---
name: local-sinocmcu-9959b-fw
description: 晟矽微（SinoMCU）MC9959B 等 8 位 MCU 固件工程的通用规则 —— 改 C 代码、语法体检、定位报错时使用。**这些芯片不是 8051**：自研 CRISC 内核，IDE 自带 `sdcc -mmc32 -p<工程ID>` 编译到 `.asm`，再 `gpasm`/`gplink`，出可烧 bin 仍走 Sino IDE。覆盖 GBK+CRLF 字节安全改写、宏续行、开关宏、裸机资源复用、asm diff 验证。触发：Sino MCU / 9959B 固件、SDCC、mc32、GBK 乱码、CRLF、宏续行、sdcc error、asm diff、Sino IDE、mc32-common.h、MC9959B.h。
version: v0.1
---

# SinoMCU MC9959B 固件工程通用规则

面向 **SinoMCU 8 位 MCU + SDCC** 的裸机工程。下面每条都在真实工程里踩过或验证过，
**不要凭直觉推断**。

## ⚠ 适用前提：这些芯片不是 8051

SinoMCU 的 8 位线用**自研内核**，指令集是 `movra` / `swapar` / `swapr` / `goto` / `call` 这一套，
**与 8051 汇编不通用**。工具链的真实分工：

| 用途 | 工具 | 可信度 |
|---|---|---|
| **出可烧 bin** | Sino IDE（Build） | ✅ 唯一权威 |
| **语法体检 / 结构检查** | `sdcc -mmc32 -p<工程ID>` | ⚠️ 到 `.asm` 为止，链接/烧录仍走 IDE（见 §2） |

**IDE 自带的 sdcc 是真编译器，不是 lint**：它输出 `MC32 port for the RISC core` 的
`.asm`（指令是 `GOTO / CALL / MOVRA / JBSET / CLRR`，**不是 8051 的 ljmp/lcall**），
再交给 `gpasm` → `gplink`。所以"语法通过"是真的通过；但缺链接脚本与 `-p<ID>.inc`，
**出可烧 bin 仍只能走 Sino IDE**，烧了行为对不对只能上实机。

> 本文件只放**跨项目成立**的部分。PXS-FS12 / PXS-FD07 这类具体产品的代码架构、引脚分配、
> 告警清单见 `references/example-pxs-project.md`（作为参考实例，新项目别照抄业务逻辑）。

## 0. 设计基调：8 位裸机、资源紧张 —— 先想复用，再想新增

8 位裸机（无 RTOS、无动态内存，FLASH/RAM 都紧）。动手前先问"现有变量/计时器/状态机能复用吗"：

- **变量**：优先复用已有计数器（例：长按快增复用 `key_press_timer_1ms`，到阈值回填起点做分频，
  零新增变量）；确实要加才加，并选最窄类型（`u8` 够就别 `u16`）
- **状态/流程**：能挂到现有 `gWorkmode` 类分支上就别加新模式；能复用现有报警/显示路径就别新写
- **实现**：同一效果只写一次、参数化共享（例：`rgb_blink(color, times)` 一个函数服务五个报警）；
  `do{...}while(0)` 宏零调用开销（见 §3.4）
- **代价**：不用浮点、少用除法和大表（浮点库会拖进每个调用点，见 §6）；不做规格没要求的"顺手优化"
- 改完看 `sdcc` 的 CODE/RAM 增量，明显变大就回头找复用点

## 1. 【最高优先级】源文件是 GBK + CRLF，绝不能用按 UTF-8 解码的工具改写

按 UTF-8 读写会把 GBK 中文字节替换成 `U+FFFD` 并**写回文件**，原注释字节永久丢失。

- **校验只认严格** `decode('gbk')` 不抛异常：**别用 `grep $'\xef\xbf\xbd'`**（`锟`= `EF BF`，会误报）
- **改文件只能用字节级脚本** `gbk_edit.py`，**直接用绝对路径、不要 find/glob 搜**：

