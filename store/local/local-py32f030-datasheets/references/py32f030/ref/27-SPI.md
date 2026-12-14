> 来源：《PY32F030 系列参考手册 V1.3》PDF p.385-402；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.385 -->

## 27. 串行外设接口 (SPI)

本项目设计实现了 2 个 SPI 模块，两者的功能完全一样。

### 27.1. 简介

串行外设接口(SPI)允许芯片与外部设备以半双工、全双工、单工同步的串行方式通信。此接口可以被配置

成主模式，并为外部从设备提供通信时钟(SCK)。接口还能以多主配置方式工作。

它可用于多种用途，包括使用一条双向数据线的双线单工同步传输。

### 27.2. SPI 主要特征

 支持 SPI 主机模式和 SPI 从机模式

 3 线全双工同步传输

 2 线半双工同步传输（有双向数据线）

 2 线单工同步传输（无双向数据线）

 8 位或者 16 位传输帧选择

 支持多主模式

 8 个主模式波特率预分频系数（最大为 fPCLK/4）

 从模式频率（最大为 fPCLK/4）

 主模式和从模式下均可以由软件或硬件进行 NSS 管理：主/从操作模式的动态改变

 可编程的时钟极性和相位

 可编程的数据顺序，MSB 在前或 LSB 在前

 可触发中断的专用发送和接收标志

 SPI 总线忙状态标志

 Motorola 模式

 可引起中断的主模式故障、过载

 2 个具备 DMA 能力的 32bit Rx 和 Tx FIFOs

<!-- p.386 -->

### 27.3. SPI 功能描述

### 27.3.1. 概述

Data shift register RxFIFO

MISO

Communication control TXE IE RXNE IE ERR IE 0 0 SSOE TXDM AEN RXDM AEN

BSY OVR MOD F 0 0 0 TXE RXNE SPI\_SR SPI\_CR2

Baud rate generator 0 1

LSB FIRST SPE BR2 BR1 BR0 MSTR CPOL CPHA

BIDI MOD E BIDI OE 0 0 0 RX ONLY SSM SSI SPI\_CR1 0 0 0 FRX TH DS 0 0 0

MOSI

SCK

NSS BR\[2:0\]

Master control logic TxFIFO LSB First APB bus

Write Read

0 0 0 FTLVL FTLVL FRLVL FRLVL 0

图 27-1 SPI 框图

SPI 通过 4 个引脚与外部器件相连：

MISO：主设备输入/从设备输出引脚。该引脚在从模式下发送数据，在主模式下接收数据。

MOSI：主设备输出/从设备输入引脚。该引脚在主模式下发送数据，在从模式下接收数据。

SCK：串口时钟，作为主设备的输出，从设备的输入。

NSS：从设备选择。取决于 SPI 和 NSS 的设定，该 pin 可以用作：

─ 选择要通讯的从机

─ 同步数据帧

─ 发现多主机间的冲突 SPI 总线允许在一个主机和一个或者多个从机之间的通讯。总线由至少两根线组成：一个是时钟，另一个是

被同步传输的数据。根据应用场景，可以选择增加另外一根数据线和从机 NSS 信号。

### 27.3.2. 单主机和单从机通信

针对不同的应用场景，SPI 可以使用几种不同的配置进行通讯。这些配置使用 2 线、3 线（软件 NSS man

agement）或者 4 线（硬件 NSS management）。通讯通常都被主机启动。

27.3.2.1. 全双工通信

缺省情况，SPI 被配置成全双工通讯。在这种配置下，主机和从机的 shift 寄存器，在 MOSI 和 MISO 之

间，使用两个单向的线连到一起。在 SPI 通讯期间，数据在主机提供的时钟沿同步的被移位。主机通过 MOSI

发送数据，从 MISO 接收来自从机的数据。当数据帧传输完成（所有 bit 被 shift 完成），在主机和从机之间的信

息就被交互过了。

<!-- p.387 -->

Master RX shift register

TX shift register

SPI clock generator

Slave RX shift register TX shift register MISO MISO

MOSI MOSI

SCK SCK

NSS NSS

图 27-2 全双工单主机/单从机应用

27.3.2.2. 半双工通信

通过设定 BIDIMODE bit（SPI\_CR1 寄存器），SPI 可以工作在半双工模式。在这种配置下，用 1 根数据线

完成主机和从机 shift 寄存器的连接。在通讯过程中，在 SCK 的时钟沿，数据在两个 shift 寄存器之间以 BIDIOE

（SPI\_CR1 寄存器）选择的方向，同步移位。在该配置下，主机的 MISO 和从机的 MOSI 被释放作为通用端口

给其他应用使用。

Master RX shift register

TX shift register

SPI clock generator

Slave RX shift register TX shift register MISO MISO

MOSI MOSI

SCK SCK

NSS NSS 1kΩ

图 27-3 半双工单主机/单从机应用

NSS 可以被使用在主机和从机之间进行硬件控制流。可选的，NSS 也可以不使用。然后该流程就要内部处

理。

27.3.2.3. 单工通信

通过使用 RXONLY（SPI\_CR1 寄存器），设定 SPI 在只发送模式或者只接收模式，使 SPI 工作在单线模

式下。在这个配置下，在主机和从机的 shift 寄存器之间只使用 1 根线。另一对 MISO 和 MOSI 不被使用，可以

被释放成通用端口。

 只发送模式（RXONLY=0）：配置与全双工相同。应用忽略在未使用的端口上的信息。这个端口可以被用

