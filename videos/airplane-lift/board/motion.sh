#!/bin/bash
# The hook motion preview: render (one GPU, memory-capped), then captions and filmstrips.
set -e
D=$(cd "$(dirname "$0")" && pwd); R=$(cd "$D/../../.." && pwd); cd "$R"
LOCK=${RENDER_LOCK:-/tmp/vid-stills.lock}
PY=~/.local/share/uv/tools/manimgx/bin/python
flock "$LOCK" systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=3G -- env PYTHONPATH="$R" \
  $PY -m manimgx render "$D/motion.py" MotionPreview -o "$D/../build/motion_preview.mp4"
PYTHONPATH="$R" systemd-run --user --scope -q -p MemoryMax=3G -- $PY "$D/motion.py"
