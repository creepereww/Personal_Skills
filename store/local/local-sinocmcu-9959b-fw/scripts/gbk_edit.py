#!/usr/bin/env python3
"""Byte-safe editing for GBK-encoded source files.

Editing these sources as UTF-8 destroys every Chinese comment (the invalid
GBK bytes get replaced by U+FFFD = EF BF BD and the result is written back).
This script only ever touches bytes and refuses to corrupt anything.

用法:
    # 单条替换（默认要求行数不变；合并/拆分行加 --allow-line-change）
    gbk_edit.py <file> <old-text> <new-text> [--count N] [--dry-run]
    gbk_edit.py <file> "<两行>" "<一行>" --allow-line-change

    # 在锚点行之后/之前插入（锚点多处匹配时【默认拒绝】，必须 --occurrence 或 --in-func）
    gbk_edit.py <file> --insert-after  "<锚点>" --from <文件|->
    gbk_edit.py <file> --insert-before "<锚点>" --text "<内容>"
    gbk_edit.py <file> --insert-after "return PRE_STICK;" --in-func wave_poll --from -

    # 按【函数名】整段替换 / 删除 —— 括号配平定位，不靠行号、不靠猜范围
    gbk_edit.py <file> --replace-func pre_at --from new_pre_at.c [--with-comments]
    gbk_edit.py <file> --delete-func  heat_pulse_pair [--keep-comments]

    # 体检
    gbk_edit.py <file> --check     # 只查编码（快）
    gbk_edit.py <file> --verify    # 编码 + 括号 + 函数配平 + 注释 + 宏重复（改完必跑）

    # 改这个脚本本身：先跑自检，70 项全绿再交付
    python selftest_gbk_edit.py [项目目录]

说明:
    * <old-text> / <new-text> / <锚点> / <text> 按 Python str 传入，脚本用文件
      自身的编码（GBK）编码后再匹配，所以可以直接写中文。
    * 插入模式推荐 --from 指向临时文件，或 `--from -` 直接从 stdin 读。
      **内容编码自动识别 UTF-8 / UTF-8-BOM / GBK**，不必先转码。
    * ⚠ Git Bash / MSYS 下，--text 以 "/" 或 "//" 开头的参数会被**路径转换**改写
      （实测 "// 注释" 变成 "/ 注释"，少一个斜杠；"\\n" 也只是字面量不是换行）。
      所以含斜杠、含换行、含引号的内容一律走 --from，不要用 --text。
    * 行尾自动跟随原文件（CRLF / LF），不会把整行变成另一种风格。
    * 修改前自动备份到系统临时目录。

为什么要有 --replace-func / --delete-func:
    以前只能靠外部 python 脚本按 `lines[a:b+1] = new` 切片，出过这些事故：
      · 用 range(a, a+30) 猜范围 → 撞到内层 `}`，函数只换了一半
      · 目标区是「2 行判据 + 1 行 return」，只替换 3 行 → return 被顶掉
      · 删函数时"向上找注释起点"一路吃，把上一段 /*====*/ 区块头也删了
    这两个命令按**括号配平**定位函数体，注释块只吃**紧邻的最后一段**，
    替换后还会校验新函数体括号是否配平 —— 上面三种事故都做不出来。
"""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile

FFFD = b"\xef\xbf\xbd"

# 函数定义行：返回类型 + 函数名(...)，行尾不能是 ';'（那是声明）
# 覆盖本项目用到的返回类型；参数允许为空 / void / void 以外的任何不带 {} 的内容
FUNC_HEAD_RE = re.compile(
    r"^\s*(?:(?:static|inline|volatile|const)\s+)*"
    r"(?:void|uint8_t|uint16_t|uint32_t|uint64_t|"
    r"u8|u16|u32|s8|s16|s32|int|char|short|long|"
    r"OutMode|bitflag|float|double)"
    r"\s+\**\s*(\w+)\s*\([^;{}]*\)\s*(?:__\w+\s*)*$"
)

MONO_TYPE_RE = re.compile(
    r"^(?:uint8_t|uint16_t|uint32_t|uint64_t|u8|u16|u32|s8|s16|s32|"
    r"int|char|long|short|void)$"
)


def detect_codec(data):
    for enc in ("gbk", "utf-8"):
        try:
            data.decode(enc)
            return enc
        except UnicodeDecodeError:
            continue
    return "gbk"


def check(path, data):
    ok = True
    n = data.count(FFFD)
    if n:
        print("!! %s: %d 个 U+FFFD(EF BF BD)，中文注释已损坏" % (path, n))
        bad = [i + 1 for i, l in enumerate(data.split(b"\n")) if FFFD in l]
        print("   受损行:", bad[:20], "..." if len(bad) > 20 else "")
        ok = False
    try:
        data.decode("gbk")
    except UnicodeDecodeError as e:
        print("!! %s: 不是合法 GBK: %s" % (path, e))
        ok = False
    if ok:
        print("OK  %s: %d bytes, 无损坏字符, GBK 合法" % (path, len(data)))
    return ok


def detect_eol(data):
    """原文件用 CRLF 还是 LF。"""
    crlf = data.count(b"\r\n")
    lf = data.count(b"\n") - crlf
    return b"\r\n" if crlf > lf else b"\n"


