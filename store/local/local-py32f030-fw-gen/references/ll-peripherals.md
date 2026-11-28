# PY32F030 LL 外设配置口径（实测参数）

> 来源：本机 LL 参考工程 `OX7_system_LL库` 的可运行代码（`SYSTEM/clock.c`、`HARDWARE/GC9A01.c`、`zd25q32.c`、`LED.c`）
> + PXD-OX7 设计检查报告 + 最新网表核对。
> **参数优先级**：参考工程实测值 > 数据手册 > 旧 HAL 代码（旧代码常有反极性、错时基）。

## 时钟树

默认档位 **PLL 48MHz**（HSI 24MHz ×2，AHB/APB 不分频）。下面所有参数按 PCLK=48MHz 计算。

升频顺序（不可颠倒）：先加 Flash 等待周期 → HSI 校准 → 开 PLL → 切系统时钟源 → `SystemCoreClockUpdate()`。
先加等待周期再升频，否则取指会读到错误数据。

若系统只跑 24MHz：SPI1=12MHz、SPI2=6MHz、TIM3 Prescaler 改 0。

## SPI1 — 屏 GC9A01

引脚：PA1=SCK(AF0)、PA3=MOSI(AF10)；CS=PA15、DC=PA5 软件翻转。

```c
LL_APB1_GRP2_EnableClock(LL_APB1_GRP2_PERIPH_SPI1);
LL_SPI_WriteReg(SPI1, CR1, 0U);
LL_SPI_WriteReg(SPI1, CR2, 0U);              /* PY32F030 的 DS=0 即 8 位帧 */
LL_SPI_WriteReg(SPI1, CR1, SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI |
                           SPI_CR1_BIDIMODE | SPI_CR1_BIDIOE);
LL_SPI_Enable(SPI1);
```

| 项 | 值 |
|---|---|
| 模式 | 主机、单线发送（`BIDIMODE|BIDIOE`）、软件 NSS（`SSM|SSI`）、模式 0 |
| 速率 | BR=0 → PCLK/2 = 24MHz |
| 数据 | 8bit MSB 先，写 DR 用 `LL_SPI_TransmitData8()` |
| DMA | DMA1_CH1（SPI1_TX request=1） |

**关屏顺序**：先拉低 SPI 输出脚，再拉高 `TFT_EN`（P-MOS 高有效关断脚）断屏电源；重开反过来。

## SPI2 — Flash ZD25Q32

引脚：PA0=SCK(AF0)、PA4=MOSI(AF2)、PF1=MISO(AF3)、PB8=CS 软件控制（常高）。

```c
LL_APB1_GRP1_ForceReset(LL_APB1_GRP1_PERIPH_SPI2);
LL_APB1_GRP1_ReleaseReset(LL_APB1_GRP1_PERIPH_SPI2);
LL_SPI_WriteReg(SPI2, CR1, SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | SPI_CR1_BR_0);
LL_SPI_WriteReg(SPI2, CR2, SPI_CR2_FRXTH);
LL_SPI_Enable(SPI2);
```

| 项 | 值 |
|---|---|
| 模式 | 主机、全双工、软件 NSS、8bit、模式 0 |
| 速率 | BR_0 → PCLK/4 = 12MHz |
| DMA | CH1=RX(request 4)、CH2=TX(request 3) |
| 片选 | PB8 低有效；未选中与休眠都必须高，否则静态电流从 µA 跳 mA 级 |

**休眠**：发深度掉电命令 → 拉高 CS → 关 SPI2 与 DMA 时钟。
复位到 GPIO 初始化之间 CS 浮空是待机电流风险点，硬件应加 10k 上拉兜底。

## TIM3_CH1 + DMA1_CH3 — WS2812

引脚：PA6 = TIM3_CH1(AF1)；灯地由 N-MOS 开关控制（高 = 通电）。