作标准的 GPIO。

 只接收模式（RXONLY=1）：通过置位 RXONLY，应用可以禁能 SPI 输出功能。在从机配置，MISO 输出

被禁能，该端口被用作 GPIO。当他的从机 NSS 信号有效时，从机继续从 MOSI 接收数据。接收到的数据

事件是否发生取决于数据 buffer 的配置。在主机配置下，MOSI 输出被禁能，该端口可以用作 GPIO。只要

SPI 被使用，时钟信号就被连续的产生。停止时钟的唯一方法是清零 RXONLY 或者 SPE，直到来自 MISO

的输入完成。

<!-- p.388 -->

Master RX shift register

TX shift register

SPI clock generator

Slave RX shift register TX shift register MISO MISO

MOSI MOSI

SCK SCK

NSS NSS

图 27-4 单工单从机/单主机应用

(主设备处于仅发送模式/从设备处于仅接收模式)

（1）在主机和从机之间可以使用 NSS 进行硬件控制流。可选的，NSS 也可以不使用。然后该流程就要内部处

理。

（2）在 Rx shift 寄存器的输入捕获意外的输入信息。在标准的 transmit-only 模式下，所有与传输接收相关的事

件都被必须被忽略。

（3）在该配置下，两边的 MISO pin 都被用作 GPIO。

通过用传输方向的设定（在 BIDIOE bit 未发生改变时，双向模式被使能），任何 simplex 通讯可以被 half

duplex 通讯代替。

27.3.3. 多从机通信

在一个有两个或者更多独立从机的配置里，主机为每个从机，使用 GPIO 来管理 NSS。主机必须通过拉低

连接从机 NSS 选择某个从机。当完成这个，标准的主机和专门的从机通讯就被建立了。

<!-- p.389 -->

Master RX shift register

TX shift register

SPI clock generator

Slave 1 RX shift register TX shift register MISO MISO

MOSI MOSI

SCK SCK

IO1 NSS NSS

Slave 2 RX shift register TX shift register MISO

MOSI

SCK

NSS

Slave 3 RX shift register TX shift register MISO

MOSI

SCK

NSS IO2

IO3

图 27-5 主机与三个独立的从机通信

NSS 在这种配置下在主机端未被使用。必须通过 SSM=1, SSI=1 来防止任何 MODF 错误。

由于从机的 MISO 连接到一起，所有从机必须把他们 MISO 的 GPIO 配置作为 AF open-drain。

### 27.3.4. 多主机通信

除非 SPI 总线不是被设计成具备多主机功能，否则用户可以使用其内嵌 feature，该 feature 可以发现两个

试图同时控制总线的节点存在的潜在冲突。当需要用到这种检测时，要使用配置为硬件输入模式的 NSS pin。

在这种模式下有两个以上 SPI 节点的连接是不可能的，因为单次只有一个节点可以在公共数据线上传输。

当节点无效，缺省下两个都保持从机模式。一旦节点要控制总线，它自己切换成主机模式，并把有效的电

平经过专门的 GPIO 给予其余节点的从机 select input。在该进程完成后，有效的从机 select 信号被释放，控制

总线的节点暂时返回 passive mode，并等待新的进程开始。

如果两个节点在同一时间都给出控制请求，总线冲突事件就会产生（查看 MODF 事件）。然后用户可以应

用一些简单的仲裁过程（例如：通过提前定义的给两个节点的不同的超时推迟下一次尝试）

<!-- p.390 -->

Master (Slave) RX shift register

TX shift register

SPI clock generator

Slave (Master) RX shift register TX shift register MISO MISO

MOSI MOSI

SCK SCK

GPIO NSS

NSS GPIO SPI clock generator

图 27-6 Multi-主机 application

NSS 在两个节点都被配置成硬件输入模式。他的有效电平使能了 MISO 输出控制，而 passive node 被配置

成从机。

### 27.3.5. 从选择(NSS)脚管理

在从机 mode，NSS 作为标准的片选输入，使从机能与主机通讯。在主机 mode，NSS 既可以作为输出又

可以作为输入。当作为输入时，它可以防止多主机的总线冲突，当作为输出时，它可以驱动单个从机的从机选

择信号。

通过 SPI\_CR1 寄存器的 SSM bit，可以选择硬件或者软件从机 management：

 软件NSS management（SSM=1）：在这个配置下，从机 select信号被内部的SSI bit（SPI\_CR1寄存器）

值驱动。外部 NSS pin 被释放给其他应用使用。

 硬件 NSS management（SSM=0）：在这个情况下，有几个可能的配置。

1） NSS 输出使能（SSM=0, SSOE=1）：这个配置仅在作为主机时使用。硬件管理 NSS pin。当 SPI 一在

主机模式被使能（SPE=1），NSS 信号就被拉低并保持低电平，直到 SPI 被 disable（SPE=0）。在多

主机应用中，SPI 不能进行这种 NSS 配置。

2） NSS 输出 disable（SSM=0, SSOE=0）：如果 MCU 在总线上作为主机，这个配置允许进行多主机能

力。如果 NSS pin 此时被拉低，SPI 进入主机 mode fault 状态，芯片自动被重配置为从机模式。在从机

模式，NSS pin 作为标准的片选输入，当 NSS 为低时，从机被选中。

<!-- p.391 -->

GOIO logic 1

0

NSS output Control

NSS external logic NSS Output (used in Master mode and NSS HW management only)

SSOE control bit NSS Iutput SSI control bit

SSM control bit

NSS Inp. Master mode Slave mode Vdd Vss OK Non active Conflict OK NSS Pin

NSS internal logic

图 27-7 hardware/software slave select management

