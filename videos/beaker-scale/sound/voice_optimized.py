"""Voice script_optimized.md in one Gemini Puck request and verify transcript with Vosk.

    PYTHONPATH=/home/sachin/Projects/animations ~/.local/share/uv/tools/manimgx/bin/python \
        videos/beaker-scale/sound/voice_optimized.py
"""
from __future__ import annotations

import base64
import difflib
import json
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import vosk

from kit import ffmpeg, script
from kit import gemini_voice as G
from kit.narrate import write_wav

VD = Path(__file__).resolve().parents[1]
SCRIPT_PATH = VD / "script" / "script_optimized.md"
OUT_DIR = VD / "sound" / "audition" / "Puck_optimized"
MODEL = "gemini-3.8-flash-tts"
VOICE = "Puck"

STYLE = (
    "A warm, curious friend sitting across a kitchen table, casually sharing a cool trick they just figured out. "
    "Open the first sentence ('Dip your finger into a glass of water on a kitchen scale.') with crisp, engaged, "
    "natural spoken energy — never sing-song, and never hyped or over-excited. Keep a relaxed, grounded, "
    "conversational tone at about 165 words a minute throughout, never rushed and never sounding like an announcer. "
    "Let emphasis fall naturally on the meaning of each sentence, never punching prepositions or helper words. "
    "Ask the questions with genuine curiosity, and leave a real pause at each <short pause> and <long pause> so the listener can guess. "
    "End with a friendly, playful challenge, leaving the final question hanging naturally. "
    "Read every word exactly as written, nothing added or skipped."
)


def _plain(t: str) -> str:
    t = re.sub(r"/\d*\.?\d*", " ", t).replace("[", "").replace("]", "")
    return re.sub(r"\s+", " ", t).strip()


def text() -> str:
    s = script.parse(SCRIPT_PATH)
    assert "—" not in SCRIPT_PATH.read_text() and "–" not in SCRIPT_PATH.read_text(), "Em-dashes forbidden in script!"
    raw_lines = SCRIPT_PATH.read_text().splitlines()
    lines = []
    for b in s.beats.values():
        raw = next(l for l in raw_lines if l.startswith("VO:") and _plain(l[3:]) == b.text)
        t = re.sub(r"/0\.[7-9]\d*", " <long pause> ", raw[3:])
        t = re.sub(r"/0\.\d+", " <short pause> ", t)
        t = _plain(t.replace("<short pause>", "\0").replace("<long pause>", "\1"))
        t = t.replace("\0", "<short pause>").replace("\1", "<long pause>")
        lines.append(t)
    return "\n".join(lines)


def send() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    resp_path = OUT_DIR / "response.json"
    wav_path = OUT_DIR / "take.wav"
    spoken_text = text()

    if resp_path.exists() and wav_path.exists():
        print(f"{VOICE}: already voiced -> {wav_path}")
        return wav_path

    body = {
        "contents": [{"role": "user", "parts": [{"text": spoken_text, "speech_metadata": {"style": STYLE}}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()},
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{VOICE}: HTTP {e.code}: {e.read().decode(errors='replace')[:400]}")

    resp_path.write_bytes(raw)
    data = json.loads(raw)
    x = np.concatenate([
        G._to48k(base64.b64decode(p["inlineData"]["data"]))
        for p in data["candidates"][0]["content"]["parts"]
        if "inlineData" in p
    ])
    write_wav(wav_path, x)
    dur = len(x) / 48000
    words = len(re.sub(r"<[^>]+>", " ", spoken_text).split())
    print(f"{VOICE}: {dur:.1f} s, {words / dur * 60:.0f} wpm -> {wav_path}")
    return wav_path


def check_transcript(wav_path: Path) -> int:
    vosk.SetLogLevel(-1)
    model = vosk.Model(str(VD.parents[1] / "library" / "models" / "vosk-model-small-en-us-0.15"))
    pcm = subprocess.run(
        [ffmpeg(), "-v", "error", "-i", str(wav_path), "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    rec = vosk.KaldiRecognizer(model, 16000)
    out = []
    for i in range(0, len(pcm), 8000):
        if rec.AcceptWaveform(pcm[i:i + 8000]):
            out.append(json.loads(rec.Result())["text"])
    out.append(json.loads(rec.FinalResult())["text"])
    heard = " ".join(out).split()
    want = re.sub(r"[^a-z' ]", " ", re.sub(r"<[^>]+>", " ", text()).lower()).split()
    bad = 0
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, want, heard, autojunk=False).get_opcodes():
        if op != "equal":
            print(f"  DIFF ({op}): script=[{' '.join(want[a1:a2])}] | heard=[{' '.join(heard[b1:b2])}]")
        if op == "insert" and b2 - b1 >= 3 or op == "replace" and (b2 - b1) - (a2 - a1) >= 3:
            print("EXTRA:", " ".join(heard[b1:b2]), "| script:", " ".join(want[a1:a2]))
        if op in ("delete", "replace") and (a2 - a1) - (b2 - b1) >= 3:
            bad += 1
            print("MISSING:", " ".join(want[a1:a2]), "| heard:", " ".join(heard[b1:b2]))
    print(f"script {len(want)} words, heard {len(heard)}: {'FAIL' if bad else 'OK'}")
    return bad


if __name__ == "__main__":
    wav = send()
    check_transcript(wav)
