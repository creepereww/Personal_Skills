> 来源：《PY32F030 系列参考手册 V1.3》PDF p.82-93；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.82 -->

## 9. 通用 I/O（GPIO）

9.1. 通用 IO 简介

每个 GPIO 端口有：

4 个 32 位配置寄存器(GPIOx\_MODER,GPIOx\_OTYPER,GPIOx\_OSPEEDR, GPIOx\_PUPDR)

2 个 32 位数据寄存器 (GPIOx\_IDR 和 GPIOx\_ODR)

1 个 32 位置位/复位寄存器(GPIOx\_BSRR)

1 个 32 位锁定寄存器(GPIOx\_LCKR)

2 个复用功能选择寄存器(GPIOx\_AFRH 和 GPIOx\_AFRL)。

### 9.2. 通用 IO 功能描述

 输出状态：push-pull 或者 open drain + 上拉/下拉

 数据寄存器(GPIOx\_ODR)或者外设（复用功能输出）数据输出

 每个 I/O 可进行速度选择

 输入状态：floating，pull-up/down，analog

 数据输入送给输入数据寄存器(GPIOx\_IDR)或者外设（复用功能输入）

 位置位/复位寄存器（GPIOx\_BSRR），允许对 GPIOx\_ODR 的位写访问

 锁定机制 (GPIOx\_LCKR)会冻结 I/O 口配置功能

 模拟功能

 复用功能选择寄存器（每个 IO 口最多 16 种复用功能）

 单周期内快速翻转的能力

 高度灵活的 I/O 多路选择功能，使得 I/O 口作为 GPIO，或者作为各种外设接口功能

### 9.3. 通用 IO 功能描述

每个 GPIO 的每个位，可以通过软件编程，进行几种模式的配置：

─ 输入浮空

─ 输入上拉

─ 输入下拉

─ 模拟输入

─ 开漏输出，带上拉或者下拉

─ push-pull 输出，带上拉或者下拉

─ 带上拉或者下拉的复用功能的 push-pull

─ 带上拉或者下拉的复用的开漏

每个 I/O 口可以自由编程，然而 I/O 端口寄存器必须按 32 位字、半字或者字节被访问。GPIOx\_BSRR 和

GPIOx\_BRR 寄存器允许对任何 GPIOx\_ODR 寄存器的读/更改的独立访问。这样，在读和更改访问之间产生

IRQ 时不会发生危险。

下图给出了一个 I/O 端口（1bit）的基本结构

<!-- p.83 -->

Output control P-MOS

N-MOS VDD TTL Schmitt Trigger VDD Analog input/output

Digital input

Read

Write

Read/write

Alternate function output From on-chip peripheral To on-chip peripherals, power control and EXTI

Input driver

Output driver On/off

On/off

On/off I/O pad

图 9-1 IO 端口位的基本结构

9.3.1. 通用 I/O(GPIO)

复位期间和复位后，复用功能未被激活，大多数 IO 被配置为模拟模式。

Debug 引脚默认被置于复用功能上拉或下拉模式：

─PA14-SWCLK：置于下拉模式

─PA13-SWDIO：置于上拉模式 Boot 引脚默认置于 input mode，下拉模式

─PF4-Boot：置于下拉模式 当管脚被配置为输出时，写入到输出数据寄存器（GPIOx\_ODR）的值会输出到 I/O 上。有可能会使用

push-pull 或者开漏模式的输出(低电平是输出的，高电平是 HI-Z)。 输入数据寄存器（GPIOx\_IDR）在每个 AHB 时钟会获取 I/O 脚上的电平。

所有的 GPIO 引脚都有内部的弱上拉和弱下拉电阻，可以通过 GPIOx\_PUPDR 寄存器使能或者不使能该功

能。

9.3.2. I/O 管脚复用功能多路选择和映射

设备 I/O 口通过多路选择器连着板级的外设/模块，一个外设每次可以通过复用功能连着一个 IO 口。这样可

以避免同一个 IO 口上的可用外设不会出现冲突。

每个 I/O 口上的多路选择器多达 16 种复用功能输入（AF0 to AF7），可通过寄存器 GPIOx\_AFRL (for pin

0 to 7) 和 GPIOx\_AFRH (for pin 8 to 15)来配置。

 刚复位后，多路选择器默认为 AF0。I/O 口的复用功能模式通过寄存器 GPIOx\_MODER 配置

 每个脚的复用功能分布在对应的数据手上有说明参见 2.3 节

