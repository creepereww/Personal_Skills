#!/bin/bash
# ============================================================
# SinoMCU MC9959B (mc32 端口) 完整重建 + 链接 + 资源测量
#
# 解决三个真实踩过的坑:
#
#   1) SDCC 2.0.0 调 gpasm 时【不转发】 -I, 导致 gpasm 找不到器件头 7092.inc。
#      所以拆成两段:
#        1) sdcc -c        -> 只生成 .asm (内部那步 gpasm 会失败, 无妨)
#        2) gpasm -I <hdr> -> 真正汇编
#
#   2) ★ sdcc 失败时【不会重新生成 .asm】, 而旧 .asm 还在目录里。
#      后面 gpasm 拿旧 .asm 汇编 -> "链接通过但代码是上一版"。
#      本脚本显式检查: C 层错误 + .asm 必须比 .c 新。
#
#   3) `xxx.asm:12:Error[182] Unable to open file "7092.inc"` 是上面第 1 点
#      造成的固定噪音, 每次都出现, 不是编译错误 —— 所以只认 `.c:<行号>:` 形式。
#
# 用法:
#   bash build_mc32.sh <工程目录> [器件号] [模块列表]
#   例: bash build_mc32.sh D:/path/to/proj 7092 "main wave_mini smoke"
#
# 环境变量可覆盖:
#   SDCC_TOOLS  工具链根目录 (默认 SinoMCU IDE 的 tools 目录)
#   LKR         链接脚本 (默认 <tools>/share/lkr/37092.lkr)
# ============================================================
set -e

P="${1:?用法: build_mc32.sh <工程目录> [器件号] [模块列表]}"
DEV="${2:-7092}"
MODULES="${3:-PX-JOINONE wave_mini smoke communication Interrupt adc led user temp}"

# 工具链位置: 环境变量 > 常见安装路径
if [ -z "$SDCC_TOOLS" ]; then
  for cand in \
      "/d/SinemcuIDE_HID_Beta_v1.4.89_20250708/tools" \
      "/d/SinemcuIDE"*/tools \
      "/c/SinoMCU/tools" \
      "/c/Program Files/SinoMCU/tools"; do
    if [ -x "$cand/sdcc.exe" ]; then SDCC_TOOLS="$cand"; break; fi
  done
fi
[ -n "$SDCC_TOOLS" ] && [ -x "$SDCC_TOOLS/sdcc.exe" ] || {
  echo "!! 找不到 sdcc.exe —— 用 SDCC_TOOLS=<tools目录> 指定" >&2; exit 2; }
T="$SDCC_TOOLS"
INC="$T/share/header"
[ -f "$INC/$DEV.inc" ] || { echo "!! 找不到器件头 $INC/$DEV.inc" >&2; exit 2; }
LKR="${LKR:-$T/share/lkr/37092.lkr}"
[ -f "$LKR" ] || { echo "!! 找不到链接脚本 $LKR" >&2; exit 2; }

cd "$P"
echo "工程: $P"
echo "工具: $T   器件: $DEV"

echo
echo "=== 步骤 1/3: sdcc 生成 .asm ==="
for m in $MODULES; do
  LOG="$PWD/.build_$m.log"
  "$T/sdcc.exe" -mmc32 -p"$DEV" -I"$T/share/include" -I"$INC" -I. \
          --out-fmt-s19 --use-non-free -c "$m.c" > "$LOG" 2>&1 || true
  # ★ 只认 C 层错误(`xxx.c:<行号>: ... error`)。
  #   `xxx.asm:12:Error[182] Unable to open file "7092.inc"` 是上面第 3 点的固定噪音。
  if grep -E "\.c:[0-9]+:" "$LOG" | grep -qi "error"; then
    echo "  [编译失败] $m.c"
    grep -E "\.c:[0-9]+:" "$LOG" | grep -i "error" | head -8
    rm -f "$LOG"; exit 1
  fi
  rm -f "$LOG"
  # .asm 必须比 .c 新, 否则就是拿旧产物在测
  [ "$m.asm" -nt "$m.c" ] || { echo "  [汇编过期] $m.asm 不是本次生成的"; exit 1; }
  echo "  ✓ $m.asm"
done

echo
echo "=== 步骤 2/3: gpasm 汇编 (带 -I 器件头) ==="
for m in $MODULES; do
  "$T/gpasm.exe" -p "$DEV" -I"$INC" -o "$m.o" -c "$m.asm" >/dev/null 2>&1 \
    && echo "  ✓ $m.o" || { echo "  ✗ $m.asm 汇编失败"; exit 1; }
done

echo
echo "=== 步骤 3/3: 链接 ==="
mkdir -p Output
OBJS=""
for m in $MODULES; do OBJS="$OBJS $m.o"; done
# 链接顺序: 库(7092.lib) 必须在最后
# ★ gplink 输出的 "Program Memory Words Used" 是 Flash 的【权威值】。
#   不要用 .map 里 program 段求和来算 —— 那些段地址有重叠(GSINIT/CODE 等),
#   求和会把同一段算两遍, 得出偏小的数字。
LINK_LOG="$PWD/.build_link.log"
"$T/gplink.exe" -I "$T/share/lib" -s "$LKR" -w -m -c \
  -o Output/firmware $OBJS "$DEV.lib" | tee "$LINK_LOG"

FLASH_WORDS=$(grep -o "Program Memory Words Used: *[0-9]*" "$LINK_LOG" \
              | grep -o "[0-9]*$")
rm -f "$LINK_LOG"

echo
echo "=== 资源测量 ==="
if [ -n "$FLASH_WORDS" ]; then
  echo "  Flash : $FLASH_WORDS / 4096 字 = $(python -c "print('%.1f' % ($FLASH_WORDS/4096*100))")%   余 $((4096-FLASH_WORDS)) 字 = $(( (4096-FLASH_WORDS)*2 )) B"
else
  echo "  Flash : (链接失败，无权威值)"
fi

python - <<'PYEOF'
import glob, os, re, sys
mp = None
for c in ("Output/firmware.map", "Output/PX-JOINONE.map"):
    if os.path.exists(c):
        mp = c; break
if not mp:
    cands = glob.glob("Output/*.map")
    mp = cands[0] if cands else None
if not mp:
    print("  (没找到 .map，跳过 RAM 统计)"); sys.exit(0)
secs = []
for l in open(mp, "r", encoding="gbk", errors="replace"):
    m = re.match(r'\s{10,}(\S+)\s+(\S+)\s+(0x[0-9a-fA-F]+)\s+(\S+)\s+(0x[0-9a-fA-F]+)\s*$', l)
    if m:
        secs.append((m.group(1), int(m.group(3), 16), m.group(4), int(m.group(5), 16)))
data = [s for s in secs if s[2] == 'data' and not s[0].startswith('UD_abs_')]
if data:
    hi = max(s[1] + s[3] for s in data)
    print("  RAM   : %d B / 256 B   用到 0x%04X   余 %d B"
          % (sum(s[3] for s in data), hi - 1, 0x100 - hi))
    print("  overlay 区 (UDL_*，省 RAM 盯这里):")
    for n, a, _loc, sz in sorted([s for s in secs if s[0].startswith('UDL_')],
                                  key=lambda x: x[1]):
        print("         %-24s %3d B" % (n, sz))
PYEOF
