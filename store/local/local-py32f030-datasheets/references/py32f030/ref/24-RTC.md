> 来源：《PY32F030 系列参考手册 V1.3》PDF p.330-340；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.330 -->

# 24. 实时时钟(RTC)

### 24.1. 简介

实时时钟（real time clock）是一个独立的定时器。RTC 模块拥有一组连续计数的计数器，在相应软件配置

下，可提供时钟日历的功能。修改计数器的值可以重新设置系统当前的时间和日期。

### 24.2. RTC 主要特性

 可编程的预分频系数：分频系数最高为 2 20

 32 位的可编程计数器，可用于较长时间段的测量

 2 个单独的时钟：用于 APB 接口的 PCLK 和 RTC 时钟(PCLK 时钟频率要比 RTC 时钟频率快四倍以上)

 可以选择以下三种 RTC 的时钟源：

─ HSE 时钟除以 128

─ LSE 振荡器时钟

─ LSI 振荡器时钟  3 个专门的可屏蔽中断：

─ 闹钟中断，用来产生一个软件可编程的闹钟中断

─ 秒中断，用来产生一个可编程的周期性中断信号(最长可达 1 秒)

─ 溢出中断，指示内部可编程计数器溢出并回转为 0 的状态

### 24.3. RTC 功能描述

24.3.1. 总览

RTC 由两个主要部分组成(参见下图)。第一部分(APB 接口)用来和 APB 总线相连。另一部分(RTC 核心)由

一组可编程计数器组成，分成两个主要模块： 第一个模块是 RTC 的预分频模块，它可编程产生最长为 1 秒的 RTC 时间基准 TR\_CLK。RTC 的预分频模

块包含了一个 20 位的可编程分频器(RTC 预分频器)。如果在 RTC\_CR 寄存器中设置了相应的允许位，则在每

个 TR\_CLK 周期中 RTC 产生一个中断(秒中断)。

第二个模块是一个 32 位的可编程计数器，可被初始化为当前的系统时间。系统时间按 TR\_CLK 周期累加

并与存储在 RTC\_ALR 寄存器中的可编程时间相比较，如果 RTC\_CR 控制寄存器中设置了相应允许位，比较匹

配时将产生一个闹钟中断。

<!-- p.331 -->

RTC\_PRL

RTC\_DIV calibration

RTC prescaler TR\_CLK RTC\_CNT

RTC\_ALR = RTC\_Alarm RTC\_Overflow RTC\_Second APB interface

SECIE OWF

ALRF SECF

OWIE ALRIE Reload 32bit programmable counter

NVIC interrupt controller &

&

& RTC\_CR

+

ASOS

ASOE & CCO RTC\_CLK

DIV64 PA4/PA6/PF3 RTC\_OUT

图 24-1 RTC 框图

PWR\_CR1 寄存器的 DBP 位用来控制对 RTC 寄存器的写保护禁止。默认情况 DBP=0，不能对 RTC 寄存

器进行写访问，软件置位 DBP 后，才能实现对 RTC 寄存器的写操作。

24.3.2. 复位 RTC 寄存器

RTC 的所有寄存器复位来自上电复位（POR/PDR/BOR）和 RTC 的软件复位(RCC\_BDCR.16)，其余复

位源(NRST/IWDG/WWDG/OBL/SYSRESETREQ)不起作用。

注意，当不能对 RTC 模块产生复位的复位源，不仅不能复位 RTC 模块，也不能复位送给 RTC 模块的时

钟源使能信号，也不能复位送给 RTC 模块的时钟源选择控制。

24.3.3. 读 RTC 寄存器

RTC core 与 APB 时钟是完全独立的。在配置软件访问 RTC\_DIV、RTC\_CNT、RTC\_ALR 寄存器的值都

是通过 APB 接口，但是相关的可读寄存器的更新，在内部都是在先经过 RTC clock 上升沿，又使用 APB 时钟

再次同步的。对于 RTC 的标志寄存器也是如此。

