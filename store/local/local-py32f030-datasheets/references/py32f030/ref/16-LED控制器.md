> 来源：《PY32F030 系列参考手册 V1.3》PDF p.167-172；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.167 -->

# 16. LED 控制器

## 16.1. LED 简介

本项目支持 1~4 个 8 段式共阴极 LED 数码管的控制功能。该控制器通过 4 个支持超大灌电流

（80mA/60mA/40mA/20mA 可配置）的管脚（PB），输出对应点亮 4 个 7-segment 数码管，同一时间只点亮

### 一个数字。

## 16.2. LED 功能介绍

 框图

COM3 SEG0 SEG1 SEG2 SEG3 SEG4 SEG5 SEG6

COM2 COM1 COM0 MCU DATA3 DATA2 DATA1 DATA0

A B C D E F G DP A B C D E F G DP A B C D E F G DP A B C D E F G DP SEG7

图 16-1 系统应用框图

APB interface LED\_Data0

LED\_Data1

LED\_Data2

LED\_Data3 Seg0~seg7

LED控制电路

预分频器 LED\_COM0~3 COM0~3

Sysclk LEDClk

图 16-2 LED 架构图

 LED 控制器序列

LED controller 可以驱动 1-4 个数码管，波形如下描述：

<!-- p.168 -->

T1 T2 T1 T2 T1 T2 T1 T2 T1 T2 T1 T2 T1 T2 T1 T2

### COM0

### COM1

### COM2

### COM3

### INT

### Data0

### Data1

### Data2

### Data3

### Data0

### Data1

### Data2

### Data3

图 16-3 LED controller sequence

软件通过写 LED\_DRx 寄存器，选择要点亮的数码管。

通过软件配置 LED\_TR 寄存器，产生 T1 和 T2 的时间，达到显示数字扫描的效果。每个 T1（即点亮 1 个

数字的时间）后，可选择是否产生中断。T2 时间里，GPIO 的输出会被关闭。同一时间，只能点亮一个数字。

## 16.3. LED 寄存器

### 16.3.1. 控制寄存器 (LED\_CR)

### Address offset:0x00

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res EHS Res Res Res Res Res Res Res Res IE LED\_COM\_SEL\[1:0\] LED ON RW RW RW RW

Bit Name R/W Reset Value Function 31：13 Reserved -

12 EHS RW 00 LED 管亮度级别设置控制位。 0：非 LED COM 输出 1：LED COM 输出，IO 为大驱动能力。配合 LED IO （PA15、PB3、PB4、PB5）的 GPIO\_OSPEEDR 形成如下 驱动能力（亮度）的控制： 00：Level 0，所有被选定作为 COM 口的 IO 管脚灌电流 能力 20mA 01：Level 1，所有被选定作为 COM 口的 IO 管脚灌电流 能力 40mA 10：Level 2，所有被选定作为 COM 口的 IO 管脚灌电流 能力 60mA 11：Level 3，所有被选定作为 COM 口的 IO 管脚灌电流 能力 80mA 11：4 Reserved

3 IE RW 0 LED 中断使能位 0：LED 中断不使能 1：LED 中断使能

2：1 LED\_COM\_S EL\[1:0\] RW 00 LED 数码管位选择 00：1 个数字 01：2 个数字轮流亮灯 10：3 个数字轮流亮灯 11：4 个数字轮流亮灯

0 LEDON RW 0 LED 使能控制位 0：LED 不使能 1：LED 使能

<!-- p.169 -->

## 16.3.2. 预分频寄存器(LED\_PR)

### Address offset:0x04

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res PR\[7:0\]

### RW

Bit Name R/W Reset Value Function 31：8 Reserved -

7：0 PR\[7:0\] RW 0x00 LED 预分频系数控制位。 fLED = fPCLK/(PR+1)

### 其中：

fLED为定时器工作计数的时钟频率 fPCLK为芯片系统时钟频率 PR 为预分频系数

## 16.3.3. 时间寄存器 (LED\_TR)

### Address offset:0x08

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 T2\[7:0\] T1\[7:0\] RW RW

Bit Name R/W Reset Value Function 31：16 Reserved -

15：8 T2\[7:0\] RW 0x00 LED 切换时间控制，T2 在 fLED下计数 注：T2 不能为 0，否则硬件不会启动扫描时序。 7：0 T1\[7:0\] RW 0x00 LED 点亮时间控制，T1 在 fLED下计数

## 16.3.4. 数据寄存器 0 (LED\_DR0)

### Address offset:0x0C

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res DATA0\[7:0\]