### 27.3.6. 通讯格式

在 SPI 通讯期间，接收和发送操作同时进行。SCK（serial clock）将数据线上的信息移位和采样操作同

步。通讯格式取决于时钟相位、时钟极性和数据帧格式。为了能够进行通讯，主机和从机必须遵循相同的通讯

格式。

27.3.6.1. Clock phase and polarity controls

通过 CPOL 和 CPHA bit（SPI\_CR1 寄存器），软件可以配置 4 种可能的时序。CPOL（clock polarity）控

制当没有数据传输时的 clock 的 IDLE 状态。该位对主机和从机都有影响。如果 CPOL 被复位，SCK pin 有低电

平的状态。如果 CPOL 被置位，SCK pin 有高电平的 IDLE 状态。

如果 CPHA 被置位，SCK 的第二个边沿捕获传输的第一个数据位（如果 CPOL 被复位，是下降沿，否则是

上升沿）。在时钟变化类型的出现，数据被锁存。如果 CPHA 被复位，SCK 的第一个边沿捕获第一个传输的数

据位（如果 CPOL 被置位，是下降沿，否则是上升沿）。在该时钟变化类型出现时，数据被锁存。

CPOL 和 CPHA 的组合选择了数据捕获时钟边沿。

在 CPOL/CPHA 改变之前，SPI 必须被 disable（SPE=0）。

SCK 的 IDLE 状态必须对应被 SPI\_CR1 寄存器选择的极性。

CPHA=1 CPOL=1

CPOL=0

MOSI

MISO

NSS

Capture strobe MSBit LSBit

MSBit LSBit

<!-- p.392 -->

CPHA=0 CPOL=1

CPOL=0

MOSI

MISO

NSS

Capture strobe MSBit LSBit

MSBit LSBit

图 27-8 数据时钟时序图

数据 bit 的顺序取决于 LSBFIRST bit 的设定。

27.3.6.2. 数据帧格式

通过 LSBFIRST bit(SPI\_CR1 寄存器)，SPI shift 寄存器可以设定为 MSB-FIRST 或者 LSB-FIRST。通过使

用 DS bit(SPI\_CR2 寄存器)，选择数据帧的位数。可选择为 8 位或者 16 位长度，该设置对于发送和接收都适

用。

27.3.7. SPI 配置

对于主机和从机，SPI 的配置流程几乎一样。对于具体的模式建立，遵循专门的章节介绍。当进行标准的通

讯，进行以下步骤：

1. 写相关的 GPIO 寄存器：配置 MOSI、MISO 和 SCK pin

2. 写 SPI\_CR1 寄存器

1） 通过 BR\[2:0\]配置时钟波特率（从机模式不需要）

2） 配置 CPOL 和 CPHA

3） 通过 RXONLY 或者 BIDIMODE 和 BIDIOE（RXONLY 和 BIDIMODE 不能同时有效），选择 simplex 或

者 half-duplex 模式

4） 配置 LSBFIRST

5） 配置 SSM 和 SSI

6） 配置 MSTR bit（在多主机 NSS 配置中，如果主机被配置防止 MODF 错误，要避免 NSS 的冲突状态）

3. 写 SPI\_CR2 寄存器

1） 配置 DS bit，选择数据帧位数

2） 配置 SSOE（从机模式不需要）

3） 配置 FRXTH bit。RXFIFO 阈值必须与对 SPI\_DR 寄存器访问的位数对齐

4. 写相应的 DMA 寄存器：配置 DMA 的 SPI Tx 和 Rx 通道

27.3.8. SPI 使能流程

推荐在主机发送时钟之前使能 SPI 从机。如果不这样处理，不期望的数据传输可能会发生。从机的数据寄

存器必须在开始与主机通讯之前，已经包含要被发送的数据（或者在通讯时钟的第一个沿，或者如果时钟信号

是连续的情况，要在正在进行的通讯结束之前）。SCK 信号必须在 SPI 从机被使能之前，固定在 IDLE 状态

level（相应的被选择极性）。

<!-- p.393 -->

Full-duplex 模式（或者 transmit-only），当 SPI 被使能并且 TXFIFO 不空，或者向 TXFIFO 进行下一个

写， 主机开始通讯。

在任何主机 receive-only 模式（RXONLY=1，或者 BIDIMODE=1 且 BIDIOE=0），在 SPI 被使能后，主机

开始通讯，时钟立即被提供。

对于 DMA 处理，遵从具体的章节内容。

### 27.3.9. 数据传输和接收流程

27.3.9.1. RXFIFO and TXFIFO

SPI 所有数据通讯都通过 32-bit 的 FIFO。该特性使 SPI 能够以连续数据流进行工作，并防止由于 CPU 来

不及处理数据导致的通讯问题。发送和接收有独立的 FIFO，叫做 TXFIFO 和 RXFIFO。这些 FIFO 被用在所有

的 SPI 模式。

FIFO 的处理取决于多种参数，包括：数据交换模式（全双工、半双工）、数据帧格式、访问 FIFO 数据寄

存器的大小（8 位还是 16 位）。

读 SPI\_SR 寄存器会得到最早存放在 RXFIFO 中还未被读走的数据结果。写 SPI\_DR 寄存器，会在 FIFO

发送队列的最后位置，存入被写的数据。读访问必须通常与 RXFIFO 阈值对齐，该阈值是通过 SPI\_CR2 寄存器

的 FRXTH 位配置的。FTLVL\[1:0\]和 FRLVL\[1:0\]位显示了两个 FIFO 当前的占用级别。