| 项 | 值 |
|---|---|
| 计数时钟 | Prescaler=1 → 24MHz（系统 48MHz） |
| 周期 | ARR=29-1 → 827.6kHz（~1.2µs 码元） |
| 0 码 | CCR=7 ticks ≈ 0.292µs |
| 1 码 | CCR=22 ticks ≈ 0.917µs |
| 输出 | PWM 模式 1 + CCR 预装载，`CCER=CC1E` |
| DMA | DMA1_CH3，request=22（TIM3_UP），M2P、半字、内存递增、最高优先级 |
| 波形 | `wave[95]` = 4 灯 × 24bit − 1，GRB 顺序、MSB 先 |
| 帧间隔 | 210µs |

```c
LL_TIM_SetPrescaler(TIM3, 1U);
LL_TIM_SetAutoReload(TIM3, 28U);
LL_TIM_WriteReg(TIM3, CCMR1, TIM_CCMR1_OC1M_2 | TIM_CCMR1_OC1M_1 | TIM_CCMR1_OC1PE);
LL_SYSCFG_SetDMARemap_CH3(22U);
LL_DMA_ConfigTransfer(DMA1, LL_DMA_CHANNEL_3,
    LL_DMA_DIRECTION_MEMORY_TO_PERIPH | LL_DMA_MEMORY_INCREMENT |
    LL_DMA_PDATAALIGN_HALFWORD | LL_DMA_MDATAALIGN_HALFWORD | LL_DMA_PRIORITY_VERYHIGH);
LL_GPIO_SetAFPin_0_7(GPIOA, LL_GPIO_PIN_6, LL_GPIO_AF1_TIM3);
LL_TIM_EnableDMAReq_UPDATE(TIM3);
LL_TIM_EnableCounter(TIM3);
```

**关灯顺序**：先停 TIM3/DMA、把 PA6 拉低切回输出，再断灯地。
反过来做的话，浮空的 LED_GND 会经 PA6 的 ESD 二极管把灯芯片半上电，约 0.35mA/颗。

## TIM14_CH1 — 加热 PWM

引脚：PB1 = TIM14_CH1(AF0) → R18 1k → Q1(AON7534) 栅极，R17 10k 下拉到 GND。

极性由功率管拓扑定，**别凭旧报告猜**：

- 本族板卡（最新网表确认）：Q1 是**低边 N-MOS**，S=GND、D=HEAT_VOUT1、G 由 PB1 经 R18 驱动
  ⇒ **PB1 高 → Q1 导通 → 加热开，低 → 关断**，无反相级。
- 旧版本曾为"P-MOS 高边经 N-MOS 反相"：MCU 高 → 反相管导通 → P-MOS 栅极拉低 → 加热开。
  两种拓扑下 MCU 侧都是高有效，但**驱动链描述不同**，文档要按最新网表写。

```c
LL_GPIO_SetAFPin_0_7(GPIOB, LL_GPIO_PIN_1, LL_GPIO_AF0_TIM14);
LL_TIM_SetPrescaler(TIM14, PSC);              /* 频率待定，建议 1kHz 量级 */
LL_TIM_SetAutoReload(TIM14, ARR);
LL_TIM_OC_SetMode(TIM14, LL_TIM_CHANNEL_CH1, LL_TIM_OCMODE_PWM1);
LL_TIM_OC_EnablePreload(TIM14, LL_TIM_CHANNEL_CH1);
/* 高有效 ⇒ CC1P=0；TIM14 无互补输出，无需 MOE/BDTR */
LL_TIM_CC_EnableChannel(TIM14, LL_TIM_CHANNEL_CH1);
LL_TIM_EnableCounter(TIM14);
```

**TIM14 角色冲突**：旧 `timer_drv.c` 用 TIM14 做 1ms 时基（PSC=24−1、ARR=1000−1、开 TIM14_IRQn），
与加热 PWM 不兼容。解决方向：时基挪 TIM1，或 PWM 挪 PB1 的 TIM3_CH4(AF1)/TIM1_CH3N(AF2)。
**属于状态机改动，必须先获用户授权**。

