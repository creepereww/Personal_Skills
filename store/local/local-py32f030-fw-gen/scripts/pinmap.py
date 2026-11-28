#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网表 -> PY32F030 引脚配置表（pins.csv）。

干什么
    读嘉立创 EDA 网表，找到 MCU（默认自动找 PY32 或脚最多的器件），把每根 GPIO 拉成一行：
    port / phys / pin_name / net + 判定列（func,dir,init,pull,irq,irq_macro,role,note）。
    判定列按网名做**启发式预填**，再由人或模型确认（这是流程里唯一要动脑的一步）。

怎么用
    python pinmap.py <netlist.enet.json> [-o pins.csv] [--mcu U2] [--device-regex "PY32F030"]
    不给 -o 时默认写到网表同目录的 pins.csv。

前置
    网表用 local-jlceda-design-review 的取数脚本拿（**必须是最新版**）：
        python export_connection.py <工作目录>/<项目>/ --project <项目> --mode netlist
    本脚本只读文件，不连 EDA。

认两种输入
    netlist.enet.json —— ENET 网表，顶层 dict，components 是 dict
    sch_parts.json    —— `sch list` 导出，顶层是 list
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# PY32 QFN24 引脚名形如 PA10-OSC32IN / PF0-OSCIN / PB1 / VCC / VSS / NRST
# 取 P[A-F]\d+ 前缀；避开 [PCK0] 这类修饰
PORT_RE = re.compile(r"(?<![A-Za-z0-9])(P[A-F]\d{1,2})(?![0-9])")

COLUMNS = ["port", "phys", "pin_name", "net", "func", "dir", "init",
           "pull", "irq", "irq_macro", "role", "note"]

# 网名 -> 预填判定（func,dir,init,pull,irq,role,note）
# 顺序敏感：先匹配更具体的
GUESS_RULES = [
    (r"^HEAT_TEST",       ("", "in",  "0", "no",   "yes", "in",      "烟弹检测分压；禁上下拉；测阻关 EXTI")),
    (r"^VBAT_CHK$",       ("", "ana", "0", "no",   "no",  "analog",  "电池分压直读；ADC 附加功能配模拟")),
    (r"^KEY_MI$",         ("KEY_MI", "in", "0", "no", "yes", "in",  "1=吸烟中；偏置由咪头模块提供；不取反")),
    (r"^PIN_KEY$",        ("PIN_KEY", "in", "0", "up", "yes", "in", "0=按下；靠内部上拉")),
    (r"^CHG_VCC$",        ("CHG_VCC", "in", "0", "down", "yes", "in", "1=充电中；核对外部信号源是否接入")),
    (r"^RXD$",            ("UART_TX", "af", "0", "no", "no", "af", "网名是对端视角=本机 TX(PA2 AF1)；切 AF 前置高")),
    (r"^TXD$",            ("UART_RX", "af", "0", "up", "no", "af", "网名是对端视角=本机 RX(PA10 AF1)；内部上拉")),
    (r"TIM3_CH1",         ("LED_DIN", "af", "0", "no", "no", "pwm", "WS2812；PA6 AF1；休眠切模拟高阻")),
    (r"TIM14_CH1",        ("HEAT_PWM", "af", "0", "no", "no", "pwm", "加热；PB1 AF0；高=加热开(低边 N-MOS)")),
    (r"^SPI\d+_SCK$",     ("", "af", "0", "no", "no", "af", "SPI 时钟；查 pinout 的 AF")),
    (r"^SPI\d+_MOSI$",    ("", "af", "0", "no", "no", "af", "SPI MOSI；查 pinout 的 AF")),
    (r"^SPI\d+_MISO$",    ("", "af", "0", "up", "no", "af", "SPI MISO；内部上拉防悬空")),
    (r"^(SPI\d+_NSS|FLASH_CS|LCD_CS)$", ("", "out", "1", "no", "no", "out", "片选高=不选中；休眠保持高")),
    (r"^TFT_EN$",         ("TFT_EN", "out", "1", "no", "no", "out", "屏电源；极性看功率管，关屏态初值")),
    (r"^RGB_EN$",         ("RGB_EN", "out", "0", "no", "no", "out", "灯地开关；高=通电")),
    (r"^RES_CHK",         ("RES_CHK", "out", "0", "no", "no", "out", "检测支路开关；高=使能")),
    (r"^(LCD_DC|SPI1_DC)$", ("LCD_DC", "out", "0", "no", "no", "out", "低=命令 高=数据")),
]


