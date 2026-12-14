> 来源：《PY32F030 系列参考手册 V1.3》PDF p.99-113；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.99 -->

## 11. DMA

### 11.1. 简介

直接存储器存取(DMA)用来提供在外设和存储器之间或者存储器和存储器之间的高速数据传输。无须 CPU

干预，数据可以通过 DMA 快速地移动，节省了 CPU 的资源,进行其他操作。

DMA 控制器有 3 条 DMA 通道，每条通道负责管理来自 1 个或者多个外设对存储器访问的请求。DMA 控制

器包括处理 DMA 请求的仲裁器，用于处理各个 DMA 请求的优先级。

### 11.2. DMA 主要特性

 3 个独立可配置的通道

 每个通道都直接连接专用的硬件 DMA 请求，每个通道都同样支持软件触发。这些功能通过软件来配置

 在同一个 DMA 模块上，多个请求间的优先权可以通过软件编程设置(共有四级：很高、高、中等和低)，

优先权设置相等时由硬件决定（请求 1 优先于请求 2，依此类推）

 独立数据源和目标数据区的传输宽度(字节、半字、全字)，模拟打包和拆包的过程。源和目标地址必须 按数据传输宽度对齐

 支持循环的缓冲器管理

 每个通道都有 3 个事件标志(DMA 半传输、DMA 传输完成和 DMA 传输出错)，这 3 个事件标志进行

“逻辑或”，成为一个单独的中断请求

 存储器和存储器间的传输

 外设和存储器、存储器和外设、外设和外设的数据传输

 FLASH、SRAM、APB 和 AHB 外设均可作为访问的源和目的

 可编程传输数量 0~65535

### 11.3. DMA 功能描述

Cortex-M0+

Bus matrix Ch. 1

Ch. 2

Arbiter

AHB Slave DMA System Flash

SRAM

Bridge RCC CRC

ADC TIM1 USART1 TIM3 USART2 TIM16 SPI1/SPI2 TIM17 I2C

chn\_req AHB APB Ch. 3

DMAMUX dma\_ack

dma\_req

图 11-1 DMA 框图

<!-- p.100 -->

11.3.1. DMA 处理

在完成一个事件后，外设向 DMA 控制器发送一个请求信号。DMA 控制器根据通道的优先权处理请求。当

DMA 控制器开始访问发出请求的外设时，DMA 控制器立即发送给它一个应答信号。当从 DMA 控制器得到应答

信号时，外设立即释放它的请求。一旦外设释放了这个请求，DMA 控制器撤销应答信号。如果有更多的请求

时，外设可以启动下一个传送。

总之，每次 DMA 传送由三个操作组成：

 从外设数据寄存器或者从当前外设/存储器地址寄存器取数，第一次传输时的开始地址是 DMA\_CPARx

或 DMA\_CMARx 寄存器指定的外设基地址或存储器单元。

 存数据到外设寄存器或者当前外设/存储器地址寄存器指示的存储器地址，第一次传输时的开始地址是

DMA\_CPARx 或 DMA\_CMARx 寄存器指定的外设及地址或存储器单元。

 执行一次 DMA\_CNDTRx 寄存器的递减操作，该寄存器包含未完成的操作数目。

11.3.2. 仲裁器

仲裁器根据通道请求的优先级来启动外设/存储器的访问。

优先权管理分 2 个阶段：

 软件：每个通道的优先权可以在 DMA\_CCRx 寄存器中设置，有 4 个等级

 最高优先级

 高优先级

 中等优先级

 低优先级

 硬件：如果 2 个请求有相同的软件优先级，则较低编号的通道比较高编号的通道有较高的优先权。比

如，通道 2 优先于通道 4。

11.3.3. DMA 通道

每个通道都可以在有固定地址的外设寄存器和存储器地址之间执行 DMA 传输。DMA 的传输数据量是可编

程的，最大为 65535。包含要传输的数据数量的寄存器，在每次传输后递减。

可编程的数据量

外设和存储器的传输量可以通过 DMA\_CCRx 寄存器中的 PSIZE 和 MSIZE 位编程。

指针增量

通过设置 DMA\_CCRx 寄存器中的 PINC 和 MINC 标志位，外设和存储器的指针在每次传输后可以有选择

的完成自动增量。当设置为增量模式时，下一个要传输的地址将是前一个地址加上增量值，增量值取决于所选