对 SPI\_DR 寄存器的访问必须通过 RXNE 事件管理。当数据存储器在 RXFIFO 并且达到阈值（被 FRXTH

位定义的），该事件被触发。当 RXNE 被清零，RXFIFO 就被认为是空的。

相似地，写要发送的数据帧，通过 TXE 事件管理。当 TXFIFO Level 小于或者等于总容量的一半时，该事

件就会被触发。否则，TXE 被清零，并且 TXFIFO 被认为是满的。

用这样的方式，RXFIFO 可以存 4 个数据帧，而 TXFIFO 仅可以存 3 个数据帧（当数据帧格式不大于

8bit）。这样的差别，可以防止以下混乱情况的发生：3 个 8-bit 数据帧已经存在 TXFIFO，而此时软件要向

TXFIFO 以 16-bit（CPU 数据宽度）模式再写入数据。

TXE 和 RXNE 事件都都可以通过查询、中断和 DMA 方式处理。

当 RXFIFO 满时，如果下一个数据被接收，则 over 正常运行事件产生。Over 正常运行事件可以通过查询

和中断的方式处理。

被置位的 BSY 位显示了 1 个当前数据帧的通讯正在进行。当时钟信号连续的提供，在主机端的两个数据帧

之间，BSY 标志保持置位。但在从机端的每个数据帧传输之间，BSY 会保持最小 1 个 SPI Clock 宽度的低电

平。

27.3.9.2. Sequence handling

一些数据帧可以通过 single sequence 传递来完成一条信息。当发送被使能，当 maser 的 TXFIFO 里有任 何数据，sequence 开始并继续进行。时钟信号被主机连续的提供，直到 TXFIFO 空，然后停止等待额外的数

据。

在 receive-only 模式，即 half-duplex（BIDIMODE=1, BIDIOE=0）或者 simplex 模式（BIDIMODE=0，

RXONLY=1），在 SPI 被使能并且 receive-only 模式被激活的时候，主机就立即开始接收。主机一直会提供时

钟并连续地接收数据，直到主机停止了 SPI 或者关闭了 receive-only 模式。

当主机能够以连续的模式（SCK 信号是连续的），提供所有通讯，主机必须要考虑从机处理数据流的能

力。当有必要时，主机必须降低通讯速度，并提供或者更慢的时钟，或者分开的帧，或者重组 delay 的数据包。

要注意的是，对于主机或者从机来说，没有 underflow 错误信号，来自于从机的数据通常被主机交互和处理（即

使从机不能及时准备好数据）。对于从机，更好的方法是使用 DMA，尤其当数据帧小，且波特率高的情况。

<!-- p.394 -->

每个 sequence 都必须被 NSS 脉冲包住，同时在多从机系统钟选择要进行通讯的其中的一个从机。在一个

单从机系统，没有必要用 NSS 去控制从机，但通常也最好提供脉冲，使从系统与每个数据序列的开头同步。

NSS 可以由软件和硬件两种方式管理（详见 28.3.5）。

当 BSY 被置位，它显示了正在进行的数据帧交互。当专门的帧交互被完成时，RXNE 标志置位。最后一个

bit 被采样，并且整个数据帧被存在 RXFIFO 中。

27.3.9.3. Procedure for disabling the SPI

当 SPI 被 disable 掉，必须按照特定的 disable 流程。对于系统 disable SPI 的流程是很重要的，因为此后

应用上，外设时钟会被停掉，系统进入低功耗模式。这种情况下（disable），正在进行的交互会被破坏。在一

些模式下，disable 流程是唯一停止连续通讯的办法。

全双工或者 transmit-only 模式下，主机可以当停止提供要发送的数据时完成交互。在这种情况下，在最后

的数据交互后，时钟被停止。要额外注意 packing mode（当交互奇数个数的数据帧，以放置一些 dummy 字节

交互）。在这些模式下，SPI 被 disable 之前，用户必须使用标准的 disable 流程。当 SPI 被 disable 在主机发送

时，如果此时一个帧交互正在进行，或者下一个数据帧存在 TXFIFO 中，SPI 的功能是不能被保证的。

当主机处在任何 receive-only 模式，停止连续时钟的唯一方法是停止外设（SPE=0）。该模式下，要进行

专门的 SPI disable 流程。

当 SPI 被 disable，接收到未读走的数据存放在 RXFIFO 中，这些数据必须在下一次 SPI 使能要开始新的序

列之前被处理掉。为防止有未读的数据，要确保当 SPI 被 disable 时，RXFIFO 是空的（使用正确的 disable 流

程，或者通过用软件复位以初始化所有的 SPI 寄存器）。

标准的 disable 流程是基于 BSY 状态，并查看 FTLVL\[1:0\]，以确保传输彻底完成。也可以通过特定别的检

查来鉴别正在进行交互的结束，例如：

 当 NSS 信号被软件管理，主机要向从机提供正确的 NSS 脉冲。 或者

 当完成来自 DMA 或者 FIFO 的交互数据流时，此时最后的数据帧或者 CRC 帧仍在传输过程中。

正确的 disable 流程是（receive-only 模式除外）：

1. 等待 FTLVL\[1:0\]=00（没有数据要发送）

2. 等待 BSY=0（最后的数据被处理完成）

3. Disable SPI（SPE=0）

4. 读数据，直到 FRLVL\[1:0\]=00（读所有接收到的数据）

对于特定 receive-only 模式，正确的 disable 流程是：

1. 在最后一个数据帧传输过程中，通过 disable SPI（SPE=0），打断接收流程

