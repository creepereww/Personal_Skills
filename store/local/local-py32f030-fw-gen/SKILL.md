---
name: local-py32f030-fw-gen
description: PY32F030（Cortex-M0+、QFN24、LL 库）固件生成 —— 从嘉立创EDA网表出板级引脚配置与文档：board_config.h 引脚宏、LL GPIO 初始化（ODR 先于 MODER、AFR、上下拉、EXTI）、key/interrupt 骨架，并生成两份配套文档（固件接口.md 的逐脚功能/有效电平、片上外设接口.md 的外设配置口径）。含 QFN24 全引脚 AF/ADC/COMP/定时器映射参考、LL 参考工程的实测参数、自检脚本。触发：PY32F030 引脚配置、按原理图生成 IO 代码、写固件接口/片上外设接口文档、EXTI 尾号冲突排查。不写状态机、驱动层算法与应用层业务逻辑。
version: v0.3
---

# PY32F030 固件生成（LL 库）

> **给改我的人**：成熟度 `v0.x`（完善中）→ 可直接改，改完回报"改了哪个文件、改了什么"。
> 本 skill 跨机器通用：不写死本机路径、端口、具体工程名与位号（那些属于项目工作区）。
> 仓库规则见 `local-skills-hub`；脚本约定见 `local-script-first`。

## 范围与边界

**适用**：PY32F030 系列（Cortex-M0+，QFN24），用 **LL 库**做板级 IO 与文档。
**不适用**：晟矽微 8 位（走 `local-sinocmcu-8bit-codegen`）——那边是 `IOP/OEP/PUP/PDP` 字节赋值，与 ARM 的 `MODER/PUPDR/AFR/RCC/EXTI` 结构不同，**脚本与模板不可互抄**。

### 交付物白名单（只允许产出这些）

| 类 | 文件 | 内容 |
|---|---|---|
| A 引脚定义 | `Src/config/board_config.h` | 每个信号的 `*_PORT` / `*_PIN` / `*_AF` 宏，唯一来源 |
| B LL IO 层 | `Src/bsp/gpio.h/.c`、`key.h/.c`、`interrupt.h/.c` | GPIO 初始化、按键消抖、EXTI 事件标志 |
| C 文档 | `Src/docs/固件接口.md`、`片上外设接口.md` | 逐脚功能/有效电平/上电初值 + 外设配置口径 |

**明确不生成**：状态机（`sys_fsm.c`）、定时器/ADC/屏/Flash 的驱动实现、业务逻辑、阈值表、算法函数。
用户说"生成固件代码"一般指 A+B+C；说"把文档写好"指 C。要动状态机必须先获得明确授权。

### 两条硬口径（用户定的）

1. **严格按用户给的模板改**，只在指定段落填引脚/方向/电平/宏，不擅自补驱动层或应用层。
2. **能撤销的小改直接做**（加/删诊断行、改单行阈值、修失效路径），不必反复确认；**删章节/重写/改结构**才先说明再动手。

## 输入

1. **最新 ENET 网表**（连通性真值）——用 `local-jlceda-design-review` 的 `export_connection.py --mode netlist` 导出。
   ⚠️ 旧网表不能用于硬件对账：改版后引脚网名会变（踩过：PA2 从 SPI1_MOSI 变 RXD、PB3 从 CHG_VCC 变 TFT_EN）。**每次判定前重新导出**。
2. **芯片手册引脚表**——见 `references/py32f030-pinout.md`（QFN24 逐脚 AF/ADC/COMP/定时器映射）。
3. **用户模板/现有工程**——照模板改，不另起骨架。
4. **LL 参考工程**（可选，用于抄运行参数）——见 `references/ll-peripherals.md`。

## 六步流程

| 步 | 做什么 | 谁做 |
|---|---|---|
| 1 | 重新导出最新 ENET 网表 | 脚本 `export_connection.py`（review skill） |
| 2 | 网表 → 引脚表（端口/物理脚/引脚名/网名 + AF） | **脚本** `pinmap.py` |
| 3 | 判定每脚：方向/初值/上下拉/EXTI/角色/复用号 | **模型 + 用户确认**（唯一要动脑的一步） |
| 4 | 算寄存器口径、写 `board_config.h` + `gpio/key/interrupt` | 模型按模板写，LL 口径见下 |
| 5 | 生成两份文档 | 脚本 `doc_skeleton.py` 出骨架 + 模型补判定依据 |
| 6 | 回读自检（宏覆盖/物理脚冲突/EXTI 尾号/文档口径） | **脚本** `fw_check.py` + 模型复核 |

