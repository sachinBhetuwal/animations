"""script.md -> beats. The single source of narration text.

Format:

    ## S02 · Slice it              {scene: s02_slices}
    ### B02.1
    VO:   Cut a thin [band] from the ball, / and the matching band from the [can]. /0.3 Equal.
    DIR:  rate +4, pitch -2 | rate -6        # per phrase; units are % and Hz
    SHOT: ...
    KEEP: sphere, can
    CHECK: F1

`/` splits phrases (default pause 0.12 s); `/0.3` splits with that pause. `[brackets]` mark
animation spans for `Scene.say`. Written forms (4πr²) stay in captions; lexicon.yaml respells.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from kit.narrate import EdgeVoice, Phrase

_SECTION = re.compile(r"^##\s+(S\d+)\s*·\s*(.*?)\s*\{scene:\s*(\w+)\}\s*$")
_BEAT = re.compile(r"^###\s+(B\d+\.\d+)\s*$")
_FIELD = re.compile(r"^(VO|DIR|SHOT|KEEP|CHECK|MEDIA|TAKE|HOLD|NOTE):\s*(.*)$")
_SPLIT = re.compile(r"\s*/(\d*\.?\d+)?\s*")


@dataclass
class Beat:
    id: str
    section: str
    scene: str
    vo: str = ""  # as written, with / and [ ]
    dir: str = ""
    shot: str = ""
    keep: str = ""
    check: str = ""
    media: str = ""  # MEDIA: photo/footage wanted for this beat (what, likely source); "" = none
    take: int = 1
    hold: float | None = None  # HOLD: silence after the beat (s); None = the scene default
    script: str = ""  # for Scene.say: brackets kept, slashes removed
    text: str = ""  # spoken+caption text: no brackets, no slashes
    phrases: tuple[Phrase, ...] = ()
    spans: int = 0

    @property
    def words(self) -> int:
        return len(self.text.split())

    def voice(self, base: EdgeVoice) -> EdgeVoice:
        from dataclasses import replace

        return replace(base, phrases=self.phrases)


@dataclass
class Script:
    beats: dict[str, Beat] = field(default_factory=dict)
    sections: dict[str, tuple[str, str]] = field(default_factory=dict)  # S -> (title, scene)

    def for_scene(self, scene: str) -> list[Beat]:
        return [b for b in self.beats.values() if b.scene == scene]

    @property
    def words(self) -> int:
        return sum(b.words for b in self.beats.values())


def _dir(spec: str) -> dict:
    out = {}
    for part in filter(None, (p.strip() for p in spec.split(","))):
        k, v = part.split(None, 1)
        v = v.strip().rstrip("%").replace("Hz", "").replace("hz", "")
        out[{"rate": "rate", "pitch": "pitch", "volume": "volume", "vol": "volume"}[k]] = int(float(v))
    return out


def _finish(b: Beat) -> None:
    pieces = _SPLIT.split(b.vo.strip())
    # pieces: text, pause, text, pause, ..., text
    texts, pauses = pieces[0::2], pieces[1::2]
    dirs = [d.strip() for d in b.dir.split("|")] if b.dir.strip() else []
    phrases, scripts = [], []
    for k, t in enumerate(texts):
        t = t.strip()
        if not t:
            continue
        clean = re.sub(r"[\[\]]", "", t)
        pause = float(pauses[k]) if k < len(pauses) and pauses[k] else 0.12
        phrases.append(Phrase(len(clean.split()), pause=pause, **(_dir(dirs[k]) if k < len(dirs) else {})))
        scripts.append(t)
    b.script = " ".join(scripts)
    b.text = re.sub(r"[\[\]]", "", b.script)
    b.phrases = tuple(phrases)
    b.spans = len(re.findall(r"\[[^\[\]]*\]", b.script))


def parse(path: str | Path) -> Script:
    s = Script()
    sec = title = scene = None
    cur: Beat | None = None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.split("  #", 1)[0].rstrip() if "  #" in raw else raw.rstrip()
        if m := _SECTION.match(line):
            sec, title, scene = m.groups()
            s.sections[sec] = (title, scene)
        elif m := _BEAT.match(line):
            if cur:
                _finish(cur)
            cur = Beat(m.group(1), sec, scene)
            s.beats[cur.id] = cur
        elif cur and (m := _FIELD.match(line.strip())):
            k, v = m.groups()
            if k == "TAKE":
                cur.take = int(v)
            elif k == "HOLD":
                cur.hold = float(v)
            elif k != "NOTE":
                setattr(cur, k.lower(), v.strip())
    if cur:
        _finish(cur)
    return s


def report(s: Script, wpm: float = 150.0) -> str:
    rows = [f"{'beat':7} {'words':>5} {'est s':>6}  text"]
    total = 0.0
    for b in s.beats.values():
        pauses = sum(p.pause for p in b.phrases[:-1])
        est = b.words / wpm * 60 + pauses
        total += est
        rows.append(f"{b.id:7} {b.words:5d} {est:6.1f}  {b.text}")
    rows.append(f"total   {s.words:5d} {total:6.1f}  (at {wpm:.0f} wpm, before inter-beat gaps)")
    return "\n".join(rows)