如果 APB 接口之前已经被 disable 掉，在 APB 接口被使能后立即进行读操作（此时又是在第一次对寄存器

更新之前），该读操作可能被破坏（通常读返回 0）。这种情况会出现在以下情况：

 系统复位或者上电复位

 芯片刚退出 stop 模式

在所有上面提到的情况下，RTC core 电路一直保持运行状态，而 APB 接口是被关掉的（reset 或者没有时

钟）。

相应的，当读 RTC 寄存器时，在已关闭 RTC APB 接口后，软件必须等待 RTC\_CRL 寄存器的 RSF 位（寄

存器同步标志）被硬件置位。

24.3.4. 配置 RTC 寄存器

必须通过置位 RTC\_CRL 寄存器的 CNF 位，进入配置模式，才能对 RTC\_PRL、RTC\_CNT、RTC\_ALR 寄

存器进行写操作。

<!-- p.332 -->

此外，只有之前的写操作结束，写任何 RTC 寄存器才能被使能。为使软件发现该状况，芯片在 RTC\_CR

寄存器里提供 RTOFF 状态位，用来显示寄存器正在进行的更新状态。只有当 RTOFF 状态位是 1，才能进行对

RTC 寄存器新值的写入。

配置过程

1. 查询 RTOFF，直到该 bit 变高

2. 置位 CNF 位，进入配置模式

3. 写 1 个或者多个 RTC 寄存器

4. 清零 CNF 位，退出配置模式

5. 查询 RTOFF，等待，直到变 1（检查写操作的结束）

仅当 CNF 位被清零，写操作才执行，至少要经过 3 个 RTC\_CLK 周期才能完成写操作。

24.3.5. RTC 标志的设置

在每一个 RTC CLOCK 时钟周期，更改 RTC 计数器之前,硬件置位 RTC 秒标志(SECF)。在计数器到达

0x0000 之前的最后一个 RTC 时钟周期，RTC 溢出标志(OWF)被置位。

在计数器的值到达闹钟寄存器的值加 1(RTC\_ALR+1)之前的 RTC 时钟周期，置位 RTC\_Alarm 和 RTC 闹

钟标志(ALRF)。对 RTC 闹钟的写操作必须使用下述过程之一与 RTC 秒标志同步：

（1）使用 RTC 闹钟中断，并在中断处理程序中修改 RTC 闹钟和/或 RTC 计数器。

（2）等待 RTC 控制寄存器中的 SECF 位被设置，再更改 RTC 闹钟和/或 RTC 计数器。

0002 0001 0000 0003 0002 0001 0000 0003 0002 0001 0000 0003 0002 0001 0000 0003 0002

1RTCCLK RTC\_PR

RTC\_Second

RTC\_CNT

RTC\_Alarm

ALRF 0000 0001 0002 0003 RTCCLK

can be cleared by software 0001 0000 0003

0004

图 24-2 RTC 秒和闹钟波形图示例，PR=0003，ALARM=00004

<!-- p.333 -->

0002 0001 0000 0003 0002 0001 0000 0003 0002 0001 0000 0003 0002 0001 0000 0003 0002

1RTCCLK RTC\_PR

RTC\_Second

RTC\_CNT

RTC\_Overflow

ALRF RTCCLK

can be cleared by software 0001 0000 0003

FFFFFFFB FFFFFFFC FFFFFFFD FFFFFFFE FFFFFFFF 0002

### 图 24-3 RTC 溢出波形图示例，PR=0003

## 24.3.6. RTC 校准

### 为了测量目的，RTC 时钟的 64 分频可以输出到 IO pin 上（PA4）。该功能是通过置位 CCO bit（RTCCR

### 寄存器）实现的。

### 通过配置 CAL\[6:0\] bit，时钟可以被减慢到 121 个 PPM。

Oscillator HSE/128

LSI LSE Clock calibration RTCCLK RTC

DIV64 CAL\[6:0\] bits in BKP\_RTCCR register

32768Hz

图 24-4 RTC 校准图

## 24.4. RTC 寄存器

