"""The final voice: the whole script in one Gemini Puck request (standard pace, no stretch).

    PY=~/.local/share/uv/tools/manimgx/bin/python
    PYTHONPATH=. $PY videos/sun-black-hole/sound/puck.py check   # print the text sent
    PYTHONPATH=. $PY videos/sun-black-hole/sound/puck.py send    # one request (never re-sent if present)
    PYTHONPATH=. $PY videos/sun-black-hole/sound/puck.py time    # words vs script; sound/voice.wav + timings

`time` only ever adds silence between lines (the guess hold and room for the gags).
"""

from __future__ import annotations

import base64
import difflib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

from kit import audio as A
from kit import gemini_voice as G
from kit.narrate import _loudness, _norm, write_wav

from draft_voice import VD, beats

D = VD / "sound" / "audition" / "Puck"
MODEL = "gemini-3.8-flash-tts"

STYLE = ("A friendly YouTube Shorts creator casually telling a friend something fun they just found out. "
         "Playful, warm and lively, at a NORMAL, relaxed conversational speed, never rushed. "
         "'and then us, right?' is a real question, left hanging. After a beat, 'Nope.' is short, cheeky and punchy. "
         "'Me too.' is dry and funny. 'Nah.' is relaxed and amused. "
         "Read every word exactly as written, nothing added or skipped. Stress the capitalised words.")

STRESS = {"don't suck.": "don't SUCK.", "just pull,": "just PULL,", "plain old gravity": "plain OLD gravity", "got tiny.": "got TINY."}
PAUSES = {"B01.2": " <long pause>", "B02.1": " <short pause>", "B02.2": " <short pause>"}

# least silence after each line (s)
GAP = {"B01.1": 0.2, "B01.2": 1.0, "B02.1": 0.55, "B02.2": 0.85, "B03.1": 0.25, "B03.2": 0.4, "B03.3": 0.35, "B04.1": 0.7}
TAIL = 1.35  # after the last word, for the page that slides back to frame 0


def text() -> str:
    out = "\n".join(t + PAUSES.get(bid, "") for bid, t in beats())
    for a, b in STRESS.items():
        assert a in out, a
        out = out.replace(a, b)
    return out


def send() -> None:
    if (D / "response.json").exists():
        print("already voiced:", D)
        return
    D.mkdir(parents=True, exist_ok=True)
    body = {"contents": [{"role": "user", "parts": [{"text": text(), "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Puck"}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode(errors='replace')[:600]}")
    (D / "response.json").write_bytes(raw)
    parts = json.loads(raw)["candidates"][0]["content"]["parts"]
    x = np.concatenate([G._to48k(base64.b64decode(p["inlineData"]["data"])) for p in parts if "inlineData" in p])
    write_wav(D / "take.wav", x)
    n = sum(len(t.split()) for _, t in beats())
    print(f"{len(x) / A.RATE:.1f} s, {n / (len(x) / A.RATE) * 60:.0f} wpm -> {D / 'take.wav'}")


def envelope(x, hop=240):
    """RMS in dB per 5 ms."""
    p = np.concatenate([[0.0], np.cumsum(np.pad(x, (hop, 3 * hop)).astype(float) ** 2)])
    i = np.arange(0, len(x), hop)
    return 10 * np.log10((p[i + 3 * hop] - p[i]) / (3 * hop) + 1e-12)


def timing() -> None:
    x, sr = sf.read(D / "take.wav", dtype="float32")
    assert sr == A.RATE
    lines = list(beats())
    tokens = [t.split() for _, t in lines]
    flat = [t for ts in tokens for t in ts]

    want = [_norm(t) for t in flat]
    heard = [w for w, _, _ in G.recognise(x)]
    diff = [(op, " ".join(want[a:b]), " ".join(heard[c:d])) for op, a, b, c, d in
            difflib.SequenceMatcher(None, want, [_norm(w) for w in heard], autojunk=False).get_opcodes() if op != "equal"]
    print("heard:", " ".join(heard))
    for op, w_, h_ in diff:
        print(f"  {op}: script [{w_}] heard [{h_}]")

    spans = [list(s) if s else None for s in G.vosk_align(flat, x)]
    assert all(spans), [t for t, s in zip(flat, spans) if not s]
    db = envelope(x)
    floor = np.percentile(db, 95) - 38

    # between lines: find the real silence at each boundary and widen it where needed
    cuts, i = [], 0
    for k, (bid, _) in enumerate(lines[:-1]):
        i += len(tokens[k])
        lo, hi = max(spans[i - 1][1] - 0.25, spans[i - 1][0] + 0.05), min(spans[i][0] + 0.25, spans[i][1] - 0.05)
        a, b = int(lo * 200), max(int(hi * 200), int(lo * 200) + 2)
        quiet, run, best = db[a:b] < floor, None, None
        for j, q in enumerate(np.append(quiet, False)):
            if q and run is None:
                run = j
            elif not q and run is not None:
                if best is None or j - run > best[1] - best[0]:
                    best = (run, j)
                run = None
        if best:
            have, at = (best[1] - best[0]) / 200, (a + (best[0] + best[1]) / 2) / 200
        else:
            have, at = 0.0, (a + int(np.argmin(db[a:b]))) / 200
        add = max(GAP[bid] - have, 0.0)
        cuts.append((at, add, i))
        print(f"{bid}: silence after {have:.2f} s, adding {add:.2f} s at {at:.2f}")

    loud = np.flatnonzero(db > floor)
    end = (loud[-1] + 1) / 200
    y, last = [], 0
    ramp = int(0.008 * A.RATE)
    for at, add, _ in cuts:
        piece = x[last:int(at * A.RATE)].copy()
        if add > 0:
            piece[-ramp:] *= np.linspace(1, 0, ramp)
        if y and len(y[-1]):
            piece[:ramp] *= np.linspace(0, 1, ramp)
        y += [piece, np.zeros(int(add * A.RATE), np.float32)]
        last = int(at * A.RATE)
    tail = x[last:int(min(end + 0.05, len(x) / A.RATE) * A.RATE)].copy()
    y += [tail, np.zeros(int((TAIL - 0.05) * A.RATE), np.float32)]
    y = _loudness(np.concatenate(y), -16.0)
    write_wav(VD / "sound" / "voice.wav", y)

    def shift(t, index):
        return t + sum(add for _, add, first in cuts if index >= first)

    out, i, starts = {}, 0, [0.0] + [at + sum(a for _, a, _ in cuts[:k]) for k, (at, _, _) in enumerate(cuts)]
    length = len(y) / A.RATE
    for k, (bid, txt) in enumerate(lines):
        words = []
        for token in tokens[k]:
            words.append([token, round(shift(spans[i][0], i), 3), round(shift(spans[i][1], i), 3)])
            i += 1
        stop = starts[k + 1] if k + 1 < len(lines) else length
        out[bid] = {"start": round(starts[k], 3), "end": round(stop, 3), "text": txt, "words": words}
        print(bid, f"{starts[k]:6.2f}-{stop:6.2f}", " ".join(f"{w}@{a:.2f}" for w, a, _ in words))
    (VD / "board" / "timings.json").write_text(json.dumps({"length": round(length, 3), "voiced": True, "audio": "voice.wav", "beats": out}, indent=1))
    spoken = end - spans[0][0]
    print(f"length {length:.2f} s; as read {len(flat) / spoken * 60:.0f} wpm")


if __name__ == "__main__":
    {"check": lambda: print(text()), "send": send, "time": timing}[sys.argv[1]]()
