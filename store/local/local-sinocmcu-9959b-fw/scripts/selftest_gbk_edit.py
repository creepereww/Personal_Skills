#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gbk_edit.py 自检（回归测试）。

用法:
    python selftest_gbk_edit.py [项目目录]
    项目目录默认取环境变量 PX_JOINONE，再不行就用下面 DEFAULT_PROJ。
    没有项目目录时只跑内置样本（会造一份 GBK+CRLF 的假源码）。

为什么要有这个文件:
    2026-11-20 一天之内这个脚本自己出了 5 个 bug，全是"改完没验"造成的：
      · strip_code_len_preserving 逐行独立 → 跨行块注释里的 {} 被计数 → 两个文件假报错
      · 宏重复检查不看条件编译分支 → 4 个文件假阳性（CODE/PACKED/LVD_SET/POSITION_VAL）
      · 函数定义行尾带注释就识别不到 → key_to_mode / SetPwm / adcGet 被静默跳过
      · 注释掉的旧函数体被当成真定义 → 报"2 处定义，拒绝继续"
    所以每次动这个脚本，跑一遍这个自检，全绿再交付。
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "gbk_edit.py")
DEFAULT_PROJ = r"D:\SVN\PX_DESIGN\005-货架型产品库\066-JOINONE\02-软件版本库\PX-JOINONE"

sys.path.insert(0, HERE)
import gbk_edit as G  # noqa: E402

passed = failed = 0
FAILS = []


def run(*a):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, SCRIPT] + list(a),
                       capture_output=True, env=env)
    return (p.returncode,
            p.stdout.decode("utf-8", "replace"),
            p.stderr.decode("utf-8", "replace"))


