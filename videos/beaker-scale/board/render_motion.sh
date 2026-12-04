#!/bin/bash
# Render the hook preview under the workspace render lock, then captions + filmstrip.
cd "$(dirname "$0")/../../.."
export PYTHONPATH="$PWD" GEMINI_API_KEY=blocked
PY=~/.local/share/uv/tools/manimgx/bin/python
$PY - <<'PYEOF'
import subprocess, sys, os
from kit.build import render_lock
py = sys.executable
with render_lock("beaker-scale motion preview", polite=True):
    subprocess.run(["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=7G", "-p", "MemorySwapMax=3G", "--",
                    py, "-m", "manimgx", "render", "videos/beaker-scale/board/motion.py", "MotionPreview",
                    "-o", "videos/beaker-scale/build/motion_preview.mp4"], check=True)
    subprocess.run([py, "videos/beaker-scale/board/motion.py"], check=True)
PYEOF