的数据宽度位 1、2 或 4。

第一个传输的地址是存放在 DMA\_CPARx/DMA\_CMARx 寄存器中地址。在传输过程中，这些寄存器保持

他们的初始值，软件不能改变和读出当前正在传输的地址（它在内部的当前外设/存储器地址寄存器中）。

当通道配置为非循环模式时，传输结束后（即传输计数变为 0）将不再产生 DMA 操作。要开始新的 DMA

传输，需要在关闭 DMA 通道的情况下，在 DMA\_CNDTRx 寄存器中重新写入传输数目。

在循环模式下，最后一次传输结束时，DMA\_CNDTRx 寄存器的内容会自动被重新加载为其初始数值，内

部的当前外设/存储器地址寄存器也被重新加载为 DMA\_CPARx/DMA\_CMARx 寄存器设定的初始基地址。

循环模式

<!-- p.101 -->

循环模式用于处理循环缓冲区和连续的数据传输（如 ADC 的 scan 模式）。在 DMA\_CCRx 寄存器中的

CIRC 位用于开启这一功能。当启动了循环模式，数据传输的数目变为 0 时，将会自动地被恢复配置通道时设置

的初值，DMA 操作将会继续进行。

存储器到存储器模式

DMA 通道的操作可以在没有外设请求的情况下进行，这种操作就是存储器到存储模式。

当设置了 DMA\_CCRx 寄存器中的 MEM2MEM 位之后，在软件设置了 DMA\_CCRx 寄存器中的 EN 位启动

DMA 通道时，DMA 传输将马上开始。当 DMA\_CNDTRx 寄存器变为 0 时，DMA 传输结束。存储器到存储器模

式不能与循环模式同时使用。

通道配置过程

按如下步骤配置 DMA 通道：

 在 DMA\_CPARx 寄存器中设置外设寄存器的地址。发生外设数据传输请求时，这个地址将是数据传输 的源或目标。

 在 DMA\_CMARx 寄存器中设置数据存储器的地址。发生外设数据传输请求时，传输的数据将从这个地 址读出或写入这个地址。

 在 DMA\_CNDTRx 寄存器中设置要传输的数据量。在每个数据传输后，这个数值递减。

 在 DMA\_CCRx 寄存器的 PL\[1:0\]位中设置通道的优先级。

 在 DMA\_CCRx 寄存器中设置数据传输的方向、循环模式、外设和存储器的增量模式、外设和存储器 的数据宽度、传输一半产生中断或传输完成产生中断。

 设置 DMA\_CCRx 寄存器的 ENABLE 位，启动该通道。

一旦启动了 DMA 通道，即可响应连到该通道上的外设的 DMA 请求。 当传输一半的数据后，半传输标志(HTIF)被置 1，当设置了允许半传输中断位(HTIE)时，将产生一个中断请

求。在数据传输结束后，传输完成标志(TCIF)被置 1，当设置了允许传输完成中断位(TCIE)时，将产生一个中断

请求。

### 11.3.4. 可编程数据宽度、数据对齐和端点

当存储器数据宽度 MSIZE 和外设数据宽度 PSIZE 不同时，DMA 按照下表进行数据对齐：

表 11-1 数据宽度和大小端（PINC=MINC=1）

源 宽度 目标 宽度 传输 数目 源：地址/数据 传输操作 目标：地址/数据

8 8 4 0x0/B0 0x1/B1 0x2/B2 0x3/B3 1:在 0x0 读 B0\[7:0\],在 0x0 写 B0\[7:0\] 2:在 0x1 读 B1\[7:0\],在 0x1 写 B1\[7:0\] 3:在 0x2 读 B2\[7:0\],在 0x2 写 B2\[7:0\] 4:在 0x3 读 B3\[7:0\],在 0x3 写 B3\[7:0\] 0x0/B0 0x1/B1 0x2/B2 0x3/B3

8 16 4 0x0/B0 0x1/B1 0x2/B2 0x3/B3 1:在 0x0 读 B0\[7:0\],在 0x0 写 00B0\[7:0\] 2:在 0x1 读 B1\[7:0\],在 0x2 写 00B1\[7:0\] 3:在 0x2 读 B2\[7:0\],在 0x4 写 00B2\[7:0\] 4:在 0x3 读 B3\[7:0\],在 0x6 写 00B3\[7:0\] 0x0/00B0 0x2/00B1 0x4/00B2 0x6/00B3

