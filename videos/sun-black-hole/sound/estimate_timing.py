"""Silent timing: board/timings.json estimated from the script at Puck's pace (no voice request).

draft_voice.py (or the final take) writes the same file with real word times; run it only once
the wording has passed the narrative audit.
"""

from __future__ import annotations

import json
import re

from draft_voice import PAUSE, VD, beats

PUNCT = {"...": 0.3, ".": 0.26, "?": 0.22, ",": 0.14}


def main():
    out, t = {}, 0.0
    for bid, text in beats():
        start, words, tokens = t, [], text.split()
        for i, token in enumerate(tokens):
            dur = min(0.09 + 0.036 * len(re.sub(r"\W", "", token)), 0.46)
            words.append([token, round(t, 3), round(t + dur, 3)])
            t += dur
            if i < len(tokens) - 1:
                t += next((p for end, p in PUNCT.items() if token.endswith(end)), 0.0)
        t += PAUSE[bid] + 0.12
        out[bid] = {"start": round(start, 3), "end": round(t, 3), "text": text, "words": words}
        print(bid, f"{start:.2f}-{t:.2f}", text)
    (VD / "board" / "timings.json").write_text(json.dumps({"length": round(t, 3), "voiced": False, "beats": out}, indent=1))


if __name__ == "__main__":
    main()
