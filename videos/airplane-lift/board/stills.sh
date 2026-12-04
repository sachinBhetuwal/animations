#!/bin/bash
# Render Gate C stills from board/lookdev.py: hero_s01 -> HeroS01, key_B02.4_a -> KeyB024A
set -e
D=$(cd "$(dirname "$0")" && pwd); R=$(cd "$D/../../.." && pwd)
LOCK=${RENDER_LOCK:-/tmp/vid-stills.lock}
for n in "$@"; do
  cls=$(python3 -c "import sys,re; n=sys.argv[1]; p=n.split('_'); print('Hero'+p[1].upper() if p[0]=='hero' else 'Key'+p[1].replace('.','')+p[2].upper())" "$n")
  flock "$LOCK" systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=3G -- env PYTHONPATH="$R" \
    ~/.local/share/uv/tools/manimgx/bin/python -m kit.stills "$D/lookdev.py" "$cls" end "$D/$n.png"
done