## 第 3 步：判定清单

| 网名特征 | 方向 | 初值 | 上下拉 | EXTI | 备注 |
|---|---|---|---|---|---|
| `LED_DIN` / `TIM3_CH1` | AF 输出 | — | 无 | no | WS2812 休眠切模拟高阻，否则 ESD 二极管给灯半上电 |
| `TIM14_CH1` / `HEAT_PWM` | AF 输出 | 0（关断） | 按硬件下拉 | no | **极性必看功率管**：低边 N-MOS 高有效；P-MOS 高边+反相也高有效，但链路不同 |
| `KEY_MI` | 输入 | — | **无**（偏置由咪头模块提供） | 上升 | `1 = 吸烟中`，读取不取反 |
| `PIN_KEY` | 输入 | — | 内部上拉 | 下降 | `0 = 按下` |
| `CHG_VCC` | 输入 | — | 内部下拉 | 上升 | `1 = 充电中`；若外部信号源未接要标待确认 |
| `HEAT_TEST*` / `HEAT_TEST1` | 输入/模拟 | — | **禁止**（破坏分压） | 上升 | 测阻时切模拟并**关掉该 EXTI**，测完恢复 |
| `RXD` / `TXD`（网名是对端视角） | AF 输入/输出 | TX 先置高 | RX 上拉 | no | 本机 TX=网名 RXD；AF 号查 pinout 表 |
| `*_SCK/MOSI/MISO/NSS` | AF 输出/输入 | CS 高 | MISO 上拉 | no | CS 休眠必须保持高，否则静态电流从 µA 跳 mA |
| `VBAT_CHK` | 模拟输入 | — | 无 | no | 分压比如 1:1，参考是 LDO 3.3V 时不需要 VREFINT 校正 |
| 未用 IO | 输出 | 0 | 无 | no | 减少悬空输入翻转电流 |

**极性判定法**：回网表看该脚另一端——
- 低边 N-MOS：S=GND、D=负载 → **高 = 导通**（本板 Q1 AON7534 加热：`PB1→R18→G`，R17 下拉）
- 高边 P-MOS：S=正电源、D=负载 → **低 = 导通**；若前面有 N-MOS 反相级，则 MCU 侧又变回高有效
- **别凭旧报告猜**——以最新网表的 S/D/G 连接为准（踩过：旧报告写"P-MOS 高边+反相"，新网表实为低边直驱）

## LL 寄存器口径（与 8 位机完全不同）

- **先写 ODR、再切 MODER**：切模式瞬间输出复位默认的 0，会让高关断信号（如 `TFT_EN`）瞬态误开。
- `MODER`：00=输入、01=输出、10=AF、11=模拟；`PUPDR`：00=无、01=上拉、10=下拉。
- `AFRL/AFRH`：每脚 4bit，AF0~AF15；`Pxy → AFRL/AFRH` 的第 y 位（y<8 用 AFRL）。
- 复用号**必查** `references/py32f030-pinout.md`，不要凭别家芯片猜（踩过：PA2 USART1_TX=AF1、PA6 TIM3_CH1=AF1、PB1 TIM14_CH1=AF0）。
- `PA13/PA14`（SWDIO/SWCLK）保持复位默认，**禁止重配**，否则调试口锁死。复位默认 **PA13 上拉（30~70k）、PA14 下拉**；PA13 上拉若遇外部到 GND 的电阻（CC 下拉 5.1k 这类）会常通 ~73µA —— 进 Stop 只清 PA13 的 `PUPDR`（`LL_GPIO_PULL_NO`，MODER/AF 不动），醒来装回 `LL_GPIO_PULL_UP`（常见坑 12）。
- **EXTI 尾号互斥**：同尾号（如都是 EXTI3）只能用一个 GPIO 源。四条唤醒要挑尾号不同的脚（本板 0/3/5/7）。
- **软开漏信号**：数据位恒 0，靠切 `OEP`/`MODER` 方向模拟开漏——拉低=输出 0，释放=输入高阻（外部上拉拉高）。**禁止推挽输出 1**（会超过对端 VDD+0.3）。驱动宏由用户给版式，不用 PMOD。
- `AFIO/EXTICR` 配 EXTI 源端口；ISR 只置事件标志并清挂起，消抖/状态机放主循环。

## 可用脚本