def ok(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print("  PASS  %s" % name)
    else:
        failed += 1
        FAILS.append(name)
        print("  FAIL  %s   %s" % (name, detail))


def case(t):
    print("\n== %s" % t)


def rd(p):
    return open(p, "rb").read()


def wr(p, b):
    open(p, "wb").write(b)


def split_lines(b):
    return b.decode("gbk").replace("\r\n", "\n").split("\n")


# ---------------------------------------------------------------- 样本
proj = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PX_JOINONE", DEFAULT_PROJ)
work = tempfile.mkdtemp(prefix="gbkt_")
REAL = os.path.isdir(proj) and os.path.isfile(os.path.join(proj, "wave_mini.c"))

SAMPLE = """\
/* 样本: 故意做成 GBK + CRLF，覆盖注释/字符串里带括号的情况 */
#include "config.h"

/*=========================================================================
 * 区块头注释，里面有个假的 { 和 } 还有 "引号"
 *=========================================================================*/
static uint8_t helper(uint8_t x)
{
    if (x == '{') return 1u;      /* 字符串里的花括号 */
    return 0u;
}

OutMode key_to_mode(void)          /* 行尾带块注释 —— 旧版识别不到 */
{
    return 0;
}

void SetPwm(void)//0~100%
{
    helper(1u);
}

static void last_one(void)
{
    SetPwm();
}
"""


def fresh_sample():
    p = os.path.join(work, "sample.c")
    with open(p, "wb") as f:
        f.write(SAMPLE.replace("\n", "\r\n").encode("gbk"))
    return p


def fresh(fn):
    if REAL:
        dst = os.path.join(work, fn)
        shutil.copy2(os.path.join(proj, fn), dst)
        return dst
    return fresh_sample()


# ---------------------------------------------------------------- 1. 真实源码体检
if REAL:
    case("verify 正向：真实源码必须零假阳性")
    for fn in ["wave_mini.c", "wave_mini.h", "communication.c", "communication.h",
               "smoke.c", "smoke.h", "PX-JOINONE.c", "Interrupt.c", "user.c",
               "config.h", "Define.h", "led.c", "adc.c", "user.h", "Global.h",
               "system_api.h", "wave_tables.h"]:
        rc, out, err = run(os.path.join(proj, fn), "--verify")
        ok("%s 通过" % fn, rc == 0, (out + err).strip()[-120:])

    case("函数识别：行尾带注释的定义也要认得")
    for fn, want in [("communication.c", "key_to_mode"),
                     ("smoke.c", "SetPwm"),
                     ("adc.c", "adcGet"),
                     ("wave_mini.c", "pre_at")]:
        txt = split_lines(rd(os.path.join(proj, fn)))
        fs, fe, e = G.find_func_range(txt, want)
        ok("%s/%s 定位成功" % (fn, want), e is None, str(e))

# ---------------------------------------------------------------- 2. 体检负向
case("verify 负向：这些必须报出来")
base = fresh_sample()
b0 = rd(base)

p = fresh_sample()
wr(p, b0.replace(b"\r\n", b"\r\n#define DUP_MACRO 1\r\n#define DUP_MACRO 2\r\n", 1))
rc, out, err = run(p, "--verify")
ok("同分支重复宏", rc == 1 and "DUP_MACRO" in out, out[-160:])

p = fresh_sample()
wr(p, b0.replace(b"\r\n", b"\r\n#ifdef FOO\r\n#define BR 1\r\n#else\r\n#define BR 2\r\n#endif\r\n", 1))
rc, out, err = run(p, "--verify")
ok("#ifdef/#else 同名不误报", rc == 0, out[-160:])

p = fresh_sample()
i = b0.rindex(b"}")            # 少最后一个 }
wr(p, b0[:i] + b0[i + 1:])
rc, out, err = run(p, "--verify")
ok("花括号不配平", rc == 1 and "不配平" in out, out[-160:])

p = fresh_sample()
wr(p, b0 + "/*\r\n  dangling\r\n".encode("gbk"))
rc, out, err = run(p, "--verify")
ok("未闭合 /*", rc == 1 and "未闭合" in out, out[-160:])

p = fresh_sample()
wr(p, b0 + " * orphan continuation\r\n".encode("gbk"))
rc, out, err = run(p, "--verify")
ok("孤立 * 续行", rc == 1 and "孤立 *" in out, out[-160:])

p = fresh_sample()
wr(p, b0 + " */\r\n".encode("gbk"))
rc, out, err = run(p, "--verify")
ok("孤立 */", rc == 1 and "孤立 */" in out, out[-160:])

p = fresh_sample()
wr(p, b0 + b"\xef\xbf\xbd\r\n")
rc, out, err = run(p, "--verify")
ok("U+FFFD", rc == 1 and "U+FFFD" in out, out[-160:])

# ---------------------------------------------------------------- 3. replace-func 幂等
case("replace-func 自替换必须字节一致（含行尾注释的定义）")
targets = [("key_to_mode", "sample.c")]
if REAL:
    targets = [("SinoDIV", "user.c"), ("pre_at", "wave_mini.c"), ("wave_poll", "wave_mini.c"),
               ("key_to_mode", "communication.c"), ("SetPwm", "smoke.c"),
               ("adcGet", "adc.c"), ("heat_short_check_pwmduty_cal", "smoke.c")]
for fname, fn in targets:
    p = fresh(fn)
    before = rd(p)
    txt = split_lines(before)
    fs, fe, e = G.find_func_range(txt, fname)
    if e:
        ok("%s/%s 定位" % (fn, fname), False, e)
        continue
    tmp = os.path.join(work, "_payload.txt")
    with open(tmp, "wb") as f:
        f.write("\n".join(txt[fs:fe + 1]).encode("gbk"))
    rc, out, err = run(p, "--replace-func", fname, "--from", tmp, "--no-backup")
    ok("%s/%s 返回 0" % (fn, fname), rc == 0, (out + err)[-160:])
    ok("%s/%s 字节一致" % (fn, fname), rd(p) == before,
       "len %d -> %d" % (len(before), len(rd(p))))

case("replace-func --with-comments 自替换也要字节一致")
p = fresh("sample.c" if not REAL else "user.c")
before = rd(p)
name = "SinoDIV" if REAL else "helper"
txt = split_lines(before)
fs, fe, e = G.find_func_range(txt, name)
start = G.comment_block_above(txt, fs)
tmp = os.path.join(work, "_payload2.txt")
with open(tmp, "wb") as f:
    f.write("\n".join(txt[start:fe + 1]).encode("gbk"))
rc, out, err = run(p, "--replace-func", name, "--from", tmp, "--with-comments", "--no-backup")
ok("返回 0", rc == 0, (out + err)[-160:])
ok("含注释块字节一致", rd(p) == before, "%d -> %d" % (len(before), len(rd(p))))

case("replace-func 拒绝坏内容")
p = fresh("sample.c" if not REAL else "user.c")
before = rd(p)
name = "SinoDIV" if REAL else "key_to_mode"
tmp = os.path.join(work, "_bad.txt")
wr(tmp, ("void %s(void)\r\n{\r\n  x++;\r\n" % name).encode("gbk"))
rc, out, err = run(p, "--replace-func", name, "--from", tmp, "--no-backup")
ok("缺 } 被拒且未写盘", rc == 1 and rd(p) == before, (out + err)[-160:])
rc, out, err = run(p, "--replace-func", name, "--text", "   ", "--no-backup")
ok("空内容被拒且未写盘", rc == 1 and rd(p) == before, (out + err)[-160:])

case("注释掉的旧函数体不算重复定义")
p = fresh_sample()
wr(p, rd(p) + "/* void SetPwm(void)\r\n{\r\n}\r\n*/\r\n".encode("gbk"))
rc, out, err = run(p, "--verify")
ok("体检不报重复", rc == 0, out[-160:])
rc, out, err = run(p, "--delete-func", "SetPwm", "--no-backup")
ok("delete 仍能定位唯一真定义", rc == 0, (out + err)[-160:])

# ---------------------------------------------------------------- 4. delete-func
case("delete-func")
p = fresh("sample.c" if not REAL else "user.c")
before = rd(p)
name = "SinoDIV" if REAL else "SetPwm"
rc, out, err = run(p, "--delete-func", name, "--no-backup")
after = rd(p)
ok("返回 0", rc == 0, (out + err)[-160:])
ok("定义已消失", ("%s(" % name).encode("gbk") not in after)
ok("文件变小", len(after) < len(before), "%d -> %d" % (len(before), len(after)))
ok("CRLF 未被破坏", after.count(b"\r\n") == after.count(b"\n"))
rc, out, err = run(p, "--verify")
ok("删除后体检通过", rc == 0, out[-160:])

case("delete-func --keep-comments")
p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "--delete-func", "key_to_mode", "--keep-comments", "--no-backup")
txt = split_lines(rd(p))
ok("返回 0", rc == 0, (out + err)[-160:])
ok("函数体删了", not any("OutMode key_to_mode" in l for l in txt))
ok("行尾注释一起删", not any("行尾带块注释" in l for l in txt))