8 32 4 0x0/B0 0x1/B1 0x2/B2 0x3/B3 1:在 0x0 读 B0\[7:0\],在 0x0 写 000000B0\[31:0\] 2:在 0x1 读 B1\[7:0\],在 0x4 写 000000B1\[31:0\] 3:在 0x2 读 B2\[7:0\],在 0x8 写 000000B2\[31:0\] 4:在 0x3 读 B3\[7:0\],在 0xC 写 000000B3\[31:0\] 0x0/000000B0 0x4/000000B1 0x8/000000B2 0xC/000000B3

16 8 4 0x0/B1B0 0x2/B3B2 0x4/B5B4 0x6/B7B6 1:在 0x0 读 B1B0\[15:0\],在 0x0 写 B0\[7:0\] 2:在 0x2 读 B3B2\[15:0\],在 0x1 写 B2\[7:0\] 3:在 0x4 读 B5B4\[15:0\],在 0x2 写 B4\[7:0\] 4:在 0x6 读 B7B6\[15:0\],在 0x3 写 B6\[7:0\] 0x0/B0 0x1/B2 0x2/B4 0x3/B6

16 16 4 0x0/B1B0 0x2/B3B2 0x4/B5B4 1:在 0x0 读 B1B0\[15:0\],在 0x0 写 B1B0\[15:0\] 2:在 0x2 读 B3B2\[15:0\],在 0x2 写 B3B2\[15:0\] 3:在 0x4 读 B5B4\[15:0\],在 0x4 写 B5B4\[15:0\] 0x0/B1B0 0x2/B3B2 0x4/B5B4

<!-- p.102 -->

源 宽度 目标 宽度 传输 数目 源：地址/数据 传输操作 目标：地址/数据

0x6/B7B6 4:在 0x6 读 B7B6\[15:0\],在 0x6 写 B7B6\[15:0\] 0x6/B7B6 16 32 4 0x0/B1B0 0x2/B3B2 0x4/B5B4 0x6/B7B6 1:在 0x0 读 B1B0\[7:0\],在 0x0 写 0000B1B0\[31:0\] 2:在 0x2 读 B3B2\[7:0\],在 0x4 写 0000B3B2\[31:0\] 3:在 0x4 读 B5B4\[7:0\],在 0x8 写 0000B5B4\[31:0\] 4:在 0x6 读 B7B6\[7:0\],在 0xC 写 0000B7B6\[31:0\] 0x0/0000B1B0 0x4/000B3B2 0x8/0000B5B4 0xC/0000B7B6

32 8 4 0x0/B3B2B1B0 0x4/B7B6B5B4 0x8/BBBAB9B8 0xC/BFBEBDBC 1:在 0x0 读 B3B2B1B0 \[31:0\],在 0x0 写 B0\[7:0\] 2:在 0x4 读 B7B6B5B4 \[31:0\],在 0x1 写 B4\[7:0\] 3:在 0x8 读 BBBAB9B8 \[31:0\],在 0x2 写 B8\[7:0\] 4:在 0xc 读 BFBEBDBC \[31:0\],在 0x3 写 BC\[7:0\] 0x0/B0 0x1/B4 0x2/B8 0x3/BC

32 16 4 0x0/B3B2B1B0 0x4/B7B6B5B4 0x8/BBBAB9B8 0xC/BFBEBDBC 1:在 0x0 读 B3B2B1B0 \[31:0\],在 0x0 写 B1B0\[7:0\] 2:在 0x4 读 B7B6B5B4 \[31:0\],在 0x2 写 B5B4\[7:0\] 3:在 0x8 读 BBBAB9B8 \[31:0\],在 0x4 写 B9B8\[7:0\] 4:在 0xc 读 BFBEBDBC \[31:0\],在 0x6 写 BDBC\[7:0\] 0x0/B1B0 0x2/B5B4 0x4/B9B8 0x6/BDBC