def port_of(pin_name):
    """引脚名 -> 'PA0' / 'PB1' / 'PF0' 或 None。"""
    ms = list(PORT_RE.finditer(pin_name or ""))
    if not ms:
        return None
    return ms[-1].group(1)


def phys_of(pin_name):
    """引脚名 -> 物理脚号字符串（如 '15'），无则空。由调用方从 number 填。"""
    return ""


def load_components(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    comps = []
    if isinstance(data, dict) and isinstance(data.get("components"), dict):
        for _key, v in data["components"].items():
            p = v.get("props") or {}
            pins = []
            for num, pin in (v.get("pinInfoMap") or {}).items():
                pins.append({
                    "number": str(pin.get("number", num)),
                    "name": pin.get("name", "") or "",
                    "net": pin.get("net", "") or "",
                })
            comps.append({
                "designator": p.get("Designator", "") or "",
                "device": p.get("DeviceName") or p.get("Value") or "",
                "pins": pins,
            })
    elif isinstance(data, list):
        for v in data:
            comps.append({
                "designator": v.get("designator", "") or "",
                "device": v.get("device") or v.get("value") or "",
                "pins": [{
                    "number": str(p.get("number", "")),
                    "name": p.get("name", "") or "",
                    "net": p.get("net", "") or "",
                } for p in (v.get("pins") or [])],
            })
    else:
        raise SystemExit("无法识别的网表格式：顶层应是含 components(dict) 的 dict，或器件 list。")
    return comps


def find_mcu(comps, mcu, device_regex):
    if mcu:
        for c in comps:
            if c["designator"].upper() == mcu.upper():
                return c
        raise SystemExit("网表里没找到位号 %s。可用位号：%s"
                         % (mcu, ", ".join(sorted(x["designator"] for x in comps))))
    rx = re.compile(device_regex, re.I)
    best, best_score = None, -1
    for c in comps:
        n = sum(1 for p in c["pins"] if port_of(p["name"]))
        if n < 8:
            continue
        score = n * 10 + (8 if rx.search(c["device"] or "") else 0)
        if score > best_score:
            best, best_score = c, score
    if not best:
        raise SystemExit("没找到像 MCU 的器件（引脚名含 P[A-F]\\d+ 的脚不足 8 个）。用 --mcu 指定位号。")
    return best


def guess(net, pin_name):
    """按网名预填判定列。返回 7 元组(func,dir,init,pull,irq,role,note)。"""
    n = (net or "").strip().upper()
    for pattern, vals in GUESS_RULES:
        if re.search(pattern, n, re.I):
            return vals
    # 引脚名兜底：带 MCO/NRST/SWD 等保持默认
    pname = (pin_name or "").upper()
    if "SWD" in pname or "SWC" in pname or "NRST" in pname:
        return "", "in", "0", "no", "no", "", "调试/复位脚保持默认，禁止重配"
    return "", "", "0", "", "", "", "待判定"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("netlist", help="ENET 网表或 sch_parts.json")
    ap.add_argument("-o", "--output", help="输出 pins.csv（默认网表同目录）")
    ap.add_argument("--mcu", help="MCU 位号（默认自动找 PY32 或 GPIO 最多的器件）")
    ap.add_argument("--device-regex", default=r"PY32F030", help="自动找 MCU 时的器件名正则")
    args = ap.parse_args()

    src = Path(args.netlist)
    comps = load_components(src)
    mcu = find_mcu(comps, args.mcu, args.device_regex)
    print("MCU: %s (%s), %d 脚" % (mcu["designator"], mcu["device"], len(mcu["pins"])))

    out = Path(args.output) if args.output else src.with_name("pins.csv")
    rows = []
    for p in mcu["pins"]:
        port = port_of(p["name"])
        if not port:
            continue  # 电源/地/NC 不进引脚表
        func, direction, init, pull, irq, role, note = guess(p["net"], p["name"])
        rows.append({
            "port": port,
            "phys": p["number"],
            "pin_name": p["name"],
            "net": p["net"],
            "func": func,
            "dir": direction,
            "init": init,
            "pull": pull,
            "irq": irq,
            "irq_macro": "",
            "role": role,
            "note": note,
        })

    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    print("OK 引脚表 -> %s (%d 个 GPIO)" % (out, len(rows)))
    undecided = [r["port"] for r in rows if not r["dir"]]
    if undecided:
        print("! 待判定 dir:", ", ".join(undecided))
    # 回读验证
    back = list(csv.DictReader(out.open(encoding="utf-8")))
    print("回读 %d 行，列头 %s" % (len(back), ",".join(back[0].keys()) if back else "空"))


if __name__ == "__main__":
    main()
