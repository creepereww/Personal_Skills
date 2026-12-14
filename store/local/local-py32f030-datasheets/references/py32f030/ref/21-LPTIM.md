> 来源：《PY32F030 系列参考手册 V1.3》PDF p.314-320；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.314 -->

# 21. 低功耗定时器(LPTIM)

### 21.1. 简介

LPTIM 是一款 16 位定时器。LPTIM 将系统从低功耗模式中唤醒的能力使得它适合于实现低功耗应用。

LPTIM 引入了一种灵活的时钟方案，可提供所需的功能和性能，同时将功耗降至最低。

### 21.2. LPTIM 主要特性

 16 位向上计数器

 3 位预分频器，具有 8 个可能的分频因子（1、2、4、8、16、32、64、128）

 可选时钟

 内部时钟源:LSE，LSI 或 APB 时钟

 16 BIT ARR 可重载寄存器

 单次模式

## 21.3. 低功耗定时器（LPTIM）功能描述

### 21.3.1. LPTIM 框图

LPTIM Register interface

IRQ interface lptim\_it lptim\_pclk Clock domain

lptim\_pclk

16-bit counter lptim\_ker\_ck clock domain

lptim\_ker\_ck Prescaler 16-bit ARR

SNGSTRT

lptim\_wkup LPTIM

图 21-1 低功耗定时器框图

### 21.3.2. LPTIM 管脚和内部信号

表 21-1 LPTIM 内部信号

Names Signal type Description lptim\_pclk Digital input LPTIM APB clock domain lptim\_ker\_ck Digital input LPTIM kernel clock lptim\_it Digital output LPTIM global interrupt

<!-- p.315 -->

Names Signal type Description lptim\_wakeup Digital output LPTIM wakeup event

21.3.3. LPTIM 复位和时钟

LPTIM 可以使用多个时钟源进行计时。

通过 RCC 模块，可以使用内部时钟信号对其进行时钟控制（该时钟信号可以在 APB、LSI、LSE 源中进行

选择）。

### 21.3.4. 预分频器

LPTIM 16 位计数器，由一个可配置的 2 次方预分频器控制驱动。预分频器分频比由 PRESC\[2:0\]控制。

下表列出了所有情况：

表 21-2 预分频系数

Programming Dividing factor 000 /1 001 /2 010 /4 011 /8 100 /16 101 /32 110 /64 111 /128

### 21.3.5. 工作模式

LPTIM 只有一种使用 timer 模式。

 一次模式：定时器从一个触发事件开始，当达到 ARR 值时停止。

要使能单次计数，SNGSTRT 位必须置 1。

一个新的触发事件将重新启动计时器。在计数器启动之后，并到达 ARR 之前的任何触发事件都将被忽略。

### 21.3.6. 寄存器更新

PRELOAD 位控制 LPTIM\_ARR 寄存器的更新方式：

 当 PRELOAD 位被复位为“0”：LPTIM\_ARR 寄存器在任何写访问后立即更新。

 当 PRELOAD 位被设为“1”时：如果定时器已经启动，则 LPTIM\_ARR 将在当前周期结束时更新。

LPTIM APB 接口和 LPTIM Kernel 逻辑使用不同的时钟，因此在 APB 写入,和写入的值被应用到计数器比较

器时，存在一定的延迟。在此延迟周期内，必须避免对这些寄存器进行任何额外的写操作。

### 21.3.7. 使能计时器

LPTIM\_CR 寄存器中的 ENABLE 位用于使能/不使能 LPTIM 内核逻辑。置位 ENABLE 位后，需要延迟两个

计数器时钟才能使能 LPTIM。

仅当 LPTIM 禁用时，才能修改 LPTIM\_CFGR 和 LPTIM\_IER 寄存器。

21.3.8. 计数器复位 INDANG

为了将 LPTIM\_CNT 寄存器的内容复位，提供复位机制：

异步复位机制：

异步复位由 LPTIM\_CR 寄存器的 RSTARE 位控制。当该位被置为 1 时，任何读 LPTIM\_CNT 寄存器的访

问都将其内容复位为零。

<!-- p.316 -->

应注意，为了可靠地读取 LPTIM\_CNT 寄存器，必须进行 2 次读访问并比较其结果，结果一致，被则认为

是读出值是可靠的。

需要注意的是：

 使能异步复位时，第一次读会复位 LPTIM\_CNT；第二次读才能读取 LPTIM\_CNT 寄存器的计数结

果。

 在 LPTIM 计数时钟选择 PCLK/HSI 时，连续访问 2 次也不能保证读出值可靠。

### 21.3.9. 调试模式（debug mode）

当芯片进入 debug 模式，取决于 DBG 模块的 DBG\_LPTIM\_STOP 位的设定，LPTIM 或者继续正常工作，

或者停止工作。

### 21.4. LPTIM 低功耗模式

表 21-3 LPTIM 不同低功耗模式的区别

模式 描述 Sleep 没有影响. LPTIM interrupts cause the device to exit Sleep mode. Stop 没有影响 when LPTIM is clocked by LSE or LSI. LPTIM interrupts cause the device to exit Stop.

### 21.5. LPTIM 中断

如果下列事件在 LPTIM\_IER 寄存器内使能，则这些事件将生成中断/唤醒事件：

 自动重新加载匹配

注意:如果在 LPTIM\_ISR 寄存器（状态寄存器）中的相应标志置 1 后，LPTIM\_IER 寄存器（中断使能寄存

