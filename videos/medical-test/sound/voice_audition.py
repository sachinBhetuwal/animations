"""Audition quick, energetic Gemini voices on the whole medical-test script: one request per voice.

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/medical-test/sound/voice_audition.py check
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/medical-test/sound/voice_audition.py send Puck Fenrir ...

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

SLUG = "medical-test"
VD = cli.project(SLUG)[0]
OUT = VD / "sound" / "audition"
MODEL = "gemini-3.8-flash-tts"

STYLE = ("A friendly, curious YouTube Shorts creator telling a friend something surprising they just found out. "
         "Warm, lively and energetic, at a brisk conversational speed, about 210 words a minute, with no dead air between sentences, but every word clear. "
         "The first line is a bit worrying, said directly to the listener. 'So you've almost certainly got it, right?' invites agreement. "
         "A real beat after the guess '...half, or under ten percent?' and before 'So here, your chance isn't ninety nine percent.' "
         "'But look at everyone else.' is the turn. Only short breaths between sentences. Read every word exactly as written, "
         "nothing added or skipped. Stress the capitalised words.")

# numbers spelled for the voice; captions keep the digits
SAY = {"1 in 1,000": "one in a thousand", "1,000": "a thousand", "99 people in 100": "ninety nine people in a hundred",
       "1 in 100": "one in a hundred", "1 in 11": "one in eleven", "99%": "ninety nine percent", "10%": "ten percent",
       "90%": "ninety percent", "9%": "nine percent", "10 healthy": "ten healthy", "11 people": "eleven people"}
STRESS = {"But look at everyone else": "But look at EVERYONE else", "only about one is actually sick": "only about ONE is actually sick",
          "It's about nine percent": "It's about NINE percent", "how rare is this": "how RARE is this"}


def text() -> str:
    s = script.parse(VD / "script" / "script.md")
    lines = []
    for b in s.beats.values():
        raw = next(l for l in (VD / "script" / "script.md").read_text().splitlines()
                   if l.startswith("VO:") and _plain(l[3:]) == b.text)
        t = re.sub(r"/0\.[6-9]\d*", " <long pause> ", raw[3:])
        t = re.sub(r"/0\.\d+", " <short pause> ", t)
        t = _plain(t.replace("<short pause>", "\0").replace("<long pause>", "\1")).replace("\0", "<short pause>").replace("\1", "<long pause>")
        lines.append(t)
    out = "\n".join(lines)
    out = out.replace("nearly 1,000", "nearly a thousand")
    for k, v in SAY.items():
        out = out.replace(k, v)
    for k, v in STRESS.items():
        assert k in out, k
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
