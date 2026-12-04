"""B01.3 without its spoiler (user 2026-11-30: the intro said cutting the string makes the weight
rise, which gives away B06.4's guess). The new line ends at "...two springs." Its voice is the
approved take's B01.3 clip trimmed after "springs" (no Gemini request), stored in the scene voice
cache under the new text so S01 picks it up like any cached beat.

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/trim_b013.py
"""
import io
import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from manimgx._engine import digest
from manimgx.audio.sound import _identity

from kit import script
from kit.cli import base_voice

VD = Path(__file__).resolve().parents[1]
VOICE_DIR = VD / "scenes" / "voice"
OLD = VOICE_DIR / "so-by-the-end-of-this-video-you-ll-see-w-65466d4e85"

beat = script.parse(VD / "script" / "script.md").beats["B01.3"]
voice = beat.voice(base_voice(VD.name))
text = beat.text
rec = json.loads(OLD.with_suffix(".json").read_text())
x, sr = sf.read(OLD.with_suffix(".wav"), dtype="float32")
words = rec["words"]
# 'springs' trimmed off mid-sentence sounded cut off (user): keep B01.3 up to '...hanging from' and
# splice in 'two springs.' from B06.1 ('A weight, hanging from two springs.'), said as a sentence end
END = next(p for p in VOICE_DIR.glob("now-you-might-think-this-is-about-traffi-*.json"))
rec6 = json.loads(END.read_text())
x6, sr6 = sf.read(END.with_suffix(".wav"), dtype="float32")
assert sr6 == sr


def quiet_point(sig, t, span=0.05):
    """The quietest 5 ms within `span` of time t (a clean place to cut between words)."""
    mono = sig if sig.ndim == 1 else sig.mean(1)
    i0, i1 = int((t - span) * sr), int((t + span) * sr)
    hop = int(0.005 * sr)
    e = [np.sum(mono[i:i + hop] ** 2) for i in range(i0, i1, hop)]
    return i0 + hop * int(np.argmin(e))


# B01.3 = 'So by the end of this video,' + 'I'll show you the same trick in a weight hanging from' (both
# from the approved B01.3 clip) + B06.1's sentence-final 'two springs.'
def piece(sig, ws, i0, i1, t_from, t_to):
    """Samples from the quiet point before word i0 (or t_from) to the one before word i1 (or t_to)."""
    a_ = quiet_point(sig, ws[i0][1]) if t_from is None else int(t_from * sr)
    b_ = quiet_point(sig, ws[i1][1]) if t_to is None else int(t_to * sr)
    return a_, b_


fade = int(0.012 * sr)


def faded(seg, inn=True, out=True):
    seg = seg.copy()
    r = np.linspace(0, 1, fade)
    if inn:
        seg[:fade] *= r
    if out:
        seg[-fade:] *= 1 - r
    return seg


i_ill = next(i for i, w in enumerate(words) if w[0] == "I'll")
i_two = next(i for i, w in enumerate(words) if w[0] == "two")
a1 = quiet_point(x, words[6][2] + 0.03)  # after 'video,'
s2, e2 = quiet_point(x, words[i_ill][1]), quiet_point(x, words[i_two][1])
w6 = rec6["words"]
j = len(w6) - 2  # 'two' in B06.1
s3, e3 = quiet_point(x6, w6[j][1]), min(len(x6), int((w6[-1][2] + 0.25) * sr))
gap = int(0.28 * sr)
tail = faded(x6[s3:e3], out=False)
f = int(0.08 * sr)
tail[-f:] *= np.linspace(1, 0, f)
y = np.concatenate([faded(x[:a1], inn=False), np.zeros(gap, np.float32), faded(x[s2:e2]), tail,
                    np.zeros(int(0.12 * sr), np.float32)])
buf = io.BytesIO()
sf.write(buf, y, sr, format="WAV", subtype="FLOAT")
data = buf.getvalue()
t2 = a1 / sr + gap / sr  # where piece 2 starts in the new clip
t3 = t2 + (e2 - s2) / sr
new_words = ([list(w) for w in words[:7]]
             + [[w[0], w[1] - s2 / sr + t2, w[2] - s2 / sr + t2] for w in words[i_ill:i_two]]
             + [[w[0], w[1] - s3 / sr + t3, w[2] - s3 / sr + t3] for w in w6[j:]])
assert [w[0].lower().strip(".,") for w in new_words] == [t.lower().strip(".,") for t in text.split()], (new_words, text)

identity = _identity(voice)
key = f"{digest(identity.encode(), b'\0', text.encode()):016x}"
slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]
stem = VOICE_DIR / f"{slug}-{key[:10]}"
stem.with_suffix(".wav").write_bytes(data)
stem.with_suffix(".json").write_text(json.dumps(
    {"text": text, "voice": identity, "suffix": ".wav", "audio": f"{digest(data):016x}",
     "edit": rec.get("edit", {}), "words": new_words}, indent=1) + "\n", encoding="utf-8")
print(stem, round(len(y) / sr, 2), "s (was", round(len(x) / sr, 2), "s)")
