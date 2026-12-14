> 来源：《PY32F030 系列参考手册 V1.3》PDF p.159-166；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.159 -->

## 15. 比较器 (COMP)

### 15.1. 简介

芯片内集成 2 个通用比较器（general purpose comparators）COMP，分别是 COMP1 和 COMP2。这两

个模块可以作为单独的模块，也可以与 timer 组合在一起使用。

比较器可以被如下使用：

 被模拟信号触发，产生低功耗模式唤醒功能

 模拟信号调节

 当与来自 timer 的 PWM 输出连接时，Cycle by cycle 的电流控制回路

### 15.2. COMP 主要特性

 每个比较器有可配置的正或者负输入，以实现灵活的电压选择

 多路 I/O pin

 电源 VCC

 温度传感器的输出

 内部参考电压和通过分压提供的 3 个分数值（1/4、1/2、3/4）

 迟滞功能可配置

 可编程的速度和功耗

 输出可以被连接到 I/O 或者 timer 的输入作为触发

 OCREF\_CLR 事件（cycle by cycle 的电流控制）

 为快速 PWM shutdown 的刹车

 COMP1 和 COMP2 可以组合成 window COMP

 每个 COMP 具有中断产生能力，用作芯片从低功耗模式（sleep 和 stop 模式）的唤醒（通过 EXTI）

<!-- p.160 -->

# 15.3. COMP 功能描述

# 15.3.1. COMP 框图

+

- COMP1

+

- COMP2 COMP1\_INP

COMP1\_INM

VREFINT ¾ VREFINT ½ VREFINT ¼ VREFINT

¾ VREFINT

¼ VREFINT ½ VREFINT VREFINT COMP2\_INP

COMP2\_INM COMP2INMSEL COMP1INMSEL COMP1INPSEL

COMP1\_INP0

COMP2INPSEL

COMP2\_INP0 COMP1\_INM1

COMP2\_INM0 WINMODE COMP1\_OUT

COMP2\_OUT WINMODE

+

- OPA VREF1P2 VREFINT ¾ VREFINT ¼ VREFINT

½ VREFINT

### Scaler

COMP1\_INP1

COMP1\_INM0

COMP2\_INP1 COMP2\_INP2

COMP2\_INM1 COMP2\_INM2 COMP1\_INM2 filter

filter COMP1\_INM3

COMP2\_INM3 COMP2\_INM4 PA1 PB8

### SCALEREN

COMP1WINMODE

PA0 PB1

PA3 PB4 PB6

PA2 PB7 VCC TIM1\_BK1 TIM1\_Ocref\_clr TIM1\_ETR TIM3\_Ocref\_clr TIM16\_BK TIM17\_BK

TIM1\_BK1 TIM1\_Ocref\_clr TIM1\_ETR TIM3\_Ocref\_clr TIM16\_BK TIM17\_BK COMP1 interrupt request (to EXTI 17) COMP1\_OUT

COMP2 interrupt request (to EXTI 18) COMP2\_OUT PA0/PA6/PA11/PB0/PB5

PA2/PA7/PA12 COMP1POL

COMP2POL FLTEN FLTEN

VCC TS\_VOUT

PF3 COMP2\_INP3

PB3 TS\_VOUT

### COMP analog COMP\_CTRL

COMP2WINMODE PB2 COMP1\_INP2

### SCALEREN

## 图 15-1 比较器架构框图

# 15.3.2. COMP 管脚和内部信号

## 用作比较器输入的 I/O，必须在 GPIO 寄存器中被配置成模拟模式。

## 比较器输出可以通过在 GPIO 的复用功能通道（alternate function）连接到 I/O pin。

## 输出也可以在内部连接到各种 timer 的输入，达到以下目的：

##  连接刹车输入时，PWM 信号的紧急 shut-down

##  使用 OCREF\_CLR 输入的 Cycle-by-cycle 电流控制

##  时序测量的输入捕获

# 15.3.3. COMP 复位和时钟

## COMP 模块有两个时钟源：

## 1） PCLK（APB clock），用于给配置寄存器提供时钟

## 2） COMP 时钟，用于模拟比较器输出后的电路（模拟输出的锁存电路、滤毛刺电路等）的时钟，可选择

## 为 PCLK、LSE 或者 LSI。当需要在 stop 模式下工作时，选择 LSE 或者 LSI。

## COMP 模块的复位信号源有：

## 1）模拟比较器输出后电路（模拟输出的锁存电路、滤毛刺电路等）的复位，该复位信号包括 APB 复位源

## 和 COMP 模块软件复位源（RCC\_APBRSTR2.COMP1RST 和 RCC\_APBRSTR2.COMP2RST）

<!-- p.161 -->

15.3.4. COMP 锁定机制

比较器可以用在安全的用途，例如过流和温度保护。对于有特定功能性安全需求的应用，需要确保在寄存

器访问出错和 PC（program counter）混乱时，比较器的程序不能被改写。

由此，比较器控制和状态寄存器可以被写保护（只读）。

