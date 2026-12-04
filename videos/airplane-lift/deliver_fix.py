"""Deliver airplane-lift. Use this instead of `vid deliver airplane-lift` (no kit file changes):

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/airplane-lift/deliver_fix.py

Two beats get hand-set caption lines, so "top" ends its own clause (the greedy chunker put it at the
start of the next line; Gate E review, qa/review_final.md). The cover is the poster named in
project.toml [cover], which kit.deliver copies itself.
"""

from pathlib import Path

from kit import captions, deliver

VD = Path(__file__).resolve().parent
LINES = (
    ("Curving that flow also", "speeds up the air on top—", "dropping the pressure above",
     "while higher pressure", "pushes from below."),
    ("Not a race across the top—", "just a tilted wing", "throwing air at the ground."),
)
_chunks = captions.chunks
used = set()


def chunks(words, style):
    text = " ".join(w.text for w in words)
    for lines in LINES:
        if text == " ".join(lines):
            used.add(lines)
            out, i = [], 0
            for line in lines:
                n = len(line.split())
                out.append(list(words[i: i + n]))
                i += n
            return out
    return _chunks(words, style)


captions.chunks = chunks
deliver.run("airplane-lift")
assert len(used) == len(LINES), "a hand-set caption no longer matches its beat's words"

meta = VD / "deliver" / "metadata.md"
text = meta.read_text(encoding="utf-8")
old = "- [ ] Music credit present in both descriptions (CC BY 4.0 requires it)\n"
assert old in text
meta.write_text(text.replace(old, "- [ ] Music credit: kept in both descriptions (courtesy; none of these sounds requires it)\n"
                                  "- [ ] Open https://mixkit.co/license/ once and confirm the terms (the automated check was blocked)\n"),
                encoding="utf-8")
