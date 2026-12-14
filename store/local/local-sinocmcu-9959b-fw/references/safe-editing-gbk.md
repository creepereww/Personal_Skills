# GBK 安全改写

> 示例中的 `main.c` 代表工程主源文件名，按实际替换。

## 为什么要小心

这些源文件是 **GBK 编码**。GBK 汉字占 2 字节，其中大量字节序列在 UTF-8 下是非法的。
如果某个工具按 UTF-8 解码 + 编码写回，非法字节会被替换成 `U+FFFD`（`EF BF BD`），
**原注释的字节就永久丢失了**，而且这种损坏只在被改过的文件里出现，很难和"本来就乱码"区分。

快速识别：

```bash
file *.c *.h                                              # 正常应显示 ISO-8859 text（其实是 GBK）
python3 -c "open('<文件>','rb').read().decode('gbk')"      # 不抛异常 = 合法 GBK
```

**判定损坏只认严格 `decode('gbk')` 是否抛 `UnicodeDecodeError`。**
⚠️ **别用 `grep $'\xef\xbf\xbd'` 判断** —— `锟` 的 GBK 编码正好是 `EF BF`，后接 `BD`（`斤` 首字节）
时字节序列与 UTF-8 替换字符完全相同，而"锟斤拷"在这类文件里高频出现，完好文件会被误判为损坏
（2026-11-17 在 PX-JOINONE 上误判过一次）。

如果某几个文件突然变成 `UTF-8 text` 且严格解码抛异常，而其它文件仍是 `ISO-8859` 且解码通过 ——
就是被按 UTF-8 重写过。

## 怎么改

### 首选：`scripts/gbk_edit.py`

```bash
python3 scripts/gbk_edit.py main.c '旧的注释' '新的注释'
python3 scripts/gbk_edit.py main.c --check          # 只体检不修改
python3 scripts/gbk_edit.py main.c '旧' '新' --dry-run
```

它会：自动备份到 `/tmp`、拒绝引入 U+FFFD、拒绝产生非法 GBK、拒绝意外改变行数。

### ★ 一次改多处 → 用 `--batch`（事务式），别自己写 apply_*.py

改一个函数通常牵连好几处：函数体、调用点、注释、声明。**分开调用多次 = 每步各自落盘**，
中间任何一步失败就留下"半截状态"——编译报语法错，但不知道是第几步搞坏的，只能从头回读。

`--batch` 把所有改动先在内存做完，**任何一步失败整批放弃**，成功才一次性落盘：

```bash
# ops.json
[
  {"op": "replace_func", "func": "pwm_duty_track", "from": "new_track.c"},
  {"op": "replace",      "old": "旧文本", "new": "新文本"},
  {"op": "insert_after", "anchor": "锚点", "from": "ins.c", "in_func": "可选限定函数"},
  {"op": "insert_before","anchor": "锚点", "from": "ins.c"},
  {"op": "delete_func",  "func": "函数名"}
]

python3 scripts/gbk_edit.py main.c --batch ops.json --dry-run   # 先看
python3 scripts/gbk_edit.py main.c --batch ops.json             # 再写
```

| op | 定位方式 | 说明 |
|---|---|---|
| `replace_func` | **括号配平**（不是行号） | 替换整个函数体；`"with_comments": true` 连上方注释块一起 |
| `delete_func` | 括号配平 | `"keep_comments": true` 保留上方注释 |
| `insert_after` / `insert_before` | 锚点行 | 锚点多处 → **拒绝**（同单条模式）；`"in_func"` 限定范围，`"occurrence": N` 指定第几处 |
| `replace` | 文本 | 出现次数 ≠ `"count"`（默认 1）→ **拒绝**，要求 old 写精确 |

配套纪律：

1. **新内容先写成独立文件**（`--from` 指向它），别把大段代码塞进命令行参数
2. **改完立刻 `--verify` + 编译**，不要攒着改 —— 攒到第三步才发现第二步坏了，排查成本翻倍
3. `--dry-run` 先跑一遍，确认每步都命中了再落盘

> 本轮教训：我不知道工具已有 `--replace-func`，另写了 5 个自制脚本去调它，
> 结果每步各自落盘、失败即半截状态，实际翻车 5 次。**先用 `--help` 看工具已有什么。**

### ★ 自建编译脚本的三个硬要求

| 要求 | 不做的后果 |
|---|---|
| **编译错误必须暴露** | `sdcc` 失败时**不会重新生成 .asm**，旧 .asm 还在目录里 → `gpasm` 拿旧 .asm 汇编 → **"链接通过但代码是上一版"** |
| **`.asm` 必须比 `.c` 新** | 同上，且更隐蔽 |
| **错误判据要区分噪音** | `xxx.asm:12:Error[182] Unable to open file "7092.inc"` 是 `sdcc` 不转发 `-I` 给 gpasm 的固定噪音，不是编译错误 → 只认 `xxx.c:<行号>:` 形式 |

直接用 `scripts/build_mc32.sh`，这三个要求已经封好。

**Flash 数字只认 `gplink` 打印的 `Program Memory Words Used`** —— 不要用 `.map` 里
program 段**求和**（那些段地址重叠，求和会重复计数，实测偏小 700 字）。

### grep / sed 在这些文件上要加 `-a`

文件含非法 UTF-8 字节，grep 会判定为二进制，只打一行 `binary file matches` 而不给行号：