除了这种灵活的多路选择器架构，每个外设还有复用功能可以分布在不同的 I/O 口上，以便在更小的封装上

使用到的外设数量最优化。

用户按照如下说明去配置 IO：

 调试功能：每次复位后，这些调试功能脚就是默认为调试器立即可用的复用功能脚

<!-- p.84 -->

 GPIO：在 GPIOx\_MODER 将对应 I/O 口配置为输出、输入或者模拟模式

 外设复用功能：

- 寄存器 GPIOx\_AFRL 或者 GPIOx\_AFRH 配置对应的 I/O 为复用功能 x(x=0…15)

- 寄存器 GPIOx\_OTYPER, GPIOx\_PUPDR 和 GPIOX\_OSPEEDER 分别配置类型，上拉/下拉以及输出

速度

- 寄存器 GPIOx\_MODER 是配置对应 I/O 为复用功能

 额外功能

-无论 IO 口配置成任何模式，ADC 和 COMP 功能均在 ADC 和 COMP 模块的寄存器中使能。当 IO 口用做 ADC 或者 COMP 使用时，推荐通过寄存器 GPIOx\_MODER 将该口配置为模拟模式

-对于晶振额外功能，在相应的 PWR and RCC 模块寄存器里配置各自功能。这些配置比标准的 GPIO 配置 具有更高优先级。

9.3.3. I/O 控制寄存器

每个 GPIO 口有四个 32 位内存映射控制寄存器(GPIOx\_MODER, GPIOx\_OTYPER, GPIOx\_OSPEEDR

and GPIOx\_PUPDR)，可以配置多达 16 个 I/O 口。寄存器 GPIOx\_MODER 用来选择 I/O 模式（输入、输出、 复用、模拟）。寄存器 GPIOx\_OTYPER 和 GPIOx\_OSPEEDR 用来选择输出类型（推挽或开漏）and 速度。

寄存器 GPIOx\_PUPDR 用来选择上拉/下拉不分 I/O 的方向。

### 9.3.4. I/O 数据寄存器

每个 GPIO 有 2 个 16 位内存映射的数据寄存器：输入和输出数据寄存器（GPIOx\_IDR 和

GPIOx\_ODR）。寄存器 GPIOx\_ODR 保存了要输出的数据，可读可写。输入数据寄存器（GPIOx\_IDR）用来

保存 I/O 口上的电平状态，只读的。

9.3.5. I/O 数据按位处理

置位/复位寄存器(GPIOx\_BSRR)是一个 32 位寄存器，可以将输出数据寄存器(GPIOx\_ODR)的单独每位置

位和复位。置位/复位寄存器位数是输出寄存器（GPIOx\_ODR）的两倍。

GPIOx\_ODR 的每一位对应 GPIOx\_BSRR 的两个控制位：BS(i) and BR(i)。位 BS(i)置 1 可将

GPIOx\_ODR 对应位置 1，位 BR(i)置 1 可将 GPIOx\_ODR 对应位清 0。

寄存器 GPIOx\_BSRR 任意位写 0 并不影响寄存器 GPIOx\_ODR 对应的位。如果 GPIOx\_BSRR 对某一位

同时清 0 和置 1 操作，置 1 操作具有优先权。

使用寄存器 GPIOx\_BSRR 改变寄存器 GPIOx\_ODR 的对应位只有一次性的作用，并不会锁定寄存器

GPIOx\_ODR 的位。寄存器 GPIOx\_ODR 也可以直接访问。寄存器 GPIOx\_BSRR 只是提供一种原子位操作处

理方式。

当软件编程操作 GPIOx\_ODR 的位时没必要关闭中断：在一个 AHB 写访问过程中有可能修改了一个或者多

个位。

9.3.6. GPIO 锁定机制

寄存器 GPIOx\_LCKR 通过一系列特殊写时序可以冻结 IO 的控制寄存器，包括

GPIOx\_MODER,GPIOx\_OTYPER,GPIOx\_OSPEEDR,GPIOx\_PUPDR,GPIOx\_AFRL 和 GPIOx\_AFRH。

