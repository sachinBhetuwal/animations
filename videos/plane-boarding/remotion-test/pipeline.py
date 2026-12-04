"""Run the kit's QA / delivery on this Remotion-built video. kit.mix.timeline normally reads the
ManimGX scene beat logs; here the voice timeline is board/beat_timings.json (70.0 s).
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/remotion-test/pipeline.py qa <video.mp4>
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/remotion-test/pipeline.py deliver
"""
import json
import sys
from pathlib import Path

VDIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VDIR))
from kit import mix  # noqa: E402

BEATS = json.load(open(VDIR / "board" / "beat_timings.json"))
mix.timeline = lambda vdir, profile: ([{**b, "scene": "remotion"} for b in BEATS], 70.0)

cmd = sys.argv[1]
if cmd == "qa":
    from kit import qa
    rep = qa.run("plane-boarding", "final", sys.argv[2])
    print("blockers:", rep["blockers"] or "none")
elif cmd == "deliver":
    from kit import deliver
    deliver.run("plane-boarding")
