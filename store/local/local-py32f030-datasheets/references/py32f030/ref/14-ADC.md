> 来源：《PY32F030 系列参考手册 V1.3》PDF p.133-158；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.133 -->

# 14. 模拟/数字转换(ADC)

### 14.1. 简介

芯片具有 1 个 12 位的 SARADC（successive approximation analog-to-digital converter）。该模块共有 12

个要被测量的通道，包括 10 个外部通道和 2 个内部通道。

各通道的转换模式可以设定为单次、连续、扫描、不连续模式。转换结果存储在左对齐或者右对齐的 16 位

数据寄存器中。

模拟 watchdog 允许应用检测是否输入电压超出了用户定义的高或者低阈值。

ADC 实现了在低频率下运行，可获得很低的功耗。

### 14.2. ADC 主要特性

 高性能

 12bit、10bit、8bit 和 6bit 分辨率可配置

 ADC 转换时间：1us@12bit（1MHz）

 自校准

 可编程的采样时间

 可编程的数据对齐模式

 支持 DMA

 低功耗

 为低功耗操作，降低 PCLK 频率，而仍然维持合适的 ADC 性能

 等待模式：防止以低频 PCLK 运行产生溢出

 模拟输入通道

 10 个外部模拟输入通道：PA\[7:0\]和 PB\[1:0\]

 1 个内部 temperature sensor 通道

 1 个内部参考电压通道（VREFINT）

 转换操作启动可以通过

 软件启动

 可配置极性的硬件启动（TIM1、TIM3 或者 GPIO）

 转换模式

 单次模式(single mode)：可以转换 1 个单通道或者可以扫描一系列通道

 连续模式(continuous mode)：连续转换被选择的通道

 不连续模式(discontinuous mode)：每次触发，转换被选择的通道 1 次

 中断产生

 在采样结束

 在转换结束

 在连续转换结束

 模拟看门狗事件

 溢出事件

 模拟看门狗

<!-- p.134 -->

# 14.3. ADC 功能描述

# 14.3.1. ADC 框图

### input

### selection &

### scan Control

### start &stop

### Control

Supply and reference

Converted data start

### VIN SAR\_ADC

analog input channels Vsense Vrefint

ADC\_IN\[9:0\] CONT single/cont. CHSEL\[9:0\] CHSEL\[12:11\] & SCANDIR up/down

ADSTP

WAIT ADSTART S/W trigger

TIM1\_TRGO

TIM1\_CC4

TIM3\_TRGO EXTEN\[1:0\] trigger enable and edge selection H/W trigger

EXTSEL\[2:0\] trigger selection DISCEN discontinuous mode SMP\[2:0\] sampling time ADCAL self-calibration & power-on calibration CALSMP\[1:0\] (calibration sampling time) CALBYP (bypass calibration factor to 0) CALSET (set calibration factor)

CALSEL (offset/offset+linearity)

ADEN

OVRMOD (overrun mode) ALIGN left/right RESSEL\[1:0\] 12,10,8,6 bits

### AWDx

### analog

### watchdog

DATA\[11:0\] EOSMP EOSEQ EOC OVR AWD

### APB

### interface

DMAEN DMACFG AHB to APB slave A H B

master master CPU IRQ

DMA

### DMA request

Analog Supply 1.8V to 5V VCCA VDDA

CAL\_BOUT \[6:0\] CAL\_C5OUT\[7:0\] CAL\_C4OUT\[7:0\] CAL\_C3OUT\[7:0\] CAL\_C2OUT\[7:0\] CAL\_C1OUT\[7:0\] CAL\_C0OUT\[7:0\] conversion data

calibration factor

### ADC interrupt

AWDEN

AWDSGL

AWDCH\[4:0\]

LT\[11:0\]

HT\[11:0\] CAL\_BIO \[6:0\] CAL\_C5IO\[7:0\] CAL\_C4IO\[7:0\] CAL\_C3IO\[7:0\] CAL\_C2IO\[7:0\] CAL\_C1IO\[7:0\] CAL\_C0IO\[7:0\]

### CALFAIL

### CALON

## SAR

## ADC

## ADC\_IN0

## ADC\_IN1

## ADC\_IN2

## ADC\_IN3

## ADC\_IN4

## ADC\_IN5

## ADC\_IN6

## ADC\_IN7

## ADC\_IN8

## ADC\_IN9

## VREFINT

## TS\_VIN

## CHSEL\[3:0\]

## ADC\_EN

## SARADC

R

R

R

R

R

R

R

R

R

R

R

R

# 图 14-1 ADC channel with analog switch

<!-- p.135 -->

14.3.2. 校准 (ADCAL)

该 ADC 具有校准功能。在校准期间，ADC 计算一个用于 ADC 内部的校准因子（ADC 断电后丢失）。在

ADC 校准期间、未完成校准前，应用不能使用 ADC 模块。

在使用 ADC 转换前，要进行校准操作。校准用于消除芯片和芯片之间的，由于工艺变化引起的 offset er

ror。 校准操作包括上电校准及软件校准。

ADC 上电校准

上电后硬件会自动进行 ADC 校准。

ADC 软件校准

软件设置 ADCAL=1 可启动校准，校准只能在 ADC 未使能时 (ADEN=0)启动，且仅支持选择系统时钟作为

ADC 的时钟。当校准完成后，ADCAL 被硬件清 0。

当 ADC 的工作条件发生改变时（VCC 改变是 ADC offset 偏移的主要因素，温度改变次之），推荐进行再

次校准操作。

校准的软件操作过程：

 确认 ADEN=0、CKMODE 选择系统时钟

 设置 ADCAL=1

 等待到 ADCAL=0

### 14.3.3. ADC 开关控制 (ADEN)

芯片上电复位后，ADC 模块不使能，且处于断电模式 (ADEN=0)。

ADCEN 位用于控制位开启或关闭 ADC。

以下为启用 ADC 的过程：

1. 配 ADC\_CR 寄存器的 ADEN 位为 1

ADC 转换也由设置 ADSRART 来启动或(如果触发启动)由外部触发事件来触发启动开启。

以下为禁用 ADC 的过程：

检查 ADC\_CR 寄存器中的 ADSTART 是否为 0 以确保 ADC 不在转换过程中。若需要，可对 ADC\_CR 寄

存器中的 ADSTP 置１来停止正在进行的 ADC 转换，并等待 ADSTP 被硬件清 0(清 0 表示转换停止完成 )。

警告：在 ADCAL 被硬件清除之后的 4 个 ADC 时钟期间并且 ADCAL=1 时，ADEN 位不能被置 1。

OFF Start SMP-CONV OFF

### ADEN

### State

### EOSEQ

### ADSTART

8T Setup

图 14-2 Enabling/disabling the ADC

<!-- p.136 -->

