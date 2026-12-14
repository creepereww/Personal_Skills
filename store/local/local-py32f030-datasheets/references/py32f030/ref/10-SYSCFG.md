> 来源：《PY32F030 系列参考手册 V1.3》PDF p.94-98；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.94 -->

# 10. 系统配置控制器(SYSCFG)

芯片内有一套配置寄存器，系统配置控制器的主要目的是：

 使能或者不使能在某些 IO pin 上的 I2C fast Mode Plus

 Remap 某些 DMA 的触发源到不同的 DMA 通道

 Remap 位于代码区间开始区域的存储器

 管理连接到 GPIO 的外部中断

 管理鲁棒性特性

### 10.1. 系统配置寄存器

### 10.1.1. SYSCFG 配置寄存器 1(SYSCFG\_CFGR1)

该寄存器用作存储器和 DMA 请求 remap 和控制特殊 IO 功能的具体配置。

有两位用作配置存储器地址 0x0000 0000 访问的种类。这两位用来选择软件的物理 remap，并 bypass 掉

硬件 BOOT 选择。在复位后，这些位使用被实际 boot 模式配置的值。

Address offset:0x00

Reset value:0x0000 000x(x 是被实际 boot 模式配置选择的存储器模式) 3 1 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

R e s I2C\_PF 1\_ANF I2C\_ PF0\_ ANF I2C\_ PB8\_ ANF I2C\_ PB7\_ ANF I2C\_ PB6\_ ANF I2C

\_ PA 12\_ AN F I2C

\_ PA 11\_ AN F I2C

\_ PA 10\_ AN F I2 C\_ PA 9\_ AN F I2C\_ PA8\_ ANF I2C\_ PA7\_ ANF I2C\_ PA3\_ ANF I2C\_ PA2\_ ANF Re s Re s

RW RW RW RW RW RW RW RW R W RW RW RW RW

1 5 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

R e s Res Res Res Res Res Re s Re s Re s Re s Res Res Res Res MEM\_M ODE \[1:0\] RW

Bit Name R/W Reset Value Function 31 Reserved RW - 可读可写

30: 18 I2C\_IOx\_ANF RW 0 I2C 相关 IO 的模拟滤波使能控制 0：模拟滤波关闭 1：模拟滤波使能 17:2 Reserved RW 0 可读可写

1:0 MEM\_MODE \[1:0\] Memory mapping 选择位 软件置位，软件清零。他们控制存储器的 0x0000 0000 地 址的 mapping。在复位后，这些位采用实际实际启动模式 配置值。 X0：Main flash, mapped 在 0x0000 0000 01：System flash , mapped 在 0x0000 0000 11：SRAM, mapped 在 0x0000 0000

### 10.1.2. SYSCFG 配置寄存器 2 (SYSCFG\_CFGR2)

Address offset:0x18

Reset value：0x0000 3 1 3 0 2 9 2 8 2 7 26 25 24 23 22 21 20 19 18 1 7 16

<!-- p.95 -->

R e s R e s R e s R e s R e s Re s Re s Res Res Res Res Res Res R es R e s Res

1 5 1 4 1 3 1 2 1 1 10 9 8 7 6 5 4 3 2 1 0

R e s R e s R e s R e s R e s ETR\_SR C\_TIM1 COMP2\_ BRK\_TI M17 COMP1\_ BRK\_TI M17 COMP2\_ BRK\_TI M16 COMP1\_ BRK\_TI M16 COMP2

\_BRK\_T IM1 COMP1

\_BRK\_T IM1 P V D

\_ L O C K R e s LO CK UP

\_L OC K

RW RW RW RW RW RW RW R W RW

Bit Name R/W Reset Value Function 31:11 Reserved - - -

10:9 ETR\_SRC

\_TIM1\[1:0\] RW 2’b00 TIMER1 ETR 输入源选择。 2’b00: ETR 来源于 GPIO 2’b01: ETR 来源于 COMP1 2’b10: ETR 来源于 COMP2 2’b11: ETR 来源于 ADC

8 COMP2\_BRK

\_TIM17 RW 0 COMP2 作为 TIMx break 输入使能。 0：COMP2 输出不作为 TIM17 break input 1：COMP2 输出作为 TIM17 break input

7 COMP1\_BRK

\_TIM17 RW 0 COMP1 作为 TIMx break 输入使能。 0：COMP1 输出不作为 TIM17 break input 1：COMP1 输出作为 TIM17 break input

6 COMP2\_BRK

\_TIM16 RW 0 COMP2 作为 TIMx break 输入使能。 0：COMP2 输出不作为 TIM16 break input 1：COMP2 输出作为 TIM16 break input

5 COMP1\_BRK

\_TIM16 RW 0 COMP1 作为 TIMx break 输入使能。 0：COMP1 输出不作为 TIM16 break input 1：COMP1 输出作为 TIM16 break input

4 COMP2\_BRK

\_TIM1 RW 0 COMP2 作为 TIMx break 输入使能。 0：COMP2 输出不作为 TIM1 break input 1：COMP2 输出作为 TIM1 break input

3 COMP1\_BRK\_ TIM1 RW 0 COMP1 作为 TIMx break 输入使能。 0：COMP1 输出不作为 TIM1 break input 1：COMP1 输出作为 TIM1 break input

