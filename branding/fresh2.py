# Round 2: marks that belong to this channel only.
# A  "S casts N": a solid letter S standing on a floor, its shadow is an N (seems S, shadow says N).
# B  "The doubter": one half-lidded eye with a raised brow, glancing sideways: a character, not a symbol.
from pathlib import Path
import manimgx_fonts
from PIL import Image, ImageDraw, ImageFont, ImageChops
S = 4096; K = S/1000
FF = str(next(Path(manimgx_fonts.__file__).parent.rglob("NotoSans[[]wght[]].ttf")))
def font(px, w="Bold"):
    f = ImageFont.truetype(FF, int(px*K)); f.set_variation_by_name(w); return f
def P(p): return [(x*K, y*K) for x, y in p]
def glyph(ch, px):
    f = font(px); l, t, r, b = f.getbbox(ch)
    m = Image.new("L", (r-l, b-t), 0); ImageDraw.Draw(m).text((-l, -t), ch, font=f, fill=255); return m

def cast(wall, floor, side, face, shadow, light=None):
    im = Image.new("RGB", (S, S), wall); d = ImageDraw.Draw(im)
    d.rectangle(P([(0, 560), (1000, 1000)]), fill=floor)
    base = 790
    # shadow: an N lying on the floor, foreshortened and leaning back-right from the S's foot
    n = glyph("N", 520); w, h = n.size
    flat = n.resize((w, int(h*.42)), Image.LANCZOS)
    sh = 0.6                                          # shear: top of the N slides right
    fw, fh = flat.size
    out = flat.transform((int(fw + sh*fh), fh), Image.AFFINE, (1, sh, -sh*fh, 0, 1, 0), Image.BICUBIC)
    im.paste(shadow, (int(330*K), int(base*K) - fh), out)
    # the S, extruded toward the viewer's lower-left
    s = glyph("S", 600); sw, sh_ = s.size; x0, y0 = int(170*K), int(base*K) - sh_
    for k in range(int(46*K), 0, -int(2*K)):
        im.paste(side, (x0 + k//2, y0 - k//4), s)
    im.paste(face, (x0, y0), s)
    return im

out = {}
out["A1"] = cast((24,40,58), (36,62,86), (190,70,52), (255,108,74), (14,24,36))
out["A2"] = cast((247,238,218), (232,214,184), (20,22,30), (52,56,70), (170,140,100))

def doubter(bg, white, lid, ink, brow):
    im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
    eye = Image.new("L", (S, S), 0); ImageDraw.Draw(eye).ellipse(P([(170, 330), (830, 720)]), fill=255)
    im.paste(white, (0, 0), eye)
    pupil = Image.new("L", (S, S), 0); ImageDraw.Draw(pupil).ellipse(P([(560, 430), (760, 630)]), fill=255)
    im.paste(ink, (0, 0), ImageChops.multiply(pupil, eye))
    shine = Image.new("L", (S, S), 0); ImageDraw.Draw(shine).ellipse(P([(640, 470), (690, 520)]), fill=255)
    im.paste(white, (0, 0), shine)
    # heavy lid: covers the top of the eye with a flat, slightly tilted edge (unimpressed)
    lm = Image.new("L", (S, S), 0); ImageDraw.Draw(lm).polygon(P([(100, 200), (900, 200), (900, 470), (100, 520)]), fill=255)
    im.paste(lid, (0, 0), ImageChops.multiply(lm, eye))
    le = Image.new("L", (S, S), 0); ImageDraw.Draw(le).line(P([(150, 524), (850, 466)]), fill=255, width=int(26*K))
    im.paste(ink, (0, 0), ImageChops.multiply(le, eye))                                # lid edge, inside the eye
    em = Image.new("L", (S, S), 0); ImageDraw.Draw(em).ellipse(P([(170, 330), (830, 720)]), outline=255, width=int(26*K))
    im.paste(ink, (0, 0), em)
    # one brow, raised high and arched: "really?"
    import math; d = ImageDraw.Draw(im)                                                # brow: low at the nose, cocked high
    pts = [(240 + 560*t, 300 - 230*math.sin(t*2.2) + 40*t) for t in [i/40 for i in range(41)]]
    d.line(P(pts), fill=brow, width=int(62*K), joint="curve")
    for x, y in (pts[0], pts[-1]): d.ellipse(P([(x-31, y-31), (x+31, y+31)]), fill=brow)
    return im
out["B1"] = doubter((255,108,74), (250,246,236), (232,86,56), (16,18,26), (16,18,26))
out["B2"] = doubter((22,26,38), (250,246,236), (40,46,64), (16,18,26), (255,196,61))

for n, im in out.items(): im.resize((1024, 1024), Image.LANCZOS).save(f"fresh2_{n}.png")
sheet = Image.new("RGB", (1300, 420*len(out)), (214,216,220)); sd = ImageDraw.Draw(sheet)
for r, (n, im) in enumerate(out.items()):
    o = im.resize((1024, 1024), Image.LANCZOS); x = 110
    for s in (360, 200, 100, 48):
        am = Image.new("L", (s*4, s*4), 0); ImageDraw.Draw(am).ellipse([0, 0, s*4-1, s*4-1], fill=255)
        sheet.paste(o.resize((s, s), Image.LANCZOS), (x, r*420+210-s//2), am.resize((s, s), Image.LANCZOS)); x += s+90
    sd.text((10, r*420+195), n, fill=(0,0,0), font_size=40)
sheet.save("fresh2_options.png")