脚本只依赖 Python 标准库（本机 Node 起不了子进程，别用 node）。详细参数见各脚本 `--help`。

| 脚本 | 什么时候跑 |
|---|---|
| `scripts/pinmap.py <netlist.enet.json> [-o pins.csv] [--mcu U2]` | 步骤 2：网表 → 引脚表（判定列启发式预填）。读两种输入：ENET 或 `sch_parts.json` |
| `scripts/doc_skeleton.py pins.csv [--doc-dir Src/docs] [--project 名]` | 步骤 5：生成两份文档骨架（IO 表 + 外设总览），标 `[待核]` 待补 |
| `scripts/fw_check.py --src Src [--netlist netlist.enet.json]` | 步骤 6：自检宏覆盖/物理脚冲突/EXTI 尾号/文档待核残留 |

网表由 `local-jlceda-design-review` 取数：
`python export_connection.py <工作目录>/<项目>/ --project <项目> --mode netlist`。

## `pins.csv` 字段

`port,phys,pin_name,net,func,dir,init,pull,irq,irq_macro,role,note`

- `port`：`PA0`…`PB8`、`PF0`…；PY32 引脚名形如 `PA10-OSC32IN`、`PF0-OSCIN`，解析时取 `P[A-F]\d+` 前缀。
- `dir`∈`in|out|af|ana`；`init`∈`0|1`（只对 out 有意义）；`pull`∈空/`up`/`down`；`irq`∈`yes|no`。
- `irq_macro`：事件标志宏主干（如 `evt_key_pressed`），空则按 `func` 推。
- `role`∈空/`in`/`out`/`af`/`pwm`/`analog`，可逗号组合。
- `note` 写判定依据（"低边 N-MOS 高有效"这类），会进文档的"关键约束"列。

## 文档生成

### `固件接口.md` 第八章「板级 IO 事实」

固定小节：8.1 唯一来源（引脚只在 `board_config.h` 定义）→ **8.2 电源域 + 逐脚功能/有效电平表** → 8.3 上电初值与休眠态 → 8.4 EXTI 映射 → 8.5 跨外设时序约束 → 8.6 待确认（动代码前必须消掉）。
**8.2 的"有效电平"列必须写清**：低/高分别对应负载开/关，例如 `TFT_EN 低=开屏`、`RGB_EN 高=灯通电`、`KEY_MI 高=吸烟中`、`HEAT_PWM 高=加热开（低边直驱）`。

**IO 表之前先放电源域表**（域 / 电压 / 来源 / 负载），电池域写"最大 4.2V"而不是标称 3.7V，
并点明 MCU 属于哪个域。跨域信号单列一张表：分压比、**引脚最高电压**、依据（位号+阻值）。
做法与判定式见 `local-jlceda-design-review` 的 `references/hw-constraints-to-firmware.md`——
**审查原理图时就顺手采好，不要等到写固件再猜**。

### `片上外设接口.md`

固定章节：外设总览 → **时钟与电源（2.1 时钟树 / 2.2 电源域与电平约束）** → 逐外设配置（SPI1/SPI2/TIM3+DMA/加热PWM/USART/ADC/LPTIM+IWDG/DMA 冲突）→ 待确认清单。
状态标记：`[已验证]`（参考工程有可运行代码）/ `[已确认]`（用户拍板）/ `[待核]` / `[待决]`。
**参数来源优先级**：LL 参考工程实测值 > 数据手册 > 旧 HAL 代码（旧代码常有反极性、错时基）。

**2.2 要回答三个问题**：① MCU 和每个外设各在哪个域 ② 每个跨域脚的最高电压是多少、余量多少
③ 供电链断了会怎样（LDO 输入吃电池 ⇒ 低电量时 ADC 参考跟着掉 ⇒ 所有电压换算偏大、低压保护失效）。

## 常见坑