def backup(path):
    bak = os.path.join(tempfile.gettempdir(), os.path.basename(path) + ".bak")
    shutil.copy2(path, bak)
    print("已备份:", bak)


def read_payload_bytes(src):
    """读插入内容的原始字节：--from 文件，或 - 表示 stdin。"""
    if src == "-":
        return sys.stdin.buffer.read()
    with open(src, "rb") as f:
        return f.read()


def decode_payload(raw):
    """插入内容编码自动识别：utf-8-sig / utf-8 / gbk。

    以前只认 UTF-8：临时文件一旦被存成 GBK（本项目遍地 GBK，很常见），
    脚本直接抛 UnicodeDecodeError 追溯栈，调用方只能猜。
    """
    for enc_try in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return raw.decode(enc_try), enc_try
        except UnicodeDecodeError:
            continue
    return None, None


def load_payload(args, enc):
    """插入内容：优先 --from（文件或 - 表示 stdin，自动识别 UTF-8/GBK），其次 --text。"""
    if args.from_file:
        if args.from_file != "-" and not os.path.exists(args.from_file):
            print("!! 插入内容文件不存在: %s" % args.from_file, file=sys.stderr)
            return None
        raw = read_payload_bytes(args.from_file).replace(b"\r\n", b"\n")
        text, used = decode_payload(raw)
        if text is None:
            print("!! 插入内容既不是合法 UTF-8 也不是合法 GBK，未做修改: %s"
                  % args.from_file, file=sys.stderr)
            return None
    elif args.text is not None:
        text = args.text
    else:
        print("插入模式需要 --from <文件|-> 或 --text <内容>", file=sys.stderr)
        return None
    # 去掉末尾多余换行（插入时按行处理，末尾空行会多出空行）
    text = text.replace("\r\n", "\n").rstrip("\n")
    # 目标文件编码编不出的字符（emoji、生僻字）进不去 —— 提前拦，别让
    # UnicodeEncodeError 冒到最外层变成一坨"执行失败: ..."
    try:
        text.encode(enc)
    except UnicodeEncodeError as e:
        ch = text[e.start:e.end]
        print("!! 内容含 %s 编不出的字符 %r（U+%04X，内容第 %d 个字符），未做修改"
              % (enc.upper(), ch, ord(ch[0]), e.start + 1), file=sys.stderr)
        return None
    return text


# ---------------------------------------------------------------------------
# 结构解析：括号配平 / 函数范围 / 注释边界
# ---------------------------------------------------------------------------

def strip_code_len_preserving(s, in_block=False):
    """把注释和字符串字面量替换成等长空格，便于数括号而不受干扰。

    等长是关键：位置不变，之后还能用下标回到原文。
    返回 (处理后字符串, 行末是否仍在块注释内) —— 跨行块注释的状态必须
    在调用方之间传递，否则注释中间的行会被当成代码，里面的 {} 全被计入
    （2026-11-20 首版就踩了这个，PX-JOINONE.c / communication.c 各报一次假错）。
    """
    out = []
    i, n = 0, len(s)
    while i < n:
        if in_block:
            if s.startswith("*/", i):
                out.append("  ")
                i += 2
                in_block = False
            else:
                out.append(" ")
                i += 1
            continue
        ch = s[i]
        if s.startswith("/*", i):
            out.append("  ")
            i += 2
            in_block = True
            continue
        if s.startswith("//", i):
            out.append(" " * (n - i))
            break
        if ch == '"' or ch == "'":
            quote = ch
            out.append(" ")
            i += 1
            while i < n:
                if s[i] == "\\":
                    out.append("  ")
                    i += 2
                    continue
                if s[i] == quote:
                    out.append(" ")
                    i += 1
                    break
                out.append(" ")
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out), in_block


def code_lines(lines):
    """逐行去注释/字符串（等长空格），跨行块注释状态在行间传递。

    函数定义必须拿这个结果去匹配，不能拿原文匹配 —— 实测踩过两次：
      · 定义行尾带注释时识别不到：`OutMode key_to_mode(void)  /* ... */`、
        `void SetPwm(void)//0~100%`、`inline void adcGet(void)//27adcclk`，
        整个工程 3 个函数被静默跳过（--replace-func 报"找不到函数定义"）
      · 注释掉的旧函数体被当成真定义 → 报"2 处定义，拒绝继续"
    """
    out = []
    in_block = False
    for ln in lines:
        code, in_block = strip_code_len_preserving(ln, in_block)
        out.append(code.rstrip())
    return out


def find_func_range(lines, name):
    """按函数名定位函数体，返回 (def_idx, close_idx, err)。

    def_idx = 函数定义行（0-based），close_idx = 与定义匹配的 '}' 所在行。
    定位方式是括号配平，不是猜行数范围 —— 这是 replace-func 不会切半截的原因。
    """
    codes = code_lines(lines)
    cands = []
    for i, c in enumerate(codes):
        m = FUNC_HEAD_RE.match(c)
        if m and m.group(1) == name:
            cands.append(i)
    if not cands:
        return None, None, "找不到函数定义: %s" % name
    if len(cands) > 1:
        return None, None, "函数名 %s 有 %d 处定义（行 %s），拒绝继续" % (
            name, len(cands), [c + 1 for c in cands])

    start = cands[0]
    # 找函数体的第一个 '{'（允许 `void f()` 与 `{` 分行）
    brace = None
    for j in range(start, min(start + 4, len(lines))):
        if "{" in codes[j]:
            brace = j
            break
    if brace is None:
        return None, None, "函数 %s 定义行后 3 行内没找到 '{'" % name

    depth = 0
    for j in range(brace, len(lines)):
        for ch in codes[j]:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return start, j, None
    return None, None, "函数 %s 的花括号不配平（可能文件已损坏）" % name