器）中的相应位被置 1，则不产生中断。

中断事件 描述 自动重载匹配 当计数器寄存器的内容(LPTIM\_CNT)与自动重新加载寄存器的内容匹配(LPTIM\_ARR)，中断标志置位

### 21.6. LPTIM 寄存器

### 21.6.1. LPTIM 中断和状态寄存器 (LPTIM\_ISR)

Address offset:0x000

Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res ARRM r

Bit Name R/W Reset Value Function 31：2 Reserved - 0

1 ARRM R 0 自动重载匹配 ARRM 由硬件设置，通知应用程序 LPTIM\_CNT 寄存器值 匹配 LPTIM\_ARR 寄存器的值。向 LPTIM\_ICR 寄存器的 ARRMCF 位写入 1 可清除 ARRM 标志 0 Reserved

### 21.6.2. LPTIM 中断清除寄存器 (LPTIM\_ICR)

<!-- p.317 -->

### Address offset:0x004

### Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res Res Res Res Res Res Res Res Res Res Res

### ARRM

### CF

### Res

w

Bit Name R/W Reset Value Function 31：2 Reserved - 0

1 ARRMCF RW 0

### 自动重载匹配清除标志

向该位写入 1 可清除 LPTIM\_ISR 寄存器中的 ARRM 标志 0 Reserved

## 21.6.3. LPTIM 中断使能寄存器 (LPTIM\_IER)

### Address offset:0x008

### Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res Res Res Res Res Res Res Res Res Res Res

### ARRM

### IE

### Res

### RW

Bit Name R/W Reset Value Function 31：2 Reserved - 0 1 ARRMIE RW 0 自动重载匹配中断使能 0:ARRM 中断禁用 1:ARRM 中断使能 0 Reserved

## 21.6.4. LPTIM 配置寄存器 (LPTIM\_CFGR)

### Address offset:0x00C

### Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res PRELOAD Res Res Res Res Res Res

### rw

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res PRESC\[2:0\] Res Res Res Res Res Res Res Res Res

rw rw rw

Bit Name R/W Reset Value Function 31:23 Reserved - 0

22 PRELOAD RW 0

### 寄存器更新模式

预加载位控制 LPTIM\_ARR 寄存器更新模式 0:每次 APB 总线写访问后更新寄存器

<!-- p.318 -->

Bit Name R/W Reset Value Function 1:寄存器在当前 LPTIM 周期结束时更新 21:12 Reserved

11:9 PRESC\[2:0\] RW 0 时钟预分频器 PRESC 位配置预分频器分频系数。它可以是下列分部中的 一个因素: 000:/1 001:/2 010:/4 011:/8 100:/16 101:/32 110:/64 111:/128 8:0 Reserved - 0 保留，一直为 0

### 21.6.5. LPTIM 控制寄存器 (LPTIM\_CR)

### Address offset:0x010

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res Res Res Res Res Res Res Res RST ARE Res Res SNG STRT ENA BLE rw rw rw

Bit Name R/W Reset Value Function 31:5 Reserved - 0

4 RSTARE RW 0 读取后复位使能 此位由软件置 1 和清 0。当 RSTARE 设置为“1”时，对 LPTIM\_CNT 的任何读取访问寄存器将异步重置 LPTIM\_CNT 寄存器内容。 3:2 Reserved - 0

1 SNGSTRT RW 0 LPTIM 启动单次模式。 该位由软件置位，由硬件清零。该位置 1 将以单脉冲模式 启动 LPTIM。 注：仅当 LPTIM 使能时，此位才能置 1。它将由硬件自动 复位。

0 ENABLE RW 0 LPTIM 使能位,由软件设置和清零 0:LPTIM 禁用 1:LPTIM 使能

### 21.6.6. LPTIM 自动重装载寄存器 (LPTIM\_ARR)

### Address offset:0x018

Reset value: 0x0000 0001

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 ARR\[15:0\]

rw

Bit Name R/W Reset Value Function 31:16 Reserved - 0 保留，一直为 0

15：0 ARR RW 0x0001 自动重新加载值 ARR 是 LPTIM 的自动重载值 当 LPTIM 使能后才能更新该寄存器

<!-- p.319 -->

### 21.6.7. LPTIM 计数寄存器 (LPTIM\_CNT)

### Address offset:0x01C

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 CNT\[15:0\] R

### 21.6.8. LPTIM 寄存器映像

O ff s et Reg iste r

0 x 0 0 LPT IM\_I SR

Re set valu e 0

0 x 0 4 LPT IM\_I CR Re set valu e 0

0 x 0 8 LPT IM\_I ER Re set valu e 0

0 x 0 C LPT IM\_ CF GR

Re set valu e 0 0 0 0

0 x 1 0 LPT IM\_ CR Re set 0 0 0 Bit Name R/W Reset Value Function 31:16 Reserved - 0

15：0 CNT R 0 计数器值 当 LPTIM 以异步时钟运行时，读取 LPTIM\_CNT 寄存器可 能返回不可靠的值。因此在这种情况下，有必要执行两次 连续的读访问并验证返回的两个值是否相同。当两次连续 读取访问的值相等时，可以认为读取访问是可靠的。

<!-- p.320 -->

O ff s et Reg iste r

valu e

0 x 1 8 LPT IM\_ AR R ARR\[15:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1

0 x 1 C LPT IM\_ CN T CNT\[15:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
