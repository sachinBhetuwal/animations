"""Check a Gemini take says every script word (Gemini can skip whole lines).

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/medical-test/sound/take_check.py [take.wav]
"""
import difflib, importlib.util, json, re, subprocess, sys
from pathlib import Path
import vosk
from kit import ffmpeg

VD = Path(__file__).resolve().parents[1]
take = sys.argv[1] if len(sys.argv) > 1 else str(VD / "sound/audition/Puck/take.wav")
vosk.SetLogLevel(-1)
m = vosk.Model(str(VD.parents[1] / "library/models/vosk-model-small-en-us-0.15"))
pcm = subprocess.run([ffmpeg(), "-v", "error", "-i", take, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
r = vosk.KaldiRecognizer(m, 16000); out = []
for i in range(0, len(pcm), 8000):
    if r.AcceptWaveform(pcm[i:i + 8000]): out.append(json.loads(r.Result())["text"])
out.append(json.loads(r.FinalResult())["text"])
heard = " ".join(out).split()
spec = importlib.util.spec_from_file_location("va", VD / "sound/voice_audition.py")
va = importlib.util.module_from_spec(spec); spec.loader.exec_module(va)
want = re.sub(r"[^a-z' ]", " ", re.sub(r"<[^>]+>", " ", va.text()).lower()).split()
bad = 0
for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, want, heard, autojunk=False).get_opcodes():
    if op == "insert" and b2 - b1 >= 3 or op == "replace" and (b2 - b1) - (a2 - a1) >= 3:
        print("EXTRA:", " ".join(heard[b1:b2]), "| script:", " ".join(want[a1:a2]))
    if op in ("delete", "replace") and (a2 - a1) - (b2 - b1) >= 3:
        bad += 1; print("MISSING:", " ".join(want[a1:a2]), "| heard:", " ".join(heard[b1:b2]))
for op,a1,a2,b1,b2 in difflib.SequenceMatcher(None,want,heard,autojunk=False).get_opcodes():
    if op!="equal": print(op,"| script:"," ".join(want[max(a1-2,0):a2+2]),"| heard:"," ".join(heard[max(b1-2,0):b2+2]))
print(f"script {len(want)} words, heard {len(heard)}: {'FAIL' if bad else 'OK'}")
