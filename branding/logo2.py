import numpy as np
from PIL import Image, ImageDraw
S = 4096; K = S/1000
def P(pts): return [(x*K, y*K) for x, y in pts]
def spline(c, n=40):
    c = np.array(c, float); N = len(c); out = []
    for i in range(N):
        p0, p1, p2, p3 = (c[(i+j-1) % N] for j in range(4))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return [tuple(p) for p in out]
bg = (14, 17, 24); cream = (247, 239, 220); yellow = (255, 196, 61)
def save(im, name):
    im.resize((1024, 1024), Image.LANCZOS).save(name + ".png")
# 4: duck-rabbit. Facing left it is a duck (long parts = bill); facing right a rabbit (long parts = ears).
im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
head = [(120,330),(190,300),(300,330),(420,372),(500,355),(560,290),(660,255),(765,300),(815,400),(800,500),
        (740,570),(700,660),(715,790),(640,820),(540,800),(525,690),(505,590),(455,510),(380,470),(260,462),
        (160,505),(110,470),(190,435),(300,410),(215,390),(130,372)]
d.polygon(P(spline(head)), fill=yellow)
d.line(P(spline_open) if False else P([(170,408),(260,420),(345,436),(425,462)]), fill=bg, width=int(14*K), joint="curve")
d.ellipse(P([(600,350),(658,408)]), fill=bg)
d.ellipse(P([(634,358),(650,374)]), fill=cream)
d.arc(P([(755,430),(835,500)]), 110, 230, fill=bg, width=int(10*K))
save(im, "seemsnot_duckrabbit")
# 6: a flat rectangle that is a door standing ajar, light behind it
im = Image.new("RGB", (S, S), bg)
glow = np.zeros((1024, 1024)); yy, xx = np.mgrid[0:1024, 0:1024] * (1000/1024)
t = np.clip((yy-780)/190, 0, 1)
left, right = 585 - 330*t, 665 - 20*t
beam = ((yy >= 780) & (xx > left) & (xx < right)) * (1-t)**1.3
col = np.array(bg) + (np.array((255, 214, 120))-np.array(bg))*beam[..., None]*0.85
im = Image.fromarray(col.astype(np.uint8)).resize((S, S), Image.BICUBIC); d = ImageDraw.Draw(im)
d.rectangle(P([(335,200),(665,780)]), fill=(255, 219, 130))
d.polygon(P([(335,200),(585,238),(585,818),(335,780)]), fill=(58, 112, 190))
d.ellipse(P([(532,505),(562,540)]), fill=cream)
save(im, "seemsnot_door")
sheet = Image.new("RGB", (1500, 1000), (255, 255, 255))
for row, n in enumerate(("seemsnot_duckrabbit", "seemsnot_door")):
    src = Image.open(n + ".png"); x = 40
    for s in (440, 260, 160, 96, 48):
        a = Image.new("L", (s*4, s*4), 0); ImageDraw.Draw(a).ellipse([0, 0, s*4-1, s*4-1], fill=255)
        sheet.paste(src.resize((s, s), Image.LANCZOS), (x, row*500+250-s//2), a.resize((s, s), Image.LANCZOS)); x += s+70
sheet.save("seemsnot_logo2_sizes.png")
