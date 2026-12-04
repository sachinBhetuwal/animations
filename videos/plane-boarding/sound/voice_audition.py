"""Audition quick, energetic Gemini voices on the whole draft-2 script: one request per voice.

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/sound/voice_audition.py check
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/sound/voice_audition.py send Puck Fenrir ...

Each take: sound/audition/<Voice>/response.json + take.wav (never re-sent if present).
"""

from __future__ import annotations

import base64
import json
import re
import sys
import urllib.error
import urllib.request

from kit import cli, script
from kit import gemini_voice as G
from kit.narrate import write_wav

SLUG = "plane-boarding"
VD = cli.project(SLUG)[0]
OUT = VD / "sound" / "audition"
MODEL = "gemini-3.8-flash-tts"

STYLE = ("Fast, high-energy YouTube Shorts creator telling a friend something wild they just found out. "
         "Quick, punchy and continuous, about 180 words a minute, conversational, never a narrator or "
         "documentary voice. No long pauses: only a short beat before 'And random order finished first' and before "
         "'It's the order'. Stress the capitalised words.")

STRESS = {"random order finished first": "RANDOM order finished FIRST", "twice as fast": "TWICE as fast", "It's the order": "It's the ORDER",
          "one aisle": "ONE aisle", "same few rows": "SAME few rows"}


def text() -> str:
    s = script.parse(VD / "script" / "script.md")
    lines = []
    for b in s.beats.values():
        raw = next(l for l in (VD / "script" / "script.md").read_text().splitlines()
                   if l.startswith("VO:") and _plain(l[3:]) == b.text)
        t = re.sub(r"/0\.\d+", " <short pause> ", raw[3:])
        t = _plain(t.replace("<short pause>", "\0")).replace("\0", "<short pause>")
        lines.append(t)
    out = "\n".join(lines)
    for k, v in STRESS.items():
        out = out.replace(k, v)
    return out


def _plain(t: str) -> str:
    t = re.sub(r"/\d*\.?\d*", " ", t).replace("[", "").replace("]", "")
    return re.sub(r"\s+", " ", t).strip()


def send(voice: str) -> None:
    d = OUT / voice
    if (d / "response.json").exists():
        print(f"{voice}: already voiced"); return
    d.mkdir(parents=True, exist_ok=True)
    body = {"contents": [{"role": "user", "parts": [{"text": text(), "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        print(f"{voice}: HTTP {e.code}: {e.read().decode(errors='replace')[:400]}"); return
    (d / "response.json").write_bytes(raw)
    data = json.loads(raw)
    import numpy as np
    x = np.concatenate([G._to48k(base64.b64decode(p["inlineData"]["data"]))
                        for p in data["candidates"][0]["content"]["parts"] if "inlineData" in p])
    write_wav(d / "take.wav", x)
    words = len(re.sub(r"<[^>]+>", " ", text()).split())
    print(f"{voice}: {len(x) / 48000:.1f} s, {words / (len(x) / 48000) * 60:.0f} wpm -> {d / 'take.wav'}")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        print(text())
    else:
        for v in sys.argv[2:]:
            send(v)