如果寄存器的写完成，COMPx Lock 位要被置成 1，这使得整个寄存器变成只读，包括 COMPx Lock 位。

写保护仅能够被芯片的复位信号复位掉。

15.3.5. Window 比较器

Window 比较器的作用是监测模拟电压是否在低和高阈值范围内。

可以使用两个比较器创建 window 比较器。被监测的模拟电压同时连接到两个比较器的 non-inverting（+

端）输入，高阈值和低阈值分别连接到两个比较器的 inverting 输入端（-端）。

通过使能 WINMODE 位，可以将两个比较器的 non-inverting（+输入端）连接到一起，起到节省一个 I/O

pin 的作用。

+

- COMP1

+

- COMP2 COMP1\_INP

COMP1\_INM

COMP2\_INP

COMP2\_INM Lower threshold Upper threshold Input COMP1\_OUT

COMP2\_OUT

图 15-2 window comparator

15.3.6. 迟滞

为避免在噪声信号情况产生假的输出转换，比较器可以使能带有迟滞的功能（通过使能 COMP1\_CSR 的

HYST 位，可同时打开 COMP1 和 COMP2 的迟滞功能）。

15.3.7. 功耗模式

比较器的功耗和传输延迟可以通过 COMPx\_CSR 寄存器的 PWRMODE\[1:0\]位来选择不同模式，以实现在

特定应用的最适合的 trade-off。可选的模式包括 high speed 和 medium speed 两种，相对而言 high speed

mode 下的功耗更大，传输延迟也更小。注意，当进入 stop 之前，如果选择 PWR\_CR2 寄存器 LPR=1（即选择 用 low power regulator 供电），则需要首先设定 COMP 在 Medium speed(PWRMODE=01)。

此外，为降低功耗，APB 时钟和 COMP 时钟被 RCC\_APBENR2.COMP1EN（和

RCC\_APBENR2.COMP2EN）控制，软件可在使用 COMP 模块时，才使能该寄存器。

15.3.8. 比较器滤波

可以通过设定 COMP\_FR 寄存器，使能 COMP 的输出滤波功能及相应的滤波宽度。注意该设定应在

COMP\_EN 使能前完成。

<!-- p.162 -->

COMPEN

FLTEN

比较器输出 波形

数字滤波电路输 出波形 滤波响 应时间 滤波 响应 时间

注：滤波响应时间由FLTCNT寄存器设置的值决定，响应时间为(FLTCNT+1)T

图 15-3 COMP filter

### 15.3.9. COMP 中断

比较器输出在芯片内部连接到 EXTI 控制器（extended interrupts and events）。每个比较器有单独的

EXTI line（17 和 18），并能够产生中断或者事件。相同的机制被用作从低功耗的唤醒。

### 15.4. COMP 寄存器

### 15.4.1. COMP1 控制和状态寄存器(COMP1\_CSR)

Address offset:0x00

Reset value:0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

LOCK COMP\_ OUT Re s Re s Res Re s Re s Re s Re s Re s Re s Re s PWR MODE\[1:0\] Res HYST

RW R RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

POLAR ITY Res Re s Re s WINMO DE Re s INPSEL\[1 :0\] INMSEL\[3:0\] Res Res SCAL ER

\_EN COM P1

\_EN RW - - RW - R W R W R W R W R W R W RW RW

Bit Name R/W Reset Value Function

31 LOCK RW 0 COMP1\_CSR 寄存器 lock 软件置位，系统复位清零。当被置位，则会锁定 COMP1\_CSR 寄存器的所有 32 位 0：未锁定，可读写整个寄存器 1：锁定，整个寄存器只读

30 COMP\_OUT R COMP1 输出状态 该位只读，它反映了 COMP1 在经过极性选择的输出电 平。 29：20 Reserved

19：18 PWRMODE\[1:0\] RW 0 COMP1 功耗模式选择 软件可读可写，选择了功耗和由此而来的 COMP1 的速 度。high speed 模式下功耗更大，delay 更小 00：High speed 01：Medium speed 10：High speed 11：High speed 注：该 bit 不受 LOCK 功能控制。 17 Reserved 16 HYST RW 0 COMP1 和 COMP2 迟滞功能使能控制

<!-- p.163 -->

Bit Name R/W Reset Value Function 0：迟滞功能关闭 1：迟滞功能使能

15 POLARITY RW 0 COMP1 极性选择 软件可读可写（如果没有被锁定） 0：不反向 1：反向 14：12 Reserved

11 WINMODE RW 0 COMP1 输出选择（window 模式） 软件可读可写（如果没有被锁定） 0：信号被 INPSEL\[1:0\]选择 1：COMP2 的 COMP2\_INP 信号 注意两个 COMP 的 WINMODE 模式不能同时使能。 10 Reserved

9：8 INPSEL\[1:0\] RW 00 00：PB8 01：PB2 10：PA1 11：Reserved

