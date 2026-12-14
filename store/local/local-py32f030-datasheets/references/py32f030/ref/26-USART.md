> 来源：《PY32F030 系列参考手册 V1.3》PDF p.360-384；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.360 -->

# 26. 通用同步异步收发器 (USART)

### 26.1. 介绍

通用同步异步收发器(USART)提供了一种灵活的方法与使用工业标准NRZ异步串行数据格式的外部设备之

间进行全双工数据交换。USART利用分数波特率发生器提供宽范围的波特率选择。

它支持同步单向通信和半双工单线通信。它还允许多处理器通信。

使用多缓冲器配置的 DMA 方式，可以实现高速数据通信。

### 26.2. USART 主要特性

 全双工异步通信

 NRZ 标准格式

 可配置 16 倍或者 8 倍过采样，增加在速度和时钟容忍度的灵活性

 发送和接收共用的可编程波特率，最高达 4.5Mbit/s

 自动波特率检测

 可编程的数据长度 8 位或者 9 位

 可配置的停止位（1 或者 2 位）

 同步模式和为同步通讯的时钟输出功能

 单线半双工通讯

 独立的发送和接收使能位

 硬件流控制

 通过 DMA 缓冲接收/发送字节

 检测标志

 接收 buffer 满

 发送 buffer 空

 传输结束

 奇偶校验控制

 发送校验位

 对接收数据进行校验

 带标志的中断源

 CTS 改变

 发送寄存器空

 发送完成

 接收数据寄存器满

 检测到总线空闲

 溢出错误

 帧错误

 噪音操作

 检测错误

 多处理器通信

<!-- p.361 -->

 如果地址不匹配，则进入静默模式

 从静默模式唤醒：通过空闲检测和地址标志检测

### 26.3. USART 功能描述

USART 接口通过三个引脚与其他设备连接在一起。任何 USART 双向通信至少需要两个脚：接收数据输

入(RX)和发送数据输出(TX)。

RX：接收数据串行输。通过过采样技术来区别数据和噪音，从而恢复数据。

TX：发送数据输出。当发送器被禁止时，输出引脚恢复到它的 I/O 端口配置。当发送器被激活，并且不发送数

据时，TX 引脚处于高电平。在单线模式里，此 I/O 口被同时用于数据的发送和接收。

 总线在发送或接收前应处于空闲状态

 一个起始位

 一个数据字(8 或 9 位)，最低有效位在前

 1、2 个的停止位，由此表明数据帧的结束

 使用分数波特率发生器：12 位整数和 4 位小数的表示方法

 一个状态寄存器(USART\_SR)

 数据寄存器(USART\_DR)

 一个波特率寄存器(USART\_BRR)，12 位的整数和 4 位小数 在同步模式中需要下列引脚：

CK：发送器时钟输出。

此引脚输出用于同步传输的时钟，(在 Start 位和 Stop 位上没有时钟脉冲，软件可选地，可以在最后一个数

据位送出一个时钟脉冲)。数据可以在 RX 上同步被接收。这可以用来控制带有移位寄存器的外部设备(例如 LCD

驱动器)。时钟相位和极性都是软件可编程的。

下列引脚在硬件流控模式中需要：

 nCTS: 清除发送，若是高电平，在当前数据传输结束时阻断下一次的数据发送。

 nRTS: 发送请求，若是低电平，表明 USART 准备好接收数据。

<!-- p.362 -->

IrDA SIR EDDEC BLOCK

HARDWARE FLOW CONTROLLER TX

RX SW\_R X

RTS

CTS Transmit data register(TDR)

Transmit shift register Receive shift register Receive data register(RDR)

GT PSC

DMAT DMAR SCEN NACK HD IRLP IREN LINE STOP\[1:0\] CKEN CPOL CPHA LBCL

USART Address CK CONTROL

UE M WAKE PCE PS PEIE

TRANSMIT CONTROL WAKE UP UNIT RECEIVER CONTROL

TCIE RXNE IE TXEIE IDLE IE TE RE RW U CTS LBD TXE TC RXNE IDLE ORE

USART INTREEUPT CONTROL

/16 /USARTDIV TRANSMIT RATE CONTROL

DIV\_Mantissa DIV\_Fraction

RECEIVER RATE CONTROL PWDATA PRDATA

CR3

CR2 GTPR

CR2

CR1

CR1

SBK NE FE PE SR

USART\_BRR

TE

15 4 0

Conventional baud rate generation RE fPC LKx （x=1,2） Receiver clock Write CPU or DMA DATA REGISTER(DR)

CK CPU or DMA

图 26-1 USART 框图

## 26.3.1. USART 特征描述

字长可以通过编程 USART\_CR1 寄存器中的 M 位，选择成 8 或 9 位。在起始位期间，TX 脚处于低电平，

### 在停止位期间处于高电平。

### 空闲符号被视为完全由’1’组成的一个完整的数据帧，后面跟着包含了数据的下一帧的开始位(‘1’的位数也包

### 括了停止位的位数)。

### 断开符号被视为在一个帧周期内全部收到’0’(包括停止位期间，也是’0’)。在断开符号结束时，发送器再插

入 1 或 2 个停止位(‘1’)来应答起始位。

### 发送和接收由一共用的波特率发生器驱动，当发送器和接收器的使能位分别置位时，分别为其产生时钟。

<!-- Image omitted -->

<!-- Image omitted -->

<!-- Image omitted -->

<!-- Image omitted -->

<!-- Image omitted -->

<!-- p.363 -->

Bit0 Bit1 Bit2 Bit3 Bit4 Bit5 Bit6 Bit7 Bit8 Stop bit Next start bit Data frame Possible parity bit Next data frame Start bit

Start bit Idle frame

Break frame Stop bit Start bit Clock 9 bit word length(M bit is set),1 stop bit

Bit0 Bit1 Bit2 Bit3 Bit4 Bit5 Bit6 Bit7 Stop bit Next start bit Data frame Possible parity bit Next data frame Start bit

Start bit Idle frame

Break frame Stop bit Start bit Clock 8 bit word length(M bit is reset),1 stop bit \*\* LBCL bit controls last data clock pulse \*\*

\*\*

\*\* LBCL bit controls last data clock pulse

图 26-2 字长设置

## 26.3.2. 发送器

### 发送器根据 M 位的状态发送 8 位或 9 位的数据字。当发送使能位(TE)被设置时，发送移位寄存器中的数据

在 TX 脚上输出，相应的时钟脉冲在 CK 脚上输出。

### 26.3.2.1. 字符发送

### 在 USART 发送期间，在 TX 引脚上首先移出数据的最低有效位。在此模式 USART\_DR 寄存器包含了一个

### 内部总线和发送移位寄存器之间的缓冲器。

### 每个字符之前都有一个低电平的起始位；之后跟着的停止位，其数目可配置。USART 支持多种停止位的配

置：1 和 2 个停止位。

### 注：

### 在数据传输期间不能复位 TE 位，否则将破坏 TX 脚上的数据，因为波特率计数器停止计数。正在传输的当

