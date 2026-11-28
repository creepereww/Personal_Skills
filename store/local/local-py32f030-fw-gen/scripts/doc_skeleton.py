#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 pins.csv 生成两份文档骨架（固件接口.md / 片上外设接口.md）。

干什么
    生成文档骨架，不覆盖已有文件：
      - 固件接口.md：第八章「板级 IO 事实」的 8.2 逐脚表（从 pins.csv 填端口/信号/初值）
      - 片上外设接口.md：外设总览表 + 待确认清单
    所有判定依据留 `[待核]`，由模型/用户补全（脚本不猜极性）。

怎么用
    python doc_skeleton.py pins.csv [--doc-dir Src/docs] [--project PXD-OX7] [--force]
    默认不覆盖已存在的文档；--force 才覆盖。

前置
    pins.csv 由 pinmap.py 生成，判定列应已由人确认。
"""
import argparse
import csv
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# 网名/role -> 功能描述预填（仅描述，不判极性）
FUNC_HINT = {
    "LED_DIN": "WS2812 数据（TIM3_CH1）",
    "HEAT_PWM": "加热控制（TIM14_CH1）",
    "KEY_MI": "三线咪头吸烟检测",
    "PIN_KEY": "电源键",
    "CHG_VCC": "充电指示",
    "HEAT_TEST": "烟弹检测分压点",
    "VBAT_CHK": "电池电压检测",
    "UART_TX": "USART1_TX（网名 RXD，对端视角）",
    "UART_RX": "USART1_RX（网名 TXD）",
}


def mode_of(row):
    d = row.get("dir", "")
    return {"af": "AF 输出/输入", "ana": "模拟输入", "in": "输入", "out": "输出"}.get(d, "[待核]")


def level_hint(row):
    net = row.get("net", "")
    note = row.get("note", "")
    if note:
        return note
    return "[待核] 写清高/低分别对应负载开/关"


def gen_io_chapter(rows, project):
    lines = [
        "## 八、板级 IO 事实（%s）" % project,
        "",
        "### 8.1 唯一来源",
        "",
        "引脚号只在 `Src/config/board_config.h` 定义；`driver/`、`device/` 不得出现字面量引脚号。",
        "下表记录的是**已经写进代码的**引脚，以及保持复位默认的脚。",
        "",
        "### 8.2 每个 IO 的功能与有效电平",
        "",
        "| 信号 | 引脚 | 模式 | 功能 | 有效电平 / 关键约束 |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        name = r.get("func") or r.get("net") or r.get("port")
        desc = FUNC_HINT.get(name, r.get("net", "[待核] 功能"))
        lines.append("| %s | %s | %s | %s | %s |" % (
            name, r.get("port", ""), mode_of(r), desc, level_hint(r)))
    lines += [
        "",
        "### 8.3 上电初值与休眠态",
        "",
        "- **先写 ODR、再切 MODER**：否则切模式瞬间输出复位默认的 0，高关断脚会瞬态误开。",
        "- 上电关断态：按各负载有效电平逐项列（脚本不猜极性，[待核]）。",
        "- 进 Stop：输出脚复位到关断态，数据/SPI 信号脚切模拟高阻，只保留 EXTI 唤醒。",
        "- Flash CS 休眠必须保持高，否则静态电流从 µA 跳 mA 级。",
        "",
        "### 8.4 外部中断映射",
        "",
        "| EXTI | 源 | 边沿 | 事件标志 |",
        "|---|---|---|---|",
    ]
    for r in rows:
        if r.get("irq") == "yes":
            lines.append("| EXTI[待核] | %s | [待核] | %s |" % (
                r.get("func") or r.get("net"), r.get("irq_macro") or "[待核]"))
    lines += [
        "",
        "四条尾号必须互斥（如 0/3/5/7）。ISR 只置标志并清挂起，消抖和状态机放主循环。",
        "",
        "### 8.5 待确认（动代码前必须消掉）",
        "",
        "1. [待核] 逐项填：外部信号源未接入 / 网表过期 / 工程未接通等。",
        "",
    ]
    return "\n".join(lines)


def gen_peripheral_doc(rows, project):
    lines = [
        "# 片上外设接口",
        "",
        "> 适用范围：%s 板上用到的 PY32F030 片上外设配置规划" % project,
        "> 相关文档：`固件接口.md`、`Src/config/board_config.h`（引脚唯一来源）",
        "> 标记：**[已验证]** = LL 参考工程有可运行代码；**[已确认]** = 用户拍板；**[待核]** = 需手册或实测确认；**[待决]** = 设计口径未定",
        "",
        "---",
        "",
        "## 一、外设总览",
        "",
        "| 外设 | 板上用途 | 引脚 / 复用 | 关键参数 | 状态 |",
        "|---|---|---|---|---|",
        "| RCC + FLASH ACR | 时钟树 | — | PLL 48MHz | [待核] |",
        "| GPIOA / GPIOB / GPIOF | 板级信号 | 见 `固件接口.md` 第八章 | — | 已落地 |",
    ]
    for r in rows:
        role = r.get("role", "")
        if role in ("af", "pwm") or "SPI" in (r.get("net", "") or ""):
            lines.append("| [待核] | %s | %s | [待核] | [待核] |" % (
                r.get("func") or r.get("net"), r.get("port", "")))
    lines += [
        "",
        "---",
        "",
        "## 二、时钟树",
        "",
        "**档位**：[待核]（参考工程默认 PLL 48MHz，升频顺序见 `references/ll-peripherals.md`）。",
        "",
        "---",
        "",
        "## 三～九、逐外设配置",
        "",
        "> 按实际用到的外设逐章写：SPI1 / SPI2 / TIM3+DMA / 加热 PWM / USART / ADC / LPTIM+IWDG / DMA 冲突。",
        "> 参数来源优先级：LL 参考工程实测值 > 数据手册 > 旧 HAL 代码。",
        "> 详细口径见 skill 的 `references/ll-peripherals.md`，按板卡实际情况裁剪。",
        "",
        "---",
        "",
        "## 十、待确认清单",
        "",
        "1. [待核] 系统时钟档位。",
        "2. [待核] 定时器角色冲突（如时基与 PWM 共用）。",
        "3. [待核] AF 号逐项核对（查 `references/py32f030-pinout.md`）。",
        "4. [待核] 外设波特率 / 频率 / 协议。",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pins", help="pins.csv")
    ap.add_argument("--doc-dir", default="Src/docs", help="文档输出目录")
    ap.add_argument("--project", default="", help="项目名（写进标题）")
    ap.add_argument("--force", action="store_true", help="覆盖已存在文档")
    args = ap.parse_args()

    pins = Path(args.pins)
    rows = list(csv.DictReader(pins.open(encoding="utf-8")))
    if not rows:
        raise SystemExit("pins.csv 为空或读不了: %s" % pins)

    doc_dir = Path(args.doc_dir)
    doc_dir.mkdir(parents=True, exist_ok=True)
    project = args.project or doc_dir.parent.name

    fw = doc_dir / "固件接口.md"
    peri = doc_dir / "片上外设接口.md"

    def put(path, content):
        if path.exists() and not args.force:
            print("跳过（已存在，用 --force 覆盖）:", path)
            return
        path.write_text(content, encoding="utf-8", newline="\n")
        print("OK 骨架 -> %s (%d 行)" % (path, len(content.splitlines())))

    put(fw, gen_io_chapter(rows, project))
    put(peri, gen_peripheral_doc(rows, project))
    print("! 骨架里所有 [待核] 必须由模型/用户补全后才能交付")


if __name__ == "__main__":
    main()