## USART1 — 烧录 / 日志（待定）

PA2=TX(AF1)、PA10=RX(AF1)。网名 `RXD`/`TXD` 是**对端视角**：本机 TX(PA2) 接对端 RXD。
切 AF 前 TX 先置高避免毛刺；RX 内部上拉防空闲误判起始位。波特率/协议待定。

## ADC

本板：PB0=ADC_IN8（电池 1:1 分压）、PA7=ADC_IN7（烟弹检测，R2 1M / R3 3M 分压）。
PA2/PA3 虽映射 IN2/IN3，但已作 UART/SPI，不得再当 ADC。

| 项 | 值 |
|---|---|
| 时钟 | `ADC_CLOCK_SYNC_PCLK_DIV32` |
| 分辨率 / 对齐 | 12bit / 右对齐 |
| 扫描 / 转换 | 单次、前向、软件触发 |
| 采样时间 | `ADC_SAMPLETIME_41CYCLES_5` |
| 溢出 | 覆盖旧数据 |

LL 迁移：开 ADC 时钟 → 设分频 → 校准 → `LL_ADC_ConfigChannel()` → 软件启动 → 等 EOC → 读 DR。
PA7 测阻时切模拟并**关掉 EXTI7**，测完恢复；否则开关动作产生假边沿风暴。

## LPTIM1 / IWDG

LPTIM1：LSI 32768Hz / 128 → 256Hz，ARR=999 ⇒ 约 3.9s；`EXTI_LINE_29` 配**事件模式**（不是中断）用于 Stop 唤醒。

IWDG：分频 128、Reload 2000 → 约 7.8s 溢出；启用用编译宏 `IWDG_EN` 控制（1=启用并编译喂狗代码）。
喂狗周期 3s、LPTIM 唤醒 3.9s 均 < 7.8s。
**启用前要修旧代码问题**：`HAL_IWDG_MspInit()` 内部调 `HAL_IWDG_Init()` 是递归（MSP 是被 Init 回调的）；
工程里没有正确的启动调用点。

## DMA1 通道分配

| 通道 | 用途 A | 用途 B | 重映射 |
|---|---|---|---|
| CH1 | SPI2_RX(request 4) | SPI1_TX(request 1) | `LL_SYSCFG_SetDMARemap_CH1()` |
| CH2 | SPI2_TX(request 3) | 屏静图 DMA | `LL_SYSCFG_SetDMARemap_CH2()` |
| CH3 | TIM3_UP(WS2812, request 22) | — | 固定 |

**硬约束**：CH1/CH2 被两路共用，同一时刻只能一路。调度必须串行，不能让屏刷新与 Flash 读并发。
每次发 Flash 命令前把 CH1/CH2 重映射回 SPI2，屏静图发完再还回去；读 Flash 前恢复 CH2 外设地址。

## EXTI 映射（尾号互斥）

四条唤醒源必须挑**不同尾号**：本板 EXTI0(PF0 KEY_MI 上升) / EXTI3(PF3 PIN_KEY 下降) /
EXTI5(PB5 CHG_VCC 上升) / EXTI7(PA7 HEAT_TEST1 上升)。
ISR 只置事件标志并清挂起位，消抖和状态机放主循环。

## 上电初值与休眠

- **先写 ODR、再切 MODER**：否则切模式瞬间输出复位默认的 0，高关断脚会瞬态误开。
- 上电关断态：`TFT_EN=1`（P-MOS 高关断）、`FLASH_CS=1`、`LCD_CS=1`、`HEAT_PWM=0`、`RGB_EN=0`、`RES_CHK=0`、`LCD_DC=0`。
- 进 Stop：输出脚复位到关断态，LED_DIN 与 SPI 信号脚切模拟高阻，只保留 4 条 EXTI 唤醒。
- `PB8 FLASH_CS` 休眠必须保持高（Flash 常供，误选中静态电流跳 mA 级）。