### 前数据将丢失。

### TE 位被激活后将发送一个空闲帧。

### 26.3.2.2. 可配置的停止位

### 随每个字符发送的停止位的位数可以通过控制寄存器 2 的位 13、12 进行编程。

### 1) 1 个停止位：停止位位数的默认值。

### 2) 2 个停止位：可用于常规 USART 模式、单线模式以及调制解调器模式。

### 空闲帧包括了停止位。

<!-- p.364 -->

断开帧是 10 位低电平，后跟停止位(当 m=0 时)；或者 11 位低电平，后跟停止位(m=1 时)。不可能传输更

长的断开帧(长度大于 10 或者 11 位)。

Bit0 Bit1 Bit2 Bit3 Bit4 Bit5 Bit6 Bit7 Stop bit Next start bit Data frame Possible parity bit Next data frame Start bit

Clock a) 1 stop bit

Bit0 Bit1 Bit2 Bit3 Bit4 Bit5 Bit6 Bit7 Next start bit Data frame Possible parity bit Next data frame Start bit b) 2 stop bit

2 stop bit

图 26-3 配置停止位

配置步骤：

1) 通过在 USART\_CR1 寄存器上置位 UE 位来激活 USART

2) 编程 USART\_CR1 的 M 位来定义字长。

3) 在 USART\_CR2 中编程停止位的位数。

4) 如果采用多缓冲器通信，配置 USART\_CR3 中的 DMA 使能位(DMAT)。按多缓冲器通信中的描述配置 DMA

寄存器。

5) 利用 USART\_BRR 寄存器选择要求的波特率。

6) 设置 USART\_CR1 中的 TE 位，发送一个空闲帧作为第一次数据发送。

7) 把要发送的数据写进 USART\_DR 寄存器(此动作清除 TXE 位)。在只有一个缓冲器的情况下，对每个待发送

的数据重复步骤 7。

8) 在 USART\_DR 寄存器中写入最后一个数据字后，要等待 TC=1，它表示最后一个数据帧的传输结束。当需要

关闭 USART 或需要进入停机模式之前，需要确认传输结束，避免破坏最后一次传输。

26.3.2.3. 单字节通信

清零 TXE 位总是通过对数据寄存器的写操作来完成的。TXE 位由硬件来设置，它表明：

 数据已经从 TDR 移送到移位寄存器，数据发送已经开始

 TDR 寄存器被清空

 下一个数据可以被写进 USART\_DR 寄存器而不会覆盖先前的数据

如果 TXEIE 位被设置，此标志将产生一个中断。

如果此时 USART 正在发送数据，对 USART\_DR 寄存器的写操作把数据存进 TDR 寄存器，并在当前传输

结束时把该数据复制进移位寄存器。

如果此时 USART 没有在发送数据，处于空闲状态，对 USART\_DR 寄存器的写操作直接把数据放进移位寄

存器，数据传输开始，TXE 位立即被置起。

当一帧发送完成时(停止位发送后)并且设置了 TXE 位，TC 位被置起，如果 USART\_CR1 寄存器中的 TCIE

位被置起时，则会产生中断。

在 USART\_DR 寄存器中写入了最后一个数据字后，在关闭 USART 模块之前或设置微控制器进入低功耗模

式(详见下图)之前，必须先等待 TC=1。

<!-- p.365 -->

使用下列软件过程清除 TC 位：

1．读一次 USART\_SR 寄存器；

2．写一次 USART\_DR 寄存器。

注：TC 位也可以通过软件对它写’0’来清除。此清零方式只推荐在多缓冲器通信模式下使用。

TX line

TXE flag Idle preamble

USART\_DR

TC flag Frame 1 Frame 2 Frame 3

Set by hardware cleared by software Set by hardware cleared by software Set by hardware

F1 F2 F3

Set by hardware Software enables the USART Software waits Until TXE=1 and writes F2 into DR TC is not set because TXE=0 TC is not set because TXE=0 TC is set because TXE=1

Software waits Until TXE=1 and writes F1 into DR Software waits Until TXE=1 and writes F3 into DR Software waits Until TC=1

图 26-4 TC/TXE behavior when transmitting

26.3.2.4. 断开符号

设置 SBK 可发送一个断开符号。断开帧长度取决 M 位。如果设置 SBK=1，在完成当前数据发送后，将在

TX 线上发送一个断开符号。断开字符发送完成时(在断开符号的停止位时)SBK 被硬件复位。USART 在最后一

个断开帧的结束处插入一逻辑’1’，以保证能识别下一帧的起始位。

注意：如果在开始发送断开帧之前，软件又复位了 SBK 位，断开符号将不被发送。如果要发送两个连续的

断开帧， SBK 位应该在前一个断开符号的停止位之后置起。

26.3.2.5. 空闲符号

置位 TE 将使得 USART 在第一个数据帧前发送一空闲帧。

### 26.3.3. 接收器

USART 可以根据 USART\_CR1 的 M 位接收 8 位或 9 位的数据字。

26.3.3.1. 开始位检测

在 USART 中，如果辨认出一个特殊的采样序列，那么就认为侦测到一个起始位。该序列为： 1 1 1 0 X 0

X 0 X 0 0 0 0

<!-- p.366 -->

RX state Idle Start bit

1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 RX line

ideal sample clock

real sample clock X X X X X X X X 9 10 11 12 13 14 15 16 Sample values

6/16

7/16 7/16

One bit time

1 1 1 0 X 0 X 0 X 0 0 0 0 X X X X X X

Falling edge detection At least 2 bits out of 3 at 0 At least 2 bits out of 3 at 0

图 26-5 开始位检测

如果该序列不完整，那么接收端将退出起始位侦测并回到空闲状态(不设置标志位)等待下降沿。如果 3 个采

样点都为’0’(在第 3、5、7 位的第一次采样，和在第 8、9、10 的第二次采样都为’0’)，则确认收到起始位，这时

设置 RXNE 标志位，如果 RXNEIE=1，则产生中断。

如果两次 3 个采样点上仅有 2 个是’0’(第 3、5、7 位的采样点和第 8、9、10 位的采样点)，那么起始位仍然

是有效的，但是会设置 NE 噪声标志位。如果不能满足这个条件，则中止起始位的侦测过程，接收器会回到空闲

状态(不设置标志位)。

如果有一次 3 个采样点上仅有 2 个是’0’(第 3、5、7 位的采样点或第 8、9、10 位的采样点)，那么起始位仍

然是有效的，但是会设置 NE 噪声标志位。

26.3.3.2. 字符接收

在 USART 接收期间，数据的最低有效位首先从 RX 脚移进。在此模式里， USART\_DR 寄存器包含的缓冲

器位于内部总线和接收移位寄存器之间。

配置步骤：

1. 将 USART\_CR1 寄存器的 UE 置 1 来激活 USART。

2. 编程 USART\_CR1 的 M 位定义字长

3. 在 USART\_CR2 中编写停止位的个数

4. 如果需多缓冲器通信，选择 USART\_CR3 中的 DMA 使能位(DMAR)。按多缓冲器通信所要求的配置 DMA 寄

