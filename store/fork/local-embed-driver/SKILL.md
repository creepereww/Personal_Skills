---
name: local-embed-driver
description: 嵌入式驱动与底层 C 写法：模块边界与目录分层、头文件契约（opaque struct + 纯接口）、内存布局与栈预算、MMIO 寄存器必须 volatile 且用结构体指针访问、链接段放置（.noinit/.ramfunc/DMA 缓冲不进 CCM）、ISR 与任务路径分离、Cortex-M naked 故障骨架、可安全落地的重构顺序，另附显示/绘制路径的常见崩点。触发：驱动、寄存器、volatile、MMIO、DMA、缓冲区、链接脚本、section、内存对齐、指针所有权、拆文件、重构。不适用：RTOS 调度与资源生命周期（用固件那份）、状态迁移设计（用状态机那份）。
version: v0.1
---

> 成熟度 v0.1（完善中）—— 可直接改，改完回报改了什么。
> 来源：fork 自 `AmethystLuna/embedded-workbench` 的 `c-cpp-dev`，另吸收 `embedded-patterns` 与 `lvgl-pitfalls` 里属驱动/绘制层的条目，见 `.upstream`。
> 只放稳定方法，不写日期与 changelog。

# 嵌入式驱动 / 底层 C

语言基线由项目定：先看 `CLAUDE.md`、构建系统的 `-std=`、编译器配置，不要假定默认值。以下规则默认 32 位 ARM 目标，其它平台另行说明。

## 1 · 结构：目录即架构

- 一个目录 = 一个模块或一层，文件承担该层责任。读目录就能读出分层与允许的依赖方向；如果布局需要画图解释某个文件放哪，就把文件挪到不需要解释为止。
- 模块只持有自己的直接成员。`a.b` 可以，跨模块边界的 `a.b.c` 说明边界漏了——让拥有方动作，或让它把值返回。
- 面向接口设计，把表示藏在对象后面：C 用 opaque struct + 接收它的函数，C++ 用无公开数据的抽象类。字段一改名调用方就崩的，说明它从来不在接口后面。

## 2 · 声明与接口

- 头文件是模块的契约：小、完整、不含表示。
- C/C++ 共用的头文件里**不要定义变量**，`static` 也不行。头里 `extern`，在唯一的 `.c` 里定义一次。
- Doxygen 注释放头文件；实现文件专注行为。
- 头文件里避免 inline 函数，让接口面保持小。
- C 里允许简单的宏或薄封装，前提是局部、命名清楚。

## 3 · 实现

**控制流**：`goto` 在能简化清理或降低复杂度时可以用，但它是维护工具，不是首选。

**内存布局**：

- 留意函数内的局部变量突发——大数组、大结构体、一堆临时变量都是栈预算项。
- 结构体设计同时考虑语义与字节对齐。协议解析、字节流、线格式必须显式写明 packing 与端序。
- `pragma` / packing 属性只在匹配线格式需求且注释清楚时使用。
- 32 位目标上慎用 double 与 64 位整数：会带性能、兼容性、原子性问题，除非确实需要更宽位宽。
- 64 位值跨任务/中断/模块边界时，把访问方式写明：复制、拆开、加锁保护，或防止撕裂。

**堆与指针所有权**：

- 堆对象和指针持有的状态当生命周期敏感资源对待。
- 所有权、释放点、失效规则都要显式。
- 借来的指针不要留到保证有效的生命周期之外。
- 堆或指针密集的代码，把失效条件写进文档，免得后续改动误用失效对象。

## 4 · 硬件寄存器访问

MMIO 寄存器必须 `volatile`，否则编译器可能优化掉重复读写。用指向结构体的 `volatile` 指针（CMSIS/HAL 风格），不要裸转型。