### RW

Bit Name R/W Reset Value Function 31：8 Reserved - 7 DATA0\_DP RW 0 DATA0 的 DP 管点亮 6 DATA0\_G RW 0 DATA0 的 G 管点亮

5 DATA0\_F RW 0 DATA0 的 F 管点亮 4 DATA0\_E RW 0 DATA0 的 E 管点亮

3 DATA0\_D RW 0 DATA0 的 D 管点亮 2 DATA0\_C RW 0 DATA0 的 C 管点亮

1 DATA0\_B RW 0 DATA0 的 B 管点亮 0 DATA0\_A RW 0 DATA0 的 A 管点亮

<!-- p.170 -->

## 16.3.5. 数据寄存器 1 (LED\_DR1)

### Address offset:0x10

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res DATA1\[7:0\]

### RW

Bit Name R/W Reset Value Function 31：8 Reserved - 7 DATA1\_DP RW 0 DATA1 的 DP 管点亮

6 DATA1\_G RW 0 DATA1 的 G 管点亮

5 DATA1\_F RW 0 DATA1 的 F 管点亮

4 DATA1\_E RW 0 DATA1 的 E 管点亮

3 DATA1\_D RW 0 DATA1 的 D 管点亮

2 DATA1\_C RW 0 DATA1 的 C 管点亮

1 DATA1\_B RW 0 DATA1 的 B 管点亮

0 DATA1\_A RW 0 DATA1 的 A 管点亮

## 16.3.6. 数据寄存器 2 (LED\_DR2)

### Address offset:0x14

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res DATA2\[7:0\]

### RW

Bit Name R/W Reset Value Function 31：8 Reserved - 7 DATA2\_DP RW 0 DATA2 的 DP 管点亮

6 DATA2\_G RW 0 DATA2 的 G 管点亮

5 DATA2\_F RW 0 DATA2 的 F 管点亮

4 DATA2\_E RW 0 DATA2 的 E 管点亮

3 DATA2\_D RW 0 DATA2 的 D 管点亮

2 DATA2\_C RW 0 DATA2 的 C 管点亮

1 DATA2\_B RW 0 DATA2 的 B 管点亮

0 DATA2\_A RW 0 DATA2 的 A 管点亮

## 16.3.7. 数据寄存器 3 (LED\_DR3)

### Address offset:0x18

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res DATA3\[7:0\]

### RW

Bit Name R/W Reset Value Function 31：8 Reserved - 7 DATA3\_DP RW 0 DATA3 的 DP 管点亮

<!-- p.171 -->

Bit Name R/W Reset Value Function 6 DATA3\_G RW 0 DATA3 的 G 管点亮

5 DATA3\_F RW 0 DATA3 的 F 管点亮

4 DATA3\_E RW 0 DATA3 的 E 管点亮

3 DATA3\_D RW 0 DATA3 的 D 管点亮

2 DATA3\_C RW 0 DATA3 的 C 管点亮

1 DATA3\_B RW 0 DATA3 的 B 管点亮

0 DATA3\_A RW 0 DATA3 的 A 管点亮

## 16.3.8. 中断寄存器 (LED\_IR)

### Address offset:0x1C

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res FLAG

### RC\_W1

Bit Name R/W Reset Value Function 31：1 Reserved -

0 FLAG RC\_W1 0 硬件置位，软件写 1 清零。

### LED 完成单个数字点亮的中断标志位

0：LED 未完成单个数字的点亮 1：LED 完成单个数字的点亮

## 16.3.9. LED 寄存器映像

O ff s et Re gis ter

0 x 0 0 LE D\_ CR

Re set val ue 0 0 0 0 0

0 x 0 4 LE D\_ PR PR\[7:0\]

Re set val ue 0 0 0 0 0 0 0 0

0 x 0 8 LE D\_ TR T2\[7:0\] T1\[7:0\]

Re set val ue 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 C LE D\_ DR 0 DATA0\[7:0\]

Re set val ue 0 0 0 0 0 0 0 0

0 x LE D\_ DATA1\[7:0\]

<!-- p.172 -->

O ff s et Re gis ter

1 0 DR 1 Re set val ue 0 0 0 0 0 0 0 0

0 x 1 4 LE D\_ DR 2 DATA2\[7:0\]

Re set val ue 0 0 0 0 0 0 0 0

0 x 1 8 LE D\_ DR 3 DATA3\[7:0\]

Re set val ue 0 0 0 0 0 0 0 0

0 x 1 C LE D\_I R Re set val ue 0