存器。

5. 利用波特率寄存器 USART\_BRR 选择希望的波特率。

6. 设置 USART\_CR1 的 RE 位。激活接收器，使它开始寻找起始位。

当一字符被接收到时：

- RXNE 位被置位。它表明移位寄存器的内容被转移到 RDR。换句话说，数据已经被接收并且可以被读出(包括

与之有关的错误标志)。

<!-- p.367 -->

- 如果 RXNEIE 位被设置，产生中断。

- 在接收期间如果检测到帧错误，噪音或溢出错误，错误标志将被置起

- 在多缓冲器通信时， RXNE 在每个字节接收后被置起，并由 DMA 对数据寄存器的读操作而清零。

- 在单缓冲器模式里，由软件读 USART\_DR 寄存器完成对 RXNE 位清除。 RXNE 标志也可以通过对它写 0 来

清除。RXNE 位必须在下一字符接收结束前被清零，以避免溢出错误。

注意： 在接收数据时，RE 位不应该被复位。如果 RE 位在接收时被清零，当前字节的接收被丢失。

26.3.3.3. 断开符号

当接收到一个断开帧时，USART 像处理帧错误一样处理它。

26.3.3.4. 空闲符号

当一空闲帧被检测到时，其处理步骤和接收到普通数据帧一样，但如果 IDLEIE 位被设置将产生一个中断。

26.3.3.5. 溢出错误

如果 RXNE 还没有被复位，又接收到一个字符，则发生溢出错误。数据只有当 RXNE 位被清零后才能从移

位寄存器转移到 RDR 寄存器。 RXNE 标记是接收到每个字节后被置位的。如果下一个数据已被收到或先前

DMA 请求还没被服务时， RXNE 标志仍是置起的，溢出错误产生。

当溢出错误产生时：

- ORE 位被置位。

- RDR 内容将不会丢失。读 USART\_DR 寄存器仍能得到先前的数据。

- 移位寄存器中以前的内容将被覆盖。随后接收到的数据都将丢失。

- 如果 RXNEIE 位被设置或 EIE 和 DMAR 位都被设置，中断产生。

- 顺序执行对 USART\_SR 和 USART\_DR 寄存器的读操作，可复位 ORE 位

注意：当 ORE 位置位时，表明至少有 1 个数据已经丢失。有两种可能性：

- 如果 RXNE=1，上一个有效数据还在接收寄存器 RDR 上，可以被读出。

- 如果 RXNE=0，这意味着上一个有效数据已经被读走，RDR 已经没有东西可读。当上一个有效数据在 RDR

中被读取的同时又接收到新的(也就是丢失的)数据时，此种情况可能发生。在读序列期间(在 USART\_SR 寄存器

读访问和 USART\_DR 读访问之间)接收到新的数据，此种情况也可能发生。

26.3.3.6. 噪音错误

使用过采样技术(同步模式除外)，通过区别有效输入数据和噪音来进行数据恢复。

1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 RX line

sample clock 6/16

7/16 7/16

One bit time Sampled values

图 26-6 检测噪声的数据采样

<!-- p.368 -->

表 26-1 检测噪声的数据采样

采样值 NE 状态 接收的位值 数据有效性 000 0 0 Valid 001 1 0 Not Valid 010 1 0 Not Valid 011 1 1 Not Valid 100 1 0 Not Valid 101 1 1 Not Valid 110 1 1 Not Valid 111 0 1 Valid

当在接收帧中检测到噪音时：

- 在 RXNE 位的上升沿设置 NE 标志。

- 无效数据从移位寄存器传送到 USART\_DR 寄存器。

- 在单个字节通信情况下，没有中断产生。然而，因为 NE 标志位和 RXNE 标志位是同时被设置， RXNE

将产生中断。在多缓冲器通信情况下，如果已经设置了 USART\_CR3 寄存器中 EIE 位，将产生一个中断。

先读出 USART\_SR，再读出 USART\_DR 寄存器，将清除 NE 标志位

26.3.3.7. 帧错误

当以下情况发生时检测到帧错误：

由于没有同步上或大量噪音的原因，停止位没有在预期的时间上接和收识别出来。

当帧错误被检测到时：

- FE 位被硬件置起

- 无效数据从移位寄存器传送到 USART\_DR 寄存器。

- 在单字节通信时，没有中断产生。然而，这个位和 RXNE 位同时置起，后者将产生中断。在多缓冲器通

信情况下，如果 USART\_CR3 寄存器中 EIE 位被置位的话，将产生中断。

顺序执行对 USART\_SR 和 USART\_DR 寄存器的读操作，可复位 FE 位。

26.3.3.8. 接收期间的可配置的停止位

接收期间的可配置的停止位被接收的停止位的个数可以通过控制寄存器 2 的控制位来配置，在正常模式

时，可以是 1 或 2 个。

 1 个停止位：对 1 个停止位的采样在第 8，第 9 和第 10 采样点上进行。

 2 个停止位：对 2 个停止位的采样是在第一停止位的第 8，第 9 和第 10 个采样点完成的。如果第一个 停止位期间检测到一个帧错误，帧错误标志将被设置。第二个停止位不再检查帧错误。在第一个停止

位结束时 RXNE 标志将被设置。

### 26.3.4. 分数波特率的产生

分数波特率的产生接收器和发送器的波特率在 USARTDIV 的整数和小数寄存器中的值应设置成相同。

Tx / Rx 波特率 ＝fCK /(16\*USARTDIV )

这里的 fCK 是给外设的时钟 USARTDIV 是一个无符号的定点数。这 12 位的值设置在 USART\_BRR

寄存器。

注：在写入 USART\_BRR 之后，波特率计数器会被波特率寄存器的新值替换。因此，不要在通信进行

中改变波特率寄存器的数值。

如何从 USART\_BRR 寄存器值得到 USARTDIV

例 1：

如果 DIV\_Mantissa = 27，DIV\_Fraction = 12 (USART\_BRR=0x1BC),

<!-- p.369 -->

则：

Mantissa (USARTDIV) = 27

Fraction (USARTDIV) = 12/16 = 0.75

所以 USARTDIV = 27.75

例 2：

要求 USARTDIV = 25.62,

就有：

DIV\_Fraction = 16\*0.62 = 9.92

最接近的整数是： 10 = 0x0A

DIV\_Mantissa = mantissa (25.620) = 25 = 0x19

于是， USART\_BRR = 0x19A

例 3：

要求 USARTDIV = 50.99

就有：

DIV\_Fraction = 16\*0.99 = 15.84

最接近的整数是：16 = 0x10 => DIV\_frac\[3:0\]溢出 => 进位必须加到小数部分

DIV\_Mantissa = mantissa (50.990 + 进位) = 51 = 0x33

于是：USART\_BRR = 0x330，USARTDIV=51 波特率 FPCLK=36MHz FPCLK=72MHz 序号 Kbps 实际 置于波特率寄存器 中的值 误差（%） 实际 置于波特率寄存器 中的值 误差（%）