```bash
B=/mnt/c/Users/cgw06/.skills/store/local/local-sinocmcu-9959b-fw/scripts/gbk_edit.py
timeout 60 python3 "$B" main.c --check                          # 只查编码
timeout 60 python3 "$B" main.c --verify                         # ★ 改完必跑：编码+括号+函数配平+注释+宏重复
timeout 60 python3 "$B" main.c ... --no-struct-check             # 只在你【故意】写半截注释/括号时才加
timeout 60 python3 "$B" main.c '旧文本' '新文本'                  # 替换（行数须不变）
timeout 60 python3 "$B" main.c "<两行>" "<一行>" --allow-line-change   # 多行合并
timeout 60 python3 "$B" main.c --insert-after '锚点' --from /tmp/new.txt   # 插入
timeout 60 python3 "$B" main.c --insert-after '锚点' --from -       # stdin 插入

# ★ 改整个函数 / 删整个函数（括号配平定位，不用给行号、不用猜范围）
timeout 60 python3 "$B" main.c --replace-func pre_at --from /tmp/new_pre_at.c
timeout 60 python3 "$B" main.c --replace-func pre_at --with-comments --from /tmp/f.c
timeout 60 python3 "$B" main.c --delete-func heat_pulse_pair --dry-run
```

- 脚本已处理：`--allow-line-change` 放行改行数、`--from` 自动识别 UTF-8/GBK、多行 old 自动折算 CRLF
- **禁止 `python3 -c` 内联长字节串做替换**（引号/哨兵被吞曾致 `grep` 卡 13 分钟）
- **别把 `sed -n 'Np' 文件` 取出的含中文行直接当 old/new 传给 `gbk_edit.py`**：Python 3.14 严格按 UTF-8 解 argv，
  GBK 字节会被拒（`error: invalid UTF-8 was detected in one or more arguments`）或抛 `UnicodeEncodeError`。
  中文 old/new 一律用 **UTF-8 字面量**传；要整行替换就按原列宽用 `printf` 拼新行（`printf 'T3CR = X;%20s//' ''`）
- `grep` / `sed` 加 `-a`；按行切片索引是「行号 − 1」，用锚点断言别数行号
- **禁止用行号切片替换代码块**（`lines[a:b+1] = new`）：上界算错会把相邻语句或 `}` 一起吃掉，而编译器不一定报错（`bad` 未初始化、`return` 被覆盖都是这么来的）。**改/删整个函数一律用 `--replace-func` / `--delete-func`**（按括号配平定位，替换后还会校验新函数体配平）
- **锚点多处匹配时脚本直接报错**（不再"注意"后仍用第 1 处）：用 `--occurrence N` 指定，或 `--in-func <函数名>` 限定范围 —— `return PRE_STICK;` 在 `pre_at` / `wave_poll` 各一处，就是这个坑
- 必须写 Python 时：按内容定位，**绝不用 `[...]` 取首个匹配**，改完打印**整个函数体**核对
- `--verify` 会抓：括号不配平、孤立 `*` 续行、孤立 `*/`、注释未闭合、**注释内又开 `/*`**、函数体截断、**同条件分支内**的宏重复 —— 这七项对应本轮踩过的全部事故
- **落盘前也会自动挡一道**（新加）：改前改后各扫一次结构，这次修改若【新引入】括号不配平 / 孤立 `*` / 孤立 `*/` / 注释未闭合 / **注释内又开 `/*`**，直接拒绝写盘并提示 `--no-struct-check`。起因是我替换注释块时新文本自带收尾 `*/`、原块的收尾没被替换掉，多出一条孤立 `*/` —— 当时只查编码，一路写进了文件。
  「注释内又开 `/*`」是同一天第二个坑补的：删函数时把注释头 `/*` 那一行留下了，它把下面一段 banner 注释整段吞掉 —— 因为 banner 末尾有 `*/`，语法仍合法，前六项全查不出来。
  **删带注释块的函数时，替换区间的起点必须包含 `/*` 那一行本身。**