```c
// CORRECT
typedef struct {
    volatile uint32_t SR;   // status  @ 0x00
    volatile uint32_t DR;   // data    @ 0x04
    volatile uint32_t BRR;  // baud    @ 0x08
    volatile uint32_t CR1;  // control @ 0x0C
} UART_Regs;
#define UART2 ((UART_Regs *)0x40004400)

// BAD: 缺 volatile —— 优化后 while 可能变死循环
#define UART_SR (*(uint32_t *)0x40001000)
while (UART_SR & TX_BUSY);
```

## 5 · 链接段放置

```c
// .noinit：看门狗/系统复位后仍保留（掉电复位不清）
uint32_t reset_reason __attribute__((section(".noinit")));

// .ramfunc：flash 编程期间要在 RAM 里执行的函数
__attribute__((section(".ramfunc")))
void flash_program_word(uint32_t addr, uint32_t data) { /* ... */ }

// DMA 缓冲：绝不能落在 CCM（紧耦合内存）里
uint8_t dma_buffer[1024] __attribute__((section(".dma_ram")));
```

## 6 · ISR 与任务路径分离

ISR 路径最小化，任务侧的工作另写 wrapper。绝不在 ISR 里调阻塞 API。

```c
static void uart_rx_isr(void) {
    BaseType_t woken = pdFALSE;
    xSemaphoreGiveFromISR(xUartSem, &woken);
    portYIELD_FROM_ISR(woken);
}

void uart_rx_process_task(void) {
    if (xSemaphoreTake(xUartSem, portMAX_DELAY) == pdTRUE) {
        parse_and_dispatch(uart_rx_buf);
    }
}
```

> 「哪些原语配哪种场景、什么时候不能持锁」属调度策略，见 `local-embed-firmware` 第 1 节。

## 7 · Cortex-M 故障处理骨架

故障处理函数必须 `naked`，否则编译器序言会在捕获异常帧之前破坏栈指针。

```c
__attribute__((naked)) void HardFault_Handler(void) {
    __asm volatile(
        "tst lr, #4\n"          // 看 EXC_RETURN bit2：MSP 还是 PSP
        "ite eq\n"
        "mrseq r0, msp\n"
        "mrsne r0, psp\n"
        "b HardFault_HandlerC\n"
    );
}
```

> 现场怎么读（CFSR/HFSR/MMFAR/BFAR、栈帧还原、PC 定位到源码）见 `local-embed-firmware/references/hardfault.md`。

## 8 · 重构

重构就是在上述边界间搬代码。先看它触碰的最高边界：挪文件改了架构，暴露类型改了契约，其余都是实现。

- 改结构时保持原意清晰；重构应提升内聚、可读、可维护，不能悄悄改行为。
- 跳过只治「坏味道」而实质不改善正确性、风险、可维护性的改动。
- 优先小步抽取，一次只拆一个职责；不要大面积重写。
- 只有复用真实存在、依赖面仍然简单时，才把 helper 提到公共代码。
- 短但语义清楚、又被多处复用的块，按「含义」命名抽成接口，不按实现细节命名。
- C 模块已经难以读懂时可以考虑转 C++，但**换语言前必须先问用户**。
- 重塑 API 或控制流时，正常、失败、恢复三条路径保持完整，改完三条都复验。
- 碰到所有权、生命周期、分配，回到第 3 节的内存布局。

## 9 · 显示 / 绘制路径的崩点

UI 动画与绘制的崩溃大多不是算法问题，是生命周期问题：

- **定时器回调晚于对象销毁** → 用 generation 计数器：创建时捕获编号，回调先比对，不一致就删掉这个过期定时器。
- **清理顺序反了** → 先删动画定时器，再 `lv_obj_clean()`。反过来定时器会打在已清理的子对象上。
- **静态控件指针悬空** → `lv_obj_clean()` / `lv_obj_del()` 之后立刻把 static 指针置 NULL，`Setup()` 里用前判空。
- **绘制路径里的 HardFault**（INVSTATE、回调指针被写坏）多半来自上面三条。

> LVGL 的布局/对齐/alpha/mask 细则原文在 `store/cache/embedded-firmware-dev/references/lvgl-pitfalls.md`（原版目录保留，随时可查）。