1 2.4 2.400 937.5 0% 2.4 1875 0% 2 9.6 9.600 234.375 0% 9.6 468.75 0% 3 19.2 19.2 117.1875 0% 19.2 234.375 0% 4 57.6 57.6 39.0625 0% 57.6 78.125 0% 5 115.2 115.384 19.5 0.15% 115.2 39.0625 0% 6 230.4 230.769 9.75 0.16% 230.769 19.5 0.16% 7 460.8 461.538 4.875 0.16% 461.538 9.75 0.16% 8 921.6 923.076 2.4375 0.16% 923.076 4.875 0.16% 9 2250 2250 1 0% 2250 2 0% 10 4500 不可能 不可能 不可能 4500 1 0% 注： CPU 的时钟频率越低，则某一特定波特率的误差也越低。可以达到的波特率上限可以由这组数据得到。

26.3.5. USART 接收器容忍度

只有当整体的时钟系统地变化小于 USART 异步接收器能够容忍的范围，USART 异步接收器才能正常地工

作。影响这些变化的因素有：

 DTRA：由于发送器误差而产生的变化(包括发送器端振荡器的变化)

 DQUANT：接收器端波特率取整所产生的误差

 DREC：接收器端振荡器的变化

 DTCL：由于传输线路产生的变化(通常是由于收发器在由低变高的转换时序，与由高变低转换时序之间的

不一致性所造成)。

需要满足： DTRA + DQUANT + DREC + DTCL < USART 接收器的容忍度。

对于正常接收数据，USART 接收器的容忍度等于最大能容忍的变化，它依赖于下述选择：

 由 USART\_CR1 寄存器的 M 位定义的 10 或 11 位字符长度

 是否使用分数波特率产生

<!-- p.370 -->

表 26-2 DIV\_Fraction 为 0 时 USART 接收器的容忍度 M bit NF is an error NF is don’t care 0 3.75% 4.375% 1 3.41% 3.97%

表 26-3 DIV\_Fraction 非 0 时 USART 接收器容忍度 M bit NF is an error NF is don’t care 0 3.33% 3.88% 1 3.03% 3.53%

26.3.6. USART 自动波特率检测

USART 能够基于一个字符的接收，检测并自动设定 USARTx\_BRR 寄存器的值。自动波特率检测在以下场

景是有用处的：

1) 系统通讯速率提前未确认

2) 系统正在使用相对低精度的时钟源，该机制允许在不测量时钟偏差的情况下，获得正确的波特率

时钟源频率必须与被期望的通讯速率兼容。（必须选择 16倍过采样，并从 fCK/65535和 fCK/16之间选择）

在激活自动波特率检测之前，自动波特率检测模式必须被选择（通过 USARTx\_CR3 寄存器的

ABRMOD\[1:0\]位被选择）。基于不同的字符模式，有各种模式。

在这些自动波特率模式下，波特率在同步数据接收期间会被测量几次，每次测量都会跟之前进行对比。

这些模式是：

MODE 0: 任何以 1 开始的字符。在这种情况下，USART 测量起始位的宽度（下降沿到上升沿）

MODE 1: 任何以 10xx 位开始的字符。在这种情况下，USART 测量起始位和第一个数据位的宽度。该测量

在下降沿到下降沿之间进行，以确保在慢速信号上升情况下更好的精度。

另一个对每个 RX 的 transition 的检查也会并行进行。如果 RX 上的 transition 没有与接收器充分的同步（接

收器基于 bit 0 计算的波特率），则会产生错误。

在激活自动波特率检测之前，USARTx\_BRR 寄存器必须通过写一个 non-zero 波特率值进行初始化。

通过置位 USARTx\_CR3 寄存器的 ABREN 位，可以激活自动波特率检测功能。USART 将等待 RX 上的第

一个字符。置位 USARTx\_ISR 寄存器的 ABRF 标志，显示了自动波特率检测的完成。如果通讯线上是有噪声 的，则自动波特率检测的正确进行不能被保证。在这种情况下，BRR 的值可能被破坏，ABRE 错误标志位将被

置位。如果通讯速度与自动波特率检测范围不兼容（位宽不在 16 和 65535 个时钟周期之间@16 位过采样），

ABRE 错误也会发生。

RXNE 中断将显示了操作的完成。在以后的任何时刻，自动波特率检测可能通过复位 ABRF 标志（通过写

0）再次启动。

Note：如果在自动波特期间，清零 UE，BRR 值可能被破坏。

### 26.3.7. 多处理器通信

通过 USART 可以实现多处理器通信(将几个 USART 连在一个网络里)。例如某个 USART 设备可以是主，

它的 TX 输出和其他 USART 从设备的 RX 输入相连接；USART 从设备各自的 TX 输出逻辑地与在一起，并且和

主设备的 RX 输入相连接。

在多处理器配置中，我们通常希望只有被寻址的接收者才被激活，来接收随后的数据，这样就可以减少由

未被寻址的接收器的参与带来的多余的 USART 服务开销。

未被寻址的设备可启用其静默功能置于静默模式。在静默模式里：

 任何接收状态位都不会被设置。

 所有接收中断被禁止。

<!-- p.371 -->

 USARTx\_CR1 寄存器中的 RWU 位被置 1。RWU 可以被硬件自动控制或在某个条件下由软件写入。

根据 USARTx\_CR1 寄存器中的 WAKE 位状态，USARTx 可以用二种方法进入或退出静默模式。

 如果 WAKE 位被复位：进行空闲总线检测。

 如果 WAKE 位被设置：进行地址标记检测。

26.3.7.1. 空闲总线检测(WAKE=0)

当 RWU 位被写 1 时， USART 进入静默模式。当检测到一空闲帧时，它被唤醒。然后 RWU 被硬件清零，

但是 USART\_SR 寄存器中的 IDLE 位并不置起。 RWU 还可以被软件写 0。下图给出利用空闲总线检测来唤醒

和进入静默模式的一个例子

RX Data 1 Data 2 Data 3 Data 4 Data 5 Data 6

RWU IDLE

Mute Mode Normal Mode

RWU written to 1 Idle frame detected RXNE RXNE

图 26-7 利用空闲总线检测的静默模式

26.3.7.2. 地址标记（Address mark）检测 (WAKE=1)

在这个模式里，如果 MSB 是 1，该字节被认为是地址，否则被认为是数据。在一个地址字节中，目标接收

器的地址被放在 4 个 LSB 中。这个 4 位地址被接收器同它自己地址做比较，接收器的地址被编程在

USART\_CR2 寄存器的 ADD。

如果接收到的字节与它的编程地址不匹配时，USART 进入静默模式。此时，硬件设置 RWU 位。

接收该字节既不会设置 RXNE 标志也不会产生中断或发出 DMA 请求，因为 USART 已经在静默模式。

当接收到的字节与接收器内编程地址匹配时，USART 退出静默模式。然后 RWU 位被清零，随后的字节被

正常接收。收到这个匹配的地址字节时将设置 RXNE 位，因为 RWU 位已被清零。