1. **网表过期**：旧 ENET 会把已改的引脚当真值——判定前必重新导出。
2. **ENET 盲区**：按 UniqueId 索引，漏掉无 UniqueId 的器件；重复 UniqueId 会整条漏掉。器件数对账用 `sch_parts.json`（`sch list`）。
3. **屏蔽区**：`sch netlist` 排除、`sch list`/`sch connectivity` 不排除；重名件会让 connectivity 整体拒绝导出（脚本用 ENET 合成兜底）。
4. **检查器报多**：`sch check` 的 `wire-contact` 要交叉验证（`bridge-check` + 坐标复核），高 severity 别直接下结论。
5. **非正交（斜）导线**让 `sch check` 整体崩溃——几何类结论标 `NOT RUN`，不能当"0 问题"。
6. **前台文档决定命令可用性**：`sch_*` 要前台原理图、`pcb_*` 要 PCB；`--project` 只路由不切前台。
7. **代码文件编码**：.src 下 `.c/.h/.md` 实际 UTF-8 + LF（别按 GBK 猜）；生成文件显式 `newline="\n"`。
8. **命名后缀差异**：网表网名 `HEAT_TEST1`/`RES_CHK_EN` 与固件信号名 `HEAT_TEST`/`RES_CHK` 指同一脚——对账按物理脚号，别按字符串匹配。
9. **IWDG 递归**：旧 `iwdg_drv.c` 的 `HAL_IWDG_MspInit()` 内部调 `HAL_IWDG_Init()` 是反的（MSP 是被 Init 调用的）；启用前先修，且要有真正的启动调用点。
10. **别把 VCC 当恒压 3.3V**：MCU 由 LDO 供电而 LDO 输入就是电池时，低电量下 LDO 退出调整区，
    **ADC 参考跟着掉**——按 `3300mV` 换算会把电池算高（真实 3.0V 读成 3.41V），低压保护形同虚设。
    判据：`V_bat(min) ≥ V_out + V_dropout` 是否成立；不成立就必须用 `VREFINT` 反推 VDDA 或分段修正。
11. **分压点要同时算"采样建立"和"上电建立"**：`τ=(R_H∥R_L)×C`。上电 5τ 内读数偏低，
    典型 1M+1M / 100nF 就是 250ms——这段时间的低压保护会误触发。

12. **SWD 默认上拉遇外部到 GND 的电阻 = 常通漏电（73µA 级）**：复位后 PA13(SWDIO) 内部上拉 30~70k、PA14(SWCLK) 内部下拉（不是都上拉）。
    机理：板上只要有一个电阻把 PA13 接到 GND（如 USB CC 下拉 5.1k 与 SWDIO 共用该脚），电源经内部上拉 + 外部电阻形成直流通路，
    `I = 3.3V/(R_ext+R_pull) ≈ 3.3/(5.1k+40k) ≈ 73µA`（30~70k 对应 44~94µA）。
    这是漏电主项，不是 Stop 本身：本族 Stop-MR ≈ 70µA（含 LPR），本工程 Stop 自身只剩 ~5µA ——
    现象是"待机几十 µA 怎么都进不了 20µA 门限 / 怀疑 LPR 没生效"。
    判断法：先量待机电流，再照原理图找 SWD 两脚上有没有到 GND（或到 VCC）的电阻，代公式看数量级对不对得上。
    改法：`gpio_enter_stop()` 里 `LL_GPIO_SetPinPull(GPIOA, LL_GPIO_PIN_13, LL_GPIO_PULL_NO)`（**只清 PUPDR，不动 MODER/AF**，
    SWD 复用保持复位默认，调试口不会锁死），唤醒路径成对恢复 `LL_GPIO_PULL_UP`；PA14 默认下拉，无此问题、不动。
    上板验证：清上拉后 78µA → 14µA（省下 ~73µA，与计算吻合）。测电流时先断开 SWD 调试器（它会拉高 PA13）。
13. **恒功率 PWM 的 duty 必须按"带载"VBAT 闭环补偿**：`duty = P·R/Vbat²` 若只用开输出那一刻的**空载** VBAT 算一次，
    带载后电池内阻压降让 VBAT 掉 → 实际 P = P_set·(V_loaded/V_open)²，高功率差得最多（见过 12W 设定只出 8W）。
    做法：进 PUFF 稳定（τ≈50ms，取 4τ=200ms）后每 100ms 用带载 VBAT 重算 duty，**限步进**（≤4%/次，防相对过流判据
    "100ms 内跌 >200mV"误报），基线随当前电压走。饱和到 100% 就是电池物理带不动。
    注意 VBAT 采样经 RC 滤波（τ 50ms）时读到的才是平均带载电压。

## 扩展点

新增一块板时：①重新导出网表 → ②跑 `pinmap.py` → ③确认判定列（尤其功率管极性）→ ④按用户模板写 A/B → ⑤`doc_skeleton.py` 出 C 骨架后补依据 → ⑥`fw_check.py` 自检。
判定口径如有新发现（新功率管拓扑、新 AF 冲突），补进本文件第 3 节与 `references/pitfalls.md`，并升版本号。