14.3.4. ADC 时钟

ADC 具有双时钟域架构，ADC 时钟(ADC\_CLK) 独立 APB 时钟(PCLK)。ADC\_CLK 可由两种可能的时钟

源产生。

PCLK

RCC (Reset&Clock controller) APB interface

/1/2/4/8/ 16/32/64 Analog ADC

CKMODE HSI ADC\_Clk

图 14-3 ADC clock scheme

表 14-1 触发器和转换开始之间的延迟

ADC clock source CKMODE\[3:0\] 分频系数 Latency between the trigger event and the start of conversion（T 为时钟周期）

PCLK 0000 1 0 0001 2 0 0010 4 0 0011 8 0 0100 16 0 0101 32 0 0110 64 0 0111 / /

HSI 1000 1 0 1001 2 0 1010 4 0 1011 8 0 1100 16 0 1101 32 0 1110 64 0 1111 / /

14.3.5. 配置 ADC

软件必须在 ADC 禁止(ADEN 必须为 0) 的情况下改写 ADC\_CR 寄存器中的 ADCAL 和 ADEN 位。软件必

须在 ADC 开启且没有关闭请求挂起(ADEN=1)的情况下改写 ADC\_CR 寄存器中的 ADSTART。

对于以下这些 ADC\_IER、ADC\_CFGRi、ADC\_SMPR、ADC\_TR、ADC\_CHSELR 和 ADC\_CCR 寄存

器，软件必须在 ADC 开启 (ADEN = 1) 且无转换期间 (ADSTART = 0) 的情况下才能进行改写。

软件必须在 ADC 开启且无挂起请求 (ADSTART = 1) 的情况下改写 ADC\_CR 寄存器中的 ADSTP 位。

### 14.3.6. 通道选择 (CHSEL, SCANDIR)

共有 12 路复用通道：

- 10 个从 GPIO 引脚引入的模拟输入 (ADC\_IN0...ADC\_IN9)

- 2 个内部模拟输入(温度传感、内部参考电压)

ADC 可以转换一个单一通道或自动扫描一个序列通道。

被转换的通道序列必须在通道选择寄存器 ADC\_CHSELR 中编程选择：每个模拟输入通道有专门的一位选

择位。

ADC 扫描的通道顺序由 ADC\_CFGR1 中 SCANDIR 位的配置来决定：

<!-- p.137 -->

- SCANDIR=0: 向前扫描: 从通道 0 到通道 11

- SCANDIR=1: 回退扫描：从通道 11 到通道 0

温度传感器,VREFINT 内部通道

温度传感连接到 ADC\_IN10（TS\_VIN） 通道，内部参考电压连接到 ADC1\_IN11 通道（VREFINT）。

14.3.7. 可编程采样时间 (SMP)

在启动 ADC 转换之前，ADC 需要在被测电压源和内嵌采样电容间建立一个直接连接。采样时间必须足够

长以便输入电压源对内嵌电容充电到输入电压的水平。

可编程采样时间根据输入电压的输入阻抗来调整转换速度。

ADC 采样输入电压所用的 ADC 时钟个数可用 ADC\_SMPR 寄存器中的 SMP\[2:0\]位来进行修改。可编程采

样时间对所有通道都通用。如有应用需求，则可用软件改变和适应不同通道间的采样时间。

总转换时间计算如下：

tCONV = 采样时间 + (转换分辨率+0.5) x ADC 时钟周期

例如：

当 ADC\_CLK = 16MHz，分辨率为 12 位，且采样时间为 3.5 个 ADC 时钟周期：

tCONV = （3.5 + 12.5） x ADC 时钟周期= 16 x ADC 时钟周期 = 1 µs

EOSMP 标志位用来表明采样阶段的结束。

### 14.3.8. 单次转换模式 (CONT=0, DISCEN=0)

单次转换模式下，ADC 执行一次序列转换，转换所有被选的通道。当 ADC\_CFGR1 寄存器中的

CONT=0，DISCEN=0 时，ADC 为单次转换模式。

ADC 转换可由下述两种方法启动：

- 在 ADC\_CR 寄存器中设置 ADSTART 位

- 硬件触发事件

在序列通道的转换期间，每次转换完成后：

 转换的数据结果存放到 16 位寄存器 ADC\_DR 中。

 EOC(转换结束标志)标志置位

 若 EOCIE 位置位则产生一个中断。

通道序列转换完成后：

 EOSEQ(序列结束) 标志置位

 若 EOSIE 位置位则产生一个中断

转换结束后，ADC 停止直到新的触发事件或 ADSTART 重新置位。

注：若转换单一通道，则可编程一个长度为 1 的一个转换序列。

14.3.9. 连续转换模式 (CONT=1)

在连续转换模式中，当软件或硬件触发事件产生，ADC 执行一个序列转换。转换所有的通道一次且自动重

新开始执行相同的序列转换。当寄存器 ADC\_CFGR1 中的 CONT=1 时， ADC 选择为连续转换模式。ADC 转

换可由下述两种方法启动：

 在 ADC\_CR 寄存器中设置 ADSTART 位

 硬件触发事件 在序列通道的转换期间，每次转换完成后：

<!-- p.138 -->

 转换的数据结果存放到 16 位寄存器 ADC\_DR 中

 EOC (转换结束标志)标志置位

 若 EOCIE 位置位则产生一个中断。

通道序列转换完成后：

 EOSEQ(序列结束)标志置位

 若 EOSEQIE 位置位则产生一个中断

一次序列转换结束后，ADC 立即重新转换相同的序列通道。 注：若转换单一通道，则可编程一个长度为 1 的一个转换序列。

ADC 不能同时处于 discontinuous 转换模式和 continuous 转换模式，在这种情况下 (DISCEN=1，

CONT=1)，其表现为单次转换模式。

### 14.3.10. 非连续转换模式 (DISCEN=1)

该模式由设置 ADC\_CFGR1 寄存器中的 DISCEN 位来开启。

在这个模式 (DISCEN=1)下，需要硬件或软件的触发事件去启动定义在一个序列中的每次转换。

相反，DISCEN=0 时，一个硬件或软件的触发事件，就可以启动定义在一个序列中的所有转换。

例如：

DISCEN=1, 需要转换的通道为：0, 3, 7, 10

－ 1 st 触发：通道 0 被转换且一个 EOC 事件产生

－ 2 nd 触发：通道 3 被转换且一个 EOC 事件产生

－ 3 rd 触发：通道 7 被转换且一个 EOC 事件产生

－ 4 th 触发：通道 10 被转换且产生 EOC 和 EOSEQ 事件

－ 5 th 触发：通道 0 被转换且一个 EOC 事件产生

－ 6 th 触发：通道 3 被转换且一个 EOC 事件产生

－ ... DISCEN=0, 需要转换的通道为：0, 3, 7, 10

