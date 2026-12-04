#!/bin/bash
# board/stills.sh [name ...]   renders board/<name>.png at 1080x1920 (no names: every still)
# env: STILL_SIZE=540x960 for quick tests, LIGHT=<preset>, OUT=<folder>
cd "$(dirname "$0")/.."
export PYTHONPATH=/home/sachin/Projects/animations
OUT=${OUT:-board}; mkdir -p "$OUT"
names=("$@")
[ ${#names[@]} -eq 0 ] && mapfile -t names < <(grep -oE '^class (hero_s0[0-9]|key_[A-Za-z0-9_]+)' board/lookdev.py | awk '{print $2}')
fail=0
for n in "${names[@]}"; do
  systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- ~/.local/share/uv/tools/manimgx/bin/python -m kit.stills board/lookdev.py "$n" end "$OUT/$n.png" > "$OUT/.still.log" 2>&1 || { echo "FAILED $n"; tail -8 "$OUT/.still.log"; fail=1; }
done
rm -f "$OUT/.still.log"
exit $fail