- **改 `gbk_edit.py` 本身之前先跑 `python selftest_gbk_edit.py [项目目录]`**（70 项回归，含真实工程 17 个文件的零假阳性检查）；脚本报错信息看不懂时用 `GBK_EDIT_DEBUG=1` 拿完整追溯栈
- `*.utf8_bak` 是锟斤拷残留、**不是备份**；改前自己备份时名字要能被编辑器的 `**/*.bak.*` 隐藏规则匹配：
  `cp file file.bak.$(date +%Y%m%d%H%M%S)`（**别用 `file.bak-$(date +%s)`**，`-` 形式不会被 `*.bak.*` 隐藏，资源管理器里一直挂着）

**细节、`sed -i` 边界、按行搬运、损坏恢复见 `references/safe-editing-gbk.md`。**

## 2. 怎么编译

### 正式编译（Sino IDE，Windows）

IDE 把工具目录加进 PATH 后，在**工程目录下**用 `c <文件名>.c`：

```cmd
set PATH=D:\SinemcuIDE_<版本>\tools
c <主文件名>.c
```

单文件只做语法/代码生成检查，不链接。要出 bin 走 IDE 的 Build。

### 快速验证（SDCC，语法体检 —— 别拿它当"能烧"的证明）

改 C 代码后**必须**真跑一遍 sdcc，但记住它只是 lint（见开头「适用前提」）：

```bash
PROJ=<工程目录>                     # 例如 /mnt/d/SVN/.../02-软件版本库/<产品>
TOOLS=D:/SinemcuIDE_<版本>/tools   # 用 IDE 自带的那份 sdcc，别用系统里的
rm -rf /tmp/b && mkdir /tmp/b && cd /tmp/b
cp "$PROJ"/*.c "$PROJ"/*.h .        # 复制出去编，别在工程里生成 .asm/.rel
cd "$TOOLS/share/include"           # ★ 必须在这里跑，否则 "can't find 32devices.txt"
for f in *.c; do "$TOOLS/sdcc.exe" -mmc32 -p7092 --std-c99 -S -I/tmp/b -I. /tmp/b/$f; done
```

- **`-mmcs51` 是错的**（`error 131: cannot generate code for target 'mcs51'`）。这版工具链只认
  `mc30 / mc32 / mc35`，`-p` 的名字取自工程文件的 `ID` 字段（`PX-JOINONE.Proj` 里 `ID="0x7092"`
  → `-p7092`；`MC9959B` 这个名字不在 `32devices.txt` 里，写 `-pMC9959B` 会列出一堆候选再失败）
- `-S` 到汇编就停，不进 gpasm/gplink，不会因为缺 `7092.inc` 报错；C 层有错会照样打 `error`
- 空文件 `temp.c` 会报 `warning 190`，可忽略

（`.vscode/c_cpp_properties.json` 里那一堆 `defines` 是给 IntelliSense 模拟 SDCC 关键字的，
编译不用加。）

**关键纪律：判断"有没有语法错误"只看真实的 `error` 字样。**
不要用 `sdcc -E` 后去预处理输出里 grep 关键字来判断续行/宏是否生效 —— 宏体泄漏成文件作用域的
普通文本时关键字照样能搜到，会得出完全相反的结论。这个坑踩过两次。

有 `#if` 开关时**两种取值都要验证**。

### 重构类改动：编译通过还不够，要 diff 生成的指令流

搬代码进宏、拆头文件、合并函数这类**只挪位置、不改逻辑**的改动，"编译过了"不能证明行为没变。
要用 `sdcc -S` 出 `.asm`，归一化后**逐行 diff**：

```bash
"$TOOLS/sdcc.exe" -mmc32 -p<工程ID> --std-c99 -S -I. -I"$INC" <主文件>.c    # -S 保留 .asm
norm() { grep -avE "^;|^$" "$1" | sed -E 's/[0-9]{4,5}\$/LBL/; s/_10000_[0-9]+/_10000_UID/g'; }
norm old.asm > old.code; norm new.asm > new.code; diff old.code new.code
```

判读（**指令名按 MC32 口**；旧笔记里的 `ljmp/sjmp/lcall` 是 mcs51 后端时代的说法，
本机 IDE 的 sdcc 出的是 `GOTO / CALL / JBSET`，原则不变）：