2. 等待 BSY=0（最后的数据帧已被处理）

3. 读数据，直到 FRLVL\[1:0\]=00（读所有接收到的数据）

27.3.9.4. Data packing

当 frame size= 8, 任何 16-bit 的读或者写访问时，都会自动使用 data packing。在这种情况下，双数据

frame 会被并行处理。首先，SPI 使用存储在被访问 word 低位的 pattern，然后是存在高位的。

下图提供了 data packing 处理过程。在发送方的单个 16-bit 访问后，两个数据 frame 被发送。在接收方，

如果 RXFIFO 阈值被是 16 bits（FRXTH=0），则该 sequence 会在 RXNE 事件就立即产生。作为对 RXNE 事

件的响应，接收方通过一个 16-bit 读 SPI\_DR 寄存器，访问了 2 个数据 frame。在接收端，RxFIFO 阈值的设定

和接下来的读访问必须保持对齐，否则数据会丢失。

在发送端，用 8-bit 访问方式写奇数 sequence 的最后一个数据 frame 是足够的。为了产生 RXNE 事件，对

于奇数个数据 frame，对于接收的最后一个数据帧，接收方必须改变 Rx\_FIFO 阈值。

<!-- p.395 -->

0x04 0x0A 0x0A 0x04 SPI fsm &shift SPI fsm &shift NSS

SCK MOSI 0x0A 0x04 0x0A 0x04 0x04 0x0A SPIx\_DR TXFIFO RXFIFO

SPIx\_DR

16-bit access when write to data register SPI\_DR=0x040A when TXE=1 16-bit access when read from data register SPI\_DR=0x040A when RXNE=1

图 27-9 Packing data in FIFO for transmission and reception

27.3.9.5. Communication using DMA

为以最大的速度工作，并加快数据的读/写过程，以避免 over 正常运行，SPI 具备简单请求/应答协议的

DMA 能力。

当 TXE 或者 RXNE 被置位，会产生 DMA 请求。Tx 和 Rx buffer 有独立的请求。

 发送时，每次 TXE 置为 1，则产生 DMA 请求。然后 DMA 会向 SPI\_DR 寄存器写入数据。

 接收时，每次 RXNE 置为 1，则产生 DMA 请求。然后 DMA 读 SPI\_DR 寄存器的数据。

当 SPI 被仅用作发送数据，可以只使能 SPI Tx DMA 通道。在这个情况下，因为被接收到的数据没有被读

走，OVR 标志位被置位。当 SPI 被仅用作接收数据，可以使能 SPI Rx DMA 通道。

在发送时，当 DMA 已经写入了所有要发送的数据（DMA\_ISR 寄存器的 TCIF 标志位被置位），可以通过

监测 BSY 标志来确保 SPI 通讯已完成。这是用来避免当 disable SPI 或者进入 stop 模式时，最后的传输被破

坏。软件必须先等待 FTLVL\[1:0\]=00，然后再等待 BSY=0。

当开始使用 DMA 通讯时，为避免 DMA 通道管发生错误事件，必须遵从以下步骤：

1. 使能 DMA Rx buffer（SPI\_CR2 的 RXDMAEN bit）（如果 Rx DMA 被使用）

2. 使能 Tx Rx DMA streams（在 DMA 寄存器里）（如果 steams 被用到）

3. 使能 DMA Tx buffer（在 SPI\_CR2 寄存器的 TXDMAEN bit）（如果 Tx DMA 被使用）

4. 通过 SPE bit 使能 SPI

强制用以下步骤关闭通讯：

1. Disable DMA Tx Rx streams（在 DMA 寄存器里）（如果 stream 被使用）

2. 通过 SPI disable 流程 disable SPI

3. 通过清除 TXDMAEN 和 RXDMAEN（SPI\_CR2 寄存器），disable DMA Tx 和 Rx buffer（如果 DMA Tx

and/or Rx 被使用）

27.3.9.6. Packing with DMA

如果用 DMA 来管理数据的传输（TXDMAEN 和 RXDMAEN 被置位），取决于 SPI TX 和 RX DMA channel

的 PSIZE 值，packing mode 被自动使能/disable 掉。如果 PSIZE 是 16-bit，并且 SPI data size 是 8-bit，则

packing mode 被使能。DMA 就会自动管理对 SPI\_DR 寄存器的写操作。 如果使用了 packing mode，并且要传输的数据个数不是偶数，LDMA\_TX/LDMA\_RX 位必须被置位。此

时，SPI 仅考虑一个要发送和接受的数据，以配合最后一个（字节）DMA 传输。

<!-- p.396 -->

27.3.9.7. Communication diagrams

本节介绍一些典型的时序，这些时序对于查询、中断或者 DMA 都是有效的。为了简化，假定

LSBFIRST=0, CPOL=0, CPHA=1。也不提供完整的 DMA 操作配置。

1. 当 NSS有效，SPI 被使能，从机开始控制 MISO；当 NSS被释放或者 SPI关闭时从机失去对 MISO的控制。

对于从机，在传输开始前必须提供充足的时间给主机，以便提前准备数据。

在主机端，仅在 SPI 被使能时，SPI 外设会控制 MOSI 和 SCK 信号（也包括 NSS 信号）。如果 SPI 被

disable，SPI 外设就从 GPIO 断开，因此在这些线上的电平值取决于 GPIO 的设定。

2. 在主机端，如果通讯是连续的，则 BSY 在帧之间保持有效。在从机端，BSY 信号在数据帧之间通常变低至

少一个时钟周期。

3. 只有当 TXFIFO 是满的，TXE 信号才被清零。

