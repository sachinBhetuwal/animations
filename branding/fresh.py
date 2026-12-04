# Fresh logo concepts from the name alone: "seems ... not". Each is a thing that looks one way
# at a glance and turns out otherwise on a second look.
from pathlib import Path
import manimgx_fonts
from PIL import Image, ImageDraw, ImageFont, ImageChops
S = 4096; K = S/1000
FF = str(next(Path(manimgx_fonts.__file__).parent.rglob("NotoSans[[]wght[]].ttf")))
def font(px, w="Bold"):
    f = ImageFont.truetype(FF, int(px*K)); f.set_variation_by_name(w); return f
def P(p): return [(x*K, y*K) for x, y in p]
def new(bg): return Image.new("RGB", (S, S), bg)
def mask(): m = Image.new("L", (S, S), 0); return m, ImageDraw.Draw(m)
def stroke(d, pts, w):
    d.line(P(pts), fill=255, width=int(w*K), joint="curve")
    for x, y in pts: d.ellipse(P([(x-w/2, y-w/2), (x+w/2, y+w/2)]), fill=255)
ink=(16,18,26); cream=(246,240,226); coral=(255,92,64); yellow=(255,206,72); teal=(28,170,150)
out = {}

# 1 TICK: a confident check mark; one extra stroke turns it into a cross.
im = new(cream); m, d = mask(); stroke(d, [(250,520),(410,690),(760,300)], 120); im.paste(ink, (0,0), m)
m, d = mask(); stroke(d, [(400,330),(760,690)], 120); im.paste(coral, (0,0), m)
out["1_tick"] = im

# 2 SHADOW: a ball whose shadow is a square.
im = new(yellow); d = ImageDraw.Draw(im)
d.polygon(P([(360,660),(640,660),(740,780),(460,780)]), fill=(190,140,30))      # square shadow on the floor
d.ellipse(P([(330,200),(630,500)]), fill=coral)
d.ellipse(P([(390,255),(470,335)]), fill=(255,150,120))                          # highlight
out["2_shadow"] = im

# 3 EQUALS: reads "=" at a glance; a thin cut through both bars makes it "≠".
im = new(ink); m, d = mask()
for y in (360, 560): d.rounded_rectangle(P([(200,y),(800,y+110)]), radius=int(30*K), fill=255)
cut, cd = mask(); cd.line(P([(640,250),(360,780)]), fill=255, width=int(34*K))
im.paste(cream, (0,0), ImageChops.subtract(m, cut)); out["3_equals"] = im

# 4 TWIN LINES: two equal bars that look different (Müller-Lyer).
im = new(teal); m, d = mask()
for y, inward in ((330, False), (670, True)):
    stroke(d, [(270,y),(730,y)], 52)
    for x, s in ((270,-1),(730,1)):
        dx = 110*(s if inward else -s)
        stroke(d, [(x,y),(x-dx,y-100)], 52); stroke(d, [(x,y),(x-dx,y+100)], 52)
im.paste(cream, (0,0), m); out["4_lines"] = im

# 5 REFLECTION: "seems" above the waterline, its reflection says "not".
im = new(ink); d = ImageDraw.Draw(im)
d.text((500*K, 470*K), "seems", font=font(210), fill=cream, anchor="ms")
r = Image.new("L", (S, S), 0); ImageDraw.Draw(r).text((500*K, 470*K), "not", font=font(210), fill=200, anchor="ms")
r = r.transpose(Image.FLIP_TOP_BOTTOM)          # baseline 470 -> 530; lift it to sit under the line
im.paste((90,160,235), (0, int(-18*K)), r)
d.rectangle(P([(120,478),(880,486)]), fill=(90,160,235))
out["5_reflection"] = im

for n, im in out.items(): im.resize((1024,1024), Image.LANCZOS).save(f"fresh_{n}.png")
rows = list(out.items())
sheet = Image.new("RGB", (1300, 420*len(rows)), (214,216,220)); sd = ImageDraw.Draw(sheet)
for r_, (n, im) in enumerate(rows):
    o = im.resize((1024,1024), Image.LANCZOS); x = 110
    for s in (360, 200, 100, 48):
        am = Image.new("L", (s*4, s*4), 0); ImageDraw.Draw(am).ellipse([0,0,s*4-1,s*4-1], fill=255)
        sheet.paste(o.resize((s,s), Image.LANCZOS), (x, r_*420+210-s//2), am.resize((s,s), Image.LANCZOS)); x += s+90
    sd.text((20, r_*420+195), n.split("_")[0], fill=(0,0,0), font_size=44)
sheet.save("fresh_options.png")