7：4 INMSEL\[3:0\] RW 0000 0000：1/4 VREFINT 0001：1/2 VREFINT 0010：3/4 VREFINT 0011：VREFINT 0100：VCC 0101：TS 0110：PB1 0111：Reserved 1000：PA0 其他：1/4 VREFINT 3：2 Reserved

1 SCALER\_EN RW 0 VREFINT 相关输入使能，当选择 VREFINT、3/4 VREFINT、1/2 VREFINT、1/4 VREFINT 中任何一个作 为比较器输入时，都要打开该寄存器位。 0：不打开 SCALER 1：使能 SCALER

0 COMP1\_EN RW 0 COMP1 使能位 软件可读可写（如果没有被锁定） 0：Disable 1：Enable

### 15.4.2. COMP1 滤波寄存器(COMP1\_FR)

### Address offset:0x04

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 FLTCNT1\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res FLTEN1 RW

Bit Name R/W Reset Value Function

31:16 FLTCNT1 RW 0x0 比较器 1 采样滤波计数器 采样时钟为 APB 或 LSI 或 LSE。滤波计数值可配置。采 样次数达到滤波计数值时，结果一致输出。 采样计数周期=FLTCNT\[15:0\] 15:1 Reserved 0x0

0 FLTEN1 RW 0x0 比较器 1 数字滤波功能配置 0：禁止数字滤波功能 1：使能数字滤波功能 Note: 该位必须在 COMP1\_EN 为 0 时置位

<!-- p.164 -->

### 15.4.3. COMP2 控制和状态寄存器(COMP2\_CSR)

Address offset:0x10

Reset value:0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

LOCK COMP\_O UT Re s Re s Res Re s Res Res PWR MODE\[1:0\] Res

RW R RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

POLAR ITY Res Re s Re s WINMO DE Re s INPSEL\[1: 0\] INMSEL\[3:0\] Res Res Re s COM P2

\_EN RW - - RW - RW RW R W R W R W R W RW

Bit Name R/W Reset Value Function

31 LOCK RW 0 COMP2\_CSR 寄存器 lock 软件置位，系统复位清零。当被置位，则会锁定 COMP2\_CSR 寄 存器的所有 32 位 0：未锁定，可读写整个寄存器 1：锁定，整个寄存器只读

30 COMP\_OUT R COMP2 输出状态 该位只读，它反映了 COMP2 在经过极性选择的输出电平。 29：20 Reserved

19：18 PWRMODE\[1:0\] RW COMP2 功耗模式选择 软件可读可写，选择了功耗模式和由此而来的 COMP2 的速度 00：High speed 01：Medium speed 10：High speed 11：High speed 注：该 bit 不受 LOCK 功能控制。 17：16 reserved

15 POLARITY RW COMP2 极性选择 软件可读可写（如果没有被锁定） 0：不反向 1：反向 14：12 Reserved

11 WINMODE RW COMP2 不反向的输出选择（window 模式） 软件可读可写（如果没有被锁定） 0：信号被 INPSEL\[1:0\]选择 1：COMP1 的 COMP1\_INP 信号 注意两个 COMP 的 WINMODE 模式不能同时使能。 10 Reserved

9：8 INPSEL\[1:0\] RW COMP2 不反向输入的信号选择 软件可读可写（如果没有被锁定） 00：PB4 01：PB6 10：PA3 11：PF3

7：4 INMSEL\[3:0\] RW 0000：1/4 VREFINT 0001：3/4 VREFINT 0010：1/2 VREFINT 0011：VREFINT 0100：VCC 0101：TS 0110：PB3 0111：PB7 1000：PA2 >1000：1/4 VREFINT 3：1 Reserved

<!-- p.165 -->

Bit Name R/W Reset Value Function

0 COMP2\_EN RW COMP2 使能位 软件可读可写（如果没有被锁定） 0：Disable 1：Enable

### 15.4.4. COMP2 滤波寄存器(COMP2\_FR)

### Address offset:0x14

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 FLTCNT2\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res FLTEN2 RW

Bit Name R/W Reset Value Function

31:16 FLTCNT2\[15:0\] RW 0x0 比较器 2 采样滤波计数器 采样时钟为 APB 或 LSI 或 LSE。滤波计数值可配置。采 样次数达到滤波计数值时，结果一致输出。 采样计数周期=FLTCNT\[15:0\] 15:1 Reserved 0x00

0 FLTEN2 RW 0x0 比较器 2 数字滤波功能配置 0：禁止数字滤波功能 1：使能数字滤波功能 Note: 该位必须在 COMP2\_EN 为 0 时置位

### 15.4.5. COMP 寄存器映像

O ff s et Reg iste r

0 x 0 0 CO MP 1\_C SR INMSEL \[3:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 4 CO MP 1\_F R FLTCNT1\[15:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 0 CO MP 2\_C SR INMSEL \[3:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 4 CO MP 2\_F R FLTCNT2\[15:0\]

Re set 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

<!-- p.166 -->

O ff s et Reg iste r valu e