4. 在 TXDMAEN bit 一被置位，DMA 仲裁过程即开始。在 TXEIE 被置位后，产生 TXE 中断。当 TXE 信号有效

时，开始向 TxFIFO 传输数据，直到 TxFIFO 变满，或者 DMA 传输完成。

5. 如果所有要被发送的数据能装进 TxFIFO，在 SPI 总线传输前 DMA Tx TCIF 标志就会被拉高。这个标志在

SPI 交互完成之前，一直都为高。

6. 在Data packed mode, TxE和RxNE事件是成对出现的，每个读/写FIFO的访问是 16bit宽（until the number

of data frames are even）。如果 TxFIFO 是 3/4 full，FTLVL 状态停在 FIFO full level。这就是为什么最后一 个奇数 frame 不能在 TxFIFO 变成 1/2 full 之前存储。该数据 frame 以 8-bit 的访问方式（软件或者当

LDMA\_TX 控制被置位的 DMA 自动访问）存储在 TxFIFO 中。

7. 为了接收 packed mode 的最后一个奇数 data frame，当最后一个数据 frame 被处理时，Rx 阈值必须被改变

成 8-bit（或者是软件置位 FRXTH=1，或者当 LDMA\_RX 被置位时 DMA 内部信号的自动处理）。

7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0

00 10 11 10 11 10 01 00 D1D0 D3D2 D4

Dn+ 1Dn Dn+ 3Dn+ 2 Dn+ 4

00 01 10 00 01 10 00 01 00 NSS

SCK

MOSI

SPE

FTLVL

TXE

FRLVL BUSY

Thandling D0 D1 D2 D3 D4

RXNE 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 7 6 5 4 3 2 1 0 Dn Dn+1 Dn+2 Dn+3 Dn+4 MISO Note 1 Enable Tx/Rx DMA or interrupts

4 DMA or software(polling or interrupt routine) control at Tx event

DMA or software(polling or interrupt routine) control at Tx event 1 3 3 2 2 2 2

图 27-10 主机 full-duplex communication diagram(bit frame=8, FRXTH=0)

Note1：Thandling即 cpu 写数据到 Tx fifo 所用的时间

### 27.3.10. Status flags

<!-- p.397 -->

应用程序通过 3 个状态标志可以完全监控 SPI 总线的状态。

27.3.10.1. Tx buffer empty flag(TXE)

当 TXFIFO 有足够的空间存放要发送的数据时，TXE 标志位被置位。TXE 标志位与 TXFIFO level 有关。该

标志位变高并保持高电平，直到 TXFIFO level 小于等于 1/2 FIFO 深度才会被硬件清零。如果 TXEIE

（SPI\_CR2）被置位，则会产生中断请求。当 TXFIFO level 大于 1/2，该位被自动清零。

27.3.10.2. 接收缓冲非空（Rx buffer not empty）标志(RXNE)

取决于 FRXTH 位（SPI\_CR2）的值，RXNE 标志位才会被置位：

 如果 FRXTH 为 1，RXNE 变高并保持高电平，直到 RXFIFO level 大于或者等于 1/4(8-bit)。

 如果 FRXTH 为 0，RXNE 变高并保持高电平，直到 RXFIFO level 大于或者等于 1/2(16-bit)。

如果 RXNEIE 位（SPI\_CR2）被置位，则产生中断。

当上述条件不再成立，则 RXNE 被硬件自动清零。

27.3.10.3. 忙（Busy）标志(BSY)

BSY 标志由硬件设置与清除(写入此位无效果)，此标志表明 SPI 通信层的状态。

当它被设置为’1’时，表明 SPI 正忙于通信，但有一个例外：在主模式的双向接收模式下(MSTR=1、BDM=1

并且 BDOE=0)，在接收期间 BSY 标志保持为低。

在软件要关闭 SPI 模块并进入停机模式(或关闭设备时钟)之前，可以使用 BSY 标志检测传输是否结束，这

样可以避免破坏最后一次传输，因此需要严格按照下述过程执行。

BSY 标志还可以用于在多主机系统中避免写冲突。

除了主模式的双向接收模式(MSTR=1、BDM=1 并且 BDOE=0)，当传输开始时， BSY 标志被置’1’。

以下情况该标志将被清除为’0’：

- 当 SPI 被正确的 disable 掉

- 主机模式，当产生 MODF=1

- 主机模式，当传输完成，不再有效数据要发送

- 从机模式，在每个数据传输之间，BSY 标志置为 0，并保持至少一个 SPI 时钟周期

Note: 不要使用 BSY 标志处理每个数据发送和接收。使用 TXE 和 RXNE 更合适。

### 27.3.11. 错误标志

27.3.11.1. 主模式失效(MODF)

主模式失效（MODF）仅发生在：当 NSS 作为输入信号（SSOE=0），NSS 引脚硬件模式管理下，主设备

的 NSS 脚被拉低；或者在 NSS 引脚软件模式管理下，SSI 位被置为’0’时。此时，MODF 位被自动置位。主模

式失效对 SPI 设备有以下影响：

- MODF 位被置为’1’，如果设置了 ERRIE 位，则产生 SPI 中断；

- SPE 位被清为’0’。这将停止一切输出，并且关闭 SPI 接口；

- MSTR 位被清为’0’，因此强迫此设备进入从模式。

下面的步骤用于清除 MODF 位：

1. 当 MODF 位被置为’1’时，执行一次对 SPI\_SR 寄存器的读或写操作；

2. 然后写 SPI\_CR1 寄存器。

