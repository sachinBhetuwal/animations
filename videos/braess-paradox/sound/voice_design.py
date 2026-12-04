"""Final voice for braess-paradox: the whole narration, directed for irony and surprise, in ONE request.

    PY=~/.local/share/uv/tools/manimgx/bin/python
    PYTHONPATH=. $PY videos/braess-paradox/sound/voice_design.py check   # no request: show what will be sent
    PYTHONPATH=. $PY videos/braess-paradox/sound/voice_design.py send    # the one request (never repeats)
    PYTHONPATH=. $PY videos/braess-paradox/sound/voice_design.py cut     # no request: align, cut, store beats

Copied from videos/honest-map/sound/voice_design.py. Run `send` and `cut` before any `vid
readthrough`, which would otherwise spend requests in the old layout. The words are script.md's,
unchanged; its `/0.3` marks are the shortest pause allowed there.
"""

from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request

import numpy as np

from kit import audio as A
from kit import cli, ffmpeg, script
from kit import gemini_voice as G
from kit.narrate import _norm, respell, write_wav

SLUG = "braess-paradox"
VD = cli.project(SLUG)[0]
TAKE = VD / "sound" / "voice_take_draft4"  # voice_take/ holds the approved draft 3 take

# the same opening words on every part keep one narrator; the rest is the section's colour
BASE = ("Warm, relaxed storyteller telling one friend something curious; understated and natural, "
        "never a news reader or an advert.")

PARTS: dict[str, tuple[str, str]] = {
    "S01": ("Intrigued, as if you can hardly believe it yourself: a small lift of surprise on 'got better', "
            "then an easy invitation into the story.",
            """New York once closed forty-second Street... <short pause> and traffic got BETTER. <long pause>
How can that work? <long pause>
Close one road, and the others should get more crowded. <long pause> But watch this little town. <long pause>"""),
    "S02": ("Easy and unhurried, setting the scene with your hands; plain and clear, nothing dramatic yet. "
            "Say each number clearly, and add the trip up as if counting it on your fingers.",
            """Every morning, everyone drives from home to work, and there are two ways to go. <long pause>
Each way has one narrow bridge, and one long, wide road. <long pause>
The long road always takes forty-five minutes, <short pause> however many cars use it. <long pause> A bridge is different: <short pause> the more cars, <short pause> the longer it takes. <long pause>
So drivers split up. <long pause> With half the cars on it, a bridge takes TWENTY minutes. <long pause> Twenty on the bridge, plus forty-five on the road: <short pause> your trip takes sixty-five minutes. <long pause>"""),
    "S03": ("Cheerful good news, completely sold on the new shortcut; playful and knowing when you ask the "
            "listener to choose; the last line turns dry, with a small smile in the voice.",
            """Then the city builds... a SHORTCUT, <short pause> linking one bridge to the other. <long pause> It takes almost no time to cross. <long pause>
Now you can cross one bridge, cut over, cross the other, <short pause> and SKIP the long roads. <long pause>
Even with every car in town on it, a bridge takes just FORTY minutes. <long pause> Still quicker than the forty-five minute road. <long pause> So which way would YOU go? <long pause>
You'd take the shortcut. <short pause> And so would... everyone else. <long pause>"""),
    "S04": ("The mood drops: quiet, slow and deadpan, letting each fact land; wry rather than alarmed.",
            """But look... at the bridges. <long pause>
Before, each driver crossed just one. <long pause> Now every driver crosses BOTH. <long pause>
So each bridge gets twice the cars, <short pause> and twenty minutes becomes FORTY. <long pause>
Two bridges, forty minutes each. <long pause> That sixty-five minute trip... <long pause> now takes EIGHTY. <long pause>
So why not go back to your old way? <long pause> You'd still sit forty minutes on a packed bridge, <short pause> then drive the forty-five minute road. <long pause>
That's eighty-five minutes, even slower. <long pause> So everyone picks what's quickest for them, <short pause> and everyone LOSES. <long pause>"""),
    "S05": ("Relief and quiet delight as it comes right; the final sentence slow, warm and certain, one to "
            "repeat to a friend.",
            """Now close the shortcut. <long pause> Drivers split up again, <short pause> the bridges drop to twenty minutes, <short pause> and your trip is back to sixty-five. <long pause>
It's called Bresses Paradox, <short pause> and it helps explain forty-second Street, when it closed for Earth Day. <long pause>
Sometimes, the cure for traffic is... <short pause> one road LESS."""),
}