－ 1 st 触发：整个完整的序列转换，依次为通道 0, 3, 7 和 10。

每次转换完成，产生一个 EOC 事件，转换到最后一个通道，除产生 EOC 外，还产生一个 EOSEQ 事件。

－ 任何触发事件都会重新开始完整的序列转换。 注：让 ADC 同时处于连续模式和连续转换模式是不可能的事情， 在这种情况下( DISCEN =1，CONT=1 )，其

表现为单次转换模式。

14.3.11. 启动 ADC 转换 (ADSTART)

软件用设置 ADSTART=1 启动 ADC 转换。

当 ADSTART 设置，则转换：

 当 EXTEN=0x0(软件触发) 时，立即开始

 当 if EXTEN ≠ 0x0 时，在下一个所选择的硬件触发有效边沿开始

ADSTART 位也用于说明目前 ADC 转换操作是否正在进行。当 ADSTART=0 时，可重新配置 ADC，

说明此时 ADC 处于空闲。

ADSTART 位可由硬件清除。

 单次转换模式由软件触发 (CONT=0，EXTSEL=0x0)

－ 在序列转换结束后 (EOSEQ=1)

<!-- p.139 -->

 Discontinuous 转换模式由软件触发 (CONT=0，DISCEN=1, EXTSEL=0x0)

- 在转换结束后(EOC=1)

 在所有的情况下( CONT=X，EXTSEL=X )

－ 在软件调用并执行 ADSTP 过程后 注：在连续模式 (CONT=1) 下，ADSTART 位不能由 EOSEQ 引发的硬件清除，其原因是自动重新开始序列转

换。当硬件触发选择为单次转换模式 (CONT=0 and EXTSEL =0x01), 则当 EOSEQ 标志设置后，ADSTART 不

会被硬件清 0。这就避免了需要软件重新设置 ADSTART 位且要确保无硬件触发事件错过。

14.3.12. 转换时间

转换所用的时间由启动转换时间和与转换分辩率有关的逐次逼近时间组成。

tADC = tSMPL + tSAR = \[ 3.5|min + 12.5|12bit\] \* tADC\_CLK

tADC = tSMPL + tSAR = 218.75ns|min + 781.25 ns|12bit = 1 µs|min (for fADC\_CLK = 16 MHz)

ADC\_DR State Start Smpling CH(n) Converting Smpling CH(n+1)

Analog Channel CH(n) CH(n+1)

set by SW ADSTART

EOC set by HW cleared by SW

set by HW cleared by SW EOSMP

DATA N-1 DATA N

tSMPL depends on SMP\[2:0\] tSAR depends on RESSEL\[1:0\] tSMPL tSAR

图 14-4 analog to digital conversion timing

### 14.3.13. 停止进行中的转换(ADSTP)

用软件设置 ADC\_CR 寄存器中的 ADSTP=1 可以停上当前正在进行的转换，复位 ADC 的操作并让 ADC 进

入空闲状态，为下次转换作好准备。

当 ADSTP 由软件设置为 1，任何当前的转换中止且转换结果丢弃(ADC\_DR 寄存器不用当前的转换值进行

更新 )。

扫描序列也被中止并复位 (即重新启动 ADC 时会用新的序列进行转换)

一旦结束该过程 ADSTP 和 ADSTART 位都由硬件清 0。

<!-- p.140 -->

ADEN

ADSTP ADSTART

State OFF Start Smpling CH(n) Converting OFF set by SW cleared by HW set by SW cleared by HW

ADC\_DR DATA N-1

图 14-5 Stop timing

## 14.4. 外部触发转换和触发极性(EXTSEL, EXTEN)

一次转换或一个序列的转换可由软件或外部事件(例如：定时器捕、输入引脚) 触发。 若 EXTEN\[1:0\] ≠ “00”，则外部事件在其所选择的极性上可以用于触发转换。当软件设置 ADSTART=1 时，触发选择有效。

当正在进行 ADC 转换时，任何硬件触发都会被忽略。

当 ADSTART=0 时，任何硬件触发都会忽略。

Source EXTEN\[1:0\]

触发检测禁止 00 在上升沿检测 01 在下降沿检测 10 在上升和下降沿检测 11 注：在转换时外部触发极性不能改变。EXTSEL\[2:0\] 控制位用于选择可触发转换的事件。

下表给出了规则转换可能的外部触发。软件源触发事件可由设置 ADC\_CR 寄存器中的 ADSTART 位来产生。

表 14-2 外部触发

Name source EXTSEL\[2:0\] EXT0 TIM1\_TRGO 000 EXT1 TIM1\_CC4 001 EXT2 Reserved 010 EXT3 TIM3\_TRGO 011 EXT4 Reserved 100 EXT5 Reserved 101 EXT6 Reserved 110 EXT7 Reserved 111 注： 在转换时外部触发源不能改变。

### 14.4.1. 快速转换模式

用降低转换分辩率来获取更快的转换时间 (tSAR) 是可行的。转换分辩率可通过设置 ADC\_CFGR1 寄存器中

的 RES\[1:0\] 来配置为 12/10/8/6 位模式。当应用不需要高精度数据时，可用低的转换分辩率来加快转换时间。

转换结果也是 12 位宽度且低位补 0。

分辩率模式减少逐次逼近的转换时间，如下表所示：

RESSEL \[1:0\] tSAR (ADC 时钟周期) tSAR(ns) @ fADC = 24MHz tSMP (ADC 时钟周期) tADC(tSMP = 3.5) (ADC 时钟周期) tCONV(ns) @ fADC = 24MHz

12 12.5 521ns 3.5 16 667ns 10 10.5 438ns 3.5 14 583ns 8 8.5 396ns 3.5 12 500ns

<!-- p.141 -->

6 6.5 271ns 3.5 10 417ns

### 14.4.2. 转换结束/采样结束

ADC 通知应用每次转换结束 (EOC) 事件。

一旦在 ADC\_DR 寄存器中的一个转换数据有效后，ADC 在 ADC\_ISR 寄存器中设置 EOC 标志表明转换完 成。当 ADC\_IER 中的 EOCIE 置为 1 时，则会产生一个 EOC 中断。EOC 标志由软件写 1 清除或读 ADC\_DR

寄存器来清除。

ADC 同样在 ADC\_ISR 寄存器中给出采样阶段结束标志 EOSMP。EOSMP 标志可写 1 请除。当在

ADC\_IER 寄存器中的 EOSMPIE 置为 1 后，则会产生一个 EOSMP 中断。

### 14.4.3. 序列转换结束 (EOSEQ flag)

ADC 通知应用每次序列转换结束 (EOSEQ) 事件。

一旦一个转换序列的最后一个通道转换数据有效后，ADC 在 ADC\_ISR 寄存器中设置 EOSEQ 标志。当