case("delete-func 边界：第一个 / 最后一个函数")
p = fresh_sample()
rc, out, err = run(p, "--delete-func", "helper", "--keep-comments", "--no-backup")
rc2, out2, err2 = run(p, "--verify")
ok("删第一个函数后体检通过", rc == 0 and rc2 == 0, out2[-160:])
p = fresh_sample()
rc, out, err = run(p, "--delete-func", "last_one", "--no-backup")
rc2, out2, err2 = run(p, "--verify")
ok("删最后一个函数后体检通过", rc == 0 and rc2 == 0, out2[-160:])

case("同名函数两处定义 → 拒绝")
p = fresh_sample()
wr(p, rd(p) + "void SetPwm(void)\r\n{\r\n}\r\n".encode("gbk"))
before = rd(p)
rc, out, err = run(p, "--delete-func", "SetPwm", "--no-backup")
ok("拒绝且未写盘", rc == 1 and rd(p) == before, (out + err)[-160:])

# ---------------------------------------------------------------- 5. 插入
if REAL:
    case("insert 多处锚点默认拒绝 + --in-func 收窄（PRE_STICK 事故复现）")
    p = fresh("wave_mini.c")
    before = rd(p)
    rc, out, err = run(p, "--insert-after", "return PRE_STICK;", "--text", "// probe",
                       "--no-backup")
    ok("全文件 2 处 → 拒绝", rc == 1 and rd(p) == before, (out + err)[-160:])
    rc, out, err = run(p, "--insert-after", "return PRE_STICK;", "--in-func", "wave_poll",
                       "--text", "// probe", "--no-backup")
    ok("--in-func 后返回 0", rc == 0, (out + err)[-160:])
    after = rd(p)
    ok("只插 1 行", after.count(b"// probe") == 1, "count=%d" % after.count(b"// probe"))
    ok("CRLF 未被破坏", after.count(b"\r\n") == after.count(b"\n"))
    rc, out, err = run(p, "--verify")
    ok("插入后体检通过", rc == 0, out[-160:])