32 32 4 0x0/B3B2B1B0 0x4/B7B6B5B4 0x8/BBBAB9B8 0xC/BFBEBDBC 1:在 0x0 读 B3B2B1B0 \[31:0\],在 0x0 写 B3B2B1B0\[7:0\] 2:在 0x4 读 B7B6B5B4 \[31:0\],在 0x2 写 B7B6B5B4\[7:0\] 3:在 0x8 读 BBBAB9B8 \[31:0\],在 0x4 写 BBBAB9B8\[7:0\] 4:在 0xc 读 BFBEBDBC \[31:0\],在 0x6 写 BFBEB DBC\[7:0\] 0x0/B3B2B1B0 0x4/B7B6B5B4 0x8/BBBAB9B8 0xC/BFBEBDBC

访问不支持 byte/halfword 的从机

如果 DMA 以字节或半字写入不支持字节或半字写操作的 AHB 设备时(即 HSIZE 不适于该模块)，不会发生

错误， DMA 将按照下面两个例子写入 32 位 HWDATA 数据：

 当 HSIZE=半字时，写入半字’0xABCD’，DMA 将设置 HWDATA 总线为’0xABCDABCD’。

 当 HSIZE=字节时，写入字节’0xAB’，DMA 将设置 HWDATA 总线为’0xABABABAB’。

假定 AHB/APB 桥是一个 AHB 的 32 位从设备，它不处理 HSIZE 参数，它将按照下述方式把任何 AHB 上

的字节或半字按 32 位传送到 APB 上：

 一个 AHB 上对地址 0x0(或 0x1、0x2 或 0x3)的写字节数据’0xB0’操作，将转换到 APB 上对地址 0x0 的

写字数据’0xB0B0B0B0’操作。

 一个 AHB 上对地址 0x0(或 0x2)的写半字数据’0xB1B0’操作，将转换到 APB 上对地址 0x0 的写字数 据’0xB1B0B1B0’操作。

### 11.3.5. 错误管理

读写一个保留的地址区域，将会产生 DMA 传输错误。在 DMA 读写操作时，发生 DMA 传输错误时，硬件

会自动清除发生错误的通道所对应的通道配置寄存器（DMA\_CCRx）的 EN 位，该通道操作被停止。此时，在

DMA\_ISR 寄存器中对应该通道的传输错误中断标志位（TEIF）将被置位，如果在 DMA\_CCRx 寄存器中设置了

传输错误中断允许位，则将产生中断。

### 11.3.6. DMA 中断

每个 DMA 通道都可以在 DMA 传输过半、传输完成和传输错误时产生中断。为应用的灵活性考虑，通过设

置寄存器的不同位来打开这些中断。

表 11-2 DMA 中断请求

中断事件 事件标志位 使能控制位 传输过半 HTIF HTIE 传输完成 TCIF TCIE 传输错误 TEIF TEIE

<!-- p.103 -->

注：当 DMA\_CNDTRx 寄存器为 1 时，不会置 HTIFx 位，传输完成会置 TCIFx 位。

11.3.7. DMA 请求映像

DMA controller

表 11-3 每个通道的 DMA 请求

Peripherals Channel 1 Channel 2 Channel 3 ADC ADC ADC ADC

SPI SPI\_RX SPI\_TX SPI\_RX SPI\_TX SPI\_RX SPI\_TX

USART USART1\_RX USART1\_TX USART2\_RX USART2\_TX USART1\_RX USART1\_TX USART2\_RX USART2\_TX USART1\_RX USART1\_TX USART2\_RX USART2\_TX

I2C I2C\_RX I2C\_TX I2C\_RX I2C\_TX I2C\_RX I2C\_TX

TIM1 TIM1\_CH1 TIM1\_CH2 TIM1\_CH3 TIM1\_CH4 TIM1\_UP TIM1\_TRIG TIM1\_COM TIM1\_CH1 TIM1\_CH2 TIM1\_CH3 TIM1\_CH4 TIM1\_UP TIM1\_TRIG TIM1\_COM TIM1\_CH1 TIM1\_CH2 TIM1\_CH3 TIM1\_CH4 TIM1\_UP TIM1\_TRIG TIM1\_COM

TIM3 TIM3\_CH1 TIM3\_CH2 TIM3\_CH3 TIM3\_CH4 TIM3\_UP TIM3\_TRIG TIM3\_CH1 TIM3\_CH2 TIM3\_CH3 TIM3\_CH4 TIM3\_UP TIM3\_TRIG TIM3\_CH1 TIM3\_CH2 TIM3\_CH3 TIM3\_CH4 TIM3\_UP TIM3\_TRIG