## 24.4.1. RTC 控制寄存器 (RTC\_CRH)

### Address offset:0x00

### Reset value:0x0000

### 当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res Res Res Res Res Res Res Res Res Res OWIE

### ALR

### IE

### SEC

### IE

<!-- p.334 -->

RW RW RW

Bit Name R/W Reset Value Function 31:3 Reserved

2 OWIE RW 0 溢出中断允许位 0：不允许溢出中断 1：允许溢出中断

1 ALRIE RW 0 闹钟中断允许位 0：不允许闹钟中断 1：允许闹钟中断

0 SECIE RW 0 秒中断允许位 0：不允许秒中断 1：允许秒中断

这些位用于屏蔽中断请求。注意：系统复位后所有的中断被屏蔽，因此可通过写 RTC 寄存器来确保

### 在初始化后没有挂起的中断请求。当外设正在完成前一次写操作时(标志位 RTOFF=0)，不能对

### RTC\_CRH 寄存器进行写操作。

RTC 功能由这个控制寄存器控制。某些位必须使用专门的配置流程才能进行写操作。

### 24.4.2. RTC 控制寄存器 (RTC\_CRL)

Address offset:0x04

Reset value:0x0020

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s RTOF F CN F RSF OWF ALRF SECF

R RW RC\_W 0 RC\_W 0 RC\_W 0 RC\_W 0

Bit Name R/W Reset Value Function 31:6 Reserved

5 RTOFF R 1 RTC 操作关闭 (RTC operation OFF)，该位只读。 RTC 模块利用该位来指示对其寄存器进行的最后一次操作 的状态（指示操作是否完成）。 若此位为’0’，则表示无法对任何的 RTC 寄存器进行写操 作。 0：上一次对 RTC 寄存器的写操作仍在进行 1：上一次对 RTC 寄存器的写操作已经完成

4 CNF RW 0 配置标志 (Configuration flag) 此位必须由软件置’1’以进入配置模式，从而允许向 RTC\_CNT、RTC\_ALR 或 RTC\_PRL 寄存器写入新值。 只有当此位在被置’1’，并重新由软件清’0’后，才会执行写 操作。 0：退出配置模式(开始更新 RTC 寄存器) 1：进入配置模式

3 RSF RC\_W0 0 寄存器同步标志 (Registers synchronized flag)当 RTC\_CNT 寄存器和 RTC\_DIV 寄存器更新时，硬件置’1’该 位，软件清零该位。 在 APB 复位后，或 APB 时钟停止后，此位必须由软件 清’0’。 要进行任何的读操作之前，用户程序必须等待该位被硬件 置’1’，以确保 RTC\_CNT、RTC\_ALR 或 RTC\_PRL 已经被 同步。

<!-- p.335 -->

Bit Name R/W Reset Value Function 0：寄存器尚未被同步 1：寄存器已经被同步

2 OWF RC\_W0 0 溢出标志 (Overflow flag) 当 32 位可编程计数器溢出时，此位由硬件置’1’。如果 RTC\_CRH 寄存器中 OWIE=1，则产生中断。 此位只能由软件清’0’，写’1’无效。 0：无溢出； 1：32 位可编程计数器溢出

1 ALRF RC\_W0 0 闹钟标志 (Alarm flag) 当 32 位可编程计数器达到 RTC\_ALR 寄存器所设置的预定 值，此位由硬件置’1’。如果 RTC\_CRH 寄存器中 ALRIE=1，则产生中断。此位只能由软件清’0’，写’1’无 效。 0：无闹钟； 1：有闹钟。

0 SECF RC\_W0 0 秒标志 (Second flag) 当 32 位可编程预分频器溢出时，此位由硬件置’1’，同时 RTC 计数器加 1。 因此，此标志为分辨率可编程的 RTC 计数器提供一个周期 性的信号(通常为 1 秒)。如果 RTC\_CRH 寄存器中 SECIE=1，则产生中断。此位只能由软件清除，写’1’无 效。 0：秒标志条件不成立 1：秒标志条件成立 RTC 的功能是被该控制寄存器控制的。当外设正在继续上一次写操作时（RTOFF=0），是不能写