当接收缓冲器不包含数据时(USART\_SR 的 RXNE=0)，RWU 位可以被写 0 或 1。否则，该次写操作被忽

略。下图给出利用地址标记检测来唤醒和进入静默模式的例子。

RX IDLE Addr=0 Data 1 Data 2 Addr=1 Data 3

RWU IDLE

Mute Mode Normal Mode

RWU written to 1 (RXNE was cleared) Matching address In this example, the current address of the receiver RXNE RXNE is 1(programmed in the USART\_CR2 register)

Data 4 Addr=2 Data 5 RXNE

Non-matching address Mute Mode

Non-matching address

图 26-8 利用地址标记检测的静默模式

26.3.7.3. 校验控制

设置 USART\_CR1 寄存器上的 PCE 位，可以使能奇偶控制(发送时生成一个奇偶位，接收时进行奇偶校

验)。根据 M 位定义的帧长度，可能的 USART 帧格式列在下表中。

表 26-4 帧格式

M bit PCE bit USART fram

<!-- p.372 -->

0 0 SB—8 bit data—STB 0 1 SB—7 bit data—PB—STB 1 0 SB—9 bit data—STB 1 1 SB—8 bit data—PB—STB 在用地址标记唤醒设备时，地址的匹配只考虑到数据的 MSB 位，而不用关心校验位。 (MSB 是数据位中最

后发出的，后面紧跟校验位或者停止位)

26.3.7.4. 偶校验

校验位使得一帧中的 7 或 8 个 LSB 数据以及校验位中’1’的个数为偶数。

例如：数据=00110101，有 4 个’1’，如果选择偶校验(在 USARTx\_CR1 中的 PS＝0)，校验位将是’0’。

26.3.7.5. 奇校验

此校验位使得一帧中的 7 或 8 个 LSB 数据以及校验位中’1’的个数为奇数。

例如：数据=00110101，有 4 个’1’，如果选择奇校验(在 USARTx\_CR1 中的 PS＝1)，校验位将是’1’。

26.3.7.6. 传输模式

如果 USARTx\_CR1 的 PCE 位被置位，写进数据寄存器的数据的 MSB 位被校验位替换后发送出去(如果选

择偶校验偶数个’1’，如果选择奇校验奇数个’1’)。如果奇偶校验失败，USART\_SR 寄存器中的 PE 标志被置’1’，

并且如果 USART\_CR1 寄存器的 PEIE 在被预先设置的话，中断产生。

### 26.3.8. USART 同步模式

通过写 USART\_CR2 寄存器的 CLKEN 位为 1，选择同步模式。在同步模式里，下列位必须保持清零状

态：

- USART\_CR3 寄存器中的 HDSEL 位

USART 允许用户以主模式方式控制双向同步串行通信。CK 脚是 USART 发送器时钟的输出。在起始位和

停止位期间，CK 脚上没有时钟脉冲。根据 USART\_CR2 寄存器中 LBCL 位的状态，决定在最后一个有效数据

位期间产生或不产生时钟脉冲。USART\_CR2 寄存器的 CPOL 位允许用户选择时钟极性，USART\_CR2 寄存器

上的 CPHA 位允许用户选择外部时钟的相位。

在总线空闲期间，实际数据到来之前以及发送断开符号的时候，外部 CK 时钟不被激活。

同步模式时，USART 发送器和异步模式里工作一模一样。但是因为 CK 是与 TX 同步的(根据 CPOL 和

CPHA)，所以 TX 上的数据是随 CK 同步发出的。

同步模式的 USART 接收器工作方式与异步模式不同。如果 RE=1，数据在 CK 上采样(根据 CPOL 和

CPHA 决定在上升沿还是下降沿)，不需要任何的过采样。但必须考虑建立时间和持续时间(取决于波特率，1/16

位时间)。

注意：

CK 脚同 TX 脚一起联合工作。因而，只有在使能了发送器(TE＝1)，并且发送数据时(写入数据至

USART\_DR 寄存器)才提供时钟。这意味着在没有发送数据时是不可能接收一个同步数据的。

LBCL,CPOL 和 CPHA 位的正确配置，应该在发送器和接收器都被禁止时；当使能了发送器或接收器时，

这些位不能被改变。

建议在同一条指令中设置 TE 和 RE，以减少接收器的建立时间和保持时间。

USART 只支持主模式：它不能用来自其他设备的输入时钟接收或发送数据(CK 永远是输出)。

<!-- p.373 -->

USART RX

TX

CK Synchronous device

(e.g. slave SPI) Data out

Data in

clock

图 26-9 USART 同步传输的例子

Data on RX (from slave)

Capture strobe 0 1 2 3 4 5 6 7

0 1 2 3 4 5 6 7 Data on TX (from master) Clock(CPOL=1,CPHA=1) Clock(CPOL=1,CPHA=0) Clock(CPOL=0,CPHA=0)

Clock(CPOL=0,CPHA=1)

Start LSB MSB Stop

LSB MSB

LBCL bit controls last data clock pulse Idle or preceding transmission Start M=0(8 data bits) Stop

图 26-10 USART 数据时钟时序示例(M=0)

Data on RX (from slave)

Capture strobe 0 1 2 3 4 5 6 7

0 1 2 3 4 5 6 7 Data on TX (from master) Clock(CPOL=1,CPHA=1) Clock(CPOL=1,CPHA=0) Clock(CPOL=0,CPHA=0)

Clock(CPOL=0,CPHA=1)

Start LSB MSB Stop

LSB MSB

LBCL bit controls last data clock pulse Idle or preceding transmission Start M=0(9 data bits) Stop Idle or next transmission

8

8

图 26-11 USART 数据时钟时序示例(M=1)

<!-- p.374 -->

CK(capture strobe on CK rising edge in this example)

Data on RX (from slave)

tSETUP tHOLD

tSETUP =tHOLD 1/16 bit time

图 26-12 RX 数据采样/保持时间

### 26.3.9. 单线半双工通信

单线半双工模式通过设置 USARTx\_CR3 寄存器的 HDSEL 位选择。在这个模式里，下面的位必须保持清零

状态：

 USARTx\_CR2 寄存器的 CLKEN 位

USART 可以配置成遵循单线半双工协议。在单线半双工模式下，TX 和 RX 引脚在芯片内部互连。使用控

制位”HALF DUPLEX SEL”(USARTx\_CR3 中的 HDSEL 位)选择半双工和全双工通信。

当 HDSEL 为’1’时

 RX 不再被使用

 当没有数据传输时， TX 总是被释放。因此，它在空闲状态的或接收状态时表现为一个标准 I/O 口。这就意

味该 I/O 在不被 USART 驱动时，必须配置成悬空输入(或开漏的输出高)。

除此以外，通信与正常 USART 模式类似。由软件来管理线上的冲突(例如通过使用一个中央仲裁器)。特别

的是，发送从不会被硬件所阻碍。当 TE 位被设置时，只要数据一写到数据寄存器上，发送就继续。