ADC\_IER 中的 EOSEQIE 位置 1 时，则会产生中断。EOSEQ 标志由软件写 1 清 0。

### 14.4.4. 采样时间图

ADSTART

EOC

EOSEQ

SCANDIR

State OFF CH1 CH2 CH5 CH10 CH11 OFF CH11 CH10 CH5 CH2 CH1 OFF

by S/W by H/W DR D1 D2 D5 D10 D11 D11 D10 D5 D2 D1

图 14-6 序列的单次转换, 软件触发

1. EXTEN=0x0, CONT=0

2. CHSEL=0x20601, WAIT=0, AUTOFF=0

<!-- p.142 -->

ADSTART

EOC

EOSEQ

SCANDIR

State OFF CH1 CH2 CH5 CH10 CH11

by S/W by H/W DR D1 D2 D5 D10 D5 D10 D11 CH1 CH2 CH5 CH10 CH11 STOP CH11 CH10 CH5

D11 D1 D2 D11 D10 ADSTP

图 14-7 序列的连续转换, 软件触发

1. EXTEN=0x0, CONT=1,

2. CHSEL=0x20601, WAIT=0, AUTOFF=0

ADSTART

EOC

EOSEQ

State OFF CH1 CH2 CH5 CH10 CH11 OFF CH1 CH2 CH5 CH10 CH11 OFF

by S/W by H/W DR D1 D2 D5 D10 D11 D1 D2 D5 D10 D11 TRG

triggered ignored

图 14-8 序列的单次转换, 硬件触发

1. EXTSEL=TRGx, EXTEN=0x1 ( 上升沿 ), CONT=0

2. CHSEL=0xF, SCANDIR=0, AUTDLY=0, AUTOFF=0

<!-- p.143 -->

EOC

EOSEQ

SCANDIR

State OFF CH1 CH2 CH5 CH10 CH11

DR D1 D2 D5 D10 D5 D10 CH1 CH2 CH5 CH10 CH11 STOP

D11 D1 D2 D11 ADSTP ADSTART

TRG

by S/W by H/W

triggered ignored

图 14-9 序列的连续转换，硬件触发

1. EXTSEL=TRGx, EXTEN=0x2 ( 下降沿 ), CONT=1

2. CHSEL=0xF, SCANDIR=0, WAIT=0, AUTOFF=0

### 14.5. 数据管理

### 14.5.1. 数据寄存器和数据对齐(ADC\_DR, ALIGN)

在每次转换结束(当 EOC 事件产生时)，转换的结果数据被存放到 16 位宽 ADC\_DR 数据寄存器中。

ADC\_DR 数据格式与所配置的数据对齐和转换分辩率有关。ADC\_CFGR1 寄存器中的 ALIGN 位用于选择

数据存储的对齐方式，数据可选为右对齐 (ALIGN=0) 或左对齐(ALIGN=1)。

ALIGN RESSEL 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

0 0X0 0X0 DATA\[11:0\] 0X1 0X0 DATA\[9:0\] 0X0 0X2 0X0 DATA\[7:0\] 0x0 0X3 0X0 DATA\[6:0\] 0X0

1 0X0 DATA\[11:0\] 0X0 0X1 DATA\[9:0\] 0X0 0X0 0X2 DATA\[7:0\] 0x0 0X0 0X3 DATA\[6:0\] 0X0 0X0

### 14.5.2. ADC 过载 (OVR, OVRMOD)

ADC 过冲标志(OVR) 是指一个缓冲区过冲事件，当转换好的数据未被 CPU 或 DMA 及时读取时，另一个

转换数据已经有效时，就发生了 ADC 过冲。

若 EOC 还为‘1’的情况下，这时一个新的转换已经完成，那么 CPU 就会在 ADC\_ISR 寄存器中的 OVR

标志被置位，表明 ADC 过冲。当 ADC\_IER 寄存器中的 OVRIE 置位时，产生一个 ADC 过冲中断。

<!-- p.144 -->

当过冲事件发生时，ADC 会继续操作并且继续转换除非软件决定停止并复位这个序列转换，可用软件设置

ADC\_CR 寄存器中的 ADSTP 为 1 来停止 ADC 转换 OVR 标志可用软件写１清除。

当发生过冲事件时，可通过对 ADC\_CFGR1 寄存器中的 OVRMOD 位来设置 ADC 数据寄存器中的数据是

被保持还是被覆盖：

 OVRMOD=0

－ 一个过冲事件保持数据寄存器的值防止被覆盖：之前的数据被保持，新的转换数据丢弃。若 OVR 保持 为 1，则后续的转换会被执行但结果都被丢弃。

 OVRMOD=1

－ 用最近一次的转换结果覆盖数据寄存器，先前未读的数据丢失。若 OVR 保持为 1，则后续的转换被执行 且 ADC\_DR 寄存器存放着最新转换的结果值。

EOC

EOSEQ

State OFF CH1 CH2 CH5 CH10 CH11

D1 D2 D5 D10 D5 D10 CH1 CH2 CH5 CH10 CH11 STOP

D11 D1 D2 D11 ADSTP ADSTART

by S/W by H/W overrun DR (OVRMODE=0) D1 D2 D5 D10 D1 D2 D5 D11

DR (OVRMODE=1)

overrun Read access

图 14-10 过载

14.5.3. 在不使用 DMA 的情况下管理转换序列

若 ADC 的转换足够慢，转换序列可由软件来控制。这种情况下，软件应用 EOC 标志及其关联的中断去处

理每个转换数据。当每次转换结束时，在 ADC\_ISR 寄存器中的 EOC 位置位，此时可读 ADC\_DR 寄存器的转

换值。ADC\_CFGR1 寄存器中的 OVRMOD 位可配为 0 来管理过冲事件。

14.5.4. 在不使用 DMA 和溢出检测的情况下进行转换

存在着转换一个或多个通道且不用每次转换结果都要读取的应用。这种情况下， OVRMOD 位必须置为 1

且软件应忽略 OVR 标志。当 OVRMOD=1 时，过冲事件不能阻止 ADC 继续转换且 ADC\_DR 寄存器中的数据

一直为最后转换的数据。

14.5.5. 使用 DMA 管理转换数据

<!-- p.145 -->

因为所有通道的转换结果数据存放到一个单一的数据寄存器中， 故当转换通道超过 1 个时用 DMA 方式会

更有效。 这样可以避免丢失存在 ADC\_DR 寄存器中的转换结果。当 DMA 模式开启时 (ADC\_CFGR1 寄存器中

的 DMAEN =1), 每次转换结束时都会产生一个 DMA 请求。 这样就允许把在 ADC\_DR 寄存器中的转换数据传送

到软件指定的目标地址中。