RTC\_CR 寄存器的。

### 24.4.3. RTC 重装载寄存器高位 (RTC\_PRLH)

PRL 寄存器保持 RTC 预分频器周期性的计数值。该寄存器是被 RTC\_CR 寄存器的 RTOFF 位写保护的，

只有 RTOFF=1，才允许进行写操作。

Address offset:0x08

Write only

Reset value:0x0000

时钟源：LSI/LSE/（HSE/128）

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res PRL\[19:16\] W W W W

Bit Name R/W Reset Value Function 31：4 Reserved

3：0 PRL\[19:16\] W 0 RTC 预分频装载值高位 (RTC prescaler reload value high)根据以下公式，这些位用来定义计数 器的时钟频率： fTR\_CLK = fRTCCLK/(PRL\[19:0\]+1) 注：不推荐使用 0 值，否则无法正确的产生 RTC 中断和标志位

### 24.4.4. RTC 重装载寄存器低位 (RTC\_PRLL)

Address offset:0x0C

Write only

<!-- p.336 -->

### Reset value:0x8000

### 时钟源：LSI/LSE/HSE

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 PRL\[15:0\] W W W W W W W W W W W W W W W W

Bit Name R/W Reset Value Function 31：16 Reserved

15：0 PRL W 0x8000 RTC 预分频装载值高位 (RTC prescaler reload value high) 根据以下公式，这些位用来定义计数器的时钟频 率： fTR\_CLK = fRTCCLK/(PRL\[19:0\]+1) 注：不推荐使用 0 值，否则无法正确的产生 RTC 中断和标志位

### 24.4.5. RTC 预分频分频因子寄存器高位 (RTC\_DIVH)

在每个 TR\_CLK 周期，RTC\_PRL 寄存器的值被重装载到 RTC prescaler 的计数器里。为了得到一个精准

的时钟，读当前 prescaler 计数器的值是可能的（不需要停止他），该值就存在 RTC\_DIV 寄存器里。

该寄存器只读属性，当 RTC\_PRL 或者 RTC\_CNT 寄存器的值发生任何变化，他都被（RTC\_PRL）重新装

### 载。

### Address offset:0x10

### Reset value:0x0000

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res RTC\_DIV\[19:16\] R R R R

Bit Name R/W Reset Value Function 31：4 Reverved 3：0 RTC\_DIV\[19:16\] R 0 RTC 时钟分频器

### 24.4.6. RTC 预分频分频因子寄存器低位 (RTC\_DIVL)

### Address offset:0x14

### Reset value:0x8000

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 DIV\[15:0\] R R R R R R R R R R R R R R R R

Bit Name R/W Reset Value Function 31：16 Reverved 15：0 DIV\[15:0\] R 0x8000 RTC 时钟分频器

<!-- p.337 -->

### 24.4.7. RTC 计数寄存器高位 (RTC\_CNTH)

RTC 模块有个 32bit 可编程的计数器，该寄存器通过两个 16bit 的寄存器访问，计数基于 prescaler 产生的

TR\_CLK。

RTC\_CNT 寄存器保持该计数器的计数值。寄存器是被写保护的，仅当 RTOFF=1 时才能进行写操作。对高

16bit 的 RTC\_CNTH 或者低 16bit 的 RTC\_CNTL 寄存器进行写操作，直接装载到相应的可编程计数器里，并重

装载了 RTC prescaler。当读操作发生，返回计数器（系统日期）的当前值。

Address offset:0x18

