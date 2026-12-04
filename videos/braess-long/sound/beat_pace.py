"""Per-beat pace of the Gemini take: Vosk word times aligned to script words.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/beat_pace.py
"""
import difflib, importlib.util, json, re, subprocess, sys
from pathlib import Path
import vosk
from kit import ffmpeg
VD = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("va", VD / "sound/voice_take.py")
va = importlib.util.module_from_spec(spec); spec.loader.exec_module(va)
vosk.SetLogLevel(-1)
m = vosk.Model(str(VD.parents[1] / "library/models/vosk-model-small-en-us-0.15"))
norm = lambda t: re.sub(r"[^a-z' ]", " ", re.sub(r"<[^>]+>", " ", t).lower()).split()
rows, off = [], 0.0
for h in va.HALVES:
    wav = VD / "sound/take" / h / "take.wav"
    pcm = subprocess.run([ffmpeg(), "-v", "error", "-i", str(wav), "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    r = vosk.KaldiRecognizer(m, 16000); r.SetWords(True); ws = []
    for i in range(0, len(pcm), 8000):
        if r.AcceptWaveform(pcm[i:i + 8000]): ws += json.loads(r.Result()).get("result", [])
    ws += json.loads(r.FinalResult()).get("result", [])
    heard = [w["word"] for w in ws]
    lines = va.text(h).split("\n"); bs = va.beats(h)
    want, owner = [], []
    for k, l in enumerate(lines):
        t = norm(l); want += t; owner += [k] * len(t)
    amap = {}
    for a, b, n in difflib.SequenceMatcher(None, want, heard, autojunk=False).get_matching_blocks():
        for j in range(n): amap[a + j] = b + j
    for k, b in enumerate(bs):
        idx = [amap[i] for i in range(len(want)) if owner[i] == k and i in amap]
        s, e = ws[min(idx)]["start"], ws[max(idx)]["end"]
        n = len(norm(lines[k]))
        rows.append((b.id, off + s, off + e, n, n / (e - s) * 60))
    off += len(pcm) / 32000 + 0.8
for bid, s, e, n, w in rows:
    print(f"{bid}  {int(s // 60)}:{s % 60:04.1f}-{int(e // 60)}:{e % 60:04.1f}  {n:3d} words  {w:4.0f} wpm{'  FAST' if w > 200 else ''}")
