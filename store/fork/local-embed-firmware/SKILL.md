---
name: local-embed-firmware
description: 嵌入式固件开发（RTOS 运行期）：FreeRTOS 任务边界与同步原语选型、ISR 上下层拆分、NVM/flash 存储的四路径保证、异步生命周期清理（pending/busy/data-ready 标志必须在 stop/init/reset/recover/power-off 每条路径清零）、一次性事件消费、模式切换的容差窗口、12 条架构原则、8 条调试铁律，另带 Cortex-M 硬故障排查分册。触发：固件、RTOS、FreeRTOS、任务卡死、栈溢出、看门狗复位、中断、ISR、存储掉数据、异步标志、状态泄漏、HardFault。不适用：裸机无异步子系统的项目（用驱动那份）。
version: v0.1
---

> 成熟度 v0.1（完善中）—— 可直接改，改完回报改了什么。
> 来源：fork 自 `AmethystLuna/embedded-workbench` 的 `embedded-firmware-dev` + `debug-methodology`，见 `.upstream`。
> 只放稳定方法，不写日期与 changelog；新增条目须在别的项目也成立。

# 嵌入式固件（运行期）

固件层的职责是让「异步的东西在每条路径上都收得干净」。设计状态迁移看 `local-embed-fsm`，寄存器与内存布局看 `local-embed-driver`，条款级审计看 `local-huawei-c-review`。

## 1 · FreeRTOS

- Give each task a clear ownership boundary. Shared resources need a deliberate synchronization strategy.
- Pick the primitive by job: task notifications for one-to-one wakeups, queues for data transfer, event groups for combined state, mutexes for mutual exclusion, semaphores for one-way signalling.
- Use a **mutex** (not a binary semaphore) when mutual exclusion matters and priority inheritance is needed.
- Make every blocking wait explicit: give a timeout unless an infinite wait is deliberate.
- Keep timer callbacks short and non-blocking — schedule work, don't do it.
- Never hold a lock across flash, storage, or other long operations.
- Size task stacks from the worst-case call chain. Re-check high-water marks after adding buffers or deeper call trees.
- Use ISR-safe APIs for interrupt-to-task handoff; keep ISR-side state capture minimal.
- Avoid priority inversion: no shared locks across blocking I/O or long processing.
- If a task can be paused / restarted / signalled from several places, define resume, timeout, and recovery paths explicitly.
- For pointers crossing task boundaries: make lifetime and invalidation rules obvious, and state whether the receiver owns, borrows, or copies.
- Prefer the smallest critical section that protects the state transition; don't wrap whole operations when narrower ordering suffices.

## 2 · 中断 / ISR

- Keep the interrupt path short, deterministic, and bounded. Capture minimum state, clear the source, defer expensive work.
- Never block, sleep, allocate heap, or call non-ISR-safe APIs from an ISR.
- Prefer a top-half / bottom-half split when the handler needs more than quick state capture and a wakeup.
- Make shared-state ownership explicit; use the minimum synchronization the data requires.
- If an ISR wakes a task, use the ISR-safe primitive and preserve yield-from-ISR behaviour.
- Define clear read / clear / re-enable ordering to avoid losing edges or creating re-trigger loops.
- No logging and no complex branching in the hot path.
- If code runs in both task and ISR context, give each a separate wrapper so the ISR-safe path stays obvious.

> 代码层面的 ISR 写法（volatile、wrapper 拆法、naked handler）见 `local-embed-driver`。

## 3 · 异步生命周期清理

Any async flag (pending, in-progress, busy, data-ready) that can be set during normal operation must be explicitly cleared in **every** stop, init, reset, recover, power-off, and error-recovery path. A stale flag silently blocks the next operation with no error.

Checklist when adding a new async operation:

```text
init()   start()   stop()   reset()   recover()   power_off()   callback/timeout
  ✓        ✓        ✓        ✓         ✓           ✓              ✓
```

Cleanup must happen **before** any new operation is attempted, not after — otherwise a stale flag can abort the new attempt inside a brief race window.

```c
// CORRECT: every async flag cleared in the stop path. No stale state survives restart.
uint8_t comm_stop_sample(void) {
    g_comm.data_ready         = false;
    g_comm.state              = COMM_STATE_IDLE;
    g_comm.activating         = false;
    g_comm.command_fail_count = 0;
    g_comm.protocol_locked    = false;
    g_comm.communication_lost = false;
    g_comm.warmup_start_time  = 0;
    comm_command_complete();                      // release any pending I/O
    memset(&g_comm_data, 0, sizeof(g_comm_data)); // reset cached data
    comm_process_faults(false);                   // clear fault detection state
    return COMM_OK;
}

// BAD: half the flags survive — the next start inherits stale state.
void comm_stop_bad(void) {
    g_comm.state = COMM_STATE_IDLE;               // only state changed
    // Missing: data_ready, protocol_locked, communication_lost, fail_count...
}
```

**Derived-state invariant**: when resetting a primary state, also reset every derived / cached value computed from it. Otherwise a cached value from the old state satisfies a precondition that should be blocked. Example: resetting `display_state` to `WarmingUp` but leaving `cached_value = 42.0` lets a downstream `if (cached_value > 0) → Ready` fire before warmup finishes.

## 4 · 一次性事件消费

When a low-level driver produces a transient event that several higher-level consumers need, use an atomic check-and-clear (consume) API rather than a shared flag each consumer clears by hand.