Reset value:0x0000

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 RTC\_CNT\[31:16\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：16 Reserved

15：0 RTC\_CNT\[31:16\] RW 0x0000 RTC core counter 的高 16bit 当读 RTC\_CNTH 寄存器时，返回 RTC 计数器寄 存器的当前值的高 16bit。只有进入配置模式才能 对该寄存器进行写操作。

### 24.4.8. RTC 计数寄存器低位 (RTC\_CNTL)

Address offset:0x1C

Reset value:0x0000

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 RTC\_CNT\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：16 Reserved

15：0 RTC\_CNT\[15:0\] RW 0x0000 RTC core counter 低 16bit 当读 RTC\_CNTL 寄存器时，返回 RTC 计数器寄 存器当前值的低 16bit。只有进入配置模式才能对 该寄存器进行写操作。

### 24.4.9. RTC 闹钟寄存器高位 (RTC\_ALRH)

当可编程计数器（计数）达到存储在 RTC\_ALR 寄存器的 32bit 值时，并产生 alarm 中断请求。该寄存器是

被 RTOFF 位写保护的，只有 RTOFF=1，才允许写访问。

Address offset:0x20

Reset value:0xFFFF

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

<!-- p.338 -->

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 RTC\_ALR\[31:16\] W W W W W W W W W W W W W W W W

Bit Name R/W Reset Value Function 31：16 Reserved

15：0 ALR\[31:16\] W 0xFFFF RTC alarm 高 16bit 软件可写 Alarm 时间的高 16bit。写该寄存器必须 进入配置模式。

### 24.4.10. RTC 闹钟寄存器高位 (RTC\_ALRL)

### Address offset:0x24

### Reset value:0xFFFF

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 RTC\_ALR\[15:0\] W W W W W W W W W W W W W W W W

Bit Name R/W Reset Value Function 31：16 Reserved

15：0 ALR\[15:0\] W 0xFFFF RTC alarm 低 16bit 软件可写 Alarm 时间的低 16bit。写该寄存器必须 进入配置模式。

### 24.4.11. RTC 时钟校准寄存器(BKP\_RTCCR)

### Address offset:0x2C

### Reset value:0x0000

当 PWR\_CR1.DBP 为 1 时，才允许写该寄存器

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res ASOS ASOE CCO CAL\[6:0\] RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：10 Reserved

9 ASOS RW 0 Alarm or second output selection 当 ASOE 位被置位，ASOS 位可以被用作选择 Pin 上输出是 RTC second pulse 还是 Alarm

pulse 信号 0：RTC Alarm pulse 信号 1：RTC second pulse 信号

8 ASOE RW 0 Alarm or second output enable 当置位该位，则由 ASOS 位决定 pin 上输出是 RTC second pulse 还是 Alarm pulse 信号。

7 CCO RW 0 Calibration clock output 0：无作用

<!-- p.339 -->

Bit Name R/W Reset Value Function 1：当该位被置位，pin 上输出 RTC clock 的 64 分频。

6：0 CAL\[6:0\] RW 0 Calibration value 该值显示了每 2 20个时钟脉冲可忽略的时钟脉冲 个数，这允许 RTC 进行校准，以 1000000/220 PPM 的 step 减慢时钟。 RTC clock 可以被减慢的从 0 到 121PPM。

### 24.4.12. RTC 寄存器映像

O ff s et Reg iste r

0 x 0 0 RT C\_ CR H Re set valu e 0 0 0

0 x 0 4 RT C\_ CR L Re set valu e 1 0 0 0 0 0

0 x 0 8 RT C\_P RL H PRL\[19:16\]

Re set valu e 0 0 0 0

0 x 0 C RT C\_P RLL PRL\[15:0\]

Re set valu e 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 0 RT C\_ DIV H RTC\_DIV \[19:16\]

Re set valu e 0 0 0 0

0 x 1 4 RT C\_ DIV L DIV\[15:0\]

Re set valu e 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 8 RT C\_ CN TH RTC\_CNT\[31:16\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 C RT C\_ CN TL RTC\_CNT\[15:0\]

Re set 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

<!-- p.340 -->

O ff s et Reg iste r

valu e

0 x 2 0 RT C\_A LR H RTC\_ALR\[31:16\]

Re set valu e 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1

0 x 2 4 RT C\_A LRL RTC\_ALR\[15:0\]

Re set valu e 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1

0 x 2 C BK P\_R TC CR CAL\[6:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0