TIM16 TIM16\_CH1 TIM16\_UP TIM16\_CH1 TIM16\_UP TIM16\_CH1 TIM16\_UP

TIM17 TIM17\_CH1 TIM17\_UP TIM17\_CH1 TIM17\_UP TIM17\_CH1 TIM17\_UP

### 11.4. DMA 寄存器

### 11.4.1. DMA 中断状态寄存器（DMA\_ISR）

Address offset:0x00

Reset value:0x0000 0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Re s Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s Re s Re s Re s TEIF 3 HTIF 3 TCIF 3 GIF 3 TEIF 2 HTIF 2 TCIF 2 GIF 2 TEIF 1 HTIF 1 TCIF 1 GIF 1 R R R R R R R R R R R R

Bit Name R/W Reset Value Function 31：12 Reserved - - Reserved

11 TEIF3 R 0 通道 3 传输错误标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无传输错误（TE）； 1：通道 3 传输错误（TE）；

10 HTIF3 R 0 通道 3 半传输标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无半传输事件； 1：通道 3 发生半传输事件；

9 TCIF3 R 0 通道 3 传输完成标志。 0：无传输完成（TC）； 1：通道 3 传输完成（TC）；

<!-- p.104 -->

Bit Name R/W Reset Value Function

8 GIF3 R 0 通道 3 全局中断标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无 TE/HT/TC 事件； 1：通道 3 发生 TE/HT/TC 事件；

7 TEIF2 R 0 通道 2 传输错误标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无传输错误（TE）； 1：通道 2 传输错误（TE）；

6 HTIF2 R 0 通道 2 半传输标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无半传输事件； 1：通道 2 发生半传输事件；

5 TCIF2 R 0 通道 2 传输完成标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无传输完成（TC）； 1：通道 2 传输完成（TC）；

4 GIF2 R 0 通道 2 全局中断标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无 TE/HT/TC 事件； 1：通道 2 发生 TE/HT/TC 事件；

3 TEIF1 R 0 通道 1 传输错误标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无传输错误（TE）； 1：通道 1 传输错误（TE）；

2 HTIF1 R 0 通道 1 半传输标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无半传输事件； 1：通道 1 发生半传输事件；

1 TCIF1 R 0 通道 1 传输完成标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无传输完成（TC）； 1：通道 1 传输完成（TC）；

0 GIF1 R 0 通道 1 全局中断标志。 硬件置位，软件写 DMA\_IFCR=1 清零。 0：无 TE/HT/TC 事件； 1：通道 1 发生 TE/HT/TC 事件；

### 11.4.2. DMA 中断标志位清除寄存器（DMA\_IFCR）

### Address offset:0x04

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Re s Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s Re s Re s Re s CTEI F3 CHTI F3 CTCI F3 CGI F3 CTEI F2 CHTI F2 CTCI F2 CGI F2 CTEI F1 CHTI F1 CTCI F1 CGI F1 W W W W W W W W W W W W

Bit Name R/W Reset Value Function 31：12 Reserved - - Reserved

11 CTEIF3 W 0 通道 3 传输错误标志清零。 0：没有影响； 1：清零 TEIF3；

10 CHTIF3 W 0 通道 3 半传输标志清零。 0：没有影响； 1：清零 HTIF3；

9 CTCIF3 W 0 通道 3 传输完成标志清零。 0：没有影响；

<!-- p.105 -->

Bit Name R/W Reset Value Function 1：清零 TCIF3；

8 CGIF3 W 0 通道 3 全局中断标志清零。 0：没有影响； 1：清零通道 3 的 GIF/TEIF/HTIF/TCIF；

7 CTEIF2 W 0 通道 2 传输错误标志清零。 0：没有影响； 1：清零 TEIF2；

6 CHTIF2 W 0 通道 2 半传输标志清零。 0：没有影响； 1：清零 HTIF2；

5 CTCIF2 W 0 通道 2 传输完成标志清零。 0：没有影响； 1：清零 TCIF2；

4 CGIF2 W 0 通道 2 全局中断标志清零。 0：没有影响； 1：清零通道 2 的 GIF/TEIF/HTIF/TCIF；

3 CTEIF1 W 0 通道 1 传输错误标志清零。 0：没有影响； 1：清零 TEIF1；

2 CHTIF1 W 0 通道 1 半传输标志清零。 0：没有影响； 1：清零 HTIF1；