```bash
grep -an "PIN_KEY_MI" Interrupt.c        # -a 强制按文本处理
sed -n '174,220p' Interrupt.c | cat -A   # 自己看缩进/行尾时最直观
```

`sed -i` 只有在**替换串全是 ASCII** 时才安全；带中文就必须走 Python 字节替换。

### 行号 ≠ 索引

`d.split(b'\r\n')[i]` 的 `i` 是 0-based，等于「编辑器里的行号 − 1」。
照抄行号切会差一行（更糟的是 `IndexError`，文件末尾还有空串）。**用锚点断言代替数行号**：

```python
L = open(p, 'rb').read().split(b'\r\n')
start = next(i for i, l in enumerate(L) if l.rstrip().endswith(b'if(timer_200us < 5000)'))
assert L[start + 1].rstrip().endswith(b'led_power();')     # 确认锚点就是预期的那个
end   = next(i for i, l in enumerate(L) if i > start and l.strip() == b'}')
L[start:end + 1] = [L[start][:len(L[start]) - len(L[start].lstrip())] + b'led_charge_full();']
open(p, 'wb').write(b'\r\n'.join(L))
```

新建行时**沿用原块的缩进前缀**（`lstrip()` 前那截），这样 diff 里只少几行、不会整块重排。

### 手工字节级操作：Python

```python
p = 'main.c'
d = open(p, 'rb').read()                      # 二进制读
old = '旧文本'.encode('gbk')                  # 中文按 GBK 编码
new = '新文本'.encode('gbk')
assert d.count(old) == 1, d.count(old)        # 确认唯一匹配
d = d.replace(old, new, 1)
assert b'\xef\xbf\xbd' not in d               # 确认没引入损坏
open(p, 'wb').write(d)                        # 二进制写
```

### 大段重排/搬移时：按行切片再拼

重构（比如把一大段代码从函数挪进宏）时，按行号切片、字节原样搬运，能保证注释一个字不变：

```python
L = open(p, 'rb').read().split(b'\r\n')       # CRLF 文件
body = L[207:238]                             # 1-based 208..238，原样搬运
new  = L[:201] + body + L[238:]
open(p, 'wb').write(b'\r\n'.join(new))
```

配合断言锚点，防止行号漂移：

```python
assert L[205].strip() == b'static void evt_mitou_handle(void)'
```

### 绝对不要做的

- 用按 UTF-8 解码的编辑工具存盘（包括很多 IDE 的默认保存流程）
- `open(p, 'r')` / `open(p, 'w')` 默认文本模式（Python3 下还会把 `\n` 翻译成 `\r\n`）
- 在新写的注释里用中文（除非脚本明确 `.encode('gbk')`）
- `sed -i` 除非确认替换串全是 ASCII
- 往 GBK 文件里写 GBK 编不了的字符（`✓` `✗` `−` `①`…）→ `UnicodeEncodeError`。
  在 GBK 里用 `×` `√` `-`，写之前先 `s.encode('gbk')` 试一次

### 改 Markdown / 文档也要注意编码

工程里连 `.md`（开发日记）都是 **GBK + CRLF**。重写文档时同样走字节级写入：

```python
s = open('new.md', encoding='utf-8').read()            # 内容用 UTF-8 起草
data = s.replace('\n', '\r\n').encode('gbk')           # 落盘转 GBK + CRLF
assert b'\xef\xbf\xbd' not in data and data.decode('gbk')
open(p, 'wb').write(data)
```

## 已经损坏时的恢复

坏掉的字节是找不回来的，但可以**从旧版本里按行还原**，前提是有可对照的副本。

本工程没有 SVN pristine（`.svn/wc.db` 里查不到这个工程的节点），
所以恢复来源只有：自己的备份、或者 `另一引脚版本目录/` 里的另一个版本（引脚不同，只能对参考）。

### 逐行精确还原（无损）

如果原版本和当前版本的差异只是少量几行，可以对参考文件做同样的"破坏变换"，
再和损坏行逐字节比对——能对上就说明参考行就是原行：

```python
def lossy(b):                      # 模拟“按 UTF-8 有损解码再写回”
    return b.decode('utf-8', errors='replace').encode('utf-8')

ref_lines = open('ref.c','rb').read().splitlines(keepends=True)
index = {lossy(l): l for l in ref_lines}          # 变换后的字节 -> 原始行
damaged = open('cur.c','rb').read().splitlines(keepends=True)
fixed = [index.get(l, l) if b'\xef\xbf\xbd' in l else l for l in damaged]
```

### 按存活字节反推

`EF BF BD` 之外的字节是**完好**的（合法 UTF-8 的 GBK 字节对解码后会原样编码回去），
可以用它配合"重新变换必须逐字节复现"来反推，例如：

- `全` = `C8 AB`（C8 是 UTF-8 双字节头，AB 是延续字节 → 存活）
- `部` = `B2 B2`（B2 不是合法起始字节 → 两个都变 FFFD）
- `初始化` = `B3 F2` + `CABC` + `BBBA` → 表现为 `FFFD FFD` + `CABC` + `FFFD FFFD`

验证写法：

```python
assert lossy('初始化'.encode('gbk')) == b'\xef\xbf\xbd\xef\xbf\xbd' + \
       '始'.encode('gbk') + b'\xef\xbf\xbd\xef\xbf\xbd'
```

只有能在同样变换下逐字节复现的重建结果，才可以放心写回去。