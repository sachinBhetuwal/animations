"""Glass captions on the re-cut (new voice words) -> build/recut/captioned.mp4 (1080x1920) + captions.srt.

    systemd-run --user --scope -q -p MemoryMax=3G -- env PYTHONPATH=. $PY videos/moon-leaving/recut/captions.py
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(HERE), str(VD)]
from kit import caption_layer as CL  # noqa: E402
from kit.captions import chunks  # noqa: E402
from types import SimpleNamespace  # noqa: E402
import recut as RC  # noqa: E402

spec = importlib.util.spec_from_file_location("look", VD / "look.py")
look = importlib.util.module_from_spec(spec); spec.loader.exec_module(look)
beats = [{"beat": k, **v} for k, v in RC.NEW.items()]
out = VD / "build/recut"
CL.overlay(out / "mixed.mp4", out / "captioned.mp4", beats, look.LOOK, CL.settings(VD).get("keywords", []), 30)


def ts(t):
    ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


lines = []
for b in beats:
    ws = [SimpleNamespace(text=w[0], start=w[1], end=w[2]) for w in b["words"]]
    lines += [(c[0].start, c[-1].end, " ".join(w.text for w in c)) for c in chunks(ws, look.LOOK.captions)]
(out / "captions.srt").write_text("".join(f"{i}\n{ts(a)} --> {ts(e)}\n{t}\n\n" for i, (a, e, t) in enumerate(sorted(lines), 1)))
print(out / "captioned.mp4")