Manual clearing races: consumer A clears before B reads, or B reads a flag already re-set by the next cycle.

```c
// Atomic check-and-clear: every consumer observes the event exactly once
static volatile uint32_t event_latch;

uint32_t event_consume(uint32_t mask) {
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    uint32_t pending = event_latch & mask;
    event_latch &= ~mask;
    if (!primask) __enable_irq();
    return pending;                 // non-zero = event occurred this cycle
}
```

## 5 · 存储 / 持久化

- Separate object corruption from schema change. Rebuild the whole store only when versioned layout rules require it.
- Prefer recoverable writes: write primary → read back and verify → write backup → read back and verify.
- During delete, reset, or migration, preserve at least one valid recoverable copy.
- Prefer targeted repair and re-sync over destructive reinitialisation.
- Treat startup repair, steady-state writes, emergency writes, and factory reset as four separate paths, each with explicit guarantees.

## 6 · 边界分析

- When thresholds trip at edges, inspect debounce latency, sample timing, and ring-vs-bounded assumptions before touching constants.
- When behaviour diverges by mode, compare all branches side by side instead of debugging only the failing one.
- When a defect appears on one trigger path only, diff what each caller resets, preserves, or derives.
- For transient inconsistency, inspect raw, derived, and cached state separately — stale data in any layer masquerades as a timing problem.
- **Grace window**: after a mode switch, direction reversal, or re-initialisation, allow a bounded tolerance (1–2 samples) before applying steady-state thresholds. Otherwise the first post-switch sample produces false error accumulation.

## 7 · 架构原则

| # | 原则 | 判据 |
|---|---|---|
| 1 | 三层所有权 | BSP（寄存器/时序/原始值）→ Components（状态机/策略/变换）→ GUI（控件/布局/交互）；依赖只向下，下层不调上层 |
| 2 | 单一真相源 | 每份运行期状态只有一个拥有者：source of truth（只它写）→ derived（变化即重算，不长期缓存）→ cached（必须随源失效）。两个模块都"拥有"一个值 = 架构错了 |
| 5 | 双向状态迁移 | 有正向路径就必须有反向护栏。问每个状态变量「什么让它退回去」，答不出来就是潜在 bug |
| 8 | 显示策略单点计算 | 多个页面判断"显示值 / 加载中 / 错误"时，由一个函数出策略枚举，页面只渲染，不各自写 `if` |
| 10 | 模块边界尊重 | 排查前先映射：谁拥有真相、谁派生策略、谁只消费。**修拥有真相的那个，不要给消费者打补丁** |
| 11 | 布局与逻辑分离 | `Setup()` 只管控件与样式，业务判断产出 display model 结构体；`lv_obj_set_*()` 里不写业务条件 |
| 12 | UI 与下层解耦 | 页面不直连 BSP/组件，统一走 `xxx_get_display_data()` 呈现接口，返回已处理好的值和策略枚举 |

> 原则 3（Pull 优于 Push）、6（生命周期完整）、9（最小根因修复）、4（原子事件消费）、7（瞬态容差）已分别落在第 3、4、6 节与下面的调试铁律里，不重复列。

## 8 · 调试铁律

Debug by tracing values, not symptoms.

| 常见错觉 | 实情 |
|---|---|
| 「我知道 bug 在哪，直接改」 | 你知道的是**症状位置**，根因通常隔三层、在另一个模块 |
| 「再试一轮就成」 | 试错 2 次失败后，需要的是方法而不是坚持 |
| 「加个边界检查收工」 | 你在掩盖症状；真修在数据源头 |
| 「日志正常，是硬件问题」 | 没把时间戳和代码分支对上，等于没读日志 |

1. **日志先于代码** —— 一条已知时间戳的日志胜过读五个源文件。
2. **调用点普查** —— 值不更新时先数调用点：`grep -rn "sensor_update" --include="*.c"`。只有两处、其中一处在被 `wifi_connected` 门控，根因就出来了。
3. **多路径收敛** —— 多条独立路径报同一个错，找它们共读的那份状态，改一处。
4. **所有权边界映射** —— 改行为之前先分清谁拥有真相、谁派生策略、谁只消费。
5. **渐进收窄** —— 每轮把范围从现象收到机制、再收到具体状态、最后到根因。
6. **最小根因修复** —— 修 5 处以上调用点说明修错了地方；问「什么单一状态变化能让它们都不用改」。
7. **库源码即真理** —— 自研 2–3 轮失败后停下，读库源码（如 LVGL 的 `lv_line.c`）理解原生机制，再适配。

修复原则：

- 动手前先画出失败签名、事件时间线、状态迁移链。
- 修状态模型，不要用更大的上限、缓冲区或重试去糊症状。
- 优先改底层逻辑，而不是加特例分支。
- 若 bug 由进入/离开/恢复某状态触发，**验证每一条进入路径**，不只复现的那条。
- 每次修完，正常路径、失败路径、恢复路径三条都要过一遍。

## 9 · 深挖分册

| 分册 | 内容 | 何时读 |
|---|---|---|
| `references/hardfault.md` | 处理器异常四步法（Capture → Classify → Locate → Root-Cause）、Cortex-M 故障寄存器、故障类→代码缺陷映射、栈帧还原、PC 定位 | 板子进了 HardFault / MemManage / BusFault，或看门狗复位要找现场 |
