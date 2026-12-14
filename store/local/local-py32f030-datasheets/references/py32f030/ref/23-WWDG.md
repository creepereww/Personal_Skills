> 来源：《PY32F030 系列参考手册 V1.3》PDF p.325-329；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.325 -->

## 23. 窗口看门狗（WWDG）

### 23.1. 简介

System window watchdog(WWDG)被用作发现一个软件 fault 的出现。通常这类软件 fault 产生于外部干

扰，或者未预测到的逻辑条件，该类 fault 引起应用程序终止正常的操作顺序。Watchdog 在一个编程的时间周

期到期时，产生一个复位信号，除非程序在 T6 位清除之前，刷新向下计数器的内容。

如果 7 位向下计数器的值在向下计数器已经达到 window 寄存器值之前被刷新，也会产生复位。这暗示了

计数器必须在一个被限制的窗口内被刷新。

WWDG 时钟来自 APB 时钟的分频，有一个可配置的时间窗口（该窗口可编程，用来发现异常的早或者晚

的应用行为）。

WWDG 最适合于需要 Watchdog 在一个精准的时序窗口响应的场景。

### 23.2. WWDG 主要特性

 可编程的自由运行递减计数器

 有条件的复位

 当向下计数器低于 0x40 时

 如果再装载后的向下计数器值在窗口之外

 早唤醒中断（Early wakeup interrupt）：当向下计数器等于 0x40 时被触发（如果该功能 enable，并且

watchdog 被激活）

### 23.3. WWDG 功能描述

如果 WWDG 被激活（WDGA bit 被置位），并且当 7 位向下计数器（T\[6:0\]位）从 0x40 减小到 0x3F（T6

被清掉），则引起复位。如果软件再装载计数器时，计数器值大于存储器 window 寄存器的值，产生复位。

应用程序必须在正常操作期间以例行的间隔，写 WWDG\_CR 寄存器，以防止复位。仅当计数器值小于

window 寄存器的值并且高于 0x3F 时，上述写操作必须发生。存在 WWDG\_CR 寄存器的值必须在 0xFF 和

0xC0 之间。

### 23.3.1. WWDG 架构框图

<!-- p.326 -->

Register interface

WWDG \_CFG

WWDG \_SR

WWDG \_CR

7-bit Downcounter(CNT)

÷4096 W\[6:0\]

readback T\[6:0\]

preload cnt\_out T\[6:0\] write to WWDG\_CR T6 WDGA

EWI EWIF wwdg\_it

pclk ÷

### WWDG

图 23-1 window watchdog 架构框图

### 23.3.2. 启动看门狗

当使用者将 option byte 中 WWDG\_SW 位选择“软件 WWDG”，watchdog 在复位后通常 disable。然后

通过设置 WWDG\_CR 寄存器的 WDGA 位，WWDG 模块被 enable，然后不能被 disable 掉，除非复位发生。

当使用者 option byte 中 WWDG\_SW 选择“硬件 WWDG”，则该模块通常在复位后 enable，并且不能被

disable 掉。

### 23.3.3. 控制递减计数器

递减计数器处于自由运行状态，即使看门狗被禁止，递减计数器仍继续递减计数。当看门狗被启用时，T6

位必须被设置，以防止立即产生一个复位。

T\[5:0\]位包含 WWDG 产生复位之前增加的计数值，该数据表示了在 watchdog 产生复位之前的时间延迟。

配置寄存器(WWDG\_CFR) 中包含窗口的上限值：要避免产生复位，递减计数器必须在其值小于窗口寄存

器的数值并且大于 0x3F 时被重新装载。

另一个重装载计数器的方法是利用早期唤醒中断(EWI)。设置 WWDG\_CFR 寄存器中的 EWI 位开启该中

断。当递减计数器到达 0x40 时，则产生此中断，相应的中断服务程序(ISR)可以用来加载计数器以防止 WWDG

复位。在 WWDG\_SR 寄存器中写’0’可以清除该中断。

### 23.3.4. 高级看门狗中断功能

提前唤醒中断（EWI）可以用在特定的安全操作，或者在复位前做数据日志的情况。通过配置

WWDG\_CFR.EWI 寄存器，可以使能 EWI 功能。当递减计数器的值达到 0x40 时，EWI 中断产生，对应的中断

处理程序 ISR 可以在产生复位前执行特定操作。

### 23.3.5. 如何编写看门狗超时程序

对 WWDG\_CR 寄存器通常通过向 T6 bit 写 1，以避免产生复位。

<!-- Image omitted -->

<!-- p.327 -->

T\[6:0\] CNT downcounter

W\[6:0\]

0x3F

Refresh not allowed Refresh allowed Time

T6 bit

RESET

图 23-2 窗口看门狗时序图

计算 WWDG 超时值的公式如下：

tWWDG = tPCLK x 4096 x 2WWDGTB\[1:0\] x (T\[5:0\] + 1) (ms)

## 23.4. WWDG 寄存器

### 23.4.1. 控制寄存器 (WWDG\_CR)

### Address offset:0x00

### Reset value:0x0000 007F

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res WDGA T\[6:0\] RS RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31:8 Reserved RES - Reserved

7 WDGA RS 0 WDGA: 激活位 (Activation bit)。 此位由软件置’1’，但仅能由硬件在复位后清’0’。 当 WDGA=1 时，看门狗可以产生复位。 0：禁止； 1：使能；

6:0 T\[6:0\] RW 32’h7F 7 位计数器（MSB 至 LSB）。 该寄存器用来存储看门狗的计数值。每 （4096x2WDGTB）个 PCLK 周期减 1.当计数值从 40h 变为 3Fh 时（T\[6\]变为 0），产生看门狗复 位。

### 23.4.2. 配置寄存器 (WWDG\_CFR)

### Address offset:0x04

### Reset value:0x0000 007F

<!-- p.328 -->

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res EWI WDGTB\[1:0\] W\[6:0\] RS RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：10 Reserved RES - Reserved

9 EWI RS 0 提前唤醒中断。 该位置 1，则当计数器值达到 40h 时，即产生中 断。 此中断由硬件在复位后清除。

8：7 WDGTB\[1:0\] RW 2’b0 时基（timer base）。 预分频器的时基设置如下： 00：CK 计数器时钟（PCLK 除以 4096）除以 1； 01：CK 计数器时钟（PCLK 除以 4096）除以 2； 10：CK 计数器时钟（PCLK 除以 4096）除以 4； 11：CK 计数器时钟（PCLK 除以 4096）除以 8；

6：0 W\[6:0\] RW 7’h7F 7 位窗口值。 该寄存器包含了用来与递减计数器进行比较用的 窗口值。

### 23.4.3. 状态寄存器 (WWDG\_SR)

### Address offset:0x08

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res EWIF RC\_W0

Bit Name R/W Reset Value Function 31：1 Reserved RES - Reserved

0 EWIF RC\_W0 0 提前唤醒中断标志。 当计数器值达到 40h，此位由硬件置 1.软件写 0 清零，写 1 无效。 当中断未被使能时，该位也置 1.

<!-- p.329 -->

### 23.4.4. WWDG 寄存器映像

O ff s et Reg iste r

0 x 0 0 WW DG

\_C R T\[6:0\]

Re set valu e 0 1 1 1 1 1 1 1

0 x 0 4 WW DG

\_CF R T\[6:0\]

Re set valu e 0 0 0 1 1 1 1 1 1 1

0 x 0 8 WW DG

\_S R Re set valu e 0