26.3.10. 利用 DMA 连续通信

USART 可以利用 DMA 连续通信。Rx 缓冲器和 Tx 缓冲器的 DMA 请求是分别产生的。

26.3.10.1. 利用 DMA 发送

使用 DMA 进行发送，可以通过设置 USART\_CR3 寄存器上的 DMAT 位激活。当 TXE 位被置为’1’时，

DMA 就从指定的 SRAM 区传送数据到 USART\_DR 寄存器。为 USART 的发送分配一个 DMA 通道的步骤如下

(x 表示通道号)：

1）在 DMA 控制寄存器上将 USART\_DR 寄存器地址配置成 DMA 传输的目的地址。在每个 TXE 事件后，

数据将被传送到这个地址。

2）在 DMA 控制寄存器上将存储器地址配置成 DMA 传输的源地址。在每个 TXE 事件后，将从此存储器区

读出数据并传送到 USART\_DR 寄存器。

3）在 DMA 控制寄存器中配置要传输的总的字节数。

4）在 DMA 寄存器上配置通道优先级。

5）根据应用程序的要求，配置在传输完成一半还是全部完成时产生 DMA 中断。

6）通过写 0，清 TC 位。

7）在 DMA 寄存器上激活该通道。

当传输完成 DMA 控制器指定的数据量时，DMA 控制器在该 DMA 通道的中断向量上产生一中断。

<!-- p.375 -->

在发送模式下，当 DMA 传输完所有要发送的数据时， DMA 控制器设置 DMA\_ISR 寄存器的 TCIF 标志；

监视 USARTx\_SR 寄存器的 TC 标志可以确认 USART 通信是否结束，这样可以在关闭 USART 或进入停机模式

之前避免破坏最后一次传输的数据；软件需要先等待 TXE=1，再等待 TC=1。

set by hardware set by hardware cleared by DMA read set by hardware cleared by DMA read

ignored by the DMA because DMA transfer is complete

F1 F2 F3

set by hardware

DMA writes F1 into USART\_DR DMA writes F2 into USART\_DR DMA writes F3 into USART\_DR DMA transfer is complete(TCIF= 1 in DMA\_ISR) software configures the DMA to send 3 data enables the USART software waits until TC=1 TX line

TXE flag

DMA request

USART\_DR

TC flag

DMA writes USART\_DR

flag DMA TCIF (transfer complete) Idle preamble Frame 1 Frame 2 Frame 3

图 26-13 利用 DMA 发送

26.3.10.2. 利用 DMA 接收

可以通过设置 USART\_CR3 寄存器的 DMAR 位激活使用 DMA 进行接收，每次接收到一个字节，DMA 控

制器就就把数据从 USART\_DR 寄存器传送到指定的 SRAM 区(参考 DMA 相关说明)。为 USART 的接收分配一

个 DMA 通道的步骤如下(x 表示通道号)：

1）通过 DMA 控制寄存器把 USART\_DR 寄存器地址配置成传输的源地址。在每个 RXNE 事件后，将从此

地址读出数据并传输到存储器。

2）通过 DMA 控制寄存器把存储器地址配置成传输的目的地址。在每个 RXNE 事件后，数据将从

USART\_DR 传输到此存储器区。

3）在 DMA 控制寄存器中配置要传输的总的字节数。

4）在 DMA 寄存器上配置通道优先级。

5）根据应用程序的要求配置在传输完成一半还是全部完成时产生 DMA 中断。

6）在 DMA 控制寄存器上激活该通道。

当接收完成 DMA 控制器指定的传输量时，DMA 控制器在该 DMA 通道的中断矢量上产生一中断。

26.3.10.3. 多缓冲器通信中的错误标志和中断产生

在多缓冲器通信的情况下，通信期间如果发生任何错误，在当前字节传输后将置起错误标志。如果中断使

能位被设置，将产生中断。在单个字节接收的情况下，和 RXNE 一起被置起的帧错误、溢出错误和噪音标志，

有单独的错误标志中断使能位；如果设置了，会在当前字节传输结束后，产生中断。

### 26.3.11. 硬件流控制

<!-- p.376 -->

利用 nCTS 输入和 nRTS 输出可以控制 2 个设备间的串行数据流。下图表明在这个模式里如何连接 2 个设

备。

TX circuit

RX circuit USART1

TX circuit

RX circuit USART2 TX RX

RTS CTS

RX TX RTS

CTS

图 26-14 两个 USART 间的硬件流控制

26.3.11.1. RTS 流控制

如果 RTS 流控制被使能(RTSE=1)，只要 USART 接收器准备好接收新的数据，nRTS 就变成有效(接低电

平)。当接收寄存器内有数据到达时，nRTS 被释放，由此表明希望在当前帧结束时停止数据传输。

### RX

### RTS

### Data 1

start bit stop bit Idle stop bit

RXNE Data 1 read Data 2 can now be transmitted RXNE

### Data 2

start bit

图 26-15 RTS 流控制

26.3.11.2. CTS 流控制

如果 CTS 流控制被使能(CTSE=1)，发送器在发送下一帧前检查 nCTS 输入。如果 nCTS 有效(被拉成低电

平)，则下一个数据被发送(假设那个数据是准备发送的，也就是 TXE=0)，否则下一帧数据不被发出去。若

nCTS 在传输期间被变成无效，当前的传输完成后停止发送。 当 CTSE=1 时，只要 nCTS 输入一变换状态，硬件就自动设置 CTSIF 状态位。它表明接收器是否准备好进

行通信。如果设置了 USART\_CT3 寄存器的 CTSIE 位，则产生中断。

<!-- p.377 -->

### CTS

CTS CTS

### Data 2 empty Data 3 empty

### RX Data 2

start bit stop bit Idle start bit stop bit

### Data 1

### TDR

transmit data register

### Data 3

writing data 3 in DR Transmission of Data 3 is delayed until CTS=0

图 26-16 CTS 流控制

### 26.4. USART 中断请求

序号 中断事件 事件标志 使能位 发送/接收

1 发送数据寄存器空 TXE TXEIE 发送 2 CTS（Clear to Send）中断 CTSIF CTSIE 发送 3 传送完成 TC TCIE 发送 4 接收寄存器非空（读数据准备好） RXNE RXNEIE 接收 5 Over 正常运行错误 ORE 接收 6 空闲帧 IDLE IDLEIE 接收 7 奇偶校验错误 PE PEIE 接收 8 多处理器通讯时，噪声、over 正常运行和帧错误 NR/ORE/FE EIE 接收

所有 USART 中断共用同一个中断向量。

TC TCIE

TXE TXEIE

CTS CTSIE

IDLE IDLEIE RXNEIE ORE

RXNE RXNEIE

PEIE PE

LBDIE LBD

FE NE ORE USART interrupt

EIE DMAR

图 26-17 USART 中断映像图

### 26.5. USART 寄存器

<!-- p.378 -->

### 26.5.1. 状态寄存器 (USART\_SR)

### Address offset:0x00