1 CTCIF1 W 0 通道 1 传输完成标志清零。 0：没有影响； 1：清零 TCIF1；

0 CGIF1 W 0 通道 1 全局中断标志清零。 0：没有影响； 1：清零通道 1 的 GIF/TEIF/HTIF/TCIF；

### 11.4.3. DMA 通道 1 配置寄存器（DMA\_CCR1）

### Address offset:0x08

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Res Re s Re s Res Res Res Re s Res Res Res Re s Res Res Res Re s

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s MEM2ME M PL\[1:0\] MSIZE\[1:0 \] PSIZE\[1:0 \] MIN C PIN C CIR C DIR TEI E HTI E TCI E EN

RW R W RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：15 Reserved - - Reserved

14 MEM2MEM RW 0 通道 1 存储器到存储器模式。 0：禁止； 1：存储器到存储器模式使能；

13：12 PL\[1:0\] RW 0 通道 1 优先级配置。 00：低； 01：中等； 10：高； 11：很高；

11：10 MSIZE\[1:0\] RW 0 通道 1 存储器数据宽度。 00：8 位； 01：16 位； 10：32 位； 11：保留。

9：8 PSIZE\[1:0\] RW 0 通道 1 外设数据宽度。 00：8 位；

<!-- p.106 -->

Bit Name R/W Reset Value Function 01：16 位； 10：32 位； 11：保留。

7 MINC RW 0 通道 1 存储器地址增量模式。 0：禁止； 1：存储器地址增量模式使能；

6 PINC RW 0 通道 1 外设地址增量模式。 0：禁止； 1：外设地址增量模式使能；

5 CIRC RW 0 通道 1 循环模式。 0：禁止； 1：循环模式使能；

4 DIR RW 0 通道 1 数据传输方向。 0：从外设读； 1：从存储器读；

3 TEIE RW 0 通道 1 传输错误中断（TE）使能。 0：禁止； 1：TE 中断使能；

2 HTIE RW 0 通道 1 半传输中断（HT）使能。 0：禁止； 1：HT 中断使能；

1 TCIE RW 0 通道 1 传输完成中断（TC）使能。 0：禁止； 1：TC 中断使能；

0 EN RW 0 通道 1 使能. 0：禁止； 1：通道 1 使能；

### 11.4.4. DMA 通道 1 数据传输数量寄存器（DMA\_CNDTR1）

### Address offset:0x0C

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 NDT\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：16 Reserved - - Reserved

15：0 NDT\[15:0\] RW 0 通道 1 数据传输数量。 数据传输数量为 0~65535。该寄存器只在通道不 工作（DMA\_CCR1.EN=0）时写入。通道使能后 该寄存器为只读，表明剩余传输字节数。该寄存 器值在每次 DMA 传输后递减。 数据传输结束后，寄存器的内容或者变为 0，或 者当该通道配置为循环模式时，寄存器的内容将 被自动重新加载为之前配置时的数值。 当该寄存器值为 0 时，即使 DMA 通道开始，都 不会传输数据。

### 11.4.5. DMA 通道 1 外设地址寄存器（DMA\_CPAR1）

### Address offset:0x10

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 PA\[31:16\]

<!-- p.107 -->

RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 PA\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

31：0 PA\[31:0\] RW 0 通道 1 外设地址。 通道 1 外设数据寄存器的基址，作为数据传输的 源或目标。 当 PSIZE=2’b01，不使用 PA\[0\]位。操作自动与 半字地址对齐。 当 PSIZE=2’b10，不使用 PA\[1:0\]位。操作自动 与字地址对齐。

### 11.4.6. DMA 通道 1 存储地址寄存器（DMA\_CMAR1）