尽管如此，因 DMA 不能够及时响应 DMA 请求从而产生过载 (OVR=1) 时， ADC 就会停止产生 DMA 请求

且新的转换数据也不会再由 DMA 进行传输(当 OVR=0 时， 会继续传输)。 这意味着所有传输到 RAM 中的数据

都是有效的(因无效的数据再也不传输了)。

根据 OVRMOD 位的配置，ADC\_DR 寄存器中的数据可选择为：保持或覆盖。

DMA 传输请求会被阻止直到软件清除 OVR 位。

有两种不同的 DMA 模式，其取决于 ADC\_CFGR1 寄存器中的 DMACFG 位的配置：

- DMA 一次模式 (one shot mode)(DMACFG=0)

当 DMA 编程用于传输固定长度的数据时，可选用该模式。

- DMA 循环模式 (DMACFG=1)

当 DMA 编程为循环模式时，可选用该模式。

14.5.5.1. DMA 一次模式(DMACFG=0)

在这种模式下，ADC 在每次转换的数据有效时产生一次 DMA 请求。一旦 DMA 已达到最后一个 DMA 传输

时，即使 ADC 转换已再次启动，ADC 停止产生 DMA 请求。( 产生 DMA\_EOT 中断时，下一次的 ADC 转换有

可能已开始 )

当 DMA 传输完成 ( 配置在 DMA 控制器中的所有传输已经完成 )：

- ADC 数据寄存器的内容冻结

- 任何进行中的转换终止。且结果值丢弃

- 不给 DMA 控制器发出新的 DMA 请求。假如仍有 ADC 转换启动，这种方式可避免产生一个 ADC 过冲错

误

- ADC 扫描序列停止并复位

- DMA 停止

14.5.5.2. DMA 循环模式(DMACFG=1)

在这种模式下，即使 DMA 达到最后一个 DMA 的传输，ADC 也会在每次转换的数据有效时产生一次 DMA

请求。这允许 DMA 配置为循环模式来处理连续模拟输入数据流。

### 14.6. 低功耗特性

### 14.6.1. 自动延迟转换模式

自动延迟转换模式可用于在低速运行时简化软件以及优化应用程序的性能，当然在这种模式下不容易产生

ADC 过冲的情况。

当在 ADC\_CFGR1 寄存器中设置 WAIT 为 1 时，一个新的转换只有在刚才的 ADC 数据处理完后(比如

ADC\_DR 寄存器中的数据被读取或 EOC 标志已被清除)才开始。这是一种自适应 ADC 速度和自适应系统读取

ADC 数据速度的方法。

注：当正在转换中或自动延迟产生的情况下，任一硬件产生的触发都会被忽略。

<!-- p.146 -->

EOC

EOSEQ

State OFF CH1 DLY CH5 DLY

D1 D5 D1 CH11 DLY CH1 STOP

D11 D5 ADSTP ADSTART

by S/W by H/W DR (OVRMODE=0)

Read access DLY CH5

图 14-11 自动延迟转换模式

1. EXTEN=0x0, CONT=1

2. CHSEL=0x3, SCANDIR=0, AUTDLY=1, AUTOFF=0

### 14.7. 模拟看门狗

模拟看门狗的功能由在 ADC\_CFGR1 寄存器中的 AWDEN 位置位来开启。它可用于监控所选的单一通道或

所有使能通道所配置电压范围(窗口)。

如果模拟电压转换由 ADC 低于低阈值或高于高阈值时，AWD 模拟看门狗的状态位被置位。阈值被编程到

最多具有 12 位有效数据的 ADC\_HTR 和 ADC\_LTR 16 位寄存器中。模拟看门狗中断可用设置 ADC\_IER 寄存

器中的 AWDIE 位来使能。AWD 标志位可用软件写 1 来清除。当转换的数据分辨率小于 12 位 (由 DRES\[1:0\]

位来决定), 被编程阀值的低位必须保持清零，因为内部转换数据的比较都是按左对齐全 12 位的方式进行比较。

表 14-3 模拟看门狗比较

Resolution bits 模拟看门狗比较： 说明 原始转换数据，左对齐 阈值 00: 12-bit DATA\[11:0\] LT\[11:0\] and HT\[11:0\]

01: 10-bit DATA\[11:2\],00 LT\[11:0\] and HT\[11:0\] 用户必须配置 LT\[1:0\]和 HT\[1:0\] 为 00

10: 8-bit DATA\[11:4\],0000 LT\[11:0\] and HT\[11:0\] 用户必须配置 LT\[3:0\]和 HT\[3:0\] 为 0000

11: 6-bit DATA\[11:6\],000000 LT\[11:0\] and HT\[11:0\] 用户必须配置 LT\[5:0\]和 HT\[5:0\] 为 000000

<!-- p.147 -->

### Guarded area

### LT

### HT

Analog voltage

图 14-12 模拟看门狗保护区

表 14-4 模拟看门狗通道选择

Channels guarded by the analog watchdog AWDSGL bit AWDEN bit None x 0 All channels 0 1 Single channel 1 1

### 14.7.1. ADC\_AWD\_OUT 信号输出产生

模拟看门狗与一个内部硬件信号相关联，ADC\_AWD\_OUT 直接连接到片上定时器 TIM1 的 ETR 输入（外

部触发）。

启用模拟看门狗时，将激活 ADC\_AWD\_OUT：

 当经过 AWDCH 选择的通道转换超出程序阈值时，将设置 ADC\_AWD\_OUT。

 在下一个经过 AWDCH 选择的通道的转换结束之后，ADC\_AWD\_OUT 在编程的阈值之内复位。如果

下一个受保护的转换仍超出编程的阈值，则它将保持为 1。

 禁用 ADC 时 ADC\_AWD\_OUT 也会复位。 请注意，停止转换（ADSTP 设置为 1）可能会清除

ADC\_AWDx\_OUT 状态。

 未选择为模拟看门狗的通道，不影响 ADC\_AWD\_OUT 状态位。

AWD 标志由硬件设置并由软件复位：AWD 标志对 ADC\_AWD\_OUT 的生成没有影响（例如，如果软件未

清除该标志，则 ADC\_AWDx\_OUT 可以切换，而 AWDx 标志保持为 1）。

ADC\_AWD\_OUT 信号由 PCLK 域生成。

AWD 比较在每次 ADC 转换结束时执行。

### 14.8. 温度传感器和内部参考电压

温度传感器可以用来测量器件的接点温度 (TJ)。

温度传感器内部连接到 ADC 输入通道，可用于转换传感器的电压值到一个数值。 温度传感器的采样时间

必须大于 datasheet 给出的 Ts\_temp 的最小值。当温度传感器没被使用时，传感器可以置于断电模式。

温度传感器输出电压跟温度成线性变化关系，但是跟工艺变量有关每颗芯片会有细微差别。为了提高这个

