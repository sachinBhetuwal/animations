"""Gemini Puck take of the braess-long script, in two halves (one request each).

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/voice_take.py check [a|b]
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/voice_take.py send a b
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/voice_take.py join

Half a = S01-S05 (the town), half b = S06-S09 (springs, cities, end). Each half:
sound/take/<half>/response.json + take.wav, never re-sent if present. `join` writes
build/readthrough_gemini.wav (halves with a 0.8 s gap) and prints per-beat-free totals.
Pace: user wants exciting but NOT fast (about 160-170 wpm; the boarding take at ~240 was too fast,
and moon-leaving asked for 160 and got ~212), so the style asks for ~150.
"""

from __future__ import annotations

import base64
import json
import re
import sys
import urllib.error
import urllib.request

import numpy as np

from kit import cli, script
from kit import gemini_voice as G
from kit.narrate import write_wav

SLUG = "braess-long"
VD = cli.project(SLUG)[0]
OUT = VD / "sound" / "take"
MODEL = "gemini-3.8-flash-tts"
VOICE = "Puck"
HALVES = {"a": ("S01", "S02", "S03", "S04", "S05"), "b": ("S06", "S07", "S08", "S09")}

STYLE = ("An excited, curious YouTube explainer telling a friend about something genuinely weird they just "
         "figured out, in a long video, not a Short. Energy and warmth come from the voice, NOT from speed: "
         "speak at an unhurried, relaxed pace of about 150 words a minute, like a good storyteller, never "
         "rushed. Take a natural breath between sentences. Pause properly at each <short pause> and "
         "<long pause>, and after each question the listener is meant to answer in their head. Slow down "
         "a little on the big reveals. Read every word exactly as written, nothing added or skipped. "
         "Stress the capitalised words.")

SAY = {"Braess's": "Bress's", "Braess": "Bress", "Dietrich": "Deetrich"}  # verbatim reader: respell in text
STRESS = {"It's slower.": "It's SLOWER.", "not for long": "NOT for long", "It rises.": "It RISES.",
          "Close the shortcut.": "CLOSE the shortcut.", "who's going first?": "who's going FIRST?",
          "it never came": "it NEVER came", "one road less": "one road LESS"}


def beats(half: str):
    s = script.parse(VD / "script" / "script.md")
    return [b for bid, b in s.beats.items() if f"S{bid[1:3]}" in HALVES[half]]


def text(half: str) -> str:
    raw_lines = (VD / "script" / "script.md").read_text().splitlines()
    lines = []
    for b in beats(half):
        raw = next(l for l in raw_lines if l.startswith("VO:") and _plain(l[3:]) == b.text)
        t = re.sub(r"/(0\.[6-9]|1\.\d)", "\0L", raw[3:])
        t = re.sub(r"/0\.\d+", "\0S", t)
        t = _plain(t).replace("\0L", " <long pause> ").replace("\0S", " <short pause> ")
        lines.append(re.sub(r"\s+", " ", t).strip())
    out = "\n".join(lines)
    for k, v in {**STRESS, **SAY}.items():
        out = out.replace(k, v)
    return out


def _plain(t: str) -> str:
    t = re.sub(r"/\d*\.?\d*", " ", t).replace("[", "").replace("]", "")
    return re.sub(r"\s+", " ", t).strip()


def words(half: str) -> int:
    return len(re.sub(r"<[^>]+>", " ", text(half)).split())


def send(half: str) -> None:
    d = OUT / half
    if (d / "response.json").exists():
        print(f"{half}: already voiced"); return
    d.mkdir(parents=True, exist_ok=True)
    body = {"contents": [{"role": "user", "parts": [{"text": text(half), "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        print(f"{half}: HTTP {e.code}: {e.read().decode(errors='replace')[:400]}"); return
    (d / "response.json").write_bytes(raw)
    data = json.loads(raw)
    x = np.concatenate([G._to48k(base64.b64decode(p["inlineData"]["data"]))
                        for p in data["candidates"][0]["content"]["parts"] if "inlineData" in p])
    write_wav(d / "take.wav", x)
    print(f"{half}: {len(x) / 48000:.1f} s, {words(half) / (len(x) / 48000) * 60:.0f} wpm -> {d / 'take.wav'}")


def join() -> None:
    import soundfile as sf
    parts = [sf.read(OUT / h / "take.wav")[0] for h in HALVES]
    gap = np.zeros((int(0.8 * 48000),) + parts[0].shape[1:])
    x = np.concatenate([parts[0], gap, parts[1]])
    write_wav(VD / "build" / "readthrough_gemini.wav", x)
    n = sum(words(h) for h in HALVES)
    print(f"joined {len(x) / 48000:.1f} s ({len(x) / 48000 / 60:.2f} min), {n} words, {n / (len(x) / 48000) * 60:.0f} wpm")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check":
        for h in sys.argv[2:] or HALVES:
            print(f"--- {h}: {words(h)} words\n{text(h)}\n")
    elif cmd == "send":
        for h in sys.argv[2:]:
            send(h)
    elif cmd == "join":
        join()