### Reset value:0x0000 00C0

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Res Res Res Res Re s Res Res Res Res Res Re s Re s Re s

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s Re s Re s ABRR Q ABR E ABR F CTS Re s TX E TC RXNE IDL E OR E NE FE PE

W R R RC\_W 0 R RC\_W 0 RC\_W 0 R R R R R

Bit Name R/W Reset Value Function 31:13 Reserved RES - Reserved

12 ABRRQ W 0 自动波特率请求。 该位写 1 会复位 ABRF 标志位，并且请求下一帧 的自动波特率检测。

11 ABRE R 0 自动波特率错误标志。 当自动波特率检测出错（波特率超出范围或者字 符比较错误）时，硬件置位该寄存器。 软件通过写 1 到 ABRRQ 寄存器清零该位。

10 ABRF R 0 自动波特率检测标志。 当自动波特率设置（同时设置 RXNE=1，当中断 使能后产生中断），或者自动波特率检测操作出 错（ABRE=1，RXNE=1，FE=1）时该位由硬件 置 1。 软件通过写 1 到 USART\_RQR 寄存器的 ABRRQ 位清零该位。

9 CTS RC\_W0 0 CTS 标志。 当 CTS 输入 toggle，别 CTSE=1 时，该寄存器 为 1.软件写 0 清零。当 CTSIE=1 时，产生 CTS 中断。 0：CTS line 值未改变 1：CTS line 值改变 8 reserved

7 TXE R 1 传输寄存器空标志。 当 USART\_DR 寄存器数据传送到移位寄存器， 硬件置位该寄存器。当 TXEIE=1 时，产生中断。 写 USART\_DR 寄存器会清零该位 0：数据未传送到移位寄存器 1：数据传送到移位寄存器

6 TC RC\_W0 1 传送完成标志。 传送数据帧完成后，且 TXE=1，则硬件置位该寄 存器。TCIE=1 时产生中断。 软件先读 USART\_SR 寄存器然后写 USART\_DR 寄存器会清零该位（针对多处理器通讯）。软件 同时可以写 0 清零。 0：传送未完成 1：传送完成

5 RXNE RC\_W0 0 读数据寄存器不空标志。 当移位寄存器值传送到 USART\_DR 寄存器，硬 件置位该寄存器。 软件读 USART\_DR 寄存器、或者写 0 清零该 位。 当 RXNEIE=1 时，产生中断。 0：未收到数据 1：接收数据准备好 4 IDLE R 0 空闲标志。

<!-- p.379 -->

Bit Name R/W Reset Value Function 检测 IDLE line，硬件置位该寄存器。当 IDLEIE=1 时产生中断。 软件先读 USART\_SR 寄存器后读 USART\_DR 寄 存器可以清零该位。 0：未检测到 IDLE line 1：检测到 IDLE line

3 ORE R 0 Over 正常运行错误标志。 当 RXNE=1 时，在移位寄存器中接收到的数据正 准备转移到 RDR 寄存器时，硬件设置该位。 软件先读 USART\_SR 寄存器后读 USART\_DR 寄 存器可以清零该位。 当 RXNEIE=1 时，产生中断。 0：未产生 Over 正常运行错误 1：产生 Over 正常运行错误 注：该寄存器置位时，RDR 寄存器内容不会丢 失，但移位寄存器内容被覆盖。 当 EIE=1 时，产生 ORE 中断。

2 NE R 0 噪声错误标志。 在数据帧接收到噪声时，硬件置位该寄存器。 软件先读 USART\_SR 寄存器后读 USART\_DR 寄 存器可以清零该位。 0：未检测到噪声错误 1：检测到噪声错误 注：当 RXNE 与 NE 同时产生时，NE=1 时不产 生中断，而在设置 RXNE 标志时产生中断。在多 缓冲器通讯模式下，当 EIE=1 时 NE=1 会产生中 断。

1 FE R 0 帧错误标志。 当检测到不同步、过多的噪声或中止字符时，由 硬件设置此位。 软件先读 USART\_SR 寄存器后读 USART\_DR 寄 存器可以清零该位。 0：未检测到帧错误 1：检测到帧错误或 break 字符 注：当 RXNE 与 FE 同时产生时，FE=1 时不产生 中断，而在设置 RXNE 标志时产生中断。如果当 前传输的数据既产生了帧错误，又产生了过载错 误，硬件还是会继续该数据的传输，并且只设置 ORE 标志位。在多缓冲器通讯模式下，当 EIE=1 时 FE=1 会产生中断。

0 PE R 0 校验值错误。 当接收时校验值错误时，硬件置位该寄存器。 软件先读 USART\_SR 寄存器后读 USART\_DR 寄 存器可以清零该位。但软件在清该位前必须等待 RXNE=1. 当 PEIE 时，产生中断。 0：未产生奇偶校验错误 1：产生奇偶校验错误

### 26.5.2. 数据寄存器 (USART\_DR)

Address offset: 0x04

Reset value: undefined 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res DR\[8:0\] RW RW RW RW RW RW RW RW RW

<!-- p.380 -->

Bit Name R/W Reset Value Function 31：9 Reserved RES - Reserved

8：0 DR\[8:0\] RW undefined 接收/发送数据寄存器。 取决于读还是写操作，前者是接收到的数据，后 者是发送的数据。 DR 寄存器物理上由两个寄存器组成（一个是发送 的 TDR，一个是接收的 RDR），所以 DR 寄存器 实现了读和写的两个功能。 TDR 寄存器在内部总线和输出移位寄存器之间提 供了并行的接口，RDR 寄存器在输入移位寄存器 和内部总线之间提供了并行接口。 当奇偶校验使能打开进行发送操作时，写 MSB 位 （bit7 或者 bit8）是无效的，因为已被校验位代 替了。 当奇偶校验使能打开进行接收操作时，读出的 MSB 位是被接收到的校验位。

### 26.5.3. 波特率寄存器 (USART\_BRR)

### Address offset:0x08

### Reset value:0x0000\_0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 DIV\_Mantissa\[11:0\] DIV\_Faction\[3:0\] RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW RW

### 在自动波特率检测模式，硬件更新该寄存器。

Bit Name R/W Reset Value Function 31：16 Reserved RES - Reserved 15：4 DIV\_Mantissa\[15:4\] RW 0 12bit 整数 3：0 DIV\_Fraction\[3:0\] RW 0 4bit 小数

### 26.5.4. 控制寄存器 1 (USART\_CR1)

### Address offset:0x0C

Reset value: 0x0000\_0000 31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Re s Re s Re s Res Res Re s Res Res Res Res Res Re s Re s Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Re s Re s UE M WAK E PC E PS PEI E TXEI E TCI E RXNEI E IDLEI E TE RE RW U SB K RW RW RW RW RW RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：14 Reserved RES - Reserved

13 UE RW 0 USART 使能。当该位清零后，USART 模块会立 即停止当前操作。该位由软件置位和清零。 0：USART prescaler 和 output 禁止，low-power 模式 1：USART 使能 软件需要等待 USART\_ISR.TC 置位后，才能清 零 UE 位，进入低功耗模式； 同时，在清零 UE 位之前 DMA 通道需要禁止。 12 M RW 0 0：1 start bit，8 data bits，n stop bit