准确度，每一颗的校准值会被产品测试单独给出并且保存在系统存储区域。

内部电压参考（VREFINT）提供一个稳定电压输出给 ADC 和比较器。

注： 必须设置 TSVREF 位来激活两个内部通道：温度传感器、VREFINT。

<!-- p.148 -->

ADC

VREFINT TS\_VIN Temperature sensor

BG TSEN control bit

VREFEN control bit

图 14-13 TS and VREFINT channel

读温度

如何用温度传感器：

1. 选择 ADC1\_IN11 输入通道

2. 根据器件的规格书选择一个合适的采样时间

3. 在 ADC\_CCR 寄存器中设置 TSEN 位用来唤醒从断电模式下的温度传感器

4. 用设置在 ADC\_CR 寄存器中的 ADSTART 位 ( 也可用外部触发 ) 来启动 ADC 转换

5. 从 ADC\_DR 寄存器中读取 VSENSE 转换数据

6. 用下列公式计数温度：

𝑇𝑒𝑚𝑝𝑒𝑟𝑎𝑡𝑢𝑟𝑒(𝑖𝑛 ℃) = 85℃ − 30℃ 𝑇𝑆𝐶𝐴𝐿2 − 𝑇𝑆𝐶𝐴𝐿1 × (𝑇𝑆𝐷𝐴𝑇𝐴 − 𝑇𝑆𝐶𝐴𝐿1 )+ 30℃

TSCAL2代表 85℃温度传感器的校准值，校准值存放地址：0x1FFF 0F18

TSCAL1代表 30℃温度传感器的校准值，校准值存放地址：0x1FFF 0F14

TSDATA是 ADC 转换的实际输出值

注： 传感器从断电模式下唤醒时到能正确输出 VSENSE要有一个启动时间，ADC 从上电后启动也有一个启动时

间， 若要减少这个延时， 则需要同时设置 ADEN 和 TSEN 位。

利用内部的参考电压计算实际的 Vcc 电压

𝑉𝑅𝐸𝐹𝐼𝑁𝑇 = 1.2𝑉 = 𝐴𝐷𝐶\_𝐷𝐴𝑇𝐴𝑥 4095 × 𝑉𝐶𝐶

利用 Vcc 电压来计算 Vchannnel

𝑉𝐶𝐻𝐴𝑁𝑁𝐸𝐿 = 𝐴𝐷𝐶\_𝐷𝐴𝑇𝐴𝑥 4095 × 𝑉𝐶𝐶

VREFINT 固定值为 1.2V；

VCHANNEL 是通道电压；

ADC\_DATA 是 ADC\_DR 里面的转换数据；

4096 表示为 12 位。

### 14.9. ADC 中断

ADC 中断可由以下任一事件产生：

- 任何一次的转换结束 (EOC 标志)

- 序列转换结束 (EOS 标志)

<!-- p.149 -->

- 当模拟看门狗检测发生 (AWD 标志)

- 当采样阶段结束发生 (EOSMP 标志)

- 当数据过冲发生 (OVR 标志)

独自的中断使能位用于灵活设置 ADC 中断

表 14-5 ADC 中断

中断事件 事件标志 使能控制 转换结束 EOC EOCIE 序列转换结束 EOS EOSIE 模拟看门狗状态置位 AWD AWDIE 采样阶段结束 EOSMP EOSMPIE 过冲 OVR OVRIE

## 14.10. ADC 寄存器

### 14.10.1. ADC 中断和状态寄存器 (ADC\_ISR)

Address offset: 0x00

Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res Res Res Res Res AWD Res Res OVR EOSEQ EOC EOSMP Res

rc\_w1 rc\_w1 rc\_w1 rc\_w1 rc\_w1

Bit Name R/W Reset Value Function

31:8 Reserved

7 AWD RC\_W1 0 模拟看门狗 当转换电压值超过 ADC\_LTR 和 ADC\_HTR 寄存器编程的值时硬件置位。软件 写 1 清零。 0：无模拟看门狗事件发生（或者软件已清除该事件标志） 1：模拟看门狗事件发生 6:5 Reserved

4 OVR RC\_W1 0 ADC 过载 当过载发生时，硬件置位该位。当 EOC 标志已置起表明一次新的转换已完 成。该位写 1 清 0 0：无过载发生（或软件已应答和清除该位） 1：过载已发生

3 EOSEQ RC\_W1 0 序列结束标志 CHSEL 位选择的序列转换结束时硬件置位该位。软件写 1 清 0 0：转换序列没有完成（或者软件已经应答和清除该标志） 1：转换序列完成

2 EOC RC\_W1 0 转换结束标志 当每个通道每次转换结果后新的数据结果可以从 ADC\_DR 寄存器读到时，硬 件置位该位。软件写 1 清 0 或读 ADC\_DR 寄存器清 0 0：通道转换没有完成（或者软件已经应答和清除该标志） 1：通道转换已完成

1 EOSMP RC\_W1 0 采样结束标志，在每次转换的采样阶段结束时，硬件置位该位，软件写 1 清 0 0：不处在采样阶段结束时（或者软件已经应答和清除该标志） 1：采样阶段结束

<!-- p.150 -->

Bit Name R/W Reset Value Function

0 Reserved

### 14.10.2. ADC 中断使能寄存器 (ADC\_IER)

Address offset: 0x04

Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Re s Re s Re s Re s Res Res Re s Re s Res Res Res Res Re s

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Re s Re s Re s Re s Re s Re s Re s Re. s AWDI E Re s Re s OVRI E EOSE QIE EO CIE EOSMPI E Re s

rw rw rw rw rw

Bit Name R/W Reset Value Function 31:8 Reserved

7 AWDIE RW 0 模拟看门狗中断使能位 软件清除或置起模拟看门狗中断 0：模拟看门狗中断不使能 1：模拟看门狗中断使能

6:5 Reserved

4 OVRIE RW 0 ADC 过载中断使能位 软件清除或置起过载中断使能 0：ADC 过载中断不使能 1：ADC 过载中断使能

3 EOSEQIE RW 0 序列结束中断使能位 软件清除或置起序列结束中断使能 0：序列结束中断不使能 1：序列结束中断使能

2 EOCIE RW 0 转换结束中断使能位 软件清除或置起转换结束中断使能位 0：转换结束中断不使能 1：转换结束中断使能

1 EOSMPIE RW 0 采样标志结束中断使能位 软件清除或置起转换采样标志结束中断位 0：采样标志结束中断不使能 1：采样标志结束中断使能

0 Reserved 说明： 当 ADSTART=0 时(确保没有任何转换正在进行)软件可以写这些位

14.10.3. ADC 控制寄存器 (ADC\_CR)

Address offset: 0x08

Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 AD CAL Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s Res Re s Res Re s Res