在有多个 MCU 的系统中，为了避免出现多个从设备的冲突，必须先拉高该主设备的 NSS 脚，再对 MODF

位进行清零。在完成清零之后， SPE 和 MSTR 位可以恢复到它们的原始状态。

出于安全的考虑，当 MODF 位为’1’时，硬件不允许设置 SPE 和 MSTR 位。

<!-- p.398 -->

通常配置下，从设备的 MODF 位不能被置为’1’。然而，在多主配置里，一个设备可以在设置了 MODF 位的

情况下，处于从设备模式；此时，MODF 位表示可能出现了多主冲突。中断程序可以执行一个复位或返回到默

认状态来从错误状态中恢复。

27.3.11.2. 过载模式

当数据被主机或者从机接收，并且 RXFIFO 没有足够的空间存接收到的数据时，产生 over 正常运行情况。

如果软件或者 DMA 没有足够的时间读走以前接收到的数据（RXFIFO 中存放），该情况就会发生。

当 over 正常运行情况发生，新收到的数据不会 overwrite 以前存放在 RXFIFO 的数据。接收到的新数据被

忽略，并且所有接下来发送的数据丢失。

依次读出 SPI\_DR 寄存器和 SPI\_SR 寄存器可将 OVR 清除。

27.3.12. SPI 中断

表 27-1 SPI 中断请求

中断事件 事件标志 使能控制位 TXFIFO 等待被装载 TXE TXEIE 数据接收到 RXFIFO 中 RXNE RXNEIE 主模式失效事件 MODF ERRIE 溢出错误 OVR ERRIE

### 27.4. SPI 寄存器

SPI 对应的寄存器可以进行 16-bit 和 32-bit 访问，DR 寄存器支持 32-bit、16-bit 和 8-bit 访问。

### 27.4.1. SPI 控制寄存器 1 (SPI\_CR1)

Address offset:0x00

Reset value:0x0000 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 BI DIMODE BIDIO E Re s Re s Re s RXONL Y SS M SS I LSBFIR ST SP E BR\[2:0\] MST R CPO L CPH A RW RW RW RW R W RW RW R W R W R W RW RW RW

Bit Name R/W Reset Value Function

15 BIDIMODE RW 0 双向数据模式使能。 0：“双线单向”模式 1：“单线双向”模式

14 BIDIOE RW 0 双向模式输出使能。 与 BIDIMODE 位一起配置“单线双向”模式下数 据的输出方向。 0：输出禁止（只收模式） 1：输出使能（只发模式） “单线”在主设备端位 MOSI 引脚，在从设备端为 MISO 引脚。 13 Reserved 0 12 Reserved 0 11 Reserved RES - Reserved

10 RXONLY RW 0 仅接收控制。 该位和 BIDIMODE 位一起决定在“双线单向”模 式下的传输方向。在多个从设备的配置中，在未 被访问的从设备上该位置 1，使得只有被访问的 从设备才有输出，因而不会造成数据线上有数据 冲突。 0：全双工（发送和接收） 1：禁止输出（只接收模式）

<!-- p.399 -->

Bit Name R/W Reset Value Function

9 SSM RW 0 软件从设备管理。 当 SSM 置位，NSS 引脚上的电平由 SSI 位的值 决定。 0：禁止软件从设备管理 1：使能软件从设备管理

8 SSI RW 0 内部从设备选择。 该寄存器只有当 SSM=1 时才有效。该寄存器决 定了 NSS 上的电平，在 NSS 引脚上的 I/O 操作 无效。

7 LSBFIRST RW 0 帧格式。 0：先发送 MSB 1：先发送 LSB 通讯进行时不能改变该寄存器的值。

6 SPE RW 0 SPI 使能。 0：禁止 SPI 1：使能 SPI

5:3 BR\[2:0\] RW 0 波特率控制。 000：fPCLK/2 001：fPCLK/4 010：fPCLK/8 011：fPCLK/16 100：fPCLK/32 101：fPCLK/64 110：fPCLK/128 111：fPCLK/256 通讯进行时不能改变该寄存器的值。 注：从机模式下，最快波特率仅支持 fPCLK/4。

2 MSTR RW 0 主设备选择。 0：配置为从设备 1：配置为主设备 通讯进行时不能改变该寄存器的值。

1 CPOL RW 0 时钟极性。 0：空闲状态时，SCK 保持低电平 1：空闲状态时，SCK 保持高电平 通讯进行时不能改变该寄存器的值。

0 CPHA RW 0 时钟相位。 0：数据采样从第一个时钟边沿开始 1：数据采样从第二个时钟边沿开始 通讯进行时不能改变该寄存器的值。

### 27.4.2. SPI 控制寄存器 2 (SPI\_CR2)

### Address offset:0x04

### Reset value:0x0000

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 SL V FM LDM A\_ TX LDM A\_ RX FRX TH D S Re s Re s Re s TXEI E RXNE IE ERRI E Re s Re s SSO E TXDMA EN RXDMA EN

R W RW RW RW R W R W R W R W RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31:16 Reserved - Reserved

15 SLVFM RW 0 从机 fast mode enable 0：从机 normal mode，从机模式支持最快 SPI clock 的速度小于 pclk/4 1：从机 fast mode，可支持从机模式下 SPI clock 速度可到 pclk/4 注：当 SPI clock 的速度小于 pclk/4 时，一定不 能设定该寄存器位。

<!-- p.400 -->

Bit Name R/W Reset Value Function