case("insert 中文内容不破坏 GBK")
p = fresh_sample()
rc, out, err = run(p, "--insert-after", "#include", "--occurrence", "1",
                   "--text", "/* 中文探针 测试 */", "--no-backup")
after = rd(p)
good = rc == 0 and "中文探针" in after.decode("gbk") and b"\xef\xbf\xbd" not in after
ok("中文原样写入且无 U+FFFD", good, (out + err)[-160:])

case("insert --dry-run 不写盘")
p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "--insert-after", "#include", "--occurrence", "1",
                   "--text", "// dry", "--dry-run")
ok("返回 0 且文件未改", rc == 0 and rd(p) == before, (out + err)[-160:])

# ---------------------------------------------------------------- 6. 批量（事务式）
def _batch_file(tmp, name, ops):
    """写一个批处理 JSON，返回路径。"""
    p = os.path.join(tmp, name)
    open(p, "w", encoding="utf-8").write(json.dumps(ops, ensure_ascii=False))
    return p


case("batch 事务性：一步失败 → 整批不落盘（半截状态事故复现）")
p = fresh_sample()
before = rd(p)
b1 = _batch_file(work, "b1.json", [{"op": "replace", "old": "#include", "new": "//x"}])
b2 = _batch_file(work, "b2.json", [{"op": "replace", "old": "绝不可能存在的锚点XYZ",
                                    "new": "y"}])
rc, out, err = run(p, "--batch", b1, "--no-backup")
ok("第 1 步成功", rc == 0, (out + err)[-160:])
mid = rd(p)
ok("第 1 步已落盘", mid != before, "文件未变")
rc, out, err = run(p, "--batch", b2, "--no-backup")
ok("第 2 步失败 → 返回 1", rc == 1, (out + err)[-160:])
ok("失败步未落盘（文件与第 1 步后一致）", rd(p) == mid, "文件被改了")

case("batch 单步原子性：失败的那一步本身不落盘")
p = fresh_sample()
before = rd(p)
b = _batch_file(work, "b3.json", [{"op": "replace", "old": "绝不可能存在的锚点XYZ",
                                   "new": "y"}])
rc, out, err = run(p, "--batch", b, "--no-backup")
ok("返回 1 且文件完全未变", rc == 1 and rd(p) == before, (out + err)[-200:])

case("batch 多步：全部成功才一次落盘")
p = fresh_sample()
before = rd(p)
# "last_one" 在样本里只出现 1 次（"helper" 出现 2 次 → 会被"多处拒绝"挡掉）
b = _batch_file(work, "b4.json", [
    {"op": "replace", "old": "#include", "new": "// 第一步"},
    {"op": "replace", "old": "last_one", "new": "last_two"},
])
rc, out, err = run(p, "--batch", b, "--no-backup")
after = rd(p)
ok("返回 0", rc == 0, (out + err)[-160:])
ok("两处改动都在", "// 第一步" in after.decode("gbk") and "last_two" in after.decode("gbk"),
   (out + err)[-160:])
ok("CRLF 未被破坏", after.count(b"\r\n") == after.count(b"\n"))
rc, out, err = run(p, "--verify")
ok("批量改完体检通过", rc == 0, out[-160:])

case("batch 幂等：同一批再跑一次应失败且不改文件（不切半截）")
p = fresh_sample()
b = _batch_file(work, "b5.json", [{"op": "replace", "old": "#include", "new": "// 第一步"}])
rc, out, err = run(p, "--batch", b, "--no-backup")
ok("首次成功", rc == 0, (out + err)[-160:])
mid = rd(p)
rc, out, err = run(p, "--batch", b, "--no-backup")
ok("二次失败", rc == 1, (out + err)[-160:])
ok("二次未改文件", rd(p) == mid, "文件被改了")

