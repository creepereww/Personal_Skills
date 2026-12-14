> 来源：《PY32F030 系列参考手册 V1.3》PDF p.321-324；正文为版面抽取，表格列位/引脚图位置请以原 PDF 核对。

<!-- p.321 -->

## 22. 独立看门狗（IWDG）

### 22.1. 简介

芯片内集成了一个 Independent watchdog（简称 IWDG），该模块具有高安全级别、时序精确及灵活使用

的特点。IWDG 发现并解决由于软件失效造成的功能混乱，并在计数器达到指定的 timeout 值时触发系统复位。

IWDG 由 LSI 提供时钟，这样即使主时钟 Fail，也能保持工作。

IWDG 最适合需要 watchdog 作为主应用之外的独立过程，并且无很高的时序准确度限制的应用。

### 22.2. IWDG 主要特性

 Free-正常运行 ning 向下计数器

 由 LSI 提供时钟（在 stop 模式也可以工作）

 有条件的复位

 当向下计数器值为 0x000 复位

### 22.3. IWDG 功能描述

22.3.1. IWDG 框图

prescaler register IWDG\_PR status register IWDG\_SR reload register IWDG\_RLR key register IWDG\_KR

8-bit prescaler LSI 32kHz 12-bit reload value

12-bit dowmcounter IWDG RESET

图 22-1 IWDG 框图

当通过向 IWDG 密钥寄存器(IWDG\_KR)写 0x0000 CCCC，计数器开始从 0xFFF 向下计数。当到达计数最

终值时（0x000），产生一个复位信号（IWDG 复位）。

不管何时，0x0000 AAAA 被写入 IWDG 密钥寄存器时，IWDG\_RLR（reload 寄存器）的值被再次装载到

计数器中，IWDG 不会产生复位。

一旦运行，则 IWDG 不能被停止。

22.3.2. 硬件看门狗

如果上电装载的选项字节（选项字节）设置了打开硬件 watchdog，则 IWDG 上电被自动使能，并且如果在

计数器计数到终值之前，IWDG key 寄存器没被软件改写，则产生复位信号。

22.3.3. 硬件访问保护

对寄存器 IWDG 预分频、IWDG 重装载的写访问是被保护的。对这些寄存器的写其他数将破坏时序，如写

0x0000AAAA 加载，寄存器将被再次保护。

<!-- p.322 -->

### 如果预分频寄存器、重装载寄存器的值正在更新，状态寄存器是会体现出来的。

### 22.3.4. 调试模式

本功能为系统支持 DBG\_MCU 时才存在。

如果 CPU 进入调试模式，IWDG 继续计数还是进入 stop 模式，取决于 DBG 模块中 DBG\_IWDG\_STOP 的

### 配置。

## 22.4. IWDG 寄存器

### 22.4.1. 密钥寄存器 (IWDG\_KR)

### Address offset:0x00

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 KEY\[15:0\] W W W W W W W W W W W W W W W W

Bit Name R/W Reset Value Function 31:16 Reserved RES - Reserved

15:0 KEY\[15:0\] W 0x00 Key 值。 软件必须以一定的时间间隔向该寄存器写入 0xAAAA，否则， 当计数器计数到 0 时，看门狗会产生复位。 0x5555：表示允许访问 IWDG\_PR、IWDG\_RLR 寄存器； 0xCCCC：表示启动 IWDG（如果选择了硬件看门狗则不受此 命令字限制）。

### 22.4.2. 预分频寄存器 (IWDG\_PR)

### Address offset:0x04

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res PR\[2:0\] RW

Bit Name R/W Reset Value Function 31:3 Reserved RES - Reserved

2:0 PR\[2:0\] RW 0 预分频值。 通过配置该寄存器选择计数器时钟的预分频值。 要改变该寄存器，IWDG\_SR 寄存器的 PVU 必须为 0。 000：4 分频； 001：8 分频； 010：16 分频； 011：32 分频； 100：64 分频； 101：128 分频； 110：256 分频； 111：256 分频；

<!-- p.323 -->

### 22.4.3. 重装载寄存器 (IWDG\_RLR)

### Address offset:0x08

### Reset value:0x0000 0FFF

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res RL\[11:0\]

Bit Name R/W Reset Value Function 31:12 Reserved RES - Reserved

11:0 RL\[11:0\] RW 0 IWDG 计数器重装载值。 当向 IWDG\_KR 寄存器写入 0xAAAA 时，RL 值会传送到计数器 中。随后计数器从这个值开始递减计数。看门狗超时周期可通 过此 RL 值和时钟预分频值来计算。 只有当 IWDG\_SR.RVU=0 时，才能对寄存器进行修改。

### 22.4.4. 状态寄存器 (IWDG\_SR)

### Address offset:0x0C

### Reset value:0x0000 0000

31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res Res

15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0 Res Res Res Res Res Res Res Res Res Res Res Res Res Res RVU PVU R R

Bit Name R/W Reset Value Function 31:2 Reserved RES - Reserved

1 RVU R 0 看门狗计数器重装值更新。 该位由硬件置 1，表明重装载值正在更新。当重装载值更新结束 后，此位由硬件清零。

0 PVU R 0 看门狗预分频值更新。 该位由硬件置 1，表明预分频值正在更新。当预分频值更新结束 后，此位由硬件清零。 注：在更新 IWDG\_PR、IWDG\_SR.RLR 前，要分别等待 IWDG\_PVU、IWDG\_SR.RVU 为 0。但在更新

IWDG\_PR、IWDG\_RLR 后，不必再等待 IWDG\_SR.PVU、IWDG\_SR.RVU 为 0，可继续执行下面的代码。

### 22.4.5. IWDG 寄存器映像

O ff s et Re gis ter

0 x 0 0 IW DG

\_K R KEY\[15:0\]

Re set val ue 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 4 IW DG

\_P R PR\[2:0\]

0 0 0 0 x IW DG RL\[11:0\]

<!-- p.324 -->

O ff s et Re gis ter

0 8 \_R LR 0 0 0 0 0 0 0 0 0 0 0 0

0 x 0 C IW DG

\_S R 0 0 0