2 PVD\_LOCK RW 0 PVD Lock 使能位 软件置位，系统复位清零。它可以被用作使能和锁定 PVD 连接给 TIM1/TIM16/TIM17 的刹车输入，也锁定 PWR\_CR 寄存器的 PVDE。 0：PVD 中断不与 TIM1/TIM16/TIM17 的刹车输入连接。 PVDE 位可以被应用写入。 1：PVD 中断与 TIM1/TIM16/TIM17 的刹车输入连接。 PVDE 位只读。 1 Reserved - - -

0 LOCKUP\_ LOCK RW Cortex-M0+ LOCKUP 位的使能位 软件置位，系统复位清零。它可以使能和锁定 Cortex-M0+ 的 LOCKUP(hardfault)输出给 TIM1/TIM16/TIM17 的刹车输 入。 0：Cortex-M0+的 LOCKUP 输出不与 TIM1/TIM16/TIM17 的刹车输入连接 1：Cortex-M0+的 LOCKUP 输出与 TIM1/TIM16/TIM17 的 刹车输入连接

### 10.1.3. SYSCFG 配置寄存器 3 (SYSCFG\_CFGR3)

### Address offset:0x1C

<!-- p.96 -->

Reset value:0x0000\_0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res Res DMA3\_ ACKLVL DMA3\_MAP

RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res DMA2\_ ACKLVL DMA2\_MAP Res Res DMA1\_ ACKLVL DMA1\_MAP

RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：22 Reserved

21 DMA3\_ACKLVL RW 0 DMA 通道 3 的响应速度使能 0：普通速度响应 1：快速响应

20：16 DMA3\_MAP RW 0 00000：ADC 00001：SPI1\_TX 00010：SPI1\_RX 00011：SPI2\_TX 00100：SPI2\_RX 00101：USART1\_TX 00110：USART1\_RX 00111：USART2\_TX 01000：USART2\_RX 01001：I2C\_TX 01010：I2C\_RX 01011：TIM1\_CH1 01100：TIM1\_CH2 01101：TIM1\_CH3 01110：TIM1\_CH4 01111：TIM1\_COM; 10000：TIM1\_UP 10001：TIM1\_TRIG 10010：TIM3\_CH1 10011：TIM3\_CH3 10100：TIM3\_CH4 10101：TIM3\_TRG 10110：TIM3\_UP 10111：保留 11000：TIM16\_CH1 11001：TIM16\_UP 11010：TIM17\_CH1 11011：TIM17\_UP Others：保留 15：14 Reserved

13 DMA2\_ACKLVL RW 0 DMA 通道 2 的响应速度使能 0：普通速度响应 1：快速响应

12：8 DMA2\_MAP RW 0 00000：ADC 00001：SPI1\_TX 00010：SPI1\_RX 00011：SPI2\_TX 00100：SPI2\_RX 00101：USART1\_TX 00110：USART1\_RX 00111：USART2\_TX 01000：USART2\_RX 01001：I2C\_TX 01010：I2C\_RX 01011：TIM1\_CH1 01100：TIM1\_CH2

<!-- p.97 -->

Bit Name R/W Reset Value Function 01101：TIM1\_CH3 01110：TIM1\_CH4 01111：TIM1\_COM 10000：TIM1\_UP 10001：TIM1\_TRIG 10010：TIM3\_CH1 10011：TIM3\_CH3 10100：TIM3\_CH4 10101：TIM3\_TRG 10110：TIM3\_UP 10111：保留 11000：TIM16\_CH1 11001：TIM16\_UP 11010：TIM17\_CH1 11011：TIM17\_UP Others：保留 7：6 Reserved

5 DMA1\_ACKLVL RW 0 DMA 通道 1 的响应速度使能 0：普通速度响应 1：快速响应

4：0 DMA1\_MAP RW 0 00000：ADC 00001：SPI1\_TX 00010：SPI1\_RX 00011：SPI2\_TX 00100：SPI2\_RX 00101：USART1\_TX 00110：USART1\_RX 00111：USART2\_TX 01000：USART2\_RX 01001：I2C\_TX 01010：I2C\_RX 01011：TIM1\_CH1 01100：TIM1\_CH2 01101：TIM1\_CH3 01110：TIM1\_CH4 01111：TIM1\_COM 10000：TIM1\_UP 10001：TIM1\_TRIG 10010：TIM3\_CH1 10011：TIM3\_CH3 10100：TIM3\_CH4 10101：TIM3\_TRG 10110：TIM3\_UP 10111：保留 11000：TIM16\_CH1 11001：TIM16\_UP 11010：TIM17\_CH1 11011：TIM17\_UP Others：保留

<!-- p.98 -->

### 10.1.4. SYSCFG 寄存器映像

O ff s et Re gis ter

0 x 0 0 SY SC FG

\_ CF GR 1 Re set val ue 0 0 0 0 0 0 0 0 0 0 0 0 0 X X

0 x 1 8 SY SC FG

\_ CF GR 2

Re set val ue 0 0 0 0 0 0 0 0 0 0

0 x 1 C SY SC FG

\_ CF GR 3 DMA3\_MAP \[4:0\] DMA2\_MAP \[4:0\] DMA1\_MAP \[4:0\]

Re set val ue 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