case("batch --dry-run 不写盘")
p = fresh_sample()
before = rd(p)
b = _batch_file(work, "b6.json", [{"op": "replace", "old": "#include", "new": "// 第一步"}])
rc, out, err = run(p, "--batch", b, "--dry-run", "--no-backup")
ok("返回 0 且文件未改", rc == 0 and rd(p) == before, (out + err)[-160:])

case("batch 锚点多处 → 拒绝（与单条模式一致）")
p = fresh_sample()
before = rd(p)
# 样本里 "helper" 出现 2 次 → 批量按"多处拒绝"处理
b = _batch_file(work, "b7.json", [{"op": "replace", "old": "helper", "new": "helper2"}])
rc, out, err = run(p, "--batch", b, "--no-backup")
ok("返回 1 且未写盘", rc == 1 and rd(p) == before, (out + err)[-200:])
ok("提示要求写精确 old 或给 count", ("count" in (out + err)), (out + err)[-200:])

case("batch 坏 JSON → 拒绝")
p = fresh_sample()
before = rd(p)
bad = os.path.join(work, "bad.json")
open(bad, "w", encoding="utf-8").write("{ not json")
rc, out, err = run(p, "--batch", bad, "--no-backup")
ok("返回非 0 且未写盘", rc != 0 and rd(p) == before, (out + err)[-200:])

# ---------------------------------------------------------------- 7. 杂乱输入
case("落盘前结构回归（2026-11-24 加的闸）")
p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "--insert-after", "#include", "--occurrence", "1", "--text", " */")
ok("插入一条孤立 */ → 拒绝且未写盘", rc == 1 and rd(p) == before, (out + err)[-200:])
ok("提示指向 --no-struct-check", "--no-struct-check" in (out + err), (out + err)[-200:])
rc, out, err = run(p, "--insert-after", "#include", "--occurrence", "1", "--text", " */",
                   "--no-struct-check")
ok("--no-struct-check 放行", rc == 0 and rd(p) != before, (out + err)[-200:])

p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "static void last_one(void)", "static void last_one(void) {")
ok("多出一个 { → 拒绝且未写盘", rc == 1 and rd(p) == before, (out + err)[-200:])

p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "假的 { 和 }", "假的{和}")
ok("注释内正常改字不误拒", rc == 0 and rd(p) != before, (out + err)[-200:])

case("注释内再开 /* —— 半截注释头会把后面整段注释吞掉")
p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "--insert-after", "#include", "--occurrence", "1",
                   "--text", "/* 半截注释头", "--no-backup")
msg = out + err
ok("插入半截 /* → 拒绝且未写盘", rc == 1 and rd(p) == before, msg[-220:])
ok("提示写清是「注释内再开/又开 /*」",
   ("注释内再开" in msg) or ("在注释内又开了" in msg), msg[-220:])
rc, out, err = run(p, "--insert-after", "#include", "--occurrence", "1",
                   "--text", "/* 半截注释头", "--no-backup", "--no-struct-check")
ok("--no-struct-check 放行", rc == 0, (out + err)[-200:])
rc, out, err = run(p, "--verify")
msg = out + err
ok("--verify 事后也能报出来", "在注释内又开了" in msg, msg[-300:])

case("其它")
rc, out, err = run(os.path.join(work, "no_such_file.c"), "--verify")
ok("文件不存在 → 2", rc == 2, out + err)
p = fresh_sample()
before = rd(p)
rc, out, err = run(p, "--text", "😀", "--insert-after", "#include", "--occurrence", "1",
                   "--no-backup")
ok("GBK 编不出的字符被拒且未写盘", rc != 0 and rd(p) == before, (out + err)[-160:])
p = fresh_sample()
rc, out, err = run(p, "helper", "helper")          # 同文本替换
ok("同文本替换不炸", rc == 0, (out + err)[-160:])
p = fresh_sample()
rc, out, err = run(p, "nonexistent-text", "x")
ok("找不到文本 → 1", rc == 1, (out + err)[-160:])

print("\n============ %d passed, %d failed ============" % (passed, failed))
if FAILS:
    print("失败项: %s" % FAILS)
shutil.rmtree(work, ignore_errors=True)
sys.exit(1 if failed else 0)