rs 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

<!-- p.151 -->

Res Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s AD STP Re s AD START Re s ADE N rs rs rs

Bit Name R/W Reset Value Function

31 ADCAL RS 0 ADC 校准启动，软件设置启动 ADC 校准，校正 完成后硬件自动清 0 0: 校准完成 1: 写 1 校正 ADC，读为 1 表明校准正在进行

30:5 Reserved

4 ADSTP RS 0 ADC 停止转换命令 软件置位停止和丢弃正在进行的转换（ADSTP 命令） 当转换被丢弃并且准备接受新的转换命令时硬件 回清除该位 0: 没有正在进行的 ADC 停止转换命令 1: 写 1 停止 ADC，读为 1 表明一个 ADSTP 命令 正在进行中。 3 Reserved

2 ADSTART RS 0 ADC 启动命令 软件置位该位启动 ADC 转换。根据 EXTEN\[1： 0\]的配置来决定转换是软件立即启动，还是由硬 件触发事件来启动.该位由硬件清除：

– 在单次转换模式 (CONT=0, DISCEN=0), 选择 软件驱动时(EXTEN=00)：转换完成标志结束时 （EOSEQ 标志）

– 在非连续转换模式 (CONT=0, DISCEN=1),当 软件驱动时(EXTEN=00)：转换结束标志 （EOC）

– 其他情况下：执行 ADSTP 命令之后，同时 ADSTP 标志又被硬件清 0 之时 0: 没有正在进行的 ADC 转换 1: 写 1 启动 ADC，读为 1 表明 ADC 正在操作可 能正在转换。

Note: Software is allowed to set ADSTART only when ADEN=1 (ADC is enabled) 1 Reserved

0 ADEN RS 0 ADC 使能命令 软件置位该位使能 ADC，ADC 将准备操作。

0: 不使能 ADC (OFF state) 1: 使能 ADC

### 14.10.4. ADC 配置寄存器 1 (ADC\_CFGR1)

Address offset: 0x0C

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

Res Res AWDCH Res Res AWD EN AWD SGL Res Res Res Res Res DIS CEN RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res WAI T CO NT OV RM OD EX TEN\[1:0\] Res EXTSEL ALI GN RES\_SEL SCA NDIR DMA CFG DMAE N

RW RW RW RW RW RW RW RW RW RW RW RW RW

<!-- p.152 -->

Bit Name R/W Reset Value Function

31:30 Reserved

29:26 AWDCH\[3:0\] RW 0000 模拟看门狗通道选择，软件可清除和设置该位。 模拟看门狗监测选择的输入通道 0000：ADC 模拟输入通道 0 0001：ADC 模拟输入通道 1 0010：ADC 模拟输入通道 2

…. 1011：保留 1011：ADC 模拟输入通道 11 1100：ADC 模拟输入通道 12 其他值：保留位 说明：AWDCH\[3:0\] 位配置的通道也需要设置到 CHSELR 寄存器里 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位 25：24 Reserved

23 AWDEN RW 0 模拟看门狗使能 软件可设置和清除该位 0：不使能模拟看门狗 1：使能看门狗 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

22 AWDSGL RW 0 在一个通道或者所有通道使能模拟看门狗 软件可设置和清除该位取使能模拟看门狗在 AWDCH\[3：0\]位设置的通道 上或者所有通道 0：在所有通道上使能模拟看门狗 1：在一个通道上使能模拟看门狗 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位 21：17 Reserved

16 DISCEN RW 0 非连续模式 软件可设置和清除该位，使能/不使能非连续模式 0：不使能非连续模式 1：使能非连续模式 不可能既使能非连续模式又使能连续模式；禁止设置 DISCEN=1 和 CONT=1. 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位 15 Reserved

14 WAIT RW 0 等待转换模式 软件可设置和清除该位，使能/不使能等待转换模式 0：等待转换模式关闭 1：等待转换模式打开 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

13 CONT RW 0 单次/连续转换模式 软件可设置和清除该位。如果置为 1，直到该为被清除，否则会一致发生 转换 不可能既使能非连续模式又使能连续模式；禁止设置 DISCEN=1 和 CONT=1. 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

12 OVRMOD RW 0 过载管理模式 软件可设置和清除该位，配置数据过载管理的方式 0：当过载发生时，ADC\_DR 寄存器保留旧值 1：当过载发生时，ADC\_DR 寄存器会被上一次转换结果覆盖掉 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

11：10 EXTEN\[1:0\] RW 00 外部驱动使能和极性选择 软件可设置和清除该位，选择驱动极性和使能驱动 00：硬件驱动检测不使能（软件启动转换） 01：上升沿硬件驱动检测 10：下降沿硬件驱动检测 11：上升沿和下降沿硬件驱动检测 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位 9 Reserved

8：6 EXTSEL\[2:0\] RW 000 外部驱动选择 该位选择触发转换启动的外部事件

<!-- p.153 -->

### 14.10.5. ADC 配置寄存器 2 (ADC\_CFGR2)

Address offset: 0x10

Reset value: 0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

CKMODE Res Res Res Res Res Res Res Res Res Res Res Res

RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

Bit Name R/W Reset Value Function

31:28 CKMODE

RW 0 ADC 时钟模式，软件可设置和清除该位，定义模拟 ADC 的时钟源 0000：PCLK 0001：PCLK/2 0010：PCLK/4 0011：PCLK/8 0100：PCLK/16 0101：PCLK/32 \[3:0\]: 000：TRG0(TIM1\_TRG0) 001：TRG1(TIM1\_CC4) 010：TRG2(Reserved) 011：TRG3(TIM3\_TRGP) 100：TRG4(Reserved) 101：TRG5(Reserved) 110：TRG6(Reserved) 111：TRG7(Reserved)

5 ALIGN RW 0 数据对齐 软件设置和清除该位选择右对齐或左对齐 0：右对齐 1：左对齐 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

4：3 RESSEL\[1:0\] RW 00 数据分辨率 软件设置该位选择转换分辨率 00：12 位 01：10 位 10：8 位 11：6 位 仅当 ADEN=0 时可软件操作这些位

2 SCANDIR RW 0 扫描序列方向 软件可设置和清除该位，选择扫描序列方向 0：向上（从通道 0 到通道 11） 1：向下（从通道 11 到通道 0） 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

1 DMACFG RW 直接存储访问配置 软件可设置和清除该位，在两种 DMA 模式操作中选择并在 DMAEN＝１ 时有效 ０：DMA 单次模式选择 １：DMA 循环模式选择 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

0 DMAEN RW 0 直接存储访问使能 软件可设置和清除该位，使能 DMA 请求的产生。利用 DMA 控制器管理 自动转换数据 0：不使能 DMA 1：使能 DMA

<!-- p.154 -->