def comment_block_above(lines, idx):
    """紧邻 idx 上方的【最后一段】注释块的起始行；没有就返回 idx。

    只吃一段 —— 这是关键。以前的写法是「往上一直吃所有以 * 开头的行」，
    结果把相隔一段的 /*==== 区块头 */ 也吞了（2026-11-20 删 heat_pulse_pair 时踩过）。
    规则：idx-1 必须以 */ 结尾；从那里往上找最近的含 /* 的行，且中间不能再出现 */。
    """
    if idx <= 0:
        return idx
    last = lines[idx - 1].rstrip()
    if not last.endswith("*/"):
        return idx
    j = idx - 2
    while j >= 0:
        s = lines[j]
        if "/*" in s:
            return j
        if s.strip().endswith("*/"):
            # 又遇到一段独立注释的结尾 → 说明上面那段与本函数无关，停
            return idx
        j -= 1
    return idx


# ---------------------------------------------------------------------------
# 插入 / 替换
# ---------------------------------------------------------------------------

def do_insert(path, data, args, enc):
    anchor_txt = args.insert_after or args.insert_before
    anchor = anchor_txt.encode(enc)
    payload = load_payload(args, enc)
    if payload is None:
        return 2
    if payload == "":
        print("插入内容为空，未做修改", file=sys.stderr)
        return 1

    eol = detect_eol(data)
    # splitlines 保留行尾，便于原样回写
    lines = data.splitlines(keepends=True)

    # ---- 锚点搜索范围：默认全文，--in-func 时限定在该函数内 ----
    lo, hi = 0, len(lines)
    if args.in_func:
        text_lines = [l.decode(enc, "replace").rstrip("\r\n") for l in lines]
        fs, fe, err = find_func_range(text_lines, args.in_func)
        if err:
            print("!! %s" % err, file=sys.stderr)
            return 1
        lo, hi = fs, fe + 1
        print("范围限定在 %s() 第 %d-%d 行" % (args.in_func, fs + 1, fe + 1))

    hits = [i for i in range(lo, hi) if anchor in lines[i]]
    if not hits:
        print("!! 找不到锚点（按 %s 编码后匹配）: %r" % (enc, anchor_txt),
              file=sys.stderr)
        return 1

    # ★ 多处匹配默认拒绝：以前只打印"注意"就继续用第 1 处，
    #   结果 `return PRE_STICK;` 在 pre_at / wave_poll 各有一处，插错了函数。
    if len(hits) > 1 and args.occurrence is None:
        print("!! 锚点匹配到 %d 行（%s），拒绝继续。"
              % (len(hits), [h + 1 for h in hits]), file=sys.stderr)
        print("   请用 --occurrence N 指定第几处，或用 --in-func <函数名> 限定范围",
              file=sys.stderr)
        return 1
    pos = hits[min(args.occurrence or 1, len(hits)) - 1]

    new_lines = [pl.encode(enc) + eol for pl in payload.split("\n")]

    if args.insert_after:
        # 若锚点行是文件最后一行且没有行尾，先补一个，再接新行
        if pos == len(lines) - 1 and not lines[pos].endswith((b"\n", b"\r")):
            lines[pos] = lines[pos] + eol
        out_lines = lines[:pos + 1] + new_lines + lines[pos + 1:]
    else:
        out_lines = lines[:pos] + new_lines + lines[pos:]

    out = b"".join(out_lines)

    # ---- 安全检查（编码 + 结构回归）------------------------------------------
    if not _write_checked(path, out, data, enc, args):
        return 1

    if args.dry_run:
        print("(dry-run) 将在第 %d 行%s插入 %d 行，未写入"
              % (pos + 1, "后" if args.insert_after else "前", len(new_lines)))
        print("预览:")
        for l in new_lines:
            print("   +", l.decode(enc, "replace").rstrip("\r\n"))
        return 0

    if not args.no_backup:
        backup(path)
    with open(path, "wb") as f:
        f.write(out)
    check(path, out)
    print("已在第 %d 行%s插入 %d 行" % (pos + 1, "后" if args.insert_after else "前",
                                  len(new_lines)))
    return 0


