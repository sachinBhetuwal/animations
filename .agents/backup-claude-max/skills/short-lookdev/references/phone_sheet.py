"""Gate C phone check: the hero stills and key-beat pairs at phone size, with the real glass
captions, without and with the platform safe zones. From the workspace root:

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python .agents/skills/short-lookdev/references/phone_sheet.py <slug> [out_dir]

Reads board/hero_*.png and board/key_<beat>_a.png / _b.png
(before / after). Captions come from board/phone_captions.txt, one line per still:

    hero_s01: This war plane made it home.

Render stills WITHOUT captions when [captions] style = "glass": this draws them. Writes
hero_sheet.png and safe_heroes.png to board/ (or out_dir).
"""

import sys
import tomllib
from pathlib import Path

from PIL import Image

from kit import ROOT, layout
from kit.caption_layer import _painter, settings
from kit.qa import overlay, sheet

W, H = 1080, 1920


def captioned(path: Path, text: str, box) -> Image.Image:
    im = Image.open(path).convert("RGBA").resize((W, H), Image.LANCZOS)
    if text:
        chip, area = box(text), layout.CAPTION
        wide = area.r - area.l
        if chip.width > wide:
            chip = chip.resize((wide, round(chip.height * wide / chip.width)), Image.LANCZOS)
        cx, cy = (area.l + area.r) / 2, (area.t + area.b) / 2
        im.alpha_composite(chip, (round(cx - chip.width / 2), round(cy - chip.height / 2)))
    return im.convert("RGB")


def main(slug: str, out_dir: str | None = None) -> None:
    vdir = ROOT / "videos" / slug
    board = vdir / "board"
    out = Path(out_dir) if out_dir else board
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(f for f in board.glob("hero_*.png") if f.stem != "hero_sheet")
    files += sorted(board.glob("key_*_[ab].png"))
    if not files:
        raise SystemExit(f"no hero_*.png or key_*_a/b.png in {board}")
    cfg = settings(vdir)
    texts = {}
    listing = board / "phone_captions.txt"
    if listing.exists():
        for line in listing.read_text(encoding="utf-8").splitlines():
            if ":" in line:
                name, text = line.split(":", 1)
                texts[name.strip()] = text.strip()
    box = _painter(cfg.get("keywords", [])) if cfg else None
    if box and (missing := [f.stem for f in files if f.stem not in texts]):
        print("no caption listed for:", ", ".join(missing))
    images = [captioned(f, texts.get(f.stem, "") if box else "", box).resize((360, 640), Image.LANCZOS)
              for f in files]
    names = [f.stem for f in files]
    sheet(images, names, cols=6).save(out / "hero_sheet.png")
    sheet([overlay(i) for i in images], names, cols=6).save(out / "safe_heroes.png")
    print(out / "hero_sheet.png", out / "safe_heroes.png", sep="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