# per-line speed fixes, decided only after listening to the take
TEMPO = 1.0
TEMPOS: dict[str, float] = {}


def tighten(x: np.ndarray, tempo: float) -> np.ndarray:
    out = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0",
                          "-af", f"atempo={tempo:.4f}", "-f", "f32le", "pipe:1"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def limit(x: np.ndarray, over_lufs: float = 15.0) -> np.ndarray:
    """Hold stray peaks to `over_lufs` dB above the beat's loudness, so every beat can be
    levelled to the same [voice] lufs (kit.narrate scales a whole beat down for one peak)."""
    import pyloudnorm as pyln

    loud = pyln.Meter(A.RATE).integrated_loudness(x.astype(float))
    ceiling = min(1.0, 10 ** ((loud + over_lufs) / 20))
    out = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0", "-af",
                          f"aresample=192000,alimiter=limit={ceiling:.4f}:attack=2:release=50:level=disabled:latency=1,"
                          f"aresample={A.RATE}", "-f", "f32le", "pipe:1"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def voice_and_beats():
    s = script.parse(VD / "script" / "script.md")
    return cli.base_voice(SLUG), s, list(s.beats.values())


def spoken(v, beat) -> list[str]:
    return [t for w in beat.text.split() for t in respell(w, v.lexicon).split()]


def check() -> None:
    """The words sent must be the script's words, section by section."""
    v, s, beats = voice_and_beats()
    assert list(PARTS) == list(s.sections), "one part per script section, in order"
    for sid, (_, text) in PARTS.items():
        said = [n for n in (_norm(t) for t in re.sub(r"<[^>]+>", " ", text).split()) if n]
        want = [n for n in (_norm(t) for b in beats if b.section == sid for t in spoken(v, b)) if n]
        assert said == want, (sid, [x for x in zip(said, want) if x[0] != x[1]][:5], len(said), len(want))


def body(v) -> dict:
    return {
        "contents": [{"role": "user", "parts": [
            {"text": text, "speech_metadata": {"style": f"{BASE} {style}"}} for style, text in PARTS.values()]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v.name}}},
        },
    }