一个特殊写/读时序可以操作寄存器 GPIOx\_LCKR。当该寄存器的 Bit16 写入正确的时序，LCKR\[15:0\]写入 值就可以锁定 I/O（在写入时序过程中，LCKR\[15:0\]写入值保持不变）。当在一个端口位上执行了锁定(LOCK)

程序，在下一次 MCU 或者外设复位之前，将不能再更改端口位的配置。GPIOx\_LCKR 的每个位冻结控制寄存

<!-- p.85 -->

器（GPIOx\_MODER、GPIOx\_OTYPER、 GPIOx\_OSPEEDR、GPIOx\_PUPDR、GPIOx\_AFRL and

GPIOx\_AFRH）对应的位。

LOCK 时序只能用字（32 位长）访问 GPIOx\_LCKR 寄存器，因为 GPIOx\_LCKR 位 16 设置的同时也会设

置\[15:0\] 位。

### 9.3.7. I/O 复用功能输入/输出模式配置

每个 I/O 有两个寄存器可以用来配置复用功能输入/输出模式。用户根据应用需求将复用功能复用到 IO 口

上。

使用寄存器 GPIOx\_AFRL 和 GPIOx\_AFRH 可以在每一个 GPIO 口多路选择许多可能的外设功能，因此应

用让每个 I/O 选择其中一种功能。AF 选择信号对于复用功能输入和复用功能输出都是相同的，对于给定 I/O 的

复用功能输入/输出可以选择单独的通道。

### 9.3.8. 外部中断/唤醒线

所有端口都有外部中断能力。为了使用外部中断线，端口必须禁止配置成模拟模式或者晶振管脚，并且输

入触发需要使能。

9.3.9. I/O 输入配置

当 I/O 口配置为输入：

 输出缓冲器不使能

 施密特触发器输入使能

 根据寄存器 GPIOx\_PUPDR 配置可使能/不使能上下拉电阻

 出现在 I/O 脚上的数据在每个 AHB 时钟被采样到输入数据寄存器

 对输入数据寄存器的读访问可得到 I/O 状态

TTL Schmitt Trigger VCC Analog input/output

Read

Write

Read/write To/from on-chip peripherals, power control and EXTI Input driver

Output driver on

On/off

On/off I/O pad

图 9-2 input floating/pull up/pull down configurations

9.3.10. I/O 输出配置

<!-- p.86 -->

当 I/O 端口被配置为输出时：

 输出缓冲器被激活

─ 开漏模式：输出寄存器上的’0’激活 N-MOS，而输出寄存器上的’1’将端口置于高阻状态(PMOS 从不被激 活)。

─ 推挽模式：输出寄存器上的’0’激活 N-MOS，而输出寄存器上的’1’将激活 P-MOS。  施密特触发输入被激活

 根据寄存器 GPIOx\_PUPDR 配置可使能/不使能上下拉电阻

 出现在 I/O 脚上的数据在每个 AHB 时钟被采样到输入数据寄存器

 对输入数据寄存器的读访问可得到 I/O 状态

 对输出数据寄存器的读访问得到后一次写的值

Output control P-MOS

N-MOS VCC TTL Schmitt Trigger VCC Analog input/output

Digital input

Read

Write

Read/write

Alternate function output From on-chip peripheral To on-chip peripherals, power control and EXTI Input driver

Output driver On

On/off

On/off I/O pad

Push-pull or open-drain

图 9-3 输出配置

### 9.3.11. 复用功能配置

当 I/O 端口被配置为复用功能时：

 在开漏或推挽式配置中，输出缓冲器被打开

 内置外设的信号驱动输出缓冲器(复用功能输出)

 施密特触发输入被激活

 根据寄存器 GPIOx\_PUPDR 配置可使能/不使能上下拉电阻

 在每个 AHB 时钟周期，出现在 I/O 脚上的数据被采样到输入数据寄存器

 读输入数据寄存器时可得到 I/O 口状态

<!-- p.87 -->

Output control P-MOS

N-MOS VCC TTL Schmitt Trigger VCC Analog input/output

Digital input

Read

Write

Read/write

Alternate function output From on-chip peripheral Alternate function input Input driver

Output driver On

On/off

On/off I/O pad

Push-pull or open-drain

图 9-4 复用功能配置

### 9.3.12. 模拟配置

