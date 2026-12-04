from pathlib import Path
import manimgx_fonts
from PIL import Image, ImageDraw, ImageFont, ImageChops
K = 2; W, H = 2560*K, 1440*K
ink=(14,17,24); blue=(46,134,222); coral=(255,107,74); cream=(247,242,230)
FF = str(next(Path(manimgx_fonts.__file__).parent.rglob("NotoSans[[]wght[]].ttf")))
def font(size, weight=b"Bold"):
    f = ImageFont.truetype(FF, size*K); f.set_variation_by_name(weight.decode()); return f
def base():
    im = Image.new("RGB", (W, H), ink); ImageDraw.Draw(im).rectangle([0, 720*K, W, H], fill=blue); return im
def straw(im, cx, half, w, shift):
    # centred on cx; broken at the waterline, lower piece slid right
    for lower in (False, True):
        m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
        mid = cx - shift/2 + (shift if lower else 0)
        a = (mid + .45*half, 720-half); b = (mid - .45*half, 720+half)
        d.line([(a[0]*K, a[1]*K), (b[0]*K, b[1]*K)], fill=255, width=w*K)
        for x, y in (a, b): d.ellipse([(x-w/2)*K, (y-w/2)*K, (x+w/2)*K, (y+w/2)*K], fill=255)
        keep = Image.new("L", (W, H), 0)
        ImageDraw.Draw(keep).rectangle([0, 720*K if lower else 0, W, H if lower else 720*K-1], fill=255)
        im.paste(coral, (0, 0), ImageChops.multiply(m, keep))
def word(im, x, y, size, shift):
    f = font(size); m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((x*K, y*K), "seemsnot", font=f, fill=255, anchor="mm")
    top = m.crop((0, 0, W, 720*K)); low = m.crop((0, 720*K, W, H))
    im.paste(cream, (-shift*K//2, 0), top); im.paste(cream, (shift*K//2, 720*K), low)
# 1: the name itself looks broken at the waterline
a = base(); word(a, 1280, 720, 270, 46)
# 2: the logo's straw beside the whole name, resting on the water
b = base(); straw(b, 690, 166, 72, 94)
word(b, 1420, 686, 230, 24)
guide = Image.new("RGB", (1280, 1480), (214, 216, 220))
for i, (n, im) in enumerate((("seemsnot_banner_1", a), ("seemsnot_banner_2", b))):
    out = im.resize((2560, 1440), Image.LANCZOS); out.save(n + ".png")
    s = out.resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(s)
    d.rectangle([507//2, 509//2, 2053//2, 931//2], outline=(255, 230, 0), width=2)
    guide.paste(s, (0, i*760))
guide.save("seemsnot_banner_preview.png")

