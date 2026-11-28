#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PY32F030 固件自检：板级宏覆盖 / 物理脚冲突 / EXTI 尾号 / 文档口径。

干什么
    只读检查，不改文件。查四类问题：
      1. board_config.h 定义的 *_PORT/*_PIN 与 gpio.c/key.c 实际配置是否对得上
      2. gpio_init() 里有没有同一物理脚被配两次
      3. EXTI 用到的尾号有没有冲突（同尾号只能一个 GPIO 源）
      4. 文档里是否残留过期的口径词（错料 / 极性冲突 / 已删器件）

怎么用
    python fw_check.py --src Src [--netlist netlist.enet.json]
    python fw_check.py --src Src --strict      # 把待核项也算作告警

前置
    --src 指向工程 Src 目录（下有 config/board_config.h、bsp/*.c、docs/*.md）。
"""
import argparse
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PIN_RE = re.compile(r"LL_GPIO_PIN_(\d+)")
PAIR_RE = re.compile(
    r"#define\s+(\w+)_PORT\s+(GPIO[A-F]).*?#define\s+\1_PIN\s+(LL_GPIO_PIN_\d+)", re.S)
# 只统计"实际启用"的 EXTI 线（EnableIT / EnableRisingTrig / EnableFallingTrig 的实参），
# 不把同一根线在 port 选择 / 清挂起里的重复引用误判成尾号冲突。
# 兼容两种 LL 命名：LL_EXTI_EnableIT / LL_EXTI_EnableIT_0_31；
# EnableIT 参数可能是多线按位或（跨行），用 findall 抓括号内所有 LINE_n。
EXTI_ENABLE_RE = re.compile(
    r"LL_EXTI_(?:EnableIT|EnableRisingTrig|EnableFallingTrig)(?:_0_31)?\s*\(([^;]*?)\)", re.S)
EXTI_LINE_RE = re.compile(r"LL_EXTI_LINE_(\d+)")

# 文档里出现即告警的过期口径（文档里作为"纠错说明/否定语境"出现的不算）
STALE_WORDS = ["错料", "极性冲突", "低电平启动"]


def read(p):
    try:
        return p.read_text(encoding="utf-8")
    except Exception as e:
        print("! 读不了 %s: %s" % (p, e))
        return ""


def check_macros(src, strict):
    bc = read(src / "config/board_config.h")
    bsp = "\n".join(read(p) for p in (src / "bsp").glob("*.c"))
    pairs = dict((n, (port, pin)) for n, port, pin in PAIR_RE.findall(bc))
    used = set(re.findall(r"\b(\w+)_PORT\b", bsp))
    print("[宏覆盖] 定义 %d 组，bsp 引用 %d 组" % (len(pairs), len(used)))
    miss = sorted(set(pairs) - used)
    undef = sorted(used - set(pairs))
    if miss:
        print("  ! 定义但 bsp 未用:", ", ".join(miss))
    if undef:
        print("  ! bsp 用但未定义:", ", ".join(undef))
    if not miss and not undef:
        print("  OK 全部对齐")
    return pairs


def check_physical(src, pairs):
    gp = read(src / "bsp/gpio.c")
    body = gp.split("void gpio_init(void)")[1].split("void gpio_exti_init")[0] if "void gpio_init(void)" in gp else gp
    called = re.findall(r"pin_(?:output|input|analog|af)\(\s*(\w+)_PORT\s*,\s*\1_PIN", body)
    phys = {}
    dup = []
    for name in called:
        if name not in pairs:
            continue
        key = pairs[name]
        if key in phys:
            dup.append((key, phys[key], name))
        else:
            phys[key] = name
    print("[物理脚] gpio_init 配置 %d 次，唯一脚 %d 个" % (len(called), len(phys)))
    if dup:
        for (port, pin), first, second in dup:
            print("  ! 冲突 %s.%s: %s 与 %s" % (port, pin, first, second))
    else:
        print("  OK 无重复")


def check_exti(src):
    gp = read(src / "bsp/gpio.c")
    lines = []
    for group in EXTI_ENABLE_RE.findall(gp):
        lines += [int(x) for x in EXTI_LINE_RE.findall(group)]
    uniq = sorted(set(lines))
    print("[EXTI] 启用的尾号 %s" % (", ".join(str(x) for x in uniq) or "无"))
    # 只有"同一尾号被不同 SYSCFG port 源绑定"才是真冲突；这里给出提示让人工核对。
    sources = re.findall(r"LL_SYSCFG_SetEXTISource\s*\(\s*LL_SYSCFG_EXTI_PORT([A-F])"
                         r"\s*,\s*LL_SYSCFG_EXTI_LINE(\d+)", gp)
    if sources:
        print("  · port 源: %s" % ", ".join("EXTI%s→PORT%s" % (n, p) for p, n in sources))
    print("  · 尾号互斥需核对 port 源（同尾号只能挂一个 GPIO 端口）")


def check_docs(src, strict):
    docs = sorted((src / "docs").glob("*.md"))
    if not docs:
        print("[文档] 未找到 docs/*.md")
        return
    print("[文档] 检查 %d 份" % len(docs))
    for d in docs:
        t = read(d)
        hits = [w for w in STALE_WORDS if w in t]
        if hits:
            print("  ! %s 含过期口径: %s" % (d.name, ", ".join(hits)))
        if strict and "[待核]" in t:
            n = t.count("[待核]")
            print("  · %s 有 %d 处 [待核]" % (d.name, n))


def check_against_netlist(src, netlist):
    if not netlist:
        return
    import json
    try:
        d = json.loads(Path(netlist).read_text(encoding="utf-8"))
    except Exception as e:
        print("! 网表读不了: %s" % e)
        return
    comps = d.get("components", {})
    nets = {}
    for v in comps.values():
        pr = v.get("props", {})
        if pr.get("Designator") == "U2":  # PY32 常见位号；可按项目改
            for num, pi in (v.get("pinInfoMap") or {}).items():
                nets[num] = pi.get("net", "")
    if not nets:
        print("[网表] 未找到 U2，跳过对账")
        return
    bc = read(src / "config/board_config.h")
    pairs = dict((n, (port, pin)) for n, port, pin in PAIR_RE.findall(bc))
    # 物理脚号 -> 网名 的候选映射（从引脚名解析 P[A-F]\d 对应脚号需查 pinout，这里只提示人工核对）
    print("[网表] U2 关键网名: %s" % ", ".join("%s=%s" % (k, nets[k]) for k in ["2", "5", "13", "14", "15", "23"] if k in nets))
    print("  ·  Macro 与网名后缀可能不同（HEAT_TEST vs HEAT_TEST1），按物理脚号核对，别按字符串")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", required=True, help="工程 Src 目录")
    ap.add_argument("--netlist", help="ENET 网表路径（可选，用于提示关键网名）")
    ap.add_argument("--strict", action="store_true", help="把 [待核] 也列出来")
    args = ap.parse_args()

    src = Path(args.src)
    if not src.is_dir():
        raise SystemExit("--src 不是目录: %s" % src)
    print("=== PY32F030 固件自检 ===")
    pairs = check_macros(src, args.strict)
    check_physical(src, pairs)
    check_exti(src)
    check_docs(src, args.strict)
    check_against_netlist(src, args.netlist)
    print("=== 完成（只读，未改任何文件）===")


if __name__ == "__main__":
    main()