def do_replace(path, data, args, enc):
    # 命令行传进来的多行文本只有 \n，而源文件是 CRLF —— 不归一化就永远匹配不上。
    eol = detect_eol(data).decode()
    old = args.old.replace("\r\n", "\n").replace("\n", eol).encode(enc)
    new = args.new.replace("\r\n", "\n").replace("\n", eol).encode(enc)

    found = data.count(old)
    if found < args.count:
        print("!! 只找到 %d 处 <%d 处要求的匹配，未做修改" % (found, args.count),
              file=sys.stderr)
        return 1
    if found > args.count:
        print("注意: 找到 %d 处匹配 > 要求的 %d 处" % (found, args.count))

    out = data.replace(old, new, args.count)

    # ---- 安全检查（编码 + 结构回归）------------------------------------------
    if not _write_checked(path, out, data, enc, args):
        return 1
    n_old = len(data.split(b"\n"))
    n_new = len(out.split(b"\n"))
    if n_old != n_new and not args.allow_line_change:
        print("!! 行数会变化（%d -> %d）。要把多行合并成一行 / 拆分，加 --allow-line-change；"
              "单纯插行用 --insert-after / --insert-before" % (n_old, n_new), file=sys.stderr)
        return 1
    if n_old != n_new:
        print("注意: 行数 %d -> %d（--allow-line-change 已启用）" % (n_old, n_new))

    if args.dry_run:
        print("(dry-run) 将替换 %d 处，未写入" % args.count)
        return 0

    if not args.no_backup:
        backup(path)
    with open(path, "wb") as f:
        f.write(out)
    check(path, out)
    print("已替换 %d 处" % args.count)
    return 0


def structure_scan(text):
    """扫注释 / 花括号 / 圆括号的结构问题，返回原始计数。

    这是 verify() 与落盘前校验【共用】的同一份实现 —— 两处各写一遍必然漂。
    2026-11-24 就吃过：替换注释块时新文本自带收尾 */，而原块的收尾没被替换掉，
    多出一条孤立 */。落盘前的检查当时只看编码，放过去了，全靠事后 --verify 抓。
    """
    lines = text.split("\n")
    depth = paren = 0
    in_block = False
    block_start = 0
    orphan_star = []      # 进入行时不在注释内，但以 * 开头
    orphan_close = []     # 不在注释内却出现 */
    nested_open = []      # 已经在注释里，又遇到一个 /*  ← 说明有一句 /* 没被配对
    for i, ln in enumerate(lines):
        start_in_comment = in_block
        stripped = ln.lstrip()
        if not start_in_comment and stripped.startswith("*") and not stripped.startswith("*/"):
            orphan_star.append(i + 1)

        j = 0
        while j < len(ln):
            if in_block:
                if ln.startswith("*/", j):
                    in_block = False
                    j += 2
                    continue
                if ln.startswith("/*", j):
                    # 注释里又开一个块注释：C 不嵌套，说明前面某句 /* 没配上对
                    # （常见于"删函数时把注释头留下"——它会把后面一段注释整段吞掉）
                    nested_open.append(i + 1)
                j += 1
                continue
            if ln.startswith("/*", j):
                in_block = True
                block_start = i + 1
                j += 2
                continue
            if ln.startswith("//", j):
                break
            if ln.startswith("*/", j):
                orphan_close.append(i + 1)
                j += 2
                continue
            ch = ln[j]
            if ch == '"' or ch == "'":
                q = ch
                j += 1
                while j < len(ln):
                    if ln[j] == "\\":
                        j += 2
                        continue
                    if ln[j] == q:
                        j += 1
                        break
                    j += 1
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            elif ch == "(":
                paren += 1
            elif ch == ")":
                paren -= 1
            j += 1
    return {"depth": depth, "paren": paren, "unclosed": in_block,
            "block_start": block_start, "orphan_star": orphan_star,
            "orphan_close": orphan_close, "nested_open": nested_open}


def _struct_bad(text):
    """只取"哪几类结构坏了"，用于改前改后对比（行号会漂，不能按字符串比）。"""
    s = structure_scan(text)
    bad = set()
    if s["depth"]:
        bad.add("{}")
    if s["paren"]:
        bad.add("()")
    if s["unclosed"]:
        bad.add("/*未闭合")
    if s["orphan_close"]:
        bad.add("孤立*/")
    if s["orphan_star"]:
        bad.add("孤立*")
    if s["nested_open"]:
        bad.add("注释内再开/*")
    return bad


def _write_checked(path, out, data, enc, args=None):
    """落盘前校验：U+FFFD / GBK 合法性 / 结构回归。

    ★ 结构回归是 2026-11-24 加的：改前改后各扫一次，如果这次修改【新引入】了
      括号不配平 / 孤立 * / 孤立 */ / 注释未闭合，就拒绝写盘。原来只查编码，
      一条多余的 */ 能一路写进文件，等到 --verify 或编译器才发现。
    """
    if FFFD in out and FFFD not in data:
        print("!! 新内容会引入 U+FFFD，放弃修改", file=sys.stderr)
        return False
    try:
        out.decode("gbk")
    except UnicodeDecodeError as e:
        print("!! 新内容不是合法 GBK，放弃修改: %s" % e, file=sys.stderr)
        return False
    if args is not None and not getattr(args, "no_struct_check", False):
        new_bad = _struct_bad(out.decode(enc, "replace")) - _struct_bad(data.decode(enc, "replace"))
        if new_bad:
            print("!! 这次修改会新引入结构问题（%s），放弃写盘"
                  % "、".join(sorted(new_bad)), file=sys.stderr)
            print("   先跑 --verify 看具体行；确认就是要写入半截结构，加 --no-struct-check",
                  file=sys.stderr)
            return False
    return True