当 I/O 端口被配置为模拟配置时：

 输出缓冲器被禁止；

 禁止施密特触发输入，实现了每个模拟 I/O 引脚上的零消耗。施密特触发输出值被强置 为’0’；

 弱上拉和下拉电阻被禁止（需要软件设定）；

 读取输入数据寄存器时数值为’0’。

TTL Schmitt Trigger VCC Analog input/output

Read

Write

Read/write To/from on-chip peripherals, power control and EXTI Input driver

Output driver off

On/off

On/off I/O pad 0

图 9-5 高阻抗模拟配置

<!-- p.88 -->

9.3.13. 使用 HSE/LSE 管脚作为 GPIO

当 HSE 或 LSE 功能被关闭（复位后的默认），相应的管脚可以当作正常的 GPIO 用。

当 HSE 或 LSE 功能打开（RCC\_CSR 寄存器中设置 HSEON or LSEON），需要软件配置对应的端口为模

拟端口。

当晶振配置为用户外部时钟模式，只有 OSC\_IN 或者 OSC32\_IN 保留给时钟输入，而 OSC\_OUT 或

OSC32\_OUT 脚仍然可以用作正常 GPIO。

### 9.4. GPIO 寄存器

所有 GPIO 相关寄存器都可进行 word、half word 和 byte 写操作。

### 9.4.1. GPIO 端口模式寄存器 (GPIOx\_MODER) (x=A, B, F)

Address offset: 0x00

Reset value:

 0xEBFF FFFF for GPIOA

 0xFFFF FFFF for GPIOB

 0xFFFF FCFF For GPIOF 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 MODE15\[1: 0\] MODE14\[1: 0\] MODE13\[1: 0\] MODE12\[1: 0\] MODE11\[1: 0\] MODE10\[1: 0\] MODE9\[1: 0\] MODE8\[1: 0\] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 MODE7\[1:0\] MODE6\[1:0\] MODE5\[1:0\] MODE4\[1:0\] MODE3\[1:0\] MODE2\[1:0\] MODE1\[1: 0\] MODE0\[1: 0\] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function

31：0 MODEy\[1:0\] RW y = 15..0 软件通过这些位配置相应的 I/O 模式 00: 输入模式 01: 通用输出模式 10: 复用功能模式 11: 模拟模式(reset state)

### 9.4.2. GPIO 端口输出类型寄存器(GPIOx\_OTYPER) (x = A, B, F)

Address offset: 0x04

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 OT15 OT14 OT13 OT12 OT11 OT10 OT9 OT8 OT7 OT6 OT5 OT4 OT3 OT2 OT1 OT0 rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function 31:16 Reserved

15:0 MODE\[15:0\] RW 软件配置 I/O 的输出类型 0: 推挽输出 (复位状态) 1: 开漏输出

### 9.4.3. GPIO 端口输出速度寄存器(GPIOx\_OSPEEDR) (x = A, B, F)

Address offset: 0x08

<!-- p.89 -->

Reset value: 0x0C00 0000(for port A)

Reset value: 0x0000 0000(for other ports) 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 OSPEED15 OSPEED14 OSPEED13 OSPEED12 OSPEED11 OSPEED10 OSPEED9 OSPEED8 rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 OSPEED7 OSPEED6 OSPEED5 OSPEED4 OSPEED3 OSPEED2 OSPEED1 OSPEED0 rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function

31:0 OSPEEDy\[1:0\] RW Y = 15..0 软件配置 IO 口的输出速度 00：非常低 01：低速 10：高速 11：非常高

### 9.4.4. GPIO 端口上下拉寄存器(GPIOx\_PUPDR) (x = A, B, F)

Address offset: 0x0C

### Reset value:

### 0x2400 0000(for port A)

### 0x0000 0000(for port B)

### 0x0000 0200(for port F)

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 PUPD15\[1:0 \] PUPD14\[1:0 \] PUPD13\[1:0 \] PUPD12\[1:0 \] PUPD11\[1:0 \] PUPD10\[1:0 \] PUPD9\[1:0 \] PUPD8\[1:0 \] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 PUPD7\[1:0\] PUPD6\[1:0\] PUPD5\[1:0\] PUPD4\[1:0\] PUPD3\[1:0\] PUPD2\[1:0\] PUPD1\[1:0 \] PUPD0\[1:0 \] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function

31:0 PUPDy \[1:0\] RW Y = 15..0 软件配置 I/O 口上拉或者下拉 00: 无上下拉 01: 上拉 10: 下拉 11: 保留

### 9.4.5. GPIO 端口输入数据寄存器(GPIOx\_IDR) (x = A, B, F)

Address offset: 0x10

Reset value: 0x0000 XXXX 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Reserved 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 ID15 ID14 ID13 ID12 ID11 ID10 ID9 ID8 ID7 ID6 ID5 ID4 ID3 ID2 ID1 ID0 r r r r r r r r r r r r r r r r

Bit Name R/W Reset Value Function 31:16 Reserved 15:0 Idy R y = 15..0 这是只读的，读出值位对应 I/O 口的状态

### 9.4.6. GPIO 端口输出数据寄存器(GPIOx\_ODR) (x = A, B, F)

Address offset: 0x14

<!-- p.90 -->

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Reserved 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 OD1 5 OD1 4 OD1 3 OD1 2 OD1 1 OD1 0 OD 9 OD 8 OD 7 OD 6 OD 5 OD 4 OD 3 OD 2 OD 1 OD 0 rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function 31: 16 Reserved

15: 0 Ody\[1:0\] RW y = 15..0 软件可读可写。 说明：对 GPIOx\_BSRR or GPIOx\_BRR registers. (x=A,B,F)，可以分别对各个 ODR 位进行独立的设置/ 清除。

### 9.4.7. GPIO 端口位设置/复位寄存器(GPIOx\_BSRR) (x = A, B, F)

Address offset: 0x18

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 BR15 BR14 BR13 BR12 BR11 BR10 BR9 BR8 BR7 BR6 BR5 BR4 BR3 BR2 BR1 BR0 w w w w w w w w w w w w w w w w 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 BS15 BS14 BS13 BS12 BS11 BS10 BS9 BS8 BS7 BS6 BS5 BS4 BS3 BS2 BS1 BS0 w w w w w w w w w w w w w w w w

Bit Name R/W Reset Value Function

31:16 BRy W y = 15..0 软件可写，读出来返回值是 0 0: 对对应的 ODRy 位不产生影响 1: 清除对应的 ODRy 位 注：如果同时设置 Bsy 和 Bry 的对应位，Bsy 位起作用

15: 0 BSy W y = 15..0 软件可写， 读出来返回值是 0 0: 对对应的 ODRy 位不产生影响 1: 设置对应的 ODRy 位

### 9.4.8. GPIO 端口配置锁定寄存器(GPIOx\_LCKR) (x = A, B, F)

### 当执行正确的写序列设置了 bit16（LCKK）时，该寄存器用来锁定端口位的配置。bit\[15:0\]用于锁定 GPIO

端口的配置。在规定的写入操作期间，不能改变 LCKR\[15:0\]。当对相应的端口执行了 LOCK 序列后，在下次系

### 统复位前将不能再更改端口位的配置。

注：特殊写时序用来写 GPIOx\_LCKR 寄存器。在锁定时序中仅仅只有字访问可以被执行。

### 每个锁定位冻结一种特定的配置寄存器（控制和复用功能寄存器）

Address offset: 0x1C

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res LCK K rw 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 LCK 15 LCK 14 LCK 13 LCK 12 LCK 11 LCK 10 LCK 9 LCK 8 LCK 7 LCK 6 LCK 5 LCK 4 LCK 3 LCK 2 LCK 1 LCK 0 rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function 31:17 Reserved

<!-- p.91 -->

Bit Name R/W Reset Value Function

16 LCKK RW 该位可随时读出，它只能通过锁键写入序列修改 0: 端口配置锁键位未激活 1: 端口配置锁键位被激活，下次系统复位前 GPIOx\_LCKR 寄存器被锁定 LOCK key write sequence: 锁键的写入时序：写 1->写 0->写 1->读 0->读 1, 最后一 个读可省略，但可以用来确认锁键已被激活。 注：在操作锁键的写入时序是，不能改变 LCK\[15:0\]的 值。锁键时序的任何错误都会终止锁键被激活。对端口的 任何一位首次锁键时序之后，读 LCKK 位都是返回 1,直 接 MCU 复位或者外围复位。

15: 0 LCKy RW y = 15..0 这些位可读可写但只能在 LCKK 位为 0 是写入。 0: 不锁定端口的配置 1: 锁定端口配置

### 9.4.9. GPIO 复用功能寄存器（low）(GPIOx\_AFRL) (x = A, B, F)

Address offset: 0x20

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 AFSEL7\[3:0\] AFSEL6\[3:0\] AFSEL5\[3:0\] AFSEL4\[3:0\] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 AFSEL3\[3:0\] AFSEL2\[3:0\] AFSEL1\[3:0\] AFSEL0\[3:0\] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function

31:0 AFSELy\[3:0\]（(y= 7 to 0)） RW 软件可写这些位配置复用功能 I/O AFSELy 选择: 0000:AF0 1000: AF8 0001:AF1 1001: AF9 0010:AF2 1010: AF10 0011:AF3 1011: AF11 0100:AF4 1100: AF12 0101:AF5 1101: AF13 0110:AF6 1110: AF14 0111:AF7 1111: AF15

### 9.4.10. GPIO 复用功能寄存器（high）(GPIOx\_AFRH) (x = A, B, F)

Address offset: 0x24

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 AFSEL15\[3:0\] AFSEL14\[3:0\] AFSEL13\[3:0\] AFSEL12\[3:0\] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 AFSEL11\[3:0\] AFSEL10\[3:0\] AFSEL9\[3:0\] AFSEL8\[3:0\] rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw rw

Bit Name R/W Reset Value Function

31:0 AFSELy\[3:0\]（(y= 8 to 15)） RW 软件可写这些位配置复用功能 I/O AFSELy 选择: 0000:AF0 1000: AF8 0001:AF1 1001: AF9 0010:AF2 1010: AF10 0011:AF3 1011: AF11 0100:AF4 1100: AF12 0101:AF5 1101: AF13 0110:AF6 1110: AF14 0111:AF7 1111: AF15

<!-- p.92 -->

## 9.4.11. GPIO 端口位复位寄存器 (GPIOx\_BRR) (x = A, B, F)

### Address offset: 0x28

### Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

### Res

15 14 13 2 11 10 9 8 7 6 5 4 3 2 1 0 BR15 BR14 BR13 BR12 BR11 BR10 BR9 BR8 BR7 BR6 BR5 BR4 BR3 BR2 BR1 BR0

w w w w w w w w w w w w w w w w

Bit Name R/W Reset Value Function

### 31:16 Reserved

15:0 Bry RW y = 15..0

### 这些位软件可写，读出来返回值是 0

0: 对对应的 Ody 位不产生影响

### 1: 清除对应的 Ody 位

## 9.4.12. GPIO 寄存器映像

O ff s et Reg ister

0 x 0 0 GPIO A\_M ODE R

Reset value 1 1 1 0 1 0 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1

GPIO B\_M ODE R

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1

GPIO F\_M ODE R

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1

0 x 0 4 GPIO F\_OT YPE R (x=A, B, F) Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 8 GPIO A\_O SPE EDR

Reset value 0 0 0 0 1 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 8 GPIO x\_OS PEE DR (x=B, F) Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

<!-- p.93 -->

O ff s et Reg ister

0 x 0 C GPIO A\_PU PDR

Reset value 0 0 1 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 C GPIO B\_PU PDR

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 C GPIO F\_PU PDR

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0

0 x 1 0 GPIO x\_ID R (x=A, B, F) Reset value X X X X X X X X X X X X X X X X

0 x 1 4 GPIO x\_OD R (x=A, B, F) Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 8 GPIO x\_BS RR (x=A, B, F) Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 C GPIO x\_LC KR (x=A, B, F) Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 0 GPIO x\_AF RL (x=A, B, F) AFSEL7 \[3:0\] AFSEL6 \[3:0\] AFSEL5 \[3:0\] AFSEL4 \[3:0\] AFSEL3 \[3:0\] AFSEL2 \[3:0\] AFSEL1 \[3:0\] AFSEL0 \[3:0\]

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 4 GPIO x\_AF RH (x=A, B, F) AFSEL7 \[3:0\] AFSEL6 \[3:0\] AFSEL5 \[3:0\] AFSEL4 \[3:0\] AFSEL3 \[3:0\] AFSEL2 \[3:0\] AFSEL1 \[3:0\] AFSEL0 \[3:0\]

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 8 GPIO x\_BR R (x=A, B, F) Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
