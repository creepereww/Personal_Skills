> 来源：《PY32F030 系列参考手册 V1.3》PDF p.130-132；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.130 -->

# 13. 循环冗余校验(CRC)

### 13.1. 简介

根据生成多项式，CRC 计算单元将输入的 32 位数据，运算产生一个 CRC 结果。

### 13.2. CRC 主要特点

 使用 CRC-32（以太网）多项式：0x4C11DB7

X32 + X26 + X23 +X22 +X16 + X12 + X11 + X10 +X8 + X7 + X5 + X4 + X2 + X +1

 支持 32 位数据输入

 单个输入/输出 32 数据和结果输出共用一个寄存器

 General purpose 的 8 位寄存器（可被用作临时存储）

 计算时间：32bits 数据 4 个 AHB 时钟

### 13.3. CRC 功能描述

13.3.1. CRC 框图

Data register(Output)

CRC computation

Data register(Input) 32-bit(read access)

32-bit(write access) crc\_hclk 32-bit AHB bus

图 13-1 CRC 计算单元框图

CRC 计算单元含有 1 个 32 位数据寄存器：

 对该寄存器进行写操作时，作为输入寄存器，可以输入要进行 CRC 计算的新数据。

 对该寄存器进行读操作时，返回上一次 CRC 计算的结果。

每一次写入数据寄存器，其计算结果是前一次 CRC 计算结果和新计算结果的组合(对整个 32 位字进行

CRC 计算，而不是逐字节地计算)。

当 CRC 正在计算时，写操作会被阻止，直到 CRC 计算结束。

可以通过设置寄存器 CRC\_CR 的 RESET 位来重置寄存器 CRC\_DR 为 0xFFFF FFFF。该操作不影响寄存

器 CRC\_IDR 内的数据。

<!-- p.131 -->

## 13.4. CRC 寄存器

### 13.4.1. 数据寄存器 (CRC\_DR)

### Address offset:0x00

### Reset value:0xFFFF FFFF

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 DR\[31:16\] RW 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 DR\[15:0\] RW

Bit Name R/W Reset Value Function

31:0 DR RW 32’hFFFFFFFF 数据寄存器。 当写新数据时，作为输入寄存器。当被读时，保持之 前 CRC 计算结果。

## 13.4.2. 独立数据寄存器(CRC\_IDR)

### Address offset:0x04

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res IDR\[7:0\] RW

Bit Name R/W Reset Value Function 31:8 Reserved - 7:0 IDR\[7:0\] RW 0 通用 8bit 数据寄存器 这些位用作一个字节的临时存储。该寄存器不会被 CRC\_CR 寄存器的 RESET 位复位。

## 13.4.3. 控制寄存器(CRC\_CR)

### Address offset:0x08

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res RESET W

Bit Name R/W Reset Value Function 31:1 Reserved -

0 RESET 0 该位被软件置位，用来复位 CRC 计算单元。该位只能被置 位，由硬件自动清零。

### 13.4.4. CRC 寄存器映像

O ff s et Re gis ter

0 x CR C\_ DR DR\[31:0\]

<!-- p.132 -->

O ff s et Re gis ter

0 0 Re set val ue 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1

0 x 0 4 CR C\_I DR IDR\[7:0\]

Re set val ue 0 0 0 0 0 0 0 0

0 x 0 8 CR C\_ CR Re set val ue 0