<!-- p.381 -->

Bit Name R/W Reset Value Function 1：1 start bit，9 data bit，n stop bit

11 WAKE RW 0 接收唤醒方式。 从 mute 模式唤醒方式。由软件置位或者清零。 0：Idle line 唤醒 1：地址唤醒

10 PCE RW 0 奇偶校验控制。 0：奇偶校验禁止 1：奇偶校验使能 奇偶校验位：9bit 的第 9 位；8bit 的第 8 位。

9 PS RW 0 奇偶校验选择。由软件置位和清零。 0：偶校验 1：奇校验

8 PEIE RW 0 PE 中断使能。由软件置位和清零。 0：禁止 1：PE 中断使能

7 TXEIE RW 0 TXE 中断使能。由软件置位和清零。 0：禁止 1：TXE 中断使能

6 TCIE RW 0 传送结束中断使能。由软件置位和清零。 0：禁止 1：TC 中断使能

5 RXNEIE RW 0 RXNE 中断使能；由软件置位和清零。 0：禁止 1：ORE 或者 RXNE 中断使能

4 IDLEIE RW 0 IDLE 中断使能。由软件置位和清零。 0：禁止 1：IDLE 中断使能

3 TE RW 0 传送使能。 0：传送禁止 1：传送使能

2 RE RW 0 接收使能。 0：接收禁止 1：接收使能，开始检测 start 位

1 RWU RW 0 接收唤醒。 该位表明 USART 是否为 mute 模式。 当接收到 mute 模式序列，该寄存器置位；如果 接收到唤醒序列，该寄存器清零。具体哪种唤醒 序列（地址或者 IDLE）由寄存器 USART\_CR1.WAKEbit 控制。 0：接收器为工作模式 1：接收器为静默模式 注 1：在设置该位进入 mute 模式前，USART 要 已经先接收了一个数据字节，否则在 mute 模式 下，不能被 idle 总线检测唤醒。 注 2：当配置成地址标记检测唤醒 （WAKE=1），在 RXNE 被置位时，不能用软件 修改 RWU 位。

0 SBK RW 0 发送 break 帧。 软件置位该寄存器，发送 break 字节。Break 帧 的 stop 位发送后，硬件清零该寄存器。 0：不发送 break 字节 1：发送 break 字节

### 26.5.5. 控制寄存器 2 (USART\_CR2)

Address offset:0x10

Reset value: 0x0000\_0000

<!-- p.382 -->

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res STOP Res CLKEN CPOL CPHA LBCL Res Res Res Res ADD\[3:0\] RW RW RW RW RW RW RW RW RW

Bit Name R/W Reset Value Function 31：14 Reserved RES - Reserved

13 STOP RW 0 Stop 位配置。 0：1 stop bit； 1：2 stop 位；

12 Reserved

11 CLKEN RW 0 CK pin 使能。 0：禁止； 1：CK pin 使能； 不支持同步模式时，该位保留。

10 CPOL RW 0 时钟极性。 同步模式，CK pin 输出时钟极性。 0：传输窗外，CK pin 为稳定低值； 1：传输窗外，CK pin 为稳定高值；

9 CPHA RW 0 该位在同步模式下用于选择 CK pin 输出时钟的相 位。它与 CPOL 位一起工作，以产生所需的时钟/ 数据关系。 0：第一个时钟传输是首个数据捕获沿； 1：第二个时钟传输是首个数据捕获沿；

8 LBCL RW 0 最后一位数据的时钟脉冲是否在 CK pin 输出。 0：最后一位数据的时钟脉冲不在 CK pin 输出； 1：最后一位数据的时钟脉冲在 CK pin 输出； 7:4 Reserved RES - Reserved

3:0 ADD\[3:0\] RW 4’b0 USART 地址。 该寄存器用于多处理器 mute 模式，用作 4bit 地 址唤醒时的地址。

### 26.5.6. 控制寄存器 3 (USART\_CR3)

### Address offset:0x14

### Reset value: 0x0000\_0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Re s Res Res Res Res Res Res Res Res Res Re s Re s Res Re s Re s Re s

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0

Re s ABR MOD\[1:0\] AB R EN OVER 8 CTSI E CTS E RTS E DMA T DMA R Re s Re s HDSE L Re s Re s EIE

RW RW RW RW RW RW RW RW RW R W

Bit Name R/W Reset Value Function 31：15 Reserved RES - Reserved

14：13 ABRMOD\[1:0\] RW 2’b0 自动波特率检测模式。 00：从 start 位开始测量波特率 01：下降沿到下降沿测量 10： Reserved 11： Reserved 当 ABREN=0 或者 UE=0 时，该寄存器只写。

12 ABREN RW 0 自动波特率使能。 0：禁止

<!-- p.383 -->

Bit Name R/W Reset Value Function 1：自动波特率使能

11 OVER8 RW 0 Oversampling 模式。 0：Oversampling by 16 1：Oversampling by 8 该位仅在 UE=0 时可被写。

10 CTSIE RW 0 CTS 中断使能。 0：禁止； 1：CTSIF 中断使能；

9 CTSE RW 0 CTS 使能。 0：CTS 硬件流控制禁止； 1：CTS 模式使能。当有当 CTS 输入为 0 时，才 会传输数据。此时，当数据写入数据寄存器后， 要等待 CTS 有效后才会启动传输。

8 RTSE RW 0 RTS 使能。 0：RTS 硬件流控制禁止； 1：RTS 输出使能，只有当接收 buffer 未满时才 会请求下一个数据。当前数据发送完成后，发送 操作暂停。如果可以接收数据了，将 RTS 置为有 效（0）。

7 DMAT RW 0 传送时使能 DMA。 0：禁止； 1：传送时使能 DMA；

6 DMAR RW 0 接收时使能 DMA。 0：禁止； 1：接收时使能 DMA； 5:4 reserved

3 HDSEL RW 0 半双工选择。 0：非半双工模式； 1：半双工模式选择； 2:1

0 EIE RW 0 错误中断使能。 0：禁止； 1：帧错误 FE、over 正常运行错误 ORE、噪声 NF 中断使能。

### 26.5.7. USART 寄存器映像

O ff s et Reg iste r

0 x 0 0 US AR T\_S R Re set valu e 0 0 0 0 1 1 0 0 0 0 0 0

0 x 0 4 US AR T\_D R DR\[8:0\]

Re set valu e 0 0 0 0 0 0 0 0 0

0 x 0 8 US AR T\_B RR DIV\_Mantissa\[11:0\]

Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

<!-- p.384 -->

O ff s et Reg iste r

0 x 0 C US AR T\_C R1 Re set valu e 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 1 0 US AR T\_C R2 Re set valu e 0 0 0 0 0 0 0 0 0

0 x 1 4 US AR T\_C R3

Re set valu e 0 0 0 0 0 0 0 0 0 0 0

0 x 1 8 Re serv ed
