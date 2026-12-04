import numpy as np
from PIL import Image, ImageDraw
N = 3072
y, x = (np.mgrid[0:N, 0:N] + .5) / N * 1000 - 500
bg = np.array((14, 17, 24.)); line = np.array((70, 96, 140.))
def grid(u, v, w=7.0, step=125):
    d = np.minimum(np.abs((u+step/2) % step - step/2), np.abs((v+step/2) % step - step/2))
    return np.clip((w/2 + .7 - d)/1.4, 0, 1)[..., None]
def smooth(a): return np.clip(a, 0, 1)[..., None]
img = bg + (line-bg)*grid(x, y)
R = 330; r = np.hypot(x, y); q = np.clip(r/R, 0, 1)
# shadow, with the bright spot a drop focuses
sd = np.hypot(x-38, y-52)
img *= 1 - 0.55*smooth((R+30-sd)/60)
# the lens: magnified in the middle, bending hard at the rim
k = 0.46 + 0.62*q**5
u, v = x*k, y*k
inside = np.array((25, 70, 130.)) + (np.array((80, 185, 245.))-np.array((25, 70, 130.))) * smooth((x*.45+y)/R*.6+.45)
glass = inside + (np.array((235, 248, 255.))-inside)*grid(u, v, 9.0)
glass *= 1 - 0.55*smooth((q-.86)/.14)
cl = np.hypot(x-95, y-150)
glass += np.exp(-(cl/95)**2)[..., None]*np.array((110, 150, 150.))
m = smooth((R-r)/1.2 + .5)
img = img*(1-m) + glass*m
rim = smooth((5-np.abs(r-R))/1.5)
img = img + (np.array((150, 215, 255.))-img)*rim*.8
# highlights
def ell(cx, cy, a, b, ang):
    c, s = np.cos(ang), np.sin(ang); X, Y = x-cx, y-cy
    d = np.hypot((X*c+Y*s)/a, (-X*s+Y*c)/b)
    return smooth((1-d)*b/1.5)
for e in (ell(-150, -165, 88, 48, -0.75), ell(-218, -62, 17, 17, 0)):
    img = img + (255-img)*e*.95
out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
out.resize((1024, 1024), Image.LANCZOS).save("seemsnot_drop.png")
src = Image.open("seemsnot_drop.png"); sheet = Image.new("RGB", (1500, 640), (255, 255, 255)); X = 40
for s in (560, 320, 176, 98, 48):
    a = Image.new("L", (s*4, s*4), 0); ImageDraw.Draw(a).ellipse([0, 0, s*4-1, s*4-1], fill=255)
    sheet.paste(src.resize((s, s), Image.LANCZOS), (X, 320-s//2), a.resize((s, s), Image.LANCZOS)); X += s+50
sheet.save("seemsnot_drop_sizes.png")
