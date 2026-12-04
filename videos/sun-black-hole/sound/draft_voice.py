"""Free drafting voice (edge-tts) with word timings: sound/draft.wav + board/timings.json.

The animation (board/film.py) reads only the timings, so the final voice drops in later by
writing the same two files.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

VD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(VD.parent.parent))

from kit import audio as A  # noqa: E402
from kit.narrate import EdgeVoice, write_wav  # noqa: E402

# silence after each beat (s): the guess hold, and room for the two gags to land
PAUSE = {"B01.1": 0.15, "B01.2": 1.0, "B02.1": 0.7, "B02.2": 0.85, "B03.1": 0.25, "B03.2": 0.45, "B03.3": 0.35, "B04.1": 0.9, "B04.2": 1.4}


def beats():
    """(id, spoken text) from script.md's VO lines; pause marks are dropped."""
    bid = None
    for ln in (VD / "script" / "script.md").read_text().split("\n"):
        if ln.startswith("### "):
            bid = ln[4:].strip()
        if ln.startswith("VO:"):
            yield bid, re.sub(r"\s*/[\d.]*", "", ln[3:]).replace("[", "").replace("]", "").strip()


def main():
    voice = EdgeVoice(rate=8)
    parts, out, t = [], {}, 0.0
    for bid, text in beats():
        x, words = voice.render(text)
        pause = PAUSE[bid]
        x = np.concatenate([x, np.zeros(int(pause * A.RATE), np.float32)])
        out[bid] = {"start": t, "end": t + len(x) / A.RATE, "text": text, "words": [[w, a + t, b + t] for w, a, b in words]}
        parts.append(x)
        t += len(x) / A.RATE
        print(bid, f"{out[bid]['start']:.2f}-{t:.2f}", text)
    write_wav(VD / "sound" / "draft.wav", np.concatenate(parts))
    (VD / "board" / "timings.json").write_text(json.dumps({"length": t, "voiced": True, "beats": out}, indent=1))


if __name__ == "__main__":
    main()
