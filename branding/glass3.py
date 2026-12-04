# Logo A, made to read as "a straw in water": striped straw, wavy surface, underwater part tinted.
import numpy as np
from PIL import Image, ImageDraw
N = 2048; U = N/1000                       # draw at 2048 px, units 0..1000
y, x = np.mgrid[0:N, 0:N].astype(np.float32)/U
ink=np.array((14,17,24)); blue=np.array((46,134,222)); coral=np.array((255,107,74)); cream=np.array((247,242,230))
deep=np.array((30,104,186)); hi=np.array((150,205,250))
def mix(a,b,t): return a*(1-t)+b*t
def seg(a,b):                              # distance to segment a-b, plus position along it
    a=np.array(a,float); b=np.array(b,float); d=b-a; L=np.hypot(*d)
    t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/L**2,0,1)
    return np.hypot(x-a[0]-t*d[0], y-a[1]-t*d[1]), t*L, d/L
def cov(dist,r): return np.clip((r-dist)*U+.5,0,1)   # anti-aliased coverage
WATER=520; MID=418.9; SHIFT=130; W=120
fx=lambda yy: MID-0.45*(yy-WATER)
def paint(img,m,c): img[:]=img*(1-m[...,None])+np.asarray(c,float)*m[...,None]

def logo(wave=True, stripes=True, tint=True, bend=False, bubbles=False, glint=True):
    img=np.zeros((N,N,3)); img[:]=ink
    surf = WATER + (16*np.sin(2*np.pi*(x-80)/520) if wave else 0*x)
    below = np.clip((y-surf)*U+.5,0,1)
    water = mix(blue, deep, np.clip((y-WATER)/480,0,1)[...,None])   # a little darker with depth
    img[:] = img*(1-below[...,None]) + water*below[...,None]
    kink=(fx(330),330)
    def straw(pieces, under):
        for a,b in pieces:
            d,s,u=seg(a,b); m=cov(d,W/2)*(below if under else 1-below)
            base=mix(coral,blue,.16) if (under and tint) else coral
            paint(img,m,base)
            if stripes:   # helix-looking stripes: bands across the straw, slightly slanted
                n=np.array((-u[1],u[0])); p=(x-a[0])*u[0]+(y-a[1])*u[1]+0.55*((x-a[0])*n[0]+(y-a[1])*n[1])
                P_=120; ph=(p/P_)%1; sm=cov(np.abs(ph-0.5)*P_*0.85,26)     # crisp cream bands
                if bend: sm=sm*(1-cov(np.hypot(x-kink[0],y-kink[1]),70))  # plain elbow
                sc=mix(cream,blue,.22) if (under and tint) else cream
                paint(img,m*sm,sc)
    top=150
    if bend:
        kink=(fx(330),330); end=(kink[0]+175,kink[1]-90)
        up=[((fx(WATER+60),WATER+60),kink),(kink,end)]
    else:
        up=[((fx(WATER+60),WATER+60),(fx(top),top))]
    low=[((fx(WATER-60)+SHIFT,WATER-60),(fx(790)+SHIFT,790))]
    straw(up,False); straw(low,True)
    if bend:   # accordion ridges at the elbow
        k=np.array(up[0][1]); u0=(np.array(up[0][0])-k); u0/=np.hypot(*u0); u1=np.array(up[1][1])-k; u1/=np.hypot(*u1)
        mid=(u0+u1); mid/=np.hypot(*mid); n=np.array((-mid[1],mid[0]))  # ridges across the bisector
        for t in (-34,0,34):
            c=k+n*t*0; c=k+np.array((mid[1],-mid[0]))*t
            d,_,_=seg(c-mid*W/2*.8,c+mid*W/2*.8); paint(img,cov(d,6)*(1-below),coral*.7)
    if glint:  # bright surface line, broken where the straw pierces it
        d=np.abs(y-surf); m=cov(d,7)*(1-cov(seg((fx(WATER),WATER),(fx(WATER)+SHIFT,WATER))[0],W/2+18))
        paint(img,m,hi)
    if bubbles:
        for cx,cy,r in ((640,700,22),(690,610,15),(612,780,12),(300,640,14)):
            d=np.hypot(x-cx,y-cy); paint(img,cov(np.abs(d-r),4.5),hi)
    return Image.fromarray(img.clip(0,255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS)

opts={"D":logo(),"E":logo(bend=True),"F":logo(bubbles=True)}
for k,o in opts.items(): o.save(f"seemsnot_glass_{k}.png")
from PIL import Image as I
rows=[("A",I.open("seemsnot_glass_A.png").convert("RGB"))]+list(opts.items())
sheet=I.new("RGB",(1300,520*len(rows)),(214,216,220)); dr=ImageDraw.Draw(sheet)
for r,(n,o) in enumerate(rows):
    xx=90
    for s in (460,240,120,56):
        am=I.new("L",(s*4,s*4),0); ImageDraw.Draw(am).ellipse([0,0,s*4-1,s*4-1],fill=255)
        sheet.paste(o.resize((s,s),I.LANCZOS),(xx,r*520+260-s//2),am.resize((s,s),I.LANCZOS)); xx+=s+80
    dr.text((30,r*520+250),n,fill=(0,0,0),font_size=48)
sheet.save("seemsnot_glass_options2.png")