Bit Name R/W Reset Value Function

0110：PCLK/64 1000：HSI 1001：HSI/2 1010：HSI/4 1011：HSI/8 1100：HSI/16 1101：HSI/32 1110：HSI/64 其他： 仅当 ADC 不使能时 ADCAL=0, ADSTART=0, ADSTP=0 and ADEN=0)。软件被允许操作这些位

27:0 Reserved

### 14.10.6. ADC 采样时间寄存器 (ADC\_SMPR)

Address offset: 0x14

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res SMP RW RW RW

### 14.10.7. ADC 看门狗阈值寄存器 (ADC\_TR)

Address offset: 0x20

Reset value: 0x0FFF 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res HT RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res LT RW RW RW RW RW RW RW RW RW RW RW RW Bit Name R/W Reset Value Function 31：3 Reserved

2：0 SMP\[2:0\] RW 000 采样时钟选择 软件可配置该位选择所有通道的采样时间 000：3.5ADC 时钟周期 001：5.5 ADC 时钟周期 010：7.5 ADC 时钟周期 011：13.5 ADC 时钟周期 100：28.5 ADC 时钟周期 101：41.5 ADC 时钟周期 110：71.5 ADC 时钟周期 111：239.5 ADC 时钟周期 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件 写这些位

<!-- p.155 -->

Bit Name R/W Reset Value Function

31:28 Reserved

27:16 HT\[11:0\] RW 0xFFF 模拟看门狗高阈值 软件可配，定义模拟看门狗高阈值 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

15:12 Reserved

11:0 LT\[11:0\] RW 0x000 模拟看门狗低阈值 软件可配，定义模拟看门狗低阈值 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件写这些位

### 14.10.8. ADC 通道选择寄存器 (ADC\_CHSELR)

Address offset: 0x28

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Res Res Re s Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Re s Re s Re s CHS EL 12 CHS EL 11 Re s CHS EL 9 CHS EL 8 CHS EL 7 CHS EL 6 CHS EL 5 CHS EL 4 CHS EL 3 CHS EL 2 CHS EL 1 CHS EL 0

RW RW R W RW RW RW RW RW RW RW RW RW RW

### 14.10.9. ADC 数据寄存器 (ADC\_DR)

Address offset: 0x40

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Bit Name R/W Reset Value Function 31：14 Reserved 0 13 Reserved RW 0 该位可写可读，无实际功能

12 CHSEL12 RW 0 通道 12（VREFINT）选择使能 0：未选中该通道 1：选中该通道 仅当 ADSART=0 时（确保没有正在进行的转换）允许软 件写该位

11 CHSEL11 RW 0 通道 11（TS）选择使能 0：未选中该通道 1：选中该通道 仅当 ADSART=0 时（确保没有正在进行的转换）允许软 件写该位 10 Reserved RW 0 该位可写可读，无实际功能

9：0 CHSELx RW 0x0000 通道选择 软件可配置这些位，定义序列转换通道 0：不选择输入通道-x 1：选择输入通道-x 仅当 ADSART=0 时（确保没有正在进行的转换）允许软 件写这些位

<!-- p.156 -->

DATA\[15:0\] R R R R R R R R R R R R R R R R

Bit Name R/W Reset Value Function 31：16 Reserved

15:0 DATA\[15:0\] R 0x00 转换数据 该位时只读的。上次转换通道的转换结果放于此寄存器。 数据是左对齐或者右对齐的。

### 14.10.10. ADC 校准配置和状态寄存器(ADC\_CCSR)

Address offset: 0x44

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 CALON

. CALFAI L Res Res Res Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s R RC\_W1 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res CALSMP\[2:0 \] CALSE L Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s Re s RW RW

Bit Name R/W Reset Value Function

31 CALON R 0 Calibration flag，标志 ADC 校准正在进行。 1：ADC 校准正在进行 0：ADC 校准已结束或未启动 ADC 校准

30 CALFAIL RC\_W1 0 Calibration fail flag，显示了 ADC 校准是否 成功，与 CALON 配合使用。 CALON=0、CALFAIL=1：ADC 校准失败 CALON=0、CALFAIL=0：ADC 校准成功 CALON=1、CALFAIL=0：正在校准 CALON=1、CALFAIL=1：无效状态 硬件置位，软件写 1 清零或软件写 ADCAL=1 时清零。 29:14 Reserved - 0 -

13:12 CALSMP\[2:0\] RW 0 Calibration sample time selection 根据以下信息，配置 calibration 的采样阶段 的时钟周期个数： 00：2 个 ADC 时钟周期 01：4 个 ADC 时钟周期 10：8 个 ADC 时钟周期 11：1 个 ADC 时钟周期 校准时配置 SMP 的周期越长，校准结果更精 确，但该配置会带来校准周期延长的问题

11 CALSEL RW 0 Calibration 内容选择位，用于选择需要校准 的内容 1：校准 OFFSET 以及线性度 0：只校准 OFFSET 10:0 Reserved - 0 -

### 14.10.11. ADC 通用配置寄存器 (ADC\_CCR)

Address offset: 0x308

Reset value: 0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16

<!-- p.157 -->

Res Res Res Res Res Res Res Res TSEN VREFEN Res Res Res Res Res Res RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

### 14.10.12. ADC 寄存器映像

O ff s et Reg ister

0 x 0 0 ADC

\_IS R Re set valu e 0 0 0 0 0

0 x 0 4 ADC

\_IE R Re set valu e 0 0 0 0 0

0 x 0 8 ADC

\_CR Re set valu e 0 0 0 0

0 x 0 C ADC

\_CF GR1 AWDCH \[3:0\] EXTSE L \[2:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 0 ADC

\_CF GR2 CKMODE \[3:0\]

Re set valu e 0 0 0 0

0 x 1 4 ADC

\_SM PR SMP \[2:0\]

Re set 0 Bit Name R/W Reset Value Function 31：24 Reserved

23 TSEN RW 0 温度传感器使能位，软件可设置和清除该位，使能/不使能 温度传感器 0：不使能 1：使能 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件 写这些位

22 VREFEN RW 0 基准 Vrefint 使能位，软件可设置和清除该位，使能/不使能 基准 Vrefint 0：不使能 1：使能 仅当 ADSART=0 时（确保没有正在进行的转换）允许软件 写这些位 21：0 Reserved

<!-- p.158 -->

O ff s et Reg ister

valu e

0 x 2 0 ADC

\_TR HT\[11:0\] LT\[11:0\]

Re set valu e 1 1 1 1 1 1 1 1 1 1 1 1 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 8 ADC

\_CH SEL R Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 4 0 ADC

\_DR DATA\[15:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 4 4 ADC

\_CC SR

Re set valu e 0 0 0 0 0

0 x 3 0 8 ADC

\_CC R Re set valu e 0 0