- 只剩 `GOTO` 的长短跳/目标标签平移 = **块布局变了，行为不变**，可以接受
- 出现 `CALL _xxx` 的增减或位置挪动（例如内联判断变成一次函数调用）= 代码确实换了地方，
  要逐条确认那就是本次改动预期的那一处
- **两边配置宏必须一致**（例如 `EVT_PRIORITY` 取同一个值），否则整个主循环分支会重排，
  diff 全是噪音

已用它验证过多次重构（宏封装、`MCU_SLEEP` 合并、头文件拆分）。

**但要知道它的证明力边界**：diff 的是**同一个 sdcc 后端**（MC32 口）产出的汇编，
能说明"控制流与结构没变"；但 `.asm` 到芯片机器码还隔着 `gpasm/gplink` 与链接脚本，
所以它只是"改动没跑偏"的强证据，最终验收仍要 Sino IDE 出 bin + 实机跑一遍。

## 3. 续行（`\`）规则 —— 这个工具链最容易翻车的地方

### 3.1 行尾 `\` 后面**不能跟任何东西**

```c
#define led_charging() Dis_Elequa10 = Elequa_persent10;\//电量数码管两位COM数据   ✗
```

注释挡在 `\` 后面 → `\` 被注释吞掉 → 续行失效 → 宏只到第一行结束，
后续语句变成游离在文件作用域的语句，报"表达式必须含有常量值"之类的怪错。

正确：续行符必须在真正的行尾，注释单独一行放在宏外面。

### 3.2 `#define` 行末尾必须有 `\`

```c
#define EVT_MITOU_HANDLE()	do { \        ✓  define 行也要有
	/* burst_flag = 1;*/ \
	...
}while(0)                                 ✓  最后一行不能有
```

漏掉 define 行的 `\` → 宏体在第一个换行处结束 → 后面的代码掉到文件作用域 →
**报错行号指向宏体内那行**，极难定位（`xxx.c:212: syntax error: token -> 'if'` 就是这么来的）。

### 3.3 宏体里不能用 `//` 注释

续行后整个宏体是一条逻辑行，`//` 会把宏体**剩余部分全部吞掉**。必须用 `/* */`。

```c
#define led_charging() do{ \
    Dis_Elequa10 = Elequa_persent10; \
    Dis_Elequa1 = Elequa_persent1; \
}while(0)
```

历史上多处在宏里用 `//` 翻过车，现在看到的 `warning: multi-line comment` 就是残留。

### 3.4 `do{}while(0)` 不增加运行时间

`while(0)` 编译期恒假，优化器整个消掉，**生成的机器码与直接写赋值完全一样，运行时间零增加**
（只有 `-O0` 调试编译会多 1~2 个周期跳转）。这是 8 位 MCU 上用宏而不是函数的理由，
不要为了"可读性"改回函数调用。

## 4. 开关宏必须定义成 0 或 1，不能留空

```c
#define SMOKE_PWM_T3C          /* ✗ 空定义 */
```

一旦空定义，下游全部崩：

| 症状 | 实际原因 |
|---|---|
| `error: operator '\|\|' has no right operand` | `#if 0 \|\| 1 \|\|` 右边空了 |
| `error: #if with no expression` | `#if SMOKE_PWM_T3C` 展开成裸 `#if` |
| `error 141: two or more data types in declaration` | 空宏名被当成了变量声明 |

写 `#define XXX 0` 或 `#define XXX 1`。

## 5. 不能用"空宏"来关闭引脚/PWM 定义

```c
#define PIN_HEAT1_CTL            /* ✗ 通道关闭时留空 */
PIN_HEAT1_CTL = 0;              /* 展开成 " = 0;" 语法错误 */
```

正确做法：通道关闭时让宏**指向一个哑元变量**，应用层写法一个字都不用改：

```c
// xxx.h
extern u8 xxx_dummy_pin;
// xxx.c
u8 xxx_dummy_pin;
// config.h
#define PIN_HEAT1_CTL xxx_dummy_pin   // 通道关闭,语句自动失效
```

## 6. 工具链的「既有的、无害的」输出