### Address offset:0x14

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 MA\[31:16\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 MA\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

31：0 MA\[31:0\] RW 0 通道 1 存储器地址。 通道 1 存储器地址，作为数据传输的源或目标。 当 MSIZE=2’b01，不使用 MA\[0\]位。操作自动与 半字地址对齐。 当 MSIZE=2’b10，不使用 MA\[1:0\]位。操作自动 与字地址对齐。

### 11.4.7. DMA 通道 2 配置寄存器（DMA\_CCR2）

### Address offset:0x1C

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Res Re s Re s Res Res Res Re s Res Res Res Re s Res Res Res Re s

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s MEM2ME M PL\[1:0\] MSIZE\[1:0 \] PSIZE\[1:0 \] MIN C PIN C CIR C DIR TEI E HTI E TCI E EN

RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：15 Reserved - - Reserved

14 MEM2MEM RW 0 通道 2 存储器到存储器模式。 0：禁止； 1：存储器到存储器模式使能；

13：12 PL\[1:0\] RW 0 通道 2 优先级配置。 00：低； 01：中等； 10：高； 11：很高；

11：10 MSIZE\[1:0\] RW 0 通道 2 存储器数据宽度。 00：8 位； 01：16 位； 10：32 位；

<!-- p.108 -->

Bit Name R/W Reset Value Function 11：保留。

9：8 PSIZE\[1:0\] RW 0 通道 2 外设数据宽度。 00：8 位； 01：16 位； 10：32 位； 11：保留。

7 MINC RW 0 通道 2 存储器地址增量模式。 0：禁止； 1：存储器地址增量模式使能；

6 PINC RW 0 通道 2 外设地址增量模式。 0：禁止； 1：外设地址增量模式使能；

5 CIRC RW 0 通道 2 循环模式。 0：禁止； 1：循环模式使能；

4 DIR RW 0 通道 2 数据传输方向。 0：从外设读； 1：从存储器读；

3 TEIE RW 0 通道 2 传输错误中断（TE）使能。 0：禁止； 1：TE 中断使能；

2 HTIE RW 0 通道 2 半传输中断（HT）使能。 0：禁止； 1：HT 中断使能；

1 TCIE RW 0 通道 2 传输完成中断（TC）使能。 0：禁止； 1：TC 中断使能；

0 EN RW 0 通道 2 使能. 0：禁止； 1：通道 1 使能；

### 11.4.8. DMA 通道 2 数据传输数量寄存器（DMA\_CNDTR2）

### Address offset:0x20

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 NDT\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：16 Reserved - - Reserved

15：0 NDT\[15:0\] RW 0 通道 2 数据传输数量。 数据传输数量为 0~65535.该寄存器只在通道不工 作（DMA\_CCR2.EN=0）时写入。通道使能后该 寄存器为只读，表明剩余传输字节数。该寄存器 值在每次 DMA 传输后递减。 数据传输结束后，寄存器的内容或者变为 0，或 者当该通道配置为循环模式时，寄存器的内容将 被自动重新加载为之前配置时的数值。 当该寄存器值为 0 时，即使 DMA 通道开始，都 不会传输数据。

### 11.4.9. DMA 通道 2 外设地址寄存器（DMA\_CPAR2）

### Address offset:0x24

### Reset value:0x0000 0000

<!-- p.109 -->

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 PA\[31:16\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 PA\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

31：0 PA\[31:0\] RW 0 通道 2 外设地址。 通道 2 外设数据寄存器的基址，作为数据传输的 源或目标。 当 PSIZE=2’b01，不使用 PA\[0\]位。操作自动与 半字地址对齐。 当 PSIZE=2’b10，不使用 PA\[1:0\]位。操作自动 与字地址对齐。

### 11.4.10. DMA 通道 2 存储地址寄存器（DMA\_CMAR2）

### Address offset:0x28

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 MA\[31:16\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 MA\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

31：0 MA\[31:0\] RW 0 通道 2 存储器地址。 通道 2 存储器地址，作为数据传输的源或目标。 当 MSIZE=2’b01，不使用 MA\[0\]位。操作自动与 半字地址对齐。 当 MSIZE=2’b10，不使用 MA\[1:0\]位。操作自动 与字地址对齐。

### 11.4.11. DMA 通道 3 配置寄存器（DMA\_CCR3）

### Address offset:0x30

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Res Re s Re s Res Res Res Re s Res Res Res Re s Res Res Res Re s

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s MEM2ME M PL\[1:0\] MSIZE\[1:0 \] PSIZE\[1:0 \] MIN C PIN C CIR C DIR TEI E HTI E TCI E EN

RW R W RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：15 Reserved - - Reserved

14 MEM2MEM RW 0 通道 3 存储器到存储器模式。 0：禁止； 1：存储器到存储器模式使能；

13：12 PL\[1:0\] RW 0 通道 3 优先级配置。 00：低； 01：中等； 10：高； 11：很高；

11：10 MSIZE\[1:0\] RW 0 通道 3 存储器数据宽度。 00：8 位；

<!-- p.110 -->

Bit Name R/W Reset Value Function 01：16 位； 10：32 位； 11：保留。

9：8 PSIZE\[1:0\] RW 0 通道 3 外设数据宽度。 00：8 位； 01：16 位； 10：32 位； 11：保留。

7 MINC RW 0 通道 3 存储器地址增量模式。 0：禁止； 1：存储器地址增量模式使能；

6 PINC RW 0 通道 3 外设地址增量模式。 0：禁止； 1：外设地址增量模式使能；

5 CIRC RW 0 通道 3 循环模式。 0：禁止； 1：循环模式使能；

4 DIR RW 0 通道 3 数据传输方向。 0：从外设读； 1：从存储器读；

3 TEIE RW 0 通道 3 传输错误中断（TE）使能。 0：禁止； 1：TE 中断使能；

2 HTIE RW 0 通道 3 半传输中断（HT）使能。 0：禁止； 1：HT 中断使能；

1 TCIE RW 0 通道 3 传输完成中断（TC）使能。 0：禁止； 1：TC 中断使能；

0 EN RW 0 通道 3 使能. 0：禁止； 1：通道 1 使能；

### 11.4.12. DMA 通道 3 数据传输数量寄存器（DMA\_CNDTR3）

### Address offset:0x34

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 NDT\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：16 Reserved - - Reserved

15：0 NDT\[15:0\] RW 0 通道 3 数据传输数量。 数据传输数量为 0~65535.该寄存器只在通道不工 作（DMA\_CCR3.EN=0）时写入。通道使能后该 寄存器为只读，表明剩余传输字节数。该寄存器 值在每次 DMA 传输后递减。 数据传输结束后，寄存器的内容或者变为 0，或 者当该通道配置为循环模式时，寄存器的内容将 被自动重新加载为之前配置时的数值。 当该寄存器值为 0 时，即使 DMA 通道开始，都 不会传输数据。

### 11.4.13. DMA 通道 3 外设地址寄存器（DMA\_CPAR3）

<!-- p.111 -->

### Address offset:0x38

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 PA\[31:16\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 PA\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

31：0 PA\[31:0\] RW 0 通道 3 外设地址。 通道 3 外设数据寄存器的基址，作为数据传输的 源或目标。 当 PSIZE=2’b01，不使用 PA\[0\]位。操作自动与 半字地址对齐。 当 PSIZE=2’b10，不使用 PA\[1:0\]位。操作自动 与字地址对齐。

### 11.4.14. DMA 通道 3 存储器地址寄存器（DMA\_CMAR3）

### Address offset:0x3C

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 MA\[31:16\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 MA\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

31：0 MA\[31:0\] RW 0 通道 3 存储器地址。 通道 3 存储器地址，作为数据传输的源或目标。 当 MSIZE=2’b01，不使用 MA\[0\]位。操作自动与 半字地址对齐。 当 MSIZE=2’b10，不使用 MA\[1:0\]位。操作自动 与字地址对齐。

### 11.4.15. DMA 寄存器映像

O ff s et Regi ster

0 x 0 0 DM A\_IS R Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 4 DM A\_IF CR Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 8 DM A\_C CR1

Re set 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

<!-- p.112 -->

112 /411 O ff s et Regi ster

valu e

0 x 0 C DM A\_C NDT R1 NDT\[15:0\]

Re- set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 0 DM A\_C PAR 1 PA\[31:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 4 DM A\_C MA R1 MA\[31:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 8 Re serv ed

0 x 1 C DM A\_C CR2

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 0 DM A\_C NDT R2 NDT\[15:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 4 D M A\_C PAR 2 PA\[31:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 8 DM A\_C MA R2 MA\[31:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 2 C Re serv ed

0 x 3 0 DM A\_C CR3

Re set 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

<!-- p.113 -->

O

## ff

s

## et

## Regi

## ster

## valu

e

0 x 3 4

## DM

## A\_C

## NDT

R3

## NDT\[15:0\]

## Re

## set

## valu

e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 3 8

## DM

## A\_C

## PAR

3

## PA\[31:0\]

## Re

## set

## valu

e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 3 C

## DM

## A\_C

## MA

R3

## MA\[31:0\]

## Re

## set

## valu

e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