def send() -> None:
    check()
    v, _, _ = voice_and_beats()
    if (TAKE / "response.json").exists():
        raise SystemExit(f"already voiced: {TAKE / 'response.json'} (delete it by hand to spend another request)")
    TAKE.mkdir(parents=True, exist_ok=True)
    req_body = body(v)
    (TAKE / "request.json").write_text(json.dumps(req_body, indent=1), encoding="utf-8")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{v.model}:generateContent",
        data=json.dumps(req_body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:  # no retry: the caller decides
        raise SystemExit(f"HTTP {e.code}: {e.read().decode(errors='replace')[:1500]}")
    (TAKE / "response.json").write_bytes(raw)  # saved before any parsing: the take is never lost
    data = json.loads(raw)
    cand = data["candidates"][0]
    audio = [p["inlineData"] for p in cand["content"]["parts"] if "inlineData" in p]
    print("finish:", cand.get("finishReason"), "| audio parts:", len(audio), [a.get("mimeType") for a in audio])
    print("usage:", json.dumps(data.get("usageMetadata")))
    x = take_audio()
    print(f"take: {len(x) / A.RATE:.1f} s -> {TAKE / 'take.wav'}")


def take_audio() -> np.ndarray:
    data = json.loads((TAKE / "response.json").read_bytes())
    x = np.concatenate([G._to48k(base64.b64decode(p["inlineData"]["data"]))
                        for p in data["candidates"][0]["content"]["parts"] if "inlineData" in p])
    write_wav(TAKE / "take.wav", x)
    return x


# ── cutting the take into beats ──────────────────────────────────────────────────────────


def envelope(x: np.ndarray, hop: int = 240) -> np.ndarray:
    """RMS in dB per 5 ms hop (15 ms window)."""
    w = 3 * hop
    p = np.concatenate([[0.0], np.cumsum(np.pad(x, (hop, w)).astype(float) ** 2)])
    i = np.arange(0, len(x), hop)
    return 10 * np.log10((p[i + w] - p[i]) / w + 1e-12)


def quietest(db: np.ndarray, a: float, b: float) -> float:
    i, j = int(a * 200), max(int(b * 200), int(a * 200) + 1)
    seg = db[i:j]
    return (i + int(np.argmin(seg))) / 200 if len(seg) else a


def silences(db: np.ndarray, floor: float, min_s: float) -> list[tuple[float, float]]:
    out, start = [], None
    for k, quiet in enumerate(np.append(db < floor, False)):
        if quiet and start is None:
            start = k
        elif not quiet and start is not None:
            if (k - start) / 200 >= min_s:
                out.append((start / 200, k / 200))
            start = None
    return out


def cut() -> None:
    check()
    v, _, beats = voice_and_beats()
    x = take_audio()
    tokens = [spoken(v, b) for b in beats]
    flat = [t for ts in tokens for t in ts]
    st = G.vosk_align(flat, x)
    heard = G.recognise(x)
    db = envelope(x)
    floor = np.percentile(db, 95) - 42
    quiet = silences(db, floor, 0.12)
    idx, i = [], 0
    for ts in tokens:
        idx.append((i, i + len(ts)))
        i += len(ts)
    first = [next(st[j][0] for j in range(a, b) if st[j]) for a, b in idx]
    last = [next(st[j][1] for j in range(b - 1, a - 1, -1) if st[j]) for a, b in idx]
    # between beats: the middle of the longest real silence around the aligned boundary
    cuts = [0.0]
    for k in range(len(beats) - 1):
        lo, hi = last[k] - 0.35, first[k + 1] + 0.35
        near = [(a, e) for a, e in quiet if e > lo and a < hi]
        if not near:
            raise SystemExit(f"no silence between {beats[k].id} and {beats[k + 1].id} ({last[k]:.2f}..{first[k + 1]:.2f})")
        a, e = max(near, key=lambda s: s[1] - s[0])
        cuts.append((a + e) / 2)
    cuts.append(len(x) / A.RATE)
    G.BEATS.mkdir(parents=True, exist_ok=True)
    report = []
    for k, (b, (a, e)) in enumerate(zip(beats, idx)):
        t0, t1 = cuts[k], cuts[k + 1]
        clip = x[int(t0 * A.RATE):int(t1 * A.RATE)].copy()
        sp = [[min(max(s[0], t0), t1) - t0, min(max(s[1], t0), t1) - t0] if s else None for s in st[a:e]]
        # the first and last words reach to the real onset and decay, so nothing is clipped
        cdb = envelope(clip)
        on = np.flatnonzero(cdb > floor)
        onset, offset = on[0] / 200, min(len(clip) / A.RATE, (on[-1] + 1) / 200)
        real = [j for j, s in enumerate(sp) if s]
        sp[real[0]][0] = max(onset, sp[real[0]][0] - 0.1)  # (a breath before the first word is not the word)
        sp[real[-1]][1] = offset
        tempo = TEMPOS.get(b.id, TEMPO)
        clip = limit(tighten(clip, tempo))
        sp = [[s[0] / tempo, min(s[1] / tempo, len(clip) / A.RATE)] if s else None for s in sp]
        onset, offset = onset / tempo, offset / tempo
        # the script's shortest pauses, opened at the quietest point of that word boundary
        n, plan = 0, []
        for p in b.phrases[:-1]:
            n += p.words
            j = sum(len(respell(w, v.lexicon).split()) for w in b.text.split()[:n])
            plan.append((j, p.pause, b.text.split()[n - 1]))
        notes = []
        for j, need, word in plan:
            left = next((i for i in range(j - 1, -1, -1) if sp[i]), None)
            right = next((i for i in range(j, len(sp)) if sp[i]), None)
            if left is None or right is None:
                continue
            cdb = envelope(clip)
            end, start = sp[left][1], sp[right][0]
            sil = [(s, f) for s, f in silences(cdb, floor, 0.04) if f > end - 0.15 and s < start + 0.15]
            have = max((f - s for s, f in sil), default=0.0)
            if sil:
                s, f = max(sil, key=lambda r: r[1] - r[0])
                at = (s + f) / 2
            else:
                at = quietest(cdb, max(0.0, end - 0.08), start + 0.08)
            add = need - have
            notes.append((word, round(have, 2), need))
            if add > 0.03 and need >= 0.15:
                i0, m = int(at * A.RATE), int(add * A.RATE)
                r = int(0.008 * A.RATE)
                head, tail = clip[:i0].copy(), clip[i0:].copy()
                head[-r:] *= np.linspace(1, 0, r)[-len(head[-r:]):]
                tail[:r] *= np.linspace(0, 1, r)[:len(tail[:r])]
                clip = np.concatenate([head, np.zeros(m, np.float32), tail])
                for i, s_ in enumerate(sp):
                    if s_:
                        if i >= j:
                            sp[i] = [s_[0] + add, s_[1] + add]
                        else:
                            sp[i] = [min(s_[0], at), min(s_[1], at)]
                at += add / 2
            # the two words end and start at the silence's real edges (so render adds nothing)
            for s, f in silences(envelope(clip), floor, 0.04):
                if s - 0.01 <= at <= f + 0.01:
                    sp[left] = [min(sp[left][0], s - 0.03), s]
                    sp[right] = [f, max(sp[right][1], f + 0.03)]
        # a word neither starts nor ends inside a silence (guessed spans of unheard words do)
        gaps = silences(envelope(clip), floor, 0.08)
        for s_ in filter(None, sp):
            for a_, b_ in gaps:
                if a_ - 0.02 <= s_[0] < b_ < s_[1]:
                    s_[0] = b_
                if s_[0] < a_ < s_[1] <= b_ + 0.02:
                    s_[1] = a_
        spans = np.array([s if s else [np.nan, np.nan] for s in sp], float)
        np.savez(G.BEATS / f"{v.beat_key(tokens[k])}.npz", x=clip.astype(np.float32), spans=spans)
        report.append({"beat": b.id, "from": round(t0, 2), "to": round(t1, 2), "tempo": tempo, "speech": round(offset - onset, 2),
                       "wpm": round(len(tokens[k]) / (offset - onset) * 60), "pauses (word, had, floor)": notes,
                       "unmatched": [flat[j] for j in range(a, e) if st[j] and not any(
                           _norm(flat[j]) == _norm(w) and abs(st[j][0] - s0) < 0.01 for w, s0, _ in heard)]})
    # ManimGX's speech cache can't see that a stored beat changed: drop what was built from this take
    for f in (VD / "scenes" / "voice").glob("*"):
        if f.stat().st_mtime > (TAKE / "response.json").stat().st_mtime:
            f.unlink()
    (TAKE / "cut_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    for r in report:
        print(r["beat"], f"{r['from']:7.2f}-{r['to']:7.2f}  {r['wpm']:3} wpm", r["pauses (word, had, floor)"],
              "| unmatched:", r["unmatched"] or "-")
    print("heard:", " ".join(w for w, _, _ in heard))


if __name__ == "__main__":
    {"check": check, "send": send, "cut": cut}[sys.argv[1]]()
    if sys.argv[1] == "check":
        print(json.dumps(body(voice_and_beats()[0]), indent=1))