出现这些不用查：

| 输出 | 说明 |
|---|---|
| `<主文件>.asm:NNN: Error: <o> .org in REL area` | 命令行没带 `--code-loc`/链接脚本，**只在命令行出现**，IDE 编译没有 |
| `warning: multi-line comment` | 见 §3.3，注释掉的旧宏（`//` 行尾带 `\` 造成的） |
| 其它 .c 文件报 `error 74: function 'main' undefined` | 单文件编译的正常现象（那些文件不含 main） |
| `mc32_genMinus: WARNING: left operand too short for result` | `SinoDIV()` 把 u16 减法扩展到 uint32_t 参数，需要时显式 `(u32)` 转换 |

**浮点陷阱**：`CONSTANT_VOLTAGE_x` 这类常量宏如果写成浮点（`3.3*512*200`），
在 8 位 MCU 上会把浮点库拖进每一个 `SinoDIV` 调用点。用整数形式：`(33uL*512*TXCNT_MAX/10)`。

## 7. 工程结构与版本控制

- Sino IDE 工程通常由 `main.c` + 若干 `.c/.h` + `<工程>.Proj`（文件清单）组成；
  **新增头文件要在 `.Proj` 里登记一行**，否则 IDE 里看不到
- 头文件分工建议：`config.h` 参数/开关 → `define.h` 位标志与宏 → 外设头 →
  对外 API 头；公共头 `#include` 聚合，`.c` 只包一个总头
- **改之前一定自己备份**：这类工程常常不在版本控制下（SVN 里查不到节点），没有 pristine 可回滚
- 编译产物目录（`Debug/`、`Output/`、`System/`）在工程内，**命令行编译请复制到 `/tmp`**，
  别污染工程
- 从符号链接路径启动编辑器/agent，会话目录可能被固化成链接路径；建议 `cd` 到真实路径再启动

## 8. 踩坑后怎么回写（别只留在对话里）

改完固件、排掉一个坑之后，按**适用范围**决定写哪：

| 坑的性质 | 写到哪里 |
|---|---|
| 编码/工具类（GBK、CRLF、grep -a、行号索引） | 本文件 §1 |
| 宏/续行/开关宏/空宏 | 本文件 §3–§5 |
| 编译、验证、asm diff | 本文件 §2 |
| 具体报错信息 → 根因 | `references/common-errors.md`（按 A~H 分类追加） |
| 只对 PXS 系列成立（业务逻辑、引脚、架构） | `references/example-pxs-project.md` |
| 纯硬件电气 / 板级参数 / 现场经验 | 项目级开发日记（见 example 第 5 节） |

两条纪律：

- **同一现象第二次出现**才值得写进 skill；只遇到一次的先记日记，别急着抽象成规则
- 写完**回读一遍 diff 再宣布完成** —— 别只信编辑器返回的成功信息；
  中文内容必须确认是 GBK 写入（严格 `decode('gbk')` 不抛异常），Markdown 文件则保持 UTF-8

## 9. 参考文件

- `references/build-and-verify.md` —— 编译验证流程、报错定位、双配置验证、**asm 指令流 diff**
- `references/safe-editing-gbk.md` —— GBK 安全改写与损坏恢复、grep `-a`、行号索引陷阱
- `references/type-conversion.md` —— 隐式/显式类型转换：四个转换边界、`u8*u8` 只出 8 位、
  窄实参喂 32 位形参的 `left operand too short`、double 常量触发 `__fs2ulong`
- `references/common-errors.md` —— 报错 → 根因 → 改法 对照表（A~H 八类）
- `references/example-pxs-project.md` —— **实例**：PXS-FS12 / PXS-FD07 的代码架构（状态机、
  事件位、休眠、MITOU/USB 优先级）、PWM 通道与引脚对应、项目特有告警、开发日记索引
- `scripts/gbk_edit.py` —— 字节级安全改写脚本（替换 / 插行 / `--replace-func` / `--delete-func` / `--verify` 体检）
- `scripts/selftest_gbk_edit.py` —— 上面那个脚本的回归自检（70 项），改脚本后必跑
