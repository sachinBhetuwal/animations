"""Audition quick, energetic Gemini voices on the whole phantom-jam script: one request per voice.

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/sound/voice_audition.py check
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/sound/voice_audition.py send Puck Fenrir ...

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

SLUG = "phantom-jam"
VD = cli.project(SLUG)[0]
OUT = VD / "sound" / "audition"
MODEL = "gemini-3.8-flash-tts"

STYLE = ("A friendly, curious YouTube Shorts creator telling a friend something surprising they just found out. "
         "Warm and lively, but at a NORMAL, relaxed conversational speed: about 160 words a minute, never rushed. "
         "Natural breaths between sentences; a short beat after the guess question ending 'does the whole circle stop?', "
         "before 'It jams', before 'It tips', and before the last question 'So who caused the jam?'. "
         "Read every word exactly as written, nothing added or skipped. Stress the capitalised words.")

STRESS = {"It jams.": "It JAMS.", "It tips.": "It TIPS.", "about two metres": "about two METRES",
          "the whole circle did.": "the whole circle DID.", "bit by bit": "BIT by BIT",
          "the same tap grows into a jam": "the SAME tap GROWS into a jam"}

# Numbers spelled so the voice and take_check agree (captions keep digits).
SAY = {"25": "twenty-five", "30": "thirty", "7:40": "seven forty", "7:50": "seven fifty"}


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
    for k, v in SAY.items():
        out = re.sub(rf"(?<![\\d:]){re.escape(k)}(?![\\d:])", v, out)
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