def _load_payload_text(src, enc):
    """按路径读 payload 并解码（供 --batch 用；找不到文件返回 None）。"""
    if not src or not os.path.exists(src):
        return None
    with open(src, "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    text, _used = decode_payload(raw)
    if text is None:
        return None
    text = text.replace("\r\n", "\n").rstrip("\n")
    try:
        text.encode(enc)
    except UnicodeEncodeError:
        return None
    return text


def do_batch(path, data, args, enc):
    """事务式批量编辑：一条不匹配 / 一处失败 → 整批不落盘。

    ★ 为什么要有这个模式（实测踩出来的）：
      以前改一个函数要分几次调用 gbk_edit.py（改函数体 → 插注释 → 改调用点）。
      中间任何一次失败（锚点写错、注释忘了闭合），前面几步【已经写进文件】，
      就留下"半截状态"—— 编译报错，但不知道是第几步搞坏的，只能从头回读。
      本模式把所有改动先在内存里做完，任何一步失败就整体放弃，
      成功才一次性落盘（并且落盘前跑结构回归）。

    批处理文件是 JSON，格式:
    [
      {"op": "replace", "old": "旧文本", "new": "新文本"},
      {"op": "replace_func", "func": "函数名", "from": "新函数.c"},
      {"op": "insert_after", "anchor": "锚点", "from": "插入内容.c", "in_func": "可选"},
      {"op": "insert_before", "anchor": "锚点", "from": "插入内容.c"},
      {"op": "delete_func", "func": "函数名"}
    ]
    ★ 所有字符串按文件自身编码（GBK）匹配；"from" 是内容文件的路径。
    """
    try:
        with open(args.batch, "r", encoding="utf-8") as f:
            ops = json.load(f)
    except (OSError, ValueError) as e:
        print("!! 批处理文件读取失败: %s" % e, file=sys.stderr)
        return 2
    if not isinstance(ops, list) or not ops:
        print("!! 批处理文件必须是非空 JSON 数组", file=sys.stderr)
        return 2

    cur = data            # 当前内存中的文件内容
    eol_b = detect_eol(data)
    applied = 0

    for idx, op in enumerate(ops, 1):
        kind = op.get("op", "")
        label = "第 %d 步" % idx

        # ---------- 1. 整函数替换 ----------
        if kind == "replace_func":
            fname = op.get("func", "")
            payload = _load_payload_text(op.get("from", ""), enc)
            if payload is None:
                print("!! %s: replace_func 的 from 文件不存在/不可编码: %s"
                      % (label, op.get("from", "")), file=sys.stderr)
                return 1
            lines = cur.splitlines(keepends=True)
            tl = [l.decode(enc, "replace").rstrip("\r\n") for l in lines]
            fs, fe, err = find_func_range(tl, fname)
            if err:
                print("!! %s: %s" % (label, err), file=sys.stderr)
                return 1
            start = fs
            if op.get("with_comments"):
                c = comment_block_above(tl, fs)
                if c != fs:
                    start = c
            new_lines = [pl.encode(enc) + eol_b for pl in payload.split("\n")]
            nt = [pl.decode(enc, "replace").rstrip("\r\n") for pl in new_lines]
            ns, _ne, nerr = find_func_range(nt, fname)
            if nerr:
                print("!! %s: 替换内容里找不到完整的 %s() 定义: %s"
                      % (label, fname, nerr), file=sys.stderr)
                return 1
            cur = b"".join(lines[:start] + new_lines + lines[fe + 1:])
            applied += 1
            print("  %s: 替换 %s() 第 %d-%d 行 -> %d 行"
                  % (label, fname, start + 1, fe + 1, len(new_lines)))
            continue

        # ---------- 2. 删除函数 ----------
        if kind == "delete_func":
            fname = op.get("func", "")
            lines = cur.splitlines(keepends=True)
            tl = [l.decode(enc, "replace").rstrip("\r\n") for l in lines]
            fs, fe, err = find_func_range(tl, fname)
            if err:
                print("!! %s: %s" % (label, err), file=sys.stderr)
                return 1
            start = fs
            if not op.get("keep_comments"):
                c = comment_block_above(tl, fs)
                if c != fs:
                    start = c
            end = fe
            if end + 1 < len(lines) and not tl[end + 1].strip():
                end += 1
            cur = b"".join(lines[:start] + lines[end + 1:])
            applied += 1
            print("  %s: 删除 %s() 第 %d-%d 行" % (label, fname, start + 1, end + 1))
            continue

        # ---------- 3. 插入 ----------
        if kind in ("insert_after", "insert_before"):
            anchor = op.get("anchor", "")
            payload = _load_payload_text(op.get("from", ""), enc)
            if payload is None:
                print("!! %s: 插入内容文件不存在/不可编码: %s"
                      % (label, op.get("from", "")), file=sys.stderr)
                return 1
            if not anchor:
                print("!! %s: insert_* 缺少 anchor", file=sys.stderr)
                return 1
            lines = cur.splitlines(keepends=True)
            lo, hi = 0, len(lines)
            if op.get("in_func"):
                tl0 = [l.decode(enc, "replace").rstrip("\r\n") for l in lines]
                fs, fe, err = find_func_range(tl0, op["in_func"])
                if err:
                    print("!! %s: %s" % (label, err), file=sys.stderr)
                    return 1
                lo, hi = fs, fe + 1
            ab = anchor.encode(enc)
            hits = [i for i in range(lo, hi) if ab in lines[i]]
            if not hits:
                print("!! %s: 找不到锚点: %r" % (label, anchor), file=sys.stderr)
                return 1
            occ = op.get("occurrence")
            if len(hits) > 1 and occ is None:
                print("!! %s: 锚点匹配到 %d 行（%s），拒绝继续"
                      % (label, len(hits), [h + 1 for h in hits]), file=sys.stderr)
                print("   请在批处理里加 \"occurrence\": N，或用 \"in_func\" 限定范围",
                      file=sys.stderr)
                return 1
            pos = hits[min(occ or 1, len(hits)) - 1]
            new_lines = [pl.encode(enc) + eol_b for pl in payload.split("\n")]
            if kind == "insert_after":
                if pos == len(lines) - 1 and not lines[pos].endswith((b"\n", b"\r")):
                    lines[pos] = lines[pos] + eol_b
                cur = b"".join(lines[:pos + 1] + new_lines + lines[pos + 1:])
            else:
                cur = b"".join(lines[:pos] + new_lines + lines[pos:])
            applied += 1
            print("  %s: 在第 %d 行%s插入 %d 行"
                  % (label, pos + 1, "后" if kind == "insert_after" else "前",
                     len(new_lines)))
            continue

        # ---------- 4. 文本替换 ----------
        if kind == "replace":
            old_s = op.get("old", "")
            new_s = op.get("new", "")
            if not old_s:
                print("!! %s: replace 缺少 old", file=sys.stderr)
                return 1
            if "new_file" in op:
                payload = _load_payload_text(op["new_file"], enc)
                if payload is None:
                    print("!! %s: new_file 不可读/不可编码: %s"
                          % (label, op["new_file"]), file=sys.stderr)
                    return 1
                new_s = payload
            eol_s = eol_b.decode()
            old_b = old_s.replace("\r\n", "\n").replace("\n", eol_s).encode(enc)
            new_b = new_s.replace("\r\n", "\n").replace("\n", eol_s).encode(enc)
            n = cur.count(old_b)
            want = int(op.get("count", 1))
            if n < want:
                print("!! %s: 只找到 %d 处 < 要求 %d 处，整批放弃"
                      % (label, n, want), file=sys.stderr)
                return 1
            if n > want:
                print("!! %s: 找到 %d 处 > 要求 %d 处，整批放弃"
                      % (label, n, want), file=sys.stderr)
                print("   请把 old 写得更精确，或显式给 \"count\": %d" % want,
                      file=sys.stderr)
                return 1
            cur = cur.replace(old_b, new_b, want)
            applied += 1
            print("  %s: 替换 %d 处" % (label, want))
            continue

        print("!! %s: 未知 op 类型 %r（可用: replace / replace_func / "
              "insert_after / insert_before / delete_func）" % (label, kind),
              file=sys.stderr)
        return 1

    # ---------- 全部成功才落盘 ----------
    if not _write_checked(path, cur, data, enc, args):
        print("!! 整批放弃（结构/编码校验未通过）", file=sys.stderr)
        return 1

    if args.dry_run:
        print("(dry-run) %d 步全部匹配成功，未写入" % applied)
        return 0

    if not args.no_backup:
        backup(path)
    with open(path, "wb") as f:
        f.write(cur)
    check(path, cur)
    print("已一次性写入 %d 步改动" % applied)
    return 0


def do_replace_func(path, data, args, enc):
    """按函数名整段替换。括号配平定位 + 替换后配平校验。"""
    eol_b = detect_eol(data)
    lines = data.splitlines(keepends=True)
    text_lines = [l.decode(enc, "replace").rstrip("\r\n") for l in lines]

    fs, fe, err = find_func_range(text_lines, args.replace_func)
    if err:
        print("!! %s" % err, file=sys.stderr)
        return 1

    start = fs
    if args.with_comments:
        c = comment_block_above(text_lines, fs)
        if c != fs:
            print("包含上方注释块: 第 %d-%d 行" % (c + 1, fs))
            start = c

    payload = load_payload(args, enc)
    if payload is None:
        return 2
    if not payload.strip():
        print("!! 替换内容为空，拒绝（要删除函数请用 --delete-func）", file=sys.stderr)
        return 1

    new_lines = [pl.encode(enc) + eol_b for pl in payload.split("\n")]

    # ---- 替换后校验：新函数体括号必须配平 ----
    new_text = [pl.decode(enc, "replace").rstrip("\r\n") for pl in new_lines]
    nstart, nend, nerr = find_func_range(new_text, args.replace_func)
    if nerr:
        print("!! 替换内容里找不到完整的 %s() 定义: %s" % (args.replace_func, nerr),
              file=sys.stderr)
        print("   新内容必须以 `返回类型 %s(...)` 开头、以配平的 '}' 结尾"
              % args.replace_func, file=sys.stderr)
        return 1
    if nstart != 0:
        print("注意: 新内容第 1 行之前还有 %d 行，一并写入" % nstart)

    out = b"".join(lines[:start] + new_lines + lines[fe + 1:])
    if not _write_checked(path, out, data, enc, args):
        return 1

    if args.dry_run:
        print("(dry-run) 将替换 %s(): 第 %d-%d 行 -> %d 行，未写入"
              % (args.replace_func, start + 1, fe + 1, len(new_lines)))
        return 0

    if not args.no_backup:
        backup(path)
    with open(path, "wb") as f:
        f.write(out)
    check(path, out)
    print("已替换 %s(): 第 %d-%d 行（%d 行）-> %d 行"
          % (args.replace_func, start + 1, fe + 1, fe - start + 1, len(new_lines)))
    return 0


def do_delete_func(path, data, args, enc):
    """按函数名整段删除（默认连同紧邻的最后一段注释）。"""
    eol_b = detect_eol(data)
    lines = data.splitlines(keepends=True)
    text_lines = [l.decode(enc, "replace").rstrip("\r\n") for l in lines]

    fs, fe, err = find_func_range(text_lines, args.delete_func)
    if err:
        print("!! %s" % err, file=sys.stderr)
        return 1

    start = fs
    if not args.keep_comments:
        c = comment_block_above(text_lines, fs)
        if c != fs:
            start = c
            print("连同上方注释块: 第 %d-%d 行" % (c + 1, fs))

    # 末尾多余的一个空行一起吃掉（避免留下双空行）
    end = fe
    if end + 1 < len(lines) and not text_lines[end + 1].strip():
        end += 1

    removed = end - start + 1
    out = b"".join(lines[:start] + lines[end + 1:])
    if not _write_checked(path, out, data, enc, args):
        return 1

    if args.dry_run:
        print("(dry-run) 将删除 %s(): 第 %d-%d 行，未写入"
              % (args.delete_func, start + 1, end + 1))
        for i in range(start, end + 1):
            print("   -", text_lines[i][:88])
        return 0

    if not args.no_backup:
        backup(path)
    with open(path, "wb") as f:
        f.write(out)
    check(path, out)
    print("已删除 %s(): 第 %d-%d 行（%d 行）"
          % (args.delete_func, start + 1, end + 1, removed))
    return 0


# ---------------------------------------------------------------------------
# 结构体检
# ---------------------------------------------------------------------------

def verify(path, data, enc):
    """编码 + 括号 + 函数配平 + 注释 + 宏重复。改完代码必跑。

    这些检查对应实际踩过的坑：
      · 括号不配平      → 换了 3 行判据，把 return PRE_STICK; 顶掉了
      · 孤立 * 续行     → 多行注释只换了首行，续行留在代码区报 syntax error
      · 孤立 */         → 同上，或删除块时吃剩半截
      · 未闭合注释      → /* 插到多行注释中间，把后面的 #define 吞了
      · 宏重复定义      → SKIP_STICK 两处、config.h 抄了 Define.h 45 个
    """
    text = data.decode(enc, "replace")
    lines = text.split("\n")
    problems = []

    if FFFD in data:
        problems.append("编码: 含 %d 个 U+FFFD" % data.count(FFFD))
    try:
        data.decode("gbk")
    except UnicodeDecodeError as e:
        problems.append("编码: 不是合法 GBK (%s)" % e)

    # ---- 一次扫描同时算：括号 / 注释状态 / 孤立注释行 ----
    sc = structure_scan(text)
    depth, paren = sc["depth"], sc["paren"]
    if depth != 0:
        problems.append("括号: {} 不配平（差 %+d）" % depth)
    if paren != 0:
        problems.append("括号: () 不配平（差 %+d）" % paren)
    if sc["unclosed"]:
        problems.append("注释: 第 %d 行开始 /* 未闭合" % sc["block_start"])
    if sc["orphan_close"]:
        problems.append("注释: 孤立 */ 在第 %s 行" % sc["orphan_close"][:10])
    if sc["orphan_star"]:
        problems.append("注释: 孤立 * 续行在第 %s 行（多行注释被替换掉了一半）"
                        % sc["orphan_star"][:10])
    if sc["nested_open"]:
        problems.append("注释: 第 %s 行在注释内又开了 /*（前面有一句 /* 没配上对，"
                        "会把后面的注释整段吞掉）" % sc["nested_open"][:10])

    # ---- 每个函数体配平 ----
    codes = code_lines(lines)
    funcs = 0
    for i, c in enumerate(codes):
        m = FUNC_HEAD_RE.match(c)
        if not m:
            continue
        funcs += 1
        _, end, err = find_func_range(lines, m.group(1))
        if err:
            problems.append("函数 %s(): %s" % (m.group(1), err))

    # ---- 宏重复定义（同一条件编译分支内才算）----
    # #ifdef/#else 两支各定义一次是合法写法：CODE / PACKED / LVD_SET / POSITION_VAL
    # 在本工程里全是这种。首版不看分支一律报重，4 个文件全假阳性（2026-11-20 修）。
    seen = {}
    stack = []          # 每层条件编译的当前分支号
    for i, c in enumerate(codes):
        s = c.strip()
        if s.startswith("#"):
            if re.match(r"#\s*(if|ifdef|ifndef)\b", s):
                stack.append(0)
                continue
            if re.match(r"#\s*(elif|else)\b", s):
                if stack:
                    stack[-1] += 1
                continue
            if re.match(r"#\s*endif\b", s):
                if stack:
                    stack.pop()
                continue
        m = re.match(r"#\s*define\s+(\w+)", s)
        if m:
            seen.setdefault(m.group(1), []).append((i + 1, tuple(stack)))

    dup = {}
    for k, v in seen.items():
        paths = [p for _, p in v]
        if len(paths) > len(set(paths)):
            dup[k] = [ln for ln, _ in v]
    if dup:
        problems.append("宏: %d 个重复定义 %s"
                        % (len(dup), {k: v for k, v in list(dup.items())[:5]}))

    # ---- 输出 ----
    print("=== 结构体检: %s ===" % path)
    print("  编码  : %s, %d bytes" % (enc.upper(), len(data)))
    print("  括号  : { %+d }  ( %+d )" % (depth, paren))
    print("  函数  : %d 个" % funcs)
    print("  宏    : %d 个" % len(seen))
    if problems:
        print("  结论  : ✗ %d 项问题" % len(problems))
        for p in problems:
            print("    · %s" % p)
        return 1
    print("  结论  : ✓ 通过")
    return 0


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(
        description="GBK 源文件字节安全编辑（替换 / 插行 / 按函数改 / 结构体检）")
    ap.add_argument("file")
    ap.add_argument("old", nargs="?")
    ap.add_argument("new", nargs="?")
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-backup", action="store_true")
    ap.add_argument("--allow-line-change", action="store_true",
                    help="替换模式允许改变行数（多行合并成一行、或拆分）")
    ap.add_argument("--check", action="store_true", help="只查编码，不修改")
    ap.add_argument("--verify", action="store_true",
                    help="结构体检：编码 + 括号 + 函数配平 + 注释 + 宏重复")
    ap.add_argument("--no-struct-check", action="store_true",
                    help="落盘前不做结构回归检查（确认要写入半截注释/括号时才用）")
    # 插入模式
    ap.add_argument("--insert-after", metavar="ANCHOR", help="在包含该锚点的行之后插入")
    ap.add_argument("--insert-before", metavar="ANCHOR", help="在包含该锚点的行之前插入")
    ap.add_argument("--from", dest="from_file", metavar="FILE",
                    help="插入/替换内容来源（文件，或 - 从 stdin 读；自动识别 UTF-8/GBK）")
    ap.add_argument("--text", metavar="STR", help="插入内容（单行或多行字符串）")
    ap.add_argument("--occurrence", type=int, default=None,
                    help="锚点匹配到多处时用第几处。★ 多处匹配且未指定时直接报错")
    ap.add_argument("--in-func", metavar="NAME",
                    help="只在指定函数范围内搜锚点（解决同名语句多处出现）")
    # 按函数改
    ap.add_argument("--replace-func", metavar="NAME",
                    help="按函数名整段替换（括号配平定位，需 --from）")
    ap.add_argument("--delete-func", metavar="NAME",
                    help="按函数名整段删除（默认连同紧邻的最后一段注释）")
    ap.add_argument("--with-comments", action="store_true",
                    help="--replace-func 时连同函数上方紧邻的注释块一起替换")
    ap.add_argument("--keep-comments", action="store_true",
                    help="--delete-func 时保留上方注释")
    ap.add_argument("--batch", metavar="JSON",
                    help="事务式批量编辑：JSON 数组，一次性做完；任何一步失败整批不落盘")
    args = ap.parse_args()

    path = args.file
    if not os.path.exists(path):
        print("!! 文件不存在: %s" % path, file=sys.stderr)
        return 2
    with open(path, "rb") as f:
        data = f.read()

    if args.verify:
        return verify(path, data, detect_codec(data))

    if args.check or (args.old is None and not args.insert_after
                      and not args.insert_before
                      and not args.replace_func and not args.delete_func
                      and not args.batch):
        return 0 if check(path, data) else 1

    if args.insert_after and args.insert_before:
        print("--insert-after 与 --insert-before 不能同时用", file=sys.stderr)
        return 2
    if args.replace_func and args.delete_func:
        print("--replace-func 与 --delete-func 不能同时用", file=sys.stderr)
        return 2
    if args.batch:
        if args.old is not None or args.insert_after or args.insert_before \
                or args.replace_func or args.delete_func:
            print("--batch 不能与其他编辑模式混用", file=sys.stderr)
            return 2

    enc = detect_codec(data)

    if args.batch:
        return do_batch(path, data, args, enc)
    if args.replace_func:
        return do_replace_func(path, data, args, enc)
    if args.delete_func:
        return do_delete_func(path, data, args, enc)
    if args.insert_after or args.insert_before:
        return do_insert(path, data, args, enc)

    if args.new is None:
        print("必须同时给出 new-text", file=sys.stderr)
        return 2
    return do_replace(path, data, args, enc)


if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except BrokenPipeError:          # head 提前关管道，不算错
        sys.exit(0)
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as e:           # 别把追溯栈喷给调用方，一行说清
        if os.environ.get("GBK_EDIT_DEBUG"):   # 调脚本本身时给完整栈
            raise
        print("!! 执行失败: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        sys.exit(2)