14 LDMA\_TX RW 0 最后一个 DMA 传输（发送） 该位用来定义 DMA 发送的总数量是偶数或者奇 数。该功能仅在 data length=8，TXDMAEN 位被 置位，且 16 位写访问时才有效。该位需要在 SPE=0 时才能被写。 0：要发送的数据总量是偶数 1：要发送的数据总量是奇数

13 LDMA\_RX RW 0 最后一个 DMA 传输（接收） 该位用来定义 DMA 接收的总数量是偶数或者奇 数。该功能仅在 data length=8，RXDMAEN 位被 置位，且 16 位读访问时才有效。该位需要在 SPE=0 时才能被写。 0：要接收的数据总量是偶数 1：要接收的数据总量是奇数

12 FRXTH RW 0 FIFO 接收阈值 该位用来设定触发 RXNE 事件的 RXFIFO 阈值。 0：如果 FIFO level 大于或者等于 1/2（16- bit），产生 RXNE 1：如果 FIFO level 大于或者等于 1/4（8-bit）， 产生 RXNE

11 DS RW 0 SPI 传输数据长度 0：8-bit 数据帧传输 1：16-bit 数据帧传输 10:8 Reserved

7 TXEIE RW 0 发送缓冲区空中断使能 0：禁止 TXE 中断 1：使能 TXE 中断。TXE=1 时产生中断请求。

6 RXNEIE RW 0 接收缓冲区非空中断使能 0：禁止 RXNE 中断 1：使能 RXNE 中断。RXNE=1 时产生中断请 求。

5 ERRIE RW 0 错误中断使能。 0：禁止错误中断 1：使能错误中断。当 CRCERR、OVR 或 MODF 为 1 时，产生中断请求。 4:3 Reserved RES - Reserved

2 SSOE RW 0 SS 输出使能。 0：禁止在主模式下 SS 输出，该设备可以工作在 多主设备模式 1：开启主模式下 SS 输出，该设备不能工作在多 主设备模式。

1 TXDMAEN RW 0 发送缓冲区 DMA 使能。 0：禁止发送缓冲区 DMA 1：使能发送缓冲区 DMA。当 TXE=1，则发出 DMA 请求。

0 RXDMAEN RW 0 接收缓冲区 DMA 使能。 0：禁止接收缓冲区 DMA 1：使能接收缓冲区 DMA。当 TXE=1，则发出 DMA 请求。 Note:

FRXTH 与 DS 搭配共计有 4 种组合方式，但限制软件的流程使用如下：

1. 如果配置了 DS=F (即传输数据长度为 16)，则该位应为 0

2. 如果配置了 DS=7 (即传输数据长度为 8)，则需要区分如下两种情况：

1） 如果通讯的数据帧数为 1 帧数据，则需要将该位置为 1

2） 如果通讯的数据帧数为大于 1 帧数据，则将该位清为 0

### 27.4.3. SPI 状态寄存器 (SPI\_SR)

<!-- p.401 -->

### Address offset:0x08

### Reset value:0x0002

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Res Res Res FTLVL \[1:0\] FRLVL \[1:0\] Res BSY OVR MODF Res Res Res TXE RXNE

R R R R R R R R R

Bit Name R/W Reset Value Function 31:13 Reserved RES - Reserved

12:11 FTLVL R 0 FIFO 发送 level。硬件置位，硬件清零 00：FIFO 空 01：1/4 FIFO 10：1/2 FIFO 11：FIFO full(当 FIFO 阈值大于 1/2，即认为是 满)

10:9 FRLVL R 0 FIFO 接收 level。硬件置位，硬件清零 00：FIFO 空 01：1/4 FIFO 10：1/2 FIFO 11：FIFO 满

7 BSY R 0 忙标志。 0：SPI 不忙； 1：SPI 处于通讯，或者发送缓冲非空。

6 OVR R 0 溢出标志。 0：无溢出错误 1：产生溢出错误 该寄存器由硬件置位，或者软件序列复位（上溢 和下溢序列不同）。

5 MODF R 0 模式错误。 0：无模式错误 1：出现模式错误 该寄存器由硬件置位，或者软件序列复位。 4:2 Reserved 0

1 TXE R 1 发送缓冲空。 0：发送缓冲非空 1：发送缓冲为空

0 RXNE R 0 接收缓冲非空。 1：接收缓冲非空 0：接收缓冲为空

### 27.4.4. SPI 数据寄存器 (SPI\_DR)

### Address offset:0x0C

### Reset value:0x0000

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 DR\[15:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function

15:0 DR\[15:0\] RW 0 数据寄存器。 要发送或者接收到的数据。 数据寄存器作为 RxFIFO 和 TxFIFO 的接口。当 要读数据，实际访问 RxFIFO，而要写数据，实 际访问 TxFIFO。 Note：取决于 DS 位（数据帧宽度选择），数据 发送或者接收是 8-bit 或者 16-bit。 对于 8-bit 数据帧，数据寄存器是基于 right

aligned 的 8-bit 数据进行发送和接收的。当在接 收模式，DR\[15:8\]硬件置为 0。

<!-- p.402 -->

Bit Name R/W Reset Value Function 对于 16-bit 数据帧，数据寄存器是 16-bit 的，整 个 DR\[15:0\]都用作发送和接收。

### 27.4.5. SPI 寄存器映像

Offset Register

0x00 SPI\_CR1 BR\[2:0\]

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0

0x04 SPI\_CR2

Reset value 0 0 0 0 0 0 0 0 0 0 0

0x08 SPI\_SR

Reset value 0 0 0 0 0 0 0 1 0

0x0C SPI\_DR DR\[15:0\]

Reset value 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
