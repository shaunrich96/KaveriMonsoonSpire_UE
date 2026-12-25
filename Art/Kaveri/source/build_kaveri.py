"""Builds every Kaveri sprite from the hand-drawn poses in moves_light.png and bow_shot.png.

Each drawing is cut out, dyed to the portrait's colours, enlarged with crisp clusters and fine strands, and given joints.
In-between frames bend one drawing towards the next, so her body changes shape instead of swinging on hinges.
Joints and drawings are in sheet pixels; everything is drawn K times larger. Run: python3 build_kaveri.py [out folder] [moves...]
"""
import cmath, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
import numpy as np
import scipy.ndimage as ni
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
K, W, H, PX, GROUND = 1.5, 400, 360, 140, 230                          # scale, cell, and in sheet pixels: pivot x, floor y
TAU = 2*math.pi
G = ni.gaussian_filter

# ---------- cutting the drawings out ----------
SHEET = np.asarray(Image.open(os.path.join(HERE, 'moves_light.png')).convert('RGB')).astype(int)
mx,mn=SHEET.max(-1),SHEET.min(-1); light=(mn>205)&(mx-mn<28)
grey=(mn>120)&(mx-mn<16)
def row(y0,y1,x0=145):
    L=(light|grey)[y0:y1,x0:]; fg=~L; lab,n=ni.label(fg,np.ones((3,3)))
    sz=ni.sum(fg,lab,range(1,n+1)); ob=ni.find_objects(lab); out=[]
    big=[i for i in range(n) if sz[i]>3000]
    big.sort(key=lambda i:ob[i][1].start)
    for i in big:
        m=lab==i+1; b=ob[i]
        for j in range(n):
            if j!=i and sz[j]>=4 and sz[j]<3000:
                c=ob[j]
                if c[1].start>=b[1].start-6 and c[1].stop<=b[1].stop+6 and c[0].start>=b[0].start-6 and c[0].stop<=b[0].stop+1: m|=lab==j+1
        # fill small light holes (eyes), keep larger see-through gaps
        h,k=ni.label(ni.binary_fill_holes(m)&~m)
        for q in range(1,k+1):
            if (h==q).sum()<14: m|=h==q
        ys,xs=np.where(m); a=slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1)
        im=np.dstack([SHEET[y0:y1,x0:][a],m[a]*255]).astype(np.uint8); out.append((im,a[1].start+x0,a[0].start+y0))
    return out
def clean(im):
    im=im.astype(np.float32).copy(); a=im[...,3]>0; rgb=im[...,:3]
    for _ in range(3):                                   # white fringe left by the paper
        rim=a&~ni.binary_erosion(a,np.ones((3,3))); a&=~(rim&(rgb.min(-1)>118))
    lab,n=ni.label(a,np.ones((3,3))); sz=ni.sum(a,lab,range(1,n+1)); a=np.isin(lab,[i+1 for i in range(n) if sz[i]>40])
    im[...,3]=a*255; return im
def rgb2hsv(c):
    mx,mn=c.max(-1),c.min(-1); d=mx-mn+1e-6; r,g,b=c[...,0],c[...,1],c[...,2]
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; return h,d/(mx+1e-6),mx/255
def hsv2rgb(h,s,v):
    f=lambda n:v-v*s*np.clip(np.minimum((n+h/60)%6,4-(n+h/60)%6),0,1); return np.stack([f(5),f(3),f(1)],-1)*255
def dye(im):                                             # hair and cloth take the portrait's colours
    c=im[...,:3]; h,s,v=rgb2hsv(c)
    pk=(h>290)&(h<=360)&(s>.25); bl=(h>185)&(h<250)&(s>.25)
    h=np.where(pk,344-(344-h)*.35,h); s=np.where(pk,np.clip(s*1.0,0,.72),s); v=np.where(pk,v*.90,v)
    h=np.where(bl,213+(h-213)*.4,h); s=np.where(bl,np.clip(s*.95,0,.78),s); v=np.where(bl,v*.97,v)
    sk=(h>14)&(h<40)&(s>.3)&(s<.78)&(v>.35); h=np.where(sk,h-3,h); s=np.where(sk,s*.90,s); v=np.where(sk,v*.94,v)      # skin
    im=im.copy(); im[...,:3]=hsv2rgb(h,s,v); return im
def scrub(im,J):                                         # specks of paper caught between hair, arm and scarf
    im=im.copy(); c=im[...,:3].astype(int); y,x=np.mgrid[0:im.shape[0],0:im.shape[1]]; f=np.array(J['h'])*.5+np.array(J['n'])*.5+[14,2]
    a=im[...,3]>0; far=np.hypot(x-f[0],y-f[1])>17; p=a&far&(c.min(-1)>165)&(c.max(-1)-c.min(-1)<50); p|=ni.binary_dilation(p)&a&far&(c.min(-1)>125)&(c.max(-1)-c.min(-1)<75)
    lab,n=ni.label(p,np.ones((3,3))); im[p,3]=0; a=im[...,3]>0; i=ni.distance_transform_edt(~a,return_indices=True)[1]
    for k in range(1,n+1):                               # small ones are closed again, wide ones become see-through
        m=lab==k
        if m.sum()<14: im[m]=im[i[0][m],i[1][m]]
    return im
BONES=[('p','n'),('n','h'),('n','sN'),('sN','eN'),('eN','hN'),('n','sF'),('sF','eF'),('eF','hF'),('p','kN'),('kN','aN'),('aN','tN'),('p','kF'),('kF','aF'),('aF','tF'),('r','m'),('m','t'),('c0','c1'),('c1','c2'),('h','r')]
RAD={('p','n'):15,('n','h'):16,('p','kN'):15,('p','kF'):15,('kN','aN'):9,('kF','aF'):9,('r','m'):16,('m','t'):16,('h','r'):12}
def segd(P,a,b):
    d=b-a; t=np.clip(((P-a)@d)/(d@d+1e-6),0,1); return np.hypot(*(P-a-t[...,None]*d).transpose(2,0,1))

# ---------- more pixels ----------
def lum(c): return c@np.array([.35,.5,.15])
def sharp(c,n=14,s=1.1):
    """Shock filter: colours run towards the nearest edge, so blurred steps turn into crisp clusters."""
    for _ in range(n):
        L=G(lum(c),s); gy,gx=np.gradient(L); gyy,gyx=np.gradient(gy); gxy,gxx=np.gradient(gx); eta=gxx*gx*gx+2*gxy*gx*gy+gyy*gy*gy
        hi=ni.maximum_filter(c,(3,3,1)); lo=ni.minimum_filter(c,(3,3,1)); k=np.tanh(eta/ (3.0))[...,None]*.35
        c=np.where(k>0,c+(lo-c)*k,c+(hi-c)*-k)
    return c
def flow(L,s=2.2,t=4):
    gy,gx=np.gradient(G(L,.9)); a,b,c=G(gx*gx,s*t/2),G(gx*gy,s*t/2),G(gy*gy,s*t/2); th=.5*np.arctan2(2*b,a-c)+np.pi/2; return np.cos(th),np.sin(th)
def strands(L,seed,n=9,w=.75):
    """Fine lines that run along the drawing's own strokes."""
    vx,vy=flow(L); r=np.random.default_rng(seed).normal(size=L.shape); r=G(r,w); o=np.zeros_like(r); y,x=np.mgrid[0:L.shape[0],0:L.shape[1]].astype(float)
    for d in (1,-1):
        px,py=x.copy(),y.copy(); ux,uy=vx*d,vy*d
        for _ in range(n):
            o+=ni.map_coordinates(r,[py,px],order=1,mode='nearest'); qx=ni.map_coordinates(vx,[py,px],order=0,mode='nearest'); qy=ni.map_coordinates(vy,[py,px],order=0,mode='nearest'); s=np.sign(qx*ux+qy*uy); s[s==0]=1; ux,uy=qx*s,qy*s; px+=ux; py+=uy
    return o/o.std()
def enlarge(im,K=1.5,seed=3,detail=1.,face=None):
    """im: float RGBA, cleaned. Returns it K times larger with crisp clusters, thin outlines, strands and folds."""
    a=im[...,3]>127; h,w=a.shape; P=4; im=np.pad(im,((P,P),(P,P),(0,0))); a=np.pad(a,P); h+=2*P; w+=2*P
    i=ni.distance_transform_edt(~a,return_indices=True)[1]; rgb=im[...,:3][i[0],i[1]]; F=4
    big=np.stack([ni.zoom(rgb[...,k],F,order=3,mode='nearest',grid_mode=True) for k in range(3)],-1).clip(0,255); A=ni.zoom(G(a.astype(float),.75),F,order=1,mode='nearest',grid_mode=True)
    big=sharp(big,6,2.2).clip(0,255); L=lum(big); y,x=np.mgrid[0:L.shape[0],0:L.shape[1]]; f=np.ones_like(L,bool)
    if face is not None: f=np.hypot(x-(face[0]+P)*F,y-(face[1]+P)*F)>15*F
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),):      # thinner ink lines
        q=np.roll(big,(dy,dx),(0,1)); l=lum(q); m=f&(L<70)&(l>L+14); big[m]=q[m]; L=lum(big)
    H_,W_=int(h*K),int(w*K); yy=((np.arange(H_)+.5)*F/K).astype(int); xx=((np.arange(W_)+.5)*F/K).astype(int)
    c=G(big,(.7,.7,0))[np.ix_(yy,xx)]; al=A[np.ix_(yy,xx)]>.5
    Hh,Ss,Vv=rgb2hsv(c); L=lum(c); hair=(Hh>320)&(Ss>.35)&al; cloth=(Hh>195)&(Hh<232)&(Ss>.4)&al
    s=strands(L,seed); m=np.ones_like(L); inside=ni.binary_erosion(al,iterations=2)
    m=np.where(hair&inside&(Vv>.42),1+detail*(-.17*(s<-1.1)+.12*(s>1.2)),m); m=np.where(cloth&inside&(Vv>.36),1+detail*(-.10*(s<-1.2)+.09*(s>1.3)),m); c=c*m[...,None]
    c=c+.30*(c-G(c,(1.3,1.3,0)))                             # definition
    return np.dstack([c.clip(0,255),al*255.]),P*K
TINT=[((320,361),(62,14,38)),((195,250),(16,22,50)),((0,40),(58,26,20)),((40,70),(72,42,12))]
def outline(f):
    """A clean, unbroken edge: strays and stubble go, then one thin line in a dark shade of whatever it surrounds."""
    a=f[...,3]>127; s=ni.convolve(a.astype(int),np.ones((3,3),int),mode='constant'); a=(a&(s>=4))|(~a&(s>=7)); lab,n=ni.label(a,np.ones((3,3)))
    if n>1: z=ni.sum(a,lab,range(1,n+1)); a=np.isin(lab,1+np.where(z>25)[0])
    src=f[...,3]>127; i=ni.distance_transform_edt(~src,return_indices=True)[1]; c=f[...,:3][i[0],i[1]].astype(float)
    core=ni.binary_erosion(a,iterations=2); j=ni.distance_transform_edt(~(core&(c.max(-1)>95)),return_indices=True)[1]; near=c[j[0],j[1]]; h,s_,v=rgb2hsv(near)
    rim=a&~ni.binary_erosion(a); t=np.full(c.shape,(40,24,30),float)
    for (lo,hi),col in TINT: t[(h>=lo)&(h<hi)]=col
    in2=a&~ni.binary_erosion(a,iterations=2); H2,S2,V2=rgb2hsv(c); junk=in2&(S2<.42)&(V2>.33); c[junk]=near[junk]*.6; ring=in2&~rim&(c.max(-1)>120); c[ring]*=.8
    c[rim]=t[rim]; o=np.zeros(f.shape,np.float32); o[...,:3]=np.where(a[...,None],c,0); o[...,3]=a*255; return o

# ---------- drawings ----------
def parse(s):
    n = 'h n p sN eN hN sF eF hF kN aN tN kF aF tF r m t c0 c1 c2'.split(); v = [tuple(map(float, a.split(','))) for a in s.split()]; return {k: np.array(q) for k, q in zip(n, v)}
# joints: head top, neck, hips | near then far: shoulder elbow hand | near then far: knee ankle toe | hair root middle tip | scarf root middle tip
RUN = {3: '107,3 104,48 95,97 98,62 105,85 138,87 92,62 75,78 57,92 65,145 15,172 8,195 122,130 103,172 118,190 88,28 50,48 10,60 82,85 50,103 10,115',
       1: '103,3 100,48 95,102 92,60 92,90 130,93 82,66 64,79 39,87 50,155 22,182 25,203 113,140 105,192 125,205 80,30 45,50 8,62 80,85 45,107 8,112',
       4: '110,3 106,45 97,97 100,57 105,85 138,82 90,62 70,75 45,83 75,150 38,150 22,162 108,135 93,190 112,205 85,28 50,45 14,55 82,80 50,98 10,105',
       5: '103,3 98,45 90,97 88,58 88,85 130,72 78,66 58,79 33,87 105,138 85,150 80,152 72,140 46,188 58,206 78,28 40,48 8,62 72,85 40,103 8,112',
       0: '111,7 106,52 95,100 98,64 113,89 136,92 88,66 73,79 55,96 118,145 82,165 85,180 60,150 32,192 45,210 86,32 48,52 13,69 86,92 53,112 16,122',
       2: '103,3 98,48 87,97 90,60 105,85 128,88 80,62 65,75 47,92 118,133 88,165 92,178 58,135 20,180 20,203 78,28 40,48 5,65 78,88 45,108 8,118'}
FALL = ['80,5 82,45 80,90 60,55 48,82 42,110 93,58 100,88 108,113 60,135 47,178 55,196 95,135 97,178 113,193 62,25 35,55 5,82 62,85 38,112 12,132',
        '72,3 80,42 100,85 72,52 55,72 50,97 103,55 122,78 137,95 75,130 55,163 62,184 112,130 106,163 122,181 55,22 35,52 5,85 78,82 52,112 30,135',
        '78,3 85,38 95,78 72,48 50,60 45,85 100,55 118,72 136,82 65,120 47,140 55,161 105,118 84,142 95,157 58,22 35,50 5,72 70,78 45,103 18,118',
        '90,3 92,40 88,80 72,48 55,65 42,82 102,55 115,75 132,95 72,125 40,120 25,133 105,120 85,128 84,132 75,20 45,38 5,50 60,72 35,88 10,102',
        '105,3 98,42 65,62 80,42 84,70 103,98 100,52 108,75 125,96 62,95 25,88 10,100 82,92 60,98 55,102 85,15 50,25 5,22 50,60 40,70 25,80',
        '115,3 105,38 70,50 90,38 95,62 130,67 110,45 120,60 142,66 60,62 25,55 8,65 80,62 60,66 50,68 95,15 60,22 20,20 55,48 45,47 32,45',
        '150,16 115,32 75,35 105,32 90,45 125,45 115,38 135,45 155,44 40,35 25,35 8,42 45,25 30,30 20,36 130,18 105,15 80,5 70,30 50,25 35,25',
        '172,16 130,32 92,38 125,32 105,45 140,45 132,38 150,45 183,44 50,35 28,35 8,42 60,25 35,30 20,36 150,18 125,14 105,5 85,30 65,25 50,25']
CROUCH = '112,4 106,48 72,84 88,52 72,84 90,118 116,58 114,88 130,122 66,120 50,122 50,104 124,80 112,104 112,124 90,22 50,45 4,64 68,74 36,96 6,118'
LEAP = '105,4 100,48 84,86 100,52 120,76 147,55 85,55 80,60 84,66 50,132 18,162 8,186 122,102 86,122 82,148 82,22 45,45 5,50 75,80 45,102 8,115'
LEGS = 'kN aN tN kF aF tF'.split()

def poly(shape, pts):
    m = Image.new('L', (shape[1], shape[0])); ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255); return np.array(m) > 0
def erase(im, pts):
    """Takes out a stray hand drawn beside her chest and closes the outline."""
    m = poly(im.shape, pts) & (im[..., 3] > 0); im[m, 3] = 0; r = ni.binary_dilation(m) & (im[..., 3] > 0); im[r, :3] = (24,22,34)
def cut(im, pts, keep):
    im = im.copy(); m = poly(im.shape, pts); im[~m if keep else m, 3] = 0; return im
def under(top, low, dx, dy):
    """`low` with `top` pasted over it at (dx, dy)."""
    h, w = max(low.shape[0], dy+top.shape[0]), max(low.shape[1], dx+top.shape[1]); o = np.zeros((h, w, 4), np.uint8); o[:low.shape[0], :low.shape[1]] = low
    m = top[..., 3] > 0; o[dy:dy+top.shape[0], dx:dx+top.shape[1]][m] = top[m]; return o

STRAY = {3: [(118,50),(147,48),(147,70),(121,74),(121,62)], 1: [(115,52),(126,50),(126,72),(118,72),(116,62)], 4: [(113,50),(126,50),(126,68),(118,66)], 2: [(113,50),(132,48),(132,72),(118,72),(115,60)]}
def run_drawings():
    """Six drawings of one step. Two lack her far arm and one has a half-faded arm, so those borrow from their neighbours."""
    im = {k: v[0].copy() for k, v in enumerate(row(40, 276))}; src = im[4].copy()
    m = poly(src.shape, [(84,60),(60,66),(38,80),(38,90),(52,88),(70,80),(84,74)]) & (src[..., 3] > 0); r, g, b = (src[..., i].astype(int) for i in range(3)); m &= (r-b > 20) & (g > b-8)
    m = ni.binary_dilation(ni.binary_opening(m)) & (src[..., 3] > 0); ys, xs = np.where(m)
    for k, dx, dy in ((1, -6, 4), (5, -12, 4)): q = xs+dx >= 0; im[k][ys[q]+dy, xs[q]+dx] = src[ys[q], xs[q]]
    for k, p in STRAY.items(): erase(im[k], p)
    up = cut(im[2], [(64,104),(76,92),(102,102),(138,118),(138,207),(0,207),(0,150),(58,120)], False); low = cut(im[0], [(77,86),(102,95),(108,100),(135,130),(135,214),(15,214),(15,185),(44,142),(58,106)], True)
    o = np.zeros((214, 152, 4), np.uint8); o[4:4+up.shape[0], 8:8+up.shape[1]] = up; m = low[..., 3] > 0; o[:, :low.shape[1]][m] = low[m]; im[0] = o; return im

def stride_drawing(k, p, p2):
    """Legs of run drawing k under the upper body of run drawing 2, whose arms are taken off. p, p2: the hips of the two."""
    im = [v[0].copy() for v in row(40, 276)]; up, low = im[2], im[k]; at = lambda q, v: np.array(v, float)+q
    erase(up, STRAY[2])
    for pts in ([(66,60),(79,58),(82,66),(80,78),(64,88),(56,104),(36,106),(34,88),(52,70)], [(101,84),(106,81),(115,80),(142,70),(142,106),(101,106)]): up = cut(up, pts, False)
    up = cut(up, at(p2, [(-23,10),(-11,2),(15,10),(51,24),(51,140),(-90,140),(-90,60),(-29,26)]), False); low = cut(low, at(p, [(-20,-4),(-8,-3),(14,4),(48,26),(60,130),(-110,130),(-110,80),(-50,42),(-36,12)]), True)
    g = np.round(np.maximum(p2-p, 0)).astype(int); low = np.pad(low, ((g[1], 0), (g[0], 0), (0, 0))); d = np.round(p-p2).astype(int)+g; return under(low, up, 0, 0) if not d.any() else under(low, np.pad(up, ((d[1], 0), (d[0], 0), (0, 0))), 0, 0), up

# ---------- the bow shot picture ----------
SHOT = np.asarray(Image.open(os.path.join(HERE, 'bow_shot.png')).convert('RGB')).astype(np.float32)
DRAW_ARM = [(90,170),(92,160),(104,150),(130,150),(131,146),(152,146),(158,146),(165,141),(178,139),(185,143),(188,150),(190,162),(176,166),(152,168),(130,171),(124,178),(100,180),(91,176)]
BOW_ARM = [(240,146),(256,143),(290,139),(318,134),(324,127),(332,125),(353,123),(356,140),(351,152),(338,155),(318,154),(300,161),(285,166),(250,174),(240,172)]
BOW = [[(262,0),(278,0),(278,18),(290,27),(302,32),(330,51),(345,65),(349,80),(343,85),(343,100),(353,104),(351,115),(340,118),(326,115),(322,107),(332,100),(320,92),(320,82),(327,82),(317,64),(300,49),(282,39),(269,28),(265,18),(262,14)],
       [(336,112),(348,112),(350,154),(336,154)],
       [(338,150),(352,151),(355,161),(360,163),(359,174),(353,177),(365,187),(363,199),(355,216),(341,234),(318,255),(319,268),(315,274),(320,281),(320,290),(306,287),(300,270),(301,259),(310,249),(322,235),(333,220),(335,202),(333,176),(327,172),(335,160)]]
def lift(polys, holes=(), lines=()):
    """Cuts a piece of the picture free: whatever looks like the wall behind and touches the edge goes."""
    m = np.zeros(SHOT.shape[:2], bool); c = G(SHOT, (1.3, 0, 0))                # the picture has scan lines
    for p in polys: m |= poly(m.shape, p)
    for p in holes: m &= ~poly(m.shape, p)
    bad = np.zeros_like(m)
    for a, b, w in lines: g = Image.new('L', m.shape[::-1]); ImageDraw.Draw(g).line([a, b], fill=255, width=w); bad |= np.array(g) > 0
    bad &= (c[..., 2] > c[..., 0]+12) & (c[..., 1] > 95) | (c.min(-1) > 170); bad = ni.binary_dilation(bad, iterations=1) & (bad | (lum(c) < 200))
    i = ni.distance_transform_edt(bad, return_indices=True)[1]; c = c[i[0], i[1]]
    wall = m & (c.max(-1)-c.min(-1) < 46) & (c.max(-1) > 52) & (c.max(-1) < 190)
    for _ in range(4): m &= ~(wall & ni.binary_dilation(~m))
    m = ni.binary_opening(m, np.ones((2, 2))); k = K/2; h, w = m.shape; size = (int(w*k), int(h*k)); f = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize(size, Image.BOX))
    i = ni.distance_transform_edt(~m, return_indices=True)[1]; c = c[i[0], i[1]]; rgb = np.stack([f(c[..., j]) for j in range(3)], -1); im = dye(np.dstack([rgb, (f(m*1.) > .5)*255.]))
    q = im[..., :3]; q = q+.45*(q-G(q, (1.2, 1.2, 0))); h_, s_, v_ = rgb2hsv(q.clip(0, 255)); skin = (h_ > 4) & (h_ < 32) & (s_ > .25) & (v_ > .3); h_ = np.where(skin, 23+(h_-20)*.5, h_); s_ = np.where(skin, np.clip(s_*1.2, 0, .74), np.clip(s_*1.12, 0, 1)); v_ = np.where(skin, np.clip(v_*1.36, 0, .97), np.clip(v_*1.08, 0, 1)); im[..., :3] = hsv2rgb(h_, s_, v_); return im
GRIP, NOCK = np.array([169., 70.]), (np.array([134., 11.]), np.array([151., 131.]))      # in half-size pixels: her fist, and where the string ties on

class Drawing:
    """A drawing K times enlarged, its joints in world coordinates, and how strongly each bone holds each pixel."""
    def __init__(s, im, J, off, big=None):
        off = np.array(off, float); s.J = {k: np.array(v, float)+off for k, v in J.items()}
        if big is None:
            face = np.array(J['h'])*.45+np.array(J['n'])*.55+[9, 2]; im = dye(clean(scrub(im, J))); s.im, p = enlarge(im, K, 3, face=face); s.o = off*K-p
        else: s.im, s.o = big, off*K
        pad = 40; s.im = np.pad(s.im, ((pad, pad), (pad, pad), (0, 0))); s.o = s.o-pad; h, w = s.im.shape[:2]
        y, x = np.mgrid[0:h, 0:w]; s.P = (np.stack([x, y], -1)+s.o)/K; hue, sat, _ = rgb2hsv(s.im[..., :3]); s.hair = G(((hue > 300) & (sat > .3) & (s.im[..., 3] > 0)).astype(float), 3.2); s.grip()
    def grip(s):
        hold = []
        for a, b in BONES:
            d = np.maximum(segd(s.P, s.J[a], s.J[b])-RAD.get((a, b), 5)*.8, 0); q = 1/(d+2.2)**4
            hold.append(q*(np.clip(s.hair*3, .0001, 1) if a in 'rm' else np.clip(1-s.hair, .02, 1) if (a, b) not in (('n','h'),('h','r')) else 1))
        hold = np.stack(hold, -1); s.hold = hold/hold.sum(-1, keepdims=True); s.far = np.hypot(*(s.P-s.J['r']).transpose(2, 0, 1)); s.tail = np.clip(s.far/max(np.hypot(*(s.J['r']-s.J['t'])), 1), 0, 1.3)
    def slim(s, a, b, by=.17, R=21):
        """Draws in the shoulder and upper arm between joints a and b; what lies around them follows smoothly."""
        A, B = s.J[a], s.J[b]; u = B-A; t = np.clip(((s.P-A)@u)/max(u@u, 1), 0, 1)[..., None]; C = A+t*u; v = s.P-C; d = np.hypot(v[..., 0], v[..., 1]); g = by*np.clip(1-(d/R)**2, 0, 1)**2*(1-.8*t[..., 0])
        X = np.round((C+v*(1+g[..., None]))*K-s.o).astype(int); h, w = s.im.shape[:2]; s.im = s.im[X[..., 1].clip(0, h-1), X[..., 0].clip(0, w-1)]
    def shine(s):
        """Turns skin-coloured glints on the crown of her head into pink ones."""
        hue, sat, v = rgb2hsv(s.im[..., :3]); m = ((hue < 65) | (sat < .25)) & (v > .7) & (s.hair > .5) & (np.hypot(*(s.P-s.J['h']-[-2, 12]).transpose(2, 0, 1)) < 24); s.im[m, :3] = s.im[m, :3]*.35+np.array([250, 120, 165])*.65
    def face(s, other):
        """Puts on the face of another drawing, lined up by the eye. For the kneeling head, whose profile is pinched."""
        eye = np.array([-1.5, -17])+other.J['n']; at = np.array([6., -12.])+s.J['n']; h, w = s.im.shape[:2]; to = lambda o: [((x+at[0])*K-o[0], (y+at[1])*K-o[1]) for x, y in [(-9,-3),(-3,-8),(2,-13),(5,-20),(12,-27),(26,-27),(26,8),(14,17.5),(2,17.5),(-4,13),(-9,7)]]
        m = poly((h, w), to(s.o)); ys, xs = np.where(m); d = np.round((eye-at)*K+s.o-other.o).astype(int); s.im[ys, xs] = other.im[ys+d[1], xs+d[0]]
    def bend(s, T, wave):
        """How far each pixel moves (in sheet pixels) to bring the joints to T, plus a wave running down her hair."""
        D = np.zeros(s.P.shape)
        for i, (a, b) in enumerate(BONES):
            A, B, A2, B2 = s.J[a], s.J[b], T[a], T[b]; u, v = B-A, B2-A2; z = complex(*v)/complex(*u) if np.hypot(*u) > 3 else 1; r = abs(z); z = z/r*np.clip(r, .6, 1.6) if r > 1e-3 else 1
            q = (s.P[..., 0]-A[0]+1j*(s.P[..., 1]-A[1]))*z; c = complex(*((A2+B2)/2))-complex(*((B-A)/2))*z; D += s.hold[..., i, None]*(np.stack([q.real+c.real, q.imag+c.imag], -1)-s.P)
        amp, ph = wave; g = amp*np.clip(s.hair*1.6, 0, 1)*s.tail**1.5; D[..., 1] += g*np.sin(s.far/17-ph); D[..., 0] += .45*g*np.cos(s.far/21-ph+.6); return G(D, (2.4, 2.4, 0))*K
    def paint(s, canvas, T, wave=(0, 0)):
        D = s.bend(T, wave); h, w = D.shape[:2]; y, x = np.mgrid[0:canvas.shape[0], 0:canvas.shape[1]]; Y = np.stack([x, y], -1)-s.o; X = Y.copy()
        near = lambda X: [np.clip(X[..., 1], 0, h-1), np.clip(X[..., 0], 0, w-1)]; at = lambda X: np.stack([ni.map_coordinates(D[..., k], near(X), order=1) for k in (0, 1)], -1)
        for _ in range(12): X = X*.4+.6*(Y-at(X))
        ok = np.hypot(*(X+at(X)-Y).transpose(2, 0, 1)) < 3.5; i = np.round(X).astype(int); ok &= (i[..., 0] >= 0) & (i[..., 0] < w) & (i[..., 1] >= 0) & (i[..., 1] < h); i[~ok] = 0; q = s.im[i[..., 1], i[..., 0]]; m = ok & (q[..., 3] > 127); canvas[m] = q[m]; return canvas

def grown(im, J):
    """A cleaned, enlarged piece without joints."""
    f = np.array(J['h'])*.45+np.array(J['n'])*.55+[9, 2]; return enlarge(dye(clean(scrub(im, J))), K, 3, face=f)
def scarfed(im, d):
    "Her scarf from the leaping drawing, tied behind her waist. d: as in armed()."
    s = cut(row(540, 752)[3][0], [(0,98),(30,91),(50,85),(66,77),(75,75),(75,86),(70,93),(60,99),(48,111),(38,114),(0,126)], True)[70:, :100]; x, y = int(d[0]-9), int(d[1]+62); return under(im, np.pad(s, ((max(y, 0), 0), (max(x, 0), 0), (0, 0))), 0, 0)
def armed(im, J, off, d, both=True):
    """Her own body with the two arms of the bow shot, or only the one that holds the bow. d: where the kneeling drawing's corner lies in this one."""
    d = np.array(d)
    if both: im = cut(im, np.array([(66,41),(66,60),(72,60),(72,72),(66,78),(63,86),(48,104),(34,104),(38,72),(46,59),(56,47)])+d, False)
    im = cut(im, np.array([(103,45),(146,58),(146,106),(116,102),(102,66)])+d, False); im = scarfed(im, d)
    p = 40; im = np.pad(im, ((p, 0), (0, 2*p), (0, 0))); d = d+[0, p]; J = {k: np.array(v)+[0, p] for k, v in J.items()}; a, q = grown(im, J)
    arm = None
    for pts, at in ((BOW_ARM, FAR), (DRAW_ARM, NEAR))[:1+both]:
        up = lift([pts]); x, y = np.round((d+at)*K+q).astype(int); m = up[..., 3] > 127; ys, xs = np.where(m)
        if at is NEAR: arm = up, np.array([x, y])                       # stays loose, so it can draw the string
        else: a[ys+y, xs+x] = up[ys, xs]
    for k, v in dict(sF=(102,52), eF=(125,47), hF=(149,42), **(dict(sN=(74,50), eN=(49,57), hN=(94,47)) if both else {})).items(): J[k] = d+v
    o = np.array(off)-[0, p]-q/K; r = Drawing(None, {k: v+q/K for k, v in J.items()}, o, a)
    if arm: r.arm = arm[0], arm[1]+np.round(o*K).astype(int)
    return r
FAR, NEAR = np.array([-20, -28]), np.array([1.5, -27])

def make(name):
    X0 = 66
    if name[0] == 'run':
        k = name[1]; J = parse(RUN[k]); im = run_drawings()[k]; base = {3: 217, 1: 226, 4: 230, 5: 229, 0: 229, 2: 226}[k]; return Drawing(im, J, (PX-J['p'][0], base-im.shape[0]))
    if name[0] == 'stride':                                            # the same legs under one armless upper body; sprint() paints both arms
        k = name[1]; J, J2 = parse(RUN[k]), parse(RUN[2]); im, top = stride_drawing(k, J['p'], J2['p']); g = np.round(np.maximum(J2['p']-J['p'], 0)); d = J['p']-J2['p']+g; base = {3: 217, 1: 226, 4: 230, 5: 229, 0: 229, 2: 226}[k]
        return Drawing(im, {q: (J[q]+g if q in LEGS+['p'] else J2[q]+d) for q in J}, (PX-J['p'][0]-g[0], base-g[1]-row(40, 276)[k][0].shape[0]))
    fall = [o[0] for o in row(785, 998)]; J = [parse(j) for j in FALL]; ox = [0,-8,0,12,22,24,22,9]; off = lambda i: (X0+ox[i], GROUND-fall[i].shape[0])
    y, x = np.mgrid[0:fall[0].shape[0], 0:fall[0].shape[1]]; fall[0][(np.abs(x-89) < 7) & (np.abs(y-46) < 5) & (fall[0][..., :3].min(-1) > 120), :3] = (52,22,34)      # a white speck under her chin
    if name[0] == 'fall': i = name[1]; return Drawing(fall[i], J[i], off(i))
    up4 = [(74,74),(96,84),(103,80),(116,102),(140,120),(140,140),(8,140),(8,108),(42,104),(60,92)]
    low = {1: [(76,78),(112,82),(121,100),(140,130),(143,186),(30,186),(30,155),(55,132),(66,122),(76,100)], 2: [(72,70),(102,78),(106,86),(125,110),(141,163),(20,163),(20,140),(48,112),(62,104),(64,86)]}
    c = fall[3][..., :3].astype(int); y, x = np.mgrid[0:c.shape[0], 0:c.shape[1]]; m = (y > 74) & (y < 109) & (x < 46) & ((c[..., 2] > c[..., 0]) | (x < 37)); fall[3][m, 3] = 0      # its scarf is cut in two by her arm, so she wears the leaping one, see scarfed()
    fall[3] = cut(fall[3], [(66,60),(72,59),(73,64),(72,71),(66,77),(56,79),(50,87),(47,88),(50,80),(52,72),(57,65)], False); fall[3] = cut(fall[3], [(41,64),(46,64),(46,69),(41,72)], False)      # bits of the quiver strap
    fall[3] = np.pad(fall[3], ((0, 0), (20, 0), (0, 0)))
    for k in J[3]: J[3][k] = J[3][k]+[20, 0]
    J[3].update(c0=np.array([88., 74.]), c1=np.array([60., 94.]), c2=np.array([18., 107.])); ox[3] -= 20; up4 = [(94,74),(116,84),(123,80),(136,102),(160,120),(160,140),(0,140),(0,122),(50,112),(80,92)]
    if name[0] in ('reach', 'half', 'raise', 'aim'):                            # level head and open arms of the kneeling drawing on standing or half-crouched legs
        i = 2 if name[0] == 'half' else 1; hip = np.array(J[i]['p'])-J[3]['p']; hip = np.round(hip+([0, 0] if i == 2 else [2, -2])).astype(int); top = cut(fall[3], up4, False); lo = cut(fall[i], low[i], True)
        g = np.array([24, max(0, -hip[1])]); lo = np.pad(lo, ((g[1], 0), (g[0], 0), (0, 0))); im = under(top, lo, *(hip+g)); q = {k: np.array(J[i][k] if k in LEGS+['p'] else J[3][k]+hip)+g for k in J[i]}
        return armed(im, q, np.array(off(i))-g, hip+g+[20, 0], name[0] == 'aim') if name[0] in ('aim', 'raise') else Drawing(scarfed(im, hip+g+[20, 0]), q, np.array(off(i))-g)
    if name[0] == 'crouch': im = row(325, 488)[2][0]; return Drawing(im, parse(CROUCH), (PX-78, GROUND-im.shape[0]))
    if name[0] == 'leap': im = row(540, 752)[3][0]; return Drawing(im, parse(LEAP), (PX-84, GROUND-14-im.shape[0]))
NAMES = [('run', k) for k in (2,5)]+[('stride', k) for k in (3,1,4,5,0,2)]+[('fall', k) for k in range(8)]+[(n,) for n in ('reach','half','raise','aim','crouch','leap')]

# ---------- jointed pieces, for the moves the sheet has no drawings of ----------
S = ("fall", 0)                                                        # the standing drawing
# Two hands drawn by hand, pixel by pixel, because the sheet only has a stub: hanging down, thumb to the front.
SKIN = dict(k=(30,15,24), s=(112,54,38), d=(166,94,56), m=(212,148,96), l=(234,178,122))
OPEN = """..kdmllmk....
..kdmlllmk...
.kdmmlllmmk..
.kdmmllllmmk.
.kdmmllllmlmk
.kdmmlllsmlmk
.kdmmlllmkmlk
.kdmsmlsmkmlk
.kmlsmlsmkmmk
.kmlsmlsmlkk.
.kmlsmlsmlk..
.kmmsmlsmmk..
.kdmsmmsmk...
..kkkmmkk....
....kkk......""".split()
FIST = """..kdmllmk....
..kdmlllmk...
.kdmmllllmk..
.kdmmllllllk.
kdmmmlllmmllk
kdmmmllmslllk
kdmmmmlmsmllk
kdsmsmmsmsmlk
kmlsmlsmlsmmk
kmlsmlsmlkkk.
kmmsmmsmmk...
.kdkddkddk...
..kkkkkkk....""".split()
def give_hand(im, o, grid, dim=1.0):
    """Paints a hand below the bangle of the standing drawing's near arm; o as in Drawing."""
    h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w]; X, Y = (x+o[0])/K, (y+o[1])/K; hue, sat, v = rgb2hsv(im[..., :3]); old = (Y > 133) & (Y < 149.5) & (X > 100) & (X < 114) & ((hue < 48) | (hue > 330) | (v < .3)) & (Y < 149-.75*np.maximum(103-X, 0)); im[old, 3] = 0
    i, j = np.floor(Y-133).astype(int), np.floor(X-102.4+(Y-133)*.12).astype(int)
    for a, row_ in enumerate(grid):
        for b, c in enumerate(row_):
            if c != '.': m = (i == a) & (j == b); im[m, :3] = np.array(SKIN[c])*(dim if c != 'k' else 1); im[m, 3] = 255
class Piece:
    """Part of a finished drawing on a chain of bones. Every point of the new picture is traced back through the bones near it,
    so knees and elbows bend softly and a limb can turn as far as it likes."""
    def __init__(s, src, pts, J, bones, soft=2.5, dim=1.0, fill=None, head=None):
        d = D[src]; s.o, s.J, s.bones, s.soft = d.o, {k: np.array(v, float) for k, v in J.items()}, bones, soft; s.head = head; h, w = d.im.shape[:2]; to = lambda q: [(x*K-d.o[0], y*K-d.o[1]) for x, y in q]
        s.im = d.im.copy(); s.hair, s.tail, s.fr = d.hair, d.tail, d.far
        if fill:                                                       # paint out what lay over it
            hole = poly((h, w), to(fill)); i = ni.distance_transform_edt(hole | (s.im[..., 2] < s.im[..., 0]+45), return_indices=True)[1]; s.im[hole, :3] = G(s.im[i[0], i[1], :3], (1.5, 1.5, 0))[hole]; s.im[hole, 3] = 255
        s.im[~poly((h, w), to(pts)), 3] = 0; s.im[..., :3] *= dim
    def bare(s):
        """Keeps only the arm itself, with a dark edge below the shoulder, where it joins her body: no slivers of the hair and cloth around it."""
        hue, sat, v = rgb2hsv(s.im[..., :3]); a = s.im[..., 3] > 127; m = a & (hue > 12) & (hue < 62) & (sat > .25) & (v > .34); m = ni.binary_opening(ni.binary_closing(np.pad(m, 9), iterations=5)[9:-9, 9:-9] & a, iterations=2)
        n, k = ni.label(m); m = n == 1+np.argmax(ni.sum(m, n, range(1, k+1))); m = ni.binary_fill_holes(m); rim = ni.binary_dilation(m, iterations=2) & ~m; y, x = np.mgrid[0:m.shape[0], 0:m.shape[1]]; u = s.J['k']-s.J['p']; along = ((np.stack([x, y], -1)+s.o)/K-s.J['p'])@u/np.hypot(*u); rim &= along > 7; m &= (along > -4) | (np.hypot(*((np.stack([x, y], -1)+s.o)/K-s.J['p']).transpose(2, 0, 1)) < 8.5); m &= (along > 7) | (v > .5); s.im[~m, 3] = 0; s.im[rim] = [30, 15, 24, 255]; return s
    def paint(s, c, T, wave=(0, 0)):
        y, x = np.mgrid[0:c.shape[0], 0:c.shape[1]]; P = np.stack([x, y], -1)/K; fit = True; R = [cmath.phase(complex(*(s.J[b]-s.J[a]))/complex(*(T[b]-T[a]))) for a, b in s.bones]
        w = np.stack([1/(segd(P, T[a], T[b])+s.soft)**4 for a, b in s.bones]); w /= w.sum(0); X = np.zeros(P.shape)
        if s.head is not None:                                         # her face stays stiff: only the neck and the loose hair may bend
            i = s.bones.index(('n','h')); v = complex(*(s.head-s.J['n']))*np.exp(-1j*R[i]); o = T.get('neck', T['n']); r = np.hypot(P[..., 0]-o[0]-v.real, P[..., 1]-o[1]-v.imag); g = np.clip((31-r)/11, 0, 1); g = g*g*(3-2*g); w *= 1-g; w[i] += g
        def turn(j, r, at=None): at = T[j] if at is None else at; t = (P[..., 0]-at[0]+1j*(P[..., 1]-at[1]))*np.exp(1j*r); return np.stack([t.real+s.J[j][0], t.imag+s.J[j][1]], -1)
        if all(a[1] == b[0] for a, b in zip(s.bones, s.bones[1:])) and len(R) > 1:      # a limb: turn about the joints it shares, so a sharp knee keeps its thickness
            for k in range(1, len(R)): R[k] = R[k-1]+(R[k]-R[k-1]+math.pi) % TAU-math.pi
            r = sum(q*v for q, v in zip(w, R)); u = w[:-1]*w[1:]+1e-9*(w[:-1]+w[1:]); u /= u.sum(0)
            for q, (_, b) in zip(u, s.bones): X += q[..., None]*turn(b, r)
            fit = np.min([segd(P, T[a], T[b]) for a, b in s.bones], 0) < 23      # nothing sits further from the bone than her trousers do
        else:
            for q, v, (a, b) in zip(w, R, s.bones): X += q[..., None]*turn(a, v, T.get('neck') if b == 'h' else None)
        X = X*K-s.o; h, n = s.im.shape[:2]
        if wave[0]:
            i = [np.clip(X[..., 1], 0, h-1), np.clip(X[..., 0], 0, n-1)]; at = lambda f: ni.map_coordinates(f, i, order=1); f, g = at(s.fr), wave[0]*np.clip(at(s.hair)*1.6, 0, 1)*at(s.tail)**1.5; X = X-K*np.stack([.45*g*np.cos(f/21-wave[1]+.6), g*np.sin(f/17-wave[1])], -1)
        i = np.round(X).astype(int); ok = (i[..., 0] >= 0) & (i[..., 0] < n) & (i[..., 1] >= 0) & (i[..., 1] < h); i[~ok] = 0; q = s.im[i[..., 1], i[..., 0]]; m = ok & fit & (q[..., 3] > 127); c[m] = q[m]; return c
def way(deg): r = math.radians(deg); return np.array([math.sin(r), math.cos(r)])      # 0 is straight down, + is forward
def pieces():
    A = ('aim',); L = [('p','k'), ('k','a'), ('a','t')]; M = [('p','k'), ('k','a')]; q = {}      # an arm's a and t are its wrist and fingertips
    q['legN'] = Piece(S, [(129,121),(146,126),(147,160),(146,165),(146,172),(139,192),(125,200),(128,232),(98,232),(98,215),(106,196),(103,180),(110,160),(120,132)], dict(p=(138,126), k=(124,172), a=(114,209), t=(122,226)), L)
    q['legF'] = Piece(S, [(147,128),(158,126),(170,146),(180,170),(180,196),(172,203),(188,220),(188,231),(150,231),(155,200),(146,190),(147,165)], dict(p=(156,128), k=(162,172), a=(163,209), t=(180,225)), L, dim=.86, fill=[(147,126),(160,126),(166,142),(159,144),(159,170),(147,170)])
    q['kneelN'] = Piece(('fall', 3), [(143,164),(160,174),(161,222),(158,233),(130,233),(110,222),(106,233),(88,233),(88,215),(104,196),(118,206),(114,198),(120,188),(134,178)], dict(p=(150,176), k=(146,217), a=(116,213), t=(101,226)), L, 5)      # drawn kneeling
    q['belt'] = Piece(A, [(139,120),(147,120),(158,125),(168,122),(169,136),(169,168),(163,173),(157,168),(157,137),(140,131)], dict(p=(158,129), a=(158,137), t=(163,170)), [('p','a'), ('a','t')])
    arm = (S, [(118,79),(132,79),(136,85),(136,92),(129,104),(123,112),(119,127),(116,148),(104,147),(101,142),(100,132),(107,112),(116,93)], dict(p=(128,88), k=(115,112), a=(109,131), t=(107,146)), L, 1.5)
    for name, grid in (('arm', OPEN), ('fist', FIST)):
        for side, dim in (('N', 1.), ('F', .84)): p = q[name+side] = Piece(*arm, dim).bare(); y, x = np.mgrid[0:p.im.shape[0], 0:p.im.shape[1]]; Y = (y+p.o[1])/K; p.im[(Y > 133) | (Y > 129.5) & ((x+p.o[0])/K < 105), 3] = 0; give_hand(p.im, p.o, grid, dim)
         # the sheet never shows her far arm whole, so it is the near one in shade
    q['bowF'] = Piece(A, [(170,89),(200,84),(230,78),(230,104),(200,101),(178,106),(170,103)], dict(p=(172,98), k=(197,94), a=(221,89)), M, 1.5)
    q['body'] = Piece(A, [(60,20),(200,20),(200,88),(186,88),(180,92.5),(174,92.5),(172,93),(169,97),(170,103),(174,109),(174,118),(166,120),(167,131),(141,128),(141,110),(120,110),(112,118),(60,118)], dict(p=(158,129), n=(161,92), h=(163,60), r=(146,70), m=(117,85), t=(78,96)), [('p','n'), ('n','h'), ('r','m'), ('m','t')], 4, head=np.array([168., 76.]))
    q['scarf'] = Piece(A, [(58,138),(88,130),(110,124),(126,114),(139,112),(139,130),(130,138),(118,147),(100,153),(58,167)], dict(p=(138,122), k=(112,138), a=(70,150)), M, 4); return q
def limb(name, at, *deg):
    """Joints of a limb hanging from `at`, its bones pointing the given ways. A hand left out follows its forearm."""
    J = Q[name].J
    if 't' in J and len(deg) == 2: a, b = J['a']-J['k'], J['t']-J['a']; deg = (*deg, deg[1]+math.degrees(math.atan2(*b)-math.atan2(*a)))
    k = list('pkat')[:len(deg)+1]; T = {'p': np.array(at, float)}
    for a, b, d in zip(k, k[1:], deg): T[b] = T[a]+np.hypot(*(J[b]-J[a]))*way(d)
    return T
POSE = dict(lean=0, head=0, lift=(0,0), legN=(-14,-10,25), legF=(6,0,45), armN=(-20,-12), armF=(25,45), hair=(0,0), scarf=(0,0), tab=0, wave=(2,0))
def figure(c, at=None, floor=GROUND-1, bow=False, near=True, kneel=False, hips=None, **q):
    """Paints her in a pose, standing on the floor unless `at` says where her hips are. Leans and hair turn from how they were drawn; `lift` moves her head, and her neck stretches to follow."""
    q = {**POSE, **q}; spin = lambda v, d: (lambda r: np.array([v[0]*math.cos(r)-v[1]*math.sin(r), v[0]*math.sin(r)+v[1]*math.cos(r)]))(math.radians(d)); hip = hips or {'legN': (-6,5), 'legF': (5,5)}
    legN = 'kneelN' if kneel else 'legN'; P = np.array([PX+4., 100.]) if at is None else np.array(at, float)
    if kneel: hip['legN'] = (-13,4)
    legs = {k: limb(legN if k == 'legN' else k, P+v, *q[k]) for k, v in hip.items()}
    if at is None:                                                     # lowest heel, toe or knee touches the floor
        low = -1e9
        for k, T in legs.items():
            if kneel and k == 'legN': low = max(low, T['k'][1]+12); continue
            J = Q[k].J; r = math.atan2(*(T['t']-T['a']))-math.atan2(*(J['t']-J['a'])); low = max(low, T['k'][1]+21, *[(T['a']+spin(np.array(v), -math.degrees(r)))[1] for v in SOLE[k]])
        up = np.array([0, floor-low]); P = P+up; legs = {k: {a: v+up for a, v in T.items()} for k, T in legs.items()}
    B = Q['body'].J; T = {'p': P}; T['n'] = P+spin(B['n']-B['p'], q['lean']); T['neck'] = T['n']+q['lift']; T['h'] = T['neck']+spin(B['h']-B['n'], q['lean']+q['head']); T['r'] = T['neck']+spin(B['r']-B['n'], q['lean']+q['head']); T['m'] = T['r']+spin(B['m']-B['r'], q['hair'][0]); T['t'] = T['m']+spin(B['t']-B['m'], q['hair'][1])
    on = lambda x, y: P+spin(np.array([x, y])-B['p'], q['lean']); s = Q['scarf'].J; b = Q['belt'].J; far = 'bowF' if bow else 'armF'; F, N = limb(far, on(*((174, 99) if bow else (169, 98))), *q['armF']), limb('armN', on(146, 97)+np.array(q['lift'])*[.3, .7], *q['armN'])
    S0 = P+spin(s['p']-B['p']+[3, 2], q['lean']*.5); S1 = S0+spin(s['k']-s['p'], q['scarf'][0]); Q['scarf'].paint(c, dict(p=S0, k=S1, a=S1+spin(s['a']-s['k'], q['scarf'][1])))
    Q[far].paint(c, F); Q['legF'].paint(c, legs['legF']); front = q['legN'][0] > 70; front or Q[legN].paint(c, legs['legN']); a = P+spin(b['a']-b['p'], q['lean']*.4); Q['body'].paint(c, T, q['wave']); Q['belt'].paint(c, dict(p=P, a=a, t=a+spin(b['t']-b['a'], q['tab'])))
    if front: Q[legN].paint(c, legs['legN'])                         # curled up, her knee is in front of her chest
    if near: Q['armN'].paint(c, N)
    return dict(P=P, on=on, hF=(F['a']+F.get('t', F['a']))/2, hN=(N['a']+N['t'])/2, n=T['n'], **{k+a: v for k, t in legs.items() for a, v in t.items()})
def blend(A, B, t): A, B = {**POSE, **A}, {**POSE, **B}; return {k: tuple(np.array(A[k], float)*(1-t)+np.array(B[k], float)*t) if isinstance(A[k], tuple) else A[k] if A[k] == B[k] else A[k]*(1-t)+B[k]*t for k in A}
def around(keys, t):
    """Smooth closed curve through evenly spaced keys; t from 0 to 1."""
    k = np.array(keys, float); n = len(k); i = int(t*n) % n; f = t*n-int(t*n); a, b, c, d = (k[(i+o) % n] for o in (-1, 0, 1, 2)); return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
def whirl(f, mid, to, deg):
    """The finished picture turned about `mid`, which lands on `to`."""
    r = math.radians(deg); (a, b), (p, q) = np.array(mid)*K, np.array(to)*K; y, x = np.mgrid[0:H, 0:W]; u, v = x-p, y-q; X = np.round(a+u*math.cos(r)+v*math.sin(r)).astype(int); Y = np.round(b-u*math.sin(r)+v*math.cos(r)).astype(int)
    ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); o = np.zeros_like(f); o[ok] = f[Y[ok], X[ok]]; return o
# The sheet smears the arm she swings back in the two run drawings the jump uses, and breaks or fades it where she staggers and kneels. Each entry: the arm drawn there, her shoulder, the ways her upper arm and forearm point, and whether it is her far arm.
KNEEL_ARM = np.array([(-26,13),(-26,24),(-34,29),(-42,41),(-47,51),(-57,51),(-58,40),(-51,27),(-43,15)]); KNEELERS = [('fall', 3), ('reach',), ('half',), ('raise',)]      # these four share an upper body
BACK_ARM = {('run', 5): ([(130,80),(130,96),(112,101),(92,112),(74,110),(76,97),(100,90),(120,81)], (138,78), -51, -5, True), ('fall', 1): ([(124,90),(131,108),(126,122),(130,138),(126,143),(100,146),(98,134),(107,128),(107,112),(113,98)], (130,97), -36, -12, False), ('fall', 2): ([(134,106),(137,120),(125,128),(125,150),(116,158),(98,158),(98,147),(107,140),(107,122),(120,112)], (139,115), -58, -16, False), ('run', 2): ([(134,77),(134,92),(118,102),(108,117),(98,117),(86,112),(90,99),(108,90),(122,78)], (139,79), -58, -14, False)}
def rearm(k):
    """Swaps the smeared arm of a drawing for her own clean one, elbow bent behind her."""
    old, at, up, fore, far = BACK_ARM[k]; d = D[k]; h, w = d.im.shape[:2]; hue, sat, _ = rgb2hsv(d.im[..., :3]); hair, blue = (sat > .35) & (hue > 300), (sat > .35) & (hue > 185) & (hue < 260)
    gone = poly((h, w), [(x*K-d.o[0], y*K-d.o[1]) for x, y in old]) & ~ni.binary_opening(hair | blue, np.ones((3, 3))); d.im[gone, 3] = 0
    T = limb('armN', at, up, fore); full = Q['fistN' if k[0] == 'run' else 'armN'].paint(canvas(), T); y, x = np.mgrid[0:h, 0:w]; i = np.round(np.stack([y, x], -1)+d.o[::-1]).astype(int); ok = (i >= 0).all(-1) & (i[..., 0] < H) & (i[..., 1] < W); i[~ok] = 0
    a = full[i[..., 0], i[..., 1]]; m = ok & (a[..., 3] > 127)
    if far: m &= (d.P[..., 0] < at[0]-10) | (d.P[..., 0] < at[0]) & ((d.im[..., 3] < 128) | hair); a[..., :3] *= .9      # the rest is hidden by her back
    d.im[m] = a[m]; s = 'N' if np.hypot(*(d.J['eN']-T['k'])) < np.hypot(*(d.J['eF']-T['k'])) else 'F'; d.J['e'+s], d.J['h'+s] = T['k'], (T['a']+T['t'])/2; d.grip()
def reach(name, hip, ankle):
    """Ways the thigh and shin point so that the foot lands on `ankle`, knee forward."""
    J = Q[name].J; a, b = (np.hypot(*(J[q]-J[p])) for p, q in ('pk', 'ka')); v = np.array(ankle)-hip; d = np.clip(np.hypot(*v), 20, (a+b)*.995); w = math.atan2(v[0], v[1])
    return math.degrees(w+math.acos((a*a+d*d-b*b)/(2*a*d))), math.degrees(w-math.acos((b*b+d*d-a*a)/(2*b*d)))
SOLE = {'legN': [(-7,19),(11,19)], 'legF': [(-6,15),(20,18)]}          # heel and toe, seen from the ankle
def step(name, t, hip, mid, front=36, back=44):
    """One leg of a walk: heel down, foot rolls over and pushes off, then swings through. Both feet follow the same path."""
    J = Q[name].J; t %= 1; flat = math.degrees(math.atan2(*(J['t']-J['a']))); tilt = float(np.interp(t, [0,.1,.36,.6,.72,.88,1], [18,0,0,-42,-30,8,18]))
    r = math.radians(-tilt); turn = lambda v: np.array([v[0]*math.cos(r)-v[1]*math.sin(r), v[0]*math.sin(r)+v[1]*math.cos(r)]); f = (t-.6)/.4
    x = front-(front+back)*t/.6 if t < .6 else (front-back)/2-(front+back)/2*math.cos(math.pi*f); lift = 0 if t < .6 else 7*math.sin(math.pi*f)**2
    heel, toe = (np.array(v, float) for v in SOLE[name]); c = heel if tilt > 0 else toe; ankle = np.array([mid+x+c[0]-turn(c)[0], GROUND-1-lift-max(turn(heel)[1], turn(toe)[1])]); return (*reach(name, hip, ankle), flat+tilt)
def swing(name, a, mid, reach, bend, flex=0, dip=0, wrist=14):
    """Ways an arm points while it swings, forward at a = 0. The elbow follows the shoulder a little late and opens as the hand passes the hip; the hand trails."""
    c = math.cos(a); up = mid+reach*c*(1.12-.12*c*c); fore = up+bend+flex*math.cos(a-.4)+dip*math.cos(2*a-.8); J = Q[name].J; rest = math.degrees(math.atan2(*(J['t']-J['a']))-math.atan2(*(J['a']-J['k']))); return up, fore, fore+rest+wrist*math.sin(a-.3)

# ---------- the magic bow ----------
CYAN = np.array([(236,255,255),(150,236,244),(74,184,212),(34,104,140)], np.float32)
def bow_piece(): return lift(BOW)
def dot(c, x, y, col, r=0):
    x, y = int(round(x)), int(round(y))
    if r <= y < c.shape[0]-r and r <= x < c.shape[1]-r: c[y-r:y+r+1, x-r:x+r+1] = [*col, 255]
def beam(c, a, b, cols):
    """A line of light, bright in the middle."""
    a, b = np.array(a)*K, np.array(b)*K; n = int(np.abs(b-a).max())+1; up = abs(b[0]-a[0]) > abs(b[1]-a[1])
    for t in np.linspace(0, 1, n):
        p = a+(b-a)*t
        for off, col in cols: dot(c, p[0]+(0 if up else off), p[1]+(off if up else 0), CYAN[col])
def star(c, p, r, turn=0):
    p = np.array(p)*K
    for k in range(8):
        a = k*TAU/8+turn; l = r*K*(1 if k % 2 == 0 else .55)
        for q in np.arange(2, l): dot(c, *(p+q*np.array([math.cos(a), math.sin(a)])), CYAN[0 if q < l*.5 else 1 if q < l*.8 else 2])
    dot(c, *p, CYAN[0], 2)
def draw_bow(c, hand, there, seed):
    """The bow, `there` from 0 (gone) to 1 (solid). It grows out of her fist in light, and leaves the same way."""
    b = BOWART; o = np.round((np.array(hand)-GRIP)*K).astype(int); ys, xs = np.where(b[..., 3] > 127); g = np.hypot(xs/K-GRIP[0], ys/K-GRIP[1]); reach = there*82; m = g < reach; col = b[ys, xs, :3].copy()
    hot = np.clip(1-(reach-g)/(26 if there < 1 else 1e-3), 0, 1) if there < 1 else np.zeros(len(g)); dither = (xs+ys) % 2 == 0
    col[(hot > .62)] = CYAN[0]; col[(hot > .3) & (hot <= .62)] = CYAN[1]; col[(hot > .05) & (hot <= .3) & dither] = CYAN[2]; X, Y = xs+o[0], ys+o[1]; m &= (X >= 0) & (X < c.shape[1]) & (Y >= 0) & (Y < c.shape[0]); solid = np.zeros(c.shape[:2], bool); solid[Y[m], X[m]] = True
    if there < 1:                                                      # a checkered halo, and motes that drift in
        halo = ni.binary_dilation(solid, iterations=3) & ~solid; y, x = np.where(halo); q = (x+y) % 2 == 0; c[y[q], x[q]] = [*CYAN[2], 255]
        r = np.random.default_rng(5)
        for k in range(16): a, l = r.uniform(0, TAU), r.uniform(10, 46)*(1.15-there); s = r.uniform(.6, 1); p = np.array(hand)+[l*math.cos(a+seed*.25), l*1.5*math.sin(a+seed*.25)*s]; dot(c, *(p*K), CYAN[k % 3], 1 if k % 4 == 0 else 0)
    c[Y[m], X[m], :3] = col[m]; c[Y[m], X[m], 3] = 255
def string(c, hand, pull):
    for n in NOCK: beam(c, np.array(hand)-GRIP+n, pull, [(1, 2), (0, 0)])
def arrow(c, a, b, power=1):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.hypot(*(b-a)); n = np.array([-d[1], d[0]]); beam(c, a, b, [(-1, 2), (1, 2), (0, 0)])
    for k in range(9): beam(c, b-d*k*.9+n*k*.42, b-d*k*.9-n*k*.42, [(0, 0 if k < 6 else 1)])
    for s in (1, -1):
        for k in (2, 5, 8): beam(c, a+d*k, a+d*(k-4)+n*s*3.4, [(0, 1)])

# ---------- moves ----------
def mix(A, B, t): return {k: A[k]*(1-t)+B[k]*t for k in A}
def ease(t): return t*t*(3-2*t)
def shifted(J, **k): J = {a: v.copy() for a, v in J.items()}; [J.__setitem__(a, J[a]+v) for a, v in k.items()]; return J
def turned(J, deg, about='p', only=None):
    r = math.radians(deg); M = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]); return {k: (J[about]+M@(v-J[about]) if only is None or k in only else v.copy()) for k, v in J.items()}
UPPER = 'h n sN eN hN sF eF hF r m t c0 c1 c2'.split(); TORSO = 'h n sN eN hN sF eF hF r m t'.split()
def other(J): return {**J, **{a+'N': J[a+'F'] for a in 'kat'}, **{a+'F': J[a+'N'] for a in 'kat'}}
def canvas(): return np.zeros((H, W, 4), np.float32)
def between(a, b, t, wave=(0, 0), at=.5, A=None, B=None):
    """Drawing a on its way to drawing b: it bends towards b, and b takes over half way."""
    A, B = A or D[a].J, B or D[b].J; return D[a if t < at else b].paint(canvas(), mix(A, B, t), wave)
def pose_to_pose(a, b, t, A, B, wave):
    """For drawings further apart: each bends only part of the way before the swap, and a limb heads for whichever limb of
    the other drawing is nearest, since near and far trade places between some of them."""
    if a == b: return D[a].paint(canvas(), mix(A, B, t), wave)
    def match(X, Y):                                                   # Y with its limbs named to suit X
        Y = dict(Y)
        for limb in (('kN','aN','tN'), ('eN','hN')):
            far = [k[0]+'F' for k in limb]; d = lambda p, q: sum(np.hypot(*(X[u]-X['p']-Y[v]+Y['p'])) for u, v in zip(p, q))
            if d(limb, far)+d(far, limb) < d(limb, limb)+d(far, far): Y.update({**{u: Y[v] for u, v in zip(limb, far)}, **{v: Y[u] for u, v in zip(limb, far)}})
        return Y
    q, X = (a, mix(A, match(A, B), t*.6)) if t < .5 else (b, mix(B, match(B, A), (1-t)*.6)); return D[q].paint(canvas(), X, wave)
def track(keys, i):
    """keys: (frame, drawing, joints). Finds the pair around frame i and eases between them."""
    for (f, a, A), (g, b, B) in zip(keys, keys[1:]):
        if i <= g: return a, b, ease(max(0, i-f)/(g-f)), A, B
    return b, b, 0, B, B
STEP = [('stride', k) for k in (3,1,4,5,0,2)]                             # one step; then the legs swap roles

def idle(i, n=36):
    t = TAU*i/n; b = .5-.5*math.cos(t); J = shifted(D[S].J, **{k: np.array([0, -a*b]) for k, a in dict(h=1.9, n=1.8, sN=1.9, sF=1.9, eN=1.3, eF=1.3, hN=.7, hF=.7, p=.5, r=1.8, c0=.6, m=1.2).items()})
    J['h'][0] += .8*math.sin(t-.6); J['eN'][0] -= .8*b; J['eF'][0] += .6*b; J['c2'] += [2*math.sin(t-1.2), 2.5*math.cos(t-1.2)]; J['c1'][1] += 1.2*math.cos(t-.5); J['t'] += [2.5*math.sin(t-1), 2*math.cos(t-1)]; return D[S].paint(canvas(), J, (3.4, t))
def sprint(i, n=2):
    """Two steps. The legs of the second are drawn like the first; her two arms swing once through both, so neither ever jumps."""
    k, r = divmod(i % (6*n), n); f = r/n; a, b = STEP[k], STEP[(k+1) % 6]; A = D[a].J; B = other(D[b].J) if k == 5 else D[b].J; J = mix(A, B, f)
    if k == 2 and f:                                                   # her knees pass: the free leg swings through ahead
        for q in 'kat': J[q+'N'] = A[q+'N']*.12+B[q+'N']*.88; J[q+'F'] = A[q+'F']*.45+B[q+'F']*.55
    late = f >= .5 and k != 3; T = other(J) if late and k == 5 else J; t = TAU*i/(6*n); s = t/2-.3; near, far = (J['n']+v for v in ([-12.5+2*math.cos(s), 13.5-math.cos(2*s)], [6-2.5*math.cos(s), 19-math.cos(2*s)]))      # her shoulders turn with the arms
    c = Q['fistF'].paint(canvas(), limb('armF', far, *swing('armF', s+math.pi, -15, 44, 82, 12, 14))); D[b if late else a].paint(c, T, (1.6, t)); return Q['fistN'].paint(c, limb('armN', near, *swing('armN', s, -15, 44, 82, 12, 14)))
def walk(i, n=24):
    t = i/n; a = TAU*t; sw = math.cos(a); c = canvas(); P = np.array([PX+4., 122+2*math.cos(2*a-.3)])      # her hips rise and fall alike on both steps
    hips = dict(legN=(-6,5), legF=(5,9))                               # her far leg is drawn shorter
    figure(c, P, hips=hips, lean=-3+math.cos(2*a), head=0, lift=(-4,-4.5), legN=step('legN', t, P+hips['legN'], P[0]-4), legF=step('legF', t+.5, P+hips['legF'], P[0]+2), armN=swing('armN', a+math.pi, -5, 20, 19, 9, 0, 9), armF=swing('armF', a, 3, 20, 21, 9, 0, 9), hair=(-14+2*math.sin(2*a), -16+4*math.sin(2*a-1)), scarf=(-16+4*math.sin(2*a-.5), -20+7*math.sin(2*a-1.4)), tab=-4*sw, wave=(2.6, 2*a)); return c
def crouch(i, n=24):
    t = TAU*i/n; b = .5-.5*math.cos(t); q = ('crouch',); return D[q].paint(canvas(), shifted(D[q].J, **{k: np.array([0, a*b]) for k, a in dict(h=2, n=1.8, sN=1.6, sF=1.6, eN=.8, r=1.8, m=1, p=.6).items()}, c2=np.array([1.5*math.sin(t), 2*math.cos(t)])), (3, t))
def crouch_walk(i, n=20):
    t = TAU*i/n; q = ('crouch',); s, c = math.sin(t), math.cos(t); up = lambda v: min(0, v)*4; near, far = np.array([7*s, up(c)]), np.array([-7*s, up(-c)]); bob = np.array([1.5*c*s, 1.6*abs(s)])
    J = shifted(D[q].J, kN=near*.7+bob*.5, aN=near, tN=near, kF=far*.7+bob*.5, aF=far, tF=far, hF=far, eF=far*.6+bob*.5, hN=-far*.2+near*.8, eN=near*.5+bob*.5, **{k: bob for k in ('h','n','p','sN','sF','r','c0')}); return D[q].paint(canvas(), J, (3, t))

PULL = [.35,.62,.84,1,1,-.12,-.05,.02,.16,.1,0,0]                     # how far the string is drawn, frame by frame; it slips on the sixth
def loose(c, k, solid, fist, hand, tip):
    """String, arrow and sparks over the drawn figure."""
    d = (tip-hand)/np.hypot(*(tip-hand)); mid = sum(np.array(n) for n in NOCK)/2-GRIP+fist; fire = fist+[2, -8]
    if solid: string(c, fist, hand if 0 <= k < 5 or k == 8 else mid+[(-3 if k == 5 else 2 if k == 6 else 0), 0])
    if k < 5: arrow(c, hand, hand+d*78)
    if k in (3, 4): star(c, hand+d*78, 7 if k == 3 else 10, .3*k)
    if k == 5: star(c, fire+[8, 0], 15, .2)
    if k == 6: star(c, fire+[12, -1], 9, .5)
    return c
def draw_arm(c, by):
    im, o = D['aim',].arm; ys, xs = np.where(im[..., 3] > 127); x, y = np.round(np.array(by)*K).astype(int)+o; c[ys+y, xs+x] = im[ys, xs]; c[ys+y, xs+x, 3] = 255
def forming(i, e):
    """How solid the bow is before the first shot and after the last, e."""
    return float(np.interp(i if i < 7 else e+9-i, [2.5, 6.8], [0, .97])) if i < 7 or i >= e+3 else float(np.interp(i, [e, e+3], [.999, .8])) if i >= e else 1
def shoot(i, shots=1):
    """0-6 she reaches out and the bow forms in her hand; nine frames a shot, the arrow leaves on the sixth; ten to let the bow go."""
    A, R, U = ('aim',), ('reach',), ('raise',); e = 7+9*shots; Ja, Jr, Ju = D[A].J, D[R].J, D[U].J; ph = i*.35; c = canvas(); there = forming(i, e)
    if i < 7 or i >= e+3:
        j = i if i < 7 else e+9-i; a, b, t, P, B = track([(-1, S, D[S].J), (2.4, R, Jr), (5, U, Ju), (7, U, shifted(Ju, eN=[-3, -9], hN=[16, -13]))], j); J = mix(P, B, t)
        if there > 0: draw_bow(c, J['hF'], there, i)
        c = D[a if t < .5 else b].paint(c, J, (2.4, ph))
        if there > 0: star(c, J['hF']+[2, -1], 3+9*there*(1-there)*2, i*.4)
        return c
    k = (i-7) % 9 if i < e else 9+i-e; pull = PULL[k]; J = shifted(Ja, hN=[(1-pull)*10, (1-pull)*1.5], hF=[-1.5 if k == 5 else 0, 0], h=[-.8*max(pull, 0), 0], t=[-3 if k in (5,6) else 0, 0])
    draw_bow(c, J['hF'], there, i); c = D[A].paint(c, J, (2.4, ph)); draw_arm(c, J['hN']-Ja['hN']); return loose(c, k, there == 1, J['hF'], J['hN']+[4, 0], Ja['hF']+[70, -13])
def crouch_shot(i):
    """The same shot from one knee: she comes up from the crouch, front foot planted, and settles back into it."""
    KNEEL = dict(kneel=True, legN=(-5,-98,-51), legF=(90,4,49), scarf=(-10,-10), wave=(2.4, i*.35)); e, q = 16, ('crouch',); c = canvas(); there = forming(i, e)
    low = {**KNEEL, 'lean': 34, 'head': -20, 'legF': (98,-4,42), 'armN': (22,6), 'armF': (66,84)}; reach = {**KNEEL, 'lean': 8, 'head': -4, 'armN': (-22,-14), 'armF': (64,72)}; up = {**KNEEL, 'armN': (-34,-10), 'armF': (99,102)}; pull_ = {**up, 'armN': (-58,60)}
    aim = i >= 7 and i < e+3; j = i if i < 7 else e+9-i; k = (i-7) if i < e else 9+i-e
    if not aim and j < 1: return D[q].paint(c, D[q].J, (2.4, i*.35))
    if aim: pose = {**up, 'lean': [0,-.6,-1.2,-1.6,-1.6,1.4,.8,.2,0,0,0,0][k]}
    else:
        F = [(1, low), (3, reach), (5, up), (7, pull_)]
        for (f, A), (g, B) in zip(F, F[1:]):
            if j <= g: pose = blend(A, B, ease((j-f)/(g-f))); break
    at = figure(canvas(), **pose, bow=True); P = at['P']+[-10, 0]; fist = at['hF']+[-10, 0]
    bow = canvas()
    if there > 0: draw_bow(bow, fist, there, i)
    c = bow.copy(); at = figure(c, P, bow=True, near=not aim, **pose); m = (Q['legF'].paint(canvas(), {a: at['legF'+a] for a in 'pkat'})[..., 3] > 0) & (bow[..., 3] > 0); c[m] = bow[m]      # the bow is behind her hand but in front of her knee
    if not aim:
        if there > 0: star(c, fist+[2, -1], 3+9*there*(1-there)*2, i*.4)
        return c
    J = D['aim',].J; by = P-J['p']+[(1-PULL[k])*10, (1-PULL[k])*1.5]; draw_arm(c, by); hand = J['hN']+by+[4, 0]; return loose(c, k, there == 1, fist, hand, fist+[70, -13])

def jump(i):
    """In place: crouch 0-5, rise 6-13, apex 14-19, fall 20-25, land 26-35."""
    h, up, top, down = ('half',), ('run', 2), ('leap',), ('run', 5); dip = shifted(D[h].J, **{k: np.array([1, 7]) for k in UPPER+['p']}, kN=[2, 4], kF=[3, 4]); T = turned(D[up].J, -8, only=TORSO); fall = turned(D[down].J, -4, only=TORSO); fall['t'] = fall['t']+[6, -14]; fall['m'] = fall['m']+[3, -7]; fall['c2'] = fall['c2']+[5, -12]; fall['c1'] = fall['c1']+[2, -4]
    drag = shifted(T, t=[8, 16], m=[3, 7], c2=[8, 14]); L = shifted(D[top].J, t=[4, -6]); keys = [(-1, S, D[S].J), (2, h, D[h].J), (3.5, h, dip), (7, up, drag), (12, up, T), (16, top, L), (18, top, L), (22, down, fall), (25.5, down, fall), (28, h, dip), (30, h, D[h].J), (36, S, D[S].J)]
    a, b, t, A, B = track(keys, i); return pose_to_pose(a, b, t, A, B, (2.6 if i > 26 else 1.8, i*.35))
def dash(i):
    """Coils, then flies level with her arms swept back, light streaking behind her, and catches herself."""
    coil = dict(lean=26, head=-14, legN=(28,-42,0), legF=(-22,-62,-20), armN=(-52,-40), armF=(-20,10), hair=(-18,-24), scarf=(-14,-20)); fly = dict(lean=46, head=-34, legN=(-58,-70,-52), legF=(74,-34,14), armN=(-74,-66), armF=(-66,-56), hair=(8,2), scarf=(24,16), tab=10); brake = dict(lean=6, head=0, legN=(-26,-58,-20), legF=(44,14,58), armN=(-30,-8), armF=(38,70), hair=(4,10), scarf=(14,22))
    pose, x, y = [(coil,-8,82), (blend(coil, fly, .7),2,80), (fly,8,82), (fly,10,83), (fly,10,84), (blend(fly, brake, .25),8,85), (blend(fly, brake, .7),4,88), (brake,0,94)][i]
    pose = {**pose, 'wave': (3, i*1.4)}; at = figure(canvas(), **pose)['P']+[x, 0] if i in (0, 7) else np.array([PX+x, GROUND-y-5]); c = canvas(); g = [0,.6,1,1,1,.8,.4,0][i]; Y, X = np.mgrid[0:H, 0:W]
    for n, back in ((2, 34), (1, 18)):                                 # two fading echoes of her
        if g*n < (.5 if n == 1 else 1.2): continue
        e = canvas(); figure(e, at-[back*g, 0], **pose); m = e[..., 3] > 0; m &= (X+Y) % 2 == 0 if n == 1 else (X % 3 == 0) & (Y % 2 == 0); c[m] = [*CYAN[1+n], 255]
    r = np.random.default_rng(3)
    for n in range(9):
        yy = at[1]-58+n*12+r.uniform(-3, 3); l = r.uniform(26, 62)*g; x0 = at[0]-r.uniform(30, 62)-(i*17+n*23) % 30
        if l > 12: beam(c, [max(x0-l, 3), yy], [x0, yy], [(0, 1 if n % 3 else 0)]+([(1, 2)] if n % 2 else []))
    figure(c, at, **pose); return c
def hurt(i):
    """Staggers back, knees give way, hands down, sinks onto her arms and ends flat. The last frame is held."""
    legs = [(0,2,'l'),(1,4,'o'),(1.12,4,'l'),(2,5,'i'),(3,5,'i'),(3.1,4,'o'),(3.24,2,'l'),(3.82,1,'l'),(4,2,'o'),(4.12,6,'l'),(5,6,'i'),(5.1,3,'o'),(5.36,3,'i'),(5.86,1,'l'),(6,2,'l'),(6.08,4,'o'),(7,10,'s'),(7,8,'l')]
    how = {'l': lambda t: t, 'i': lambda t: t**1.7, 'o': lambda t: 1-(1-t)**2, 's': ease}; pos = [0.]
    for q, n, e in legs: a = pos[-1]; pos += [a+(q-a)*how[e]((k+1)/n) for k in range(n)]
    k = min(int(pos[i]), 6); f = pos[i]-k; still = max(0, (i-(len(pos)-20))/20); amp = (3.2 if pos[i] < 5 else 2.4)*(1-still)**1.3; A, B = D['fall', k].J, D['fall', k+1].J
    if k in (3, 4):                                                    # her near arm turns too far to bend from one drawing to the next: it keeps its shape and swings a little
        X, Y = (A, B) if f < .5 else (B, A); g = f if f < .5 else 1-f; hang = {q: X[q]+(Y['sN']-X['sN'])*g+(Y[q]-Y['sN']-X[q]+X['sN'])*g*.3 for q in ('eN', 'hN')}
        if k == 4: hang['hN'][1] = X['hN'][1]                          # planted on the floor
        J = {**mix(X, Y, g), **hang}; return D['fall', k if f < .5 else k+1].paint(canvas(), J, (amp, i*.42))
    return between(('fall', k), ('fall', k+1), f, (amp, i*.42))
def hit(i):
    a, b, t, A, B = track([(-1, S, D[S].J), (2, ('fall', 1), D['fall', 1].J), (5, ('fall', 1), turned(D['fall', 1].J, 2, only=TORSO)), (10, S, D[S].J)], i); return between(a, b, t, (3, i*.5), A=A, B=B)
def impaled(i):
    """Falls on her back onto spikes, jolts, goes limp and hangs there. The game draws points in front of her. The last frame is held."""
    drop = dict(lean=-20, head=-20, legN=(60,20,50), legF=(80,40,70), armN=(-190,-200), armF=(-215,-225), hair=(-30,-50), scarf=(-20,-60), tab=-60); limp = dict(lean=-34, head=-30, legN=(14,-58,-20), legF=(34,-40,0), armN=(-88,-66), armF=(-100,-74), hair=(-48,-18), scarf=(-12,-50), tab=40)
    up = {**drop, 'lean': -34, 'legN': (72,36,60), 'legF': (92,54,80), 'head': 0, 'armN': (-206,-222), 'armF': (-232,-246), 'hair': (-40,-60)}; low = {**limp, 'lean': -40, 'head': -36, 'legN': (4,-66,-30), 'legF': (26,-50,-12), 'armN': (-78,-54), 'armF': (-90,-60), 'hair': (-54,-8)}; F = [(0, drop, 62), (4, drop, 152), (6, up, 156), (11, low, 147), (15, {**limp, 'armN': (-94,-76), 'armF': (-106,-86)}, 150), (20, limp, 151), (25, limp, 151)]
    for (f, A, y), (g, B, z) in zip(F, F[1:]):
        if i <= g: t = (i-f)/(g-f); pose = blend(A, B, ease(t)); y += (z-y)*(t*t if f == 0 else ease(t)); break
    pose['wave'] = (2.4*(1-i/25), i*.6); c = canvas(); at = np.array([PX+4., 134.]); figure(c, at, **pose); return whirl(c, at, [PX, y], -60)
TUCK = dict(lean=36, head=10, legN=(112,-24,16), legF=(104,-32,8), armN=(30,66), armF=(34,50), scarf=(-20,-30), tab=60)
def flip(i, side):
    """Half crouch, push off, curl up, one turn in the air, open out. side: 1 forward, -1 back."""
    h, down = ('half',), ('run', 5); dip = shifted(D[h].J, **{k: np.array([1, 7]) for k in UPPER+['p']}, kN=[2, 4], kF=[3, 4])
    if i < 5: a, b, t, A, B = track([(-1, S, D[S].J), (2.5, h, D[h].J), (4, h, dip)], i); return pose_to_pose(a, b, t, A, B, (2, i*.35))
    if i > 22: fall = turned(D[down].J, -4, only=TORSO); return D[down].paint(canvas(), shifted(fall, t=[4, -8], c2=[4, -8]), (2, i*.35))
    lag = -1 if side > 0 else 1; tuck = {**TUCK, 'hair': (-10,-30) if side > 0 else (8,26)}
    push = dict(lean=16, head=-6, legN=(-22,-34,-20), legF=(-8,-24,-12), armN=(70,98), armF=(82,108), hair=(-8,-14)) if side > 0 else dict(lean=-20, head=-16, legN=(4,-10,-16), legF=(14,-4,-10), armN=(150,166), armF=(158,170), hair=(-18,-30))
    out = dict(lean=2, legN=(-6,-16,14), legF=(52,-34,16), armN=(-34,20), armF=(40,86), hair=(-10,-4) if side > 0 else (10,14), scarf=(8,14))
    F = [(5, push), (6.5, push), (10, tuck), (16, tuck), (21, out), (23, out)]
    for (f, A), (g, B) in zip(F, F[1:]):
        if i <= g: pose = blend(A, B, ease((i-f)/(g-f))); break
    pose['wave'] = (2.2, i*.6*-lag); c = canvas(); at = np.array([PX+4., GROUND-96.]); figure(c, at, **pose); curl = pose['legN'][0]/116; mid = at+[4+12*max(curl, 0), -16]
    deg = side*float(np.interp(i, [5, 7, 10, 16, 19, 21.5], [4, 24, 96, 268, 338, 360])); return whirl(c, mid, [PX+8, GROUND-120], deg)

HUES = [[(255,176,212), (250,90,168), (222,42,130), (170,20,98), (84,6,54)],      # her hair
        [(168,226,250), (72,158,226), (40,108,184), (24,66,124), (16,36,74)],       # her silks
        [(255,244,176), (255,206,74), (232,146,36), (160,84,24), (92,46,20)]]       # her gold
def swirl(f, i, side):
    """Mid-flip a whirl of pixels in the colours of her hair, silks and gold spins over her. She shows through it, clearest every fourth frame.
    Sprites are drawn with a cut-out material, so nothing here is really half transparent: over her the colours are mixed, around her the whirl is thinned out."""
    there = float(np.interp(i, [5, 9, 17, 20.5], [0, 1, 1, 0]))
    if there <= 0: return f
    B = 3; h, w = H//B, W//B; y, x = np.mgrid[0:h, 0:w]; cx, cy = (PX+8)*K/B, (GROUND-120)*K/B; u, v = x+.5-cx, y+.5-cy; r = np.hypot(u, v); far = 36*(.55+.45*there)
    q = side*np.arctan2(v, u)-i*math.radians(41)-2.6*np.log(r/6+.6); arm = (q/TAU*5) % 5; n = np.floor(arm).astype(int) % 5; back = arm-np.floor(arm)      # five trailing arms; back: 0 at the leading edge
    noise = np.random.default_rng(11).random((5, 64, 24)); grain = noise[n, np.clip(r*1.3, 0, 63).astype(int), np.floor((1-back)*23).astype(int)]
    edge = r/far; fill = np.clip(1.25-edge**2.2-back*(.35+.75*edge), 0, 1); on = (grain < fill*1.35*there) & (edge < 1.32); shade = np.clip(np.floor((back*.75+edge*.28+(grain-.5)*.22)*5), 0, 4).astype(int)
    hue = np.array([0, 1, 0, 2, 1])[n]; hue = np.where((r < 5) & (grain > .4), 2, hue); col = np.array(HUES, np.float32)[hue, shade]; r_ = np.random.default_rng(23)
    for k in range(34):                                                # pixels thrown off the rim
        a, born, l = r_.uniform(0, TAU), r_.uniform(5, 18), r_.uniform(.75, 1.05); t = (i-born)/7; c = r_.integers(0, 3)
        if 0 <= t < 1:
            d = far*(l+t*.75); a = side*(a+t*1.5); X, Y = int(cx+d*math.cos(a)), int(cy+d*math.sin(a))
            if 0 < X < w-1 and 0 < Y < h-1: on[Y, X] = True; col[Y, X] = HUES[c][min(4, int(t*4))]
    big = lambda a: np.kron(a, np.ones((B, B)+(1,)*(a.ndim-2), a.dtype)); veil = there*(.42, .66, .84, .66)[i % 4]; on &= np.random.default_rng(7).random((h, w)) < .55+.45*veil      # veil: how much of her the whirl hides
    m = np.zeros((H, W), bool); m[:h*B, :w*B] = big(on); C = np.zeros((H, W, 3), np.float32); C[:h*B, :w*B] = np.repeat(np.repeat(col, B, 0), B, 1); out = f.copy(); her = m & (f[..., 3] > 0); out[her, :3] = f[her, :3]*(1-veil)+C[her]*veil; m &= ~her; out[m, :3] = C[m]; out[m, 3] = 255; return out

MOVES = {'Idle': (idle, 36, 18, True), 'Sprint': (sprint, 24, 30, True), 'Jump': (jump, 36, 36, False), 'Attack': (shoot, 26, 30, False), 'Dash': (dash, 8, 30, False), 'Hurt': (hurt, 73, 24, False),
         'JumpSummersaultForward': (lambda i: flip(i, 1), 26, 30, False), 'JumpSummersaultBackward': (lambda i: flip(i, -1), 26, 30, False),
         'Walk': (walk, 24, 24, True), 'Crouch': (crouch, 24, 12, True), 'CrouchWalk': (crouch_walk, 20, 18, True), 'CrouchAttack': (crouch_shot, 26, 30, False), 'Combo': (lambda i: shoot(i, 3), 44, 30, False), 'Hit': (hit, 10, 24, False),      # Walk to Hit: art only, the game has no such moves yet
         'Impaled': (impaled, 26, 24, False)}
JUMP_PARTS = {'JumpStart': [0,5], 'JumpRise': [6,13], 'JumpApex': [14,19], 'JumpFall': [20,25], 'JumpLand': [26,35]}   # first, last
COLS = 20
LIGHT = {'Attack', 'CrouchAttack', 'Combo', 'Dash'}

# How bright a hair pixel is in the drawings, and its colour in the game: wine shadows, magenta locks, hot pink shine
HAIR = np.array([(0, 20,2,14), (60, 54,3,38), (105, 106,8,66), (150, 170,20,98), (190, 222,42,130), (225, 250,90,168), (255, 255,176,212)], float)
def vivid(im):
    """Deep, saturated magenta for her hair. The drawings have it in a dusty rose."""
    hue, sat, v = rgb2hsv(im[..., :3]); m = ((hue > 312) | (hue < 5)) & (sat > .3) & (im[..., 3] > 0); im[m, :3] = np.stack([np.interp(v[m]*255, HAIR[:, 0], HAIR[:, j]) for j in (1, 2, 3)], -1)

def prepare():
    global D, BOWART, Q
    with ProcessPoolExecutor() as p: art = p.submit(bow_piece); D = dict(zip(NAMES, p.map(make, NAMES))); BOWART = art.result()
    for d in D.values(): d.shine(); d.slim('sN', 'eN'); d.slim('sF', 'eF', .2)
    for k in KNEELERS+[('aim',)]: D[k].face(D[S])
    Q = pieces(); BACK_ARM.update({k: (KNEEL_ARM+D[k].J['n'], D[k].J['n']+[-20, 8], -50, -24, False) for k in KNEELERS})
    for k in BACK_ARM: rearm(k)
    give_hand(D[S].im, D[S].o, OPEN)
    for x in [*D.values(), *Q.values()]: vivid(x.im)
def draw(job):
    name, i = job; f = MOVES[name][0](i)
    if name in LIGHT:                                                  # the outline goes round her and the bow, not round the light
        g = f[..., :3]; glow = (f[..., 3] > 0) & np.any([np.abs(g-c).max(-1) < 1 for c in CYAN], 0); o = f.copy(); body = f[..., 3] > 0; body &= ~(glow & ~ni.binary_opening(body & ~glow, np.ones((2, 2)))); o[~body] = 0; o = outline(o); o[glow] = f[glow]; o[glow, 3] = 255; return o.clip(0, 255).astype(np.uint8)
    f = outline(f)
    if 'Summersault' in name: f = swirl(f, i, 1 if 'Forward' in name else -1)
    return f.clip(0, 255).astype(np.uint8)

# ---------- files ----------
def main(only=()):
    prepare(); names = [k for k in MOVES if not only or k in only]; jobs = [(k, i) for k in names for i in range(MOVES[k][1])]
    with ProcessPoolExecutor() as pool:
        frames = iter(pool.map(draw, jobs, chunksize=4)); out = {k: [next(frames) for _ in range(MOVES[k][1])] for k in names}
        # one shared palette, so colours never flicker between frames
        px = np.concatenate([f[f[..., 3] > 0][::23, :3] for k, v in out.items() if only or k != 'Impaled' for f in v])      # the later move borrows the palette, so the older frames keep their colours
        pal = Image.fromarray(px.reshape(1, -1, 3)).quantize(240, method=Image.Quantize.MEDIANCUT, dither=0).getpalette()[:720]
        pal = np.vstack([np.array(pal, np.uint8).reshape(-1, 3), CYAN, [(250,246,238)]]).astype(np.float32)
        size = (W*COLS, H*math.ceil(len(jobs)/COLS)); sheet = Image.new('RGBA', size); n = 0
        meta = {'frames': {}, 'meta': {'app': 'build_kaveri.py', 'image': 'Kaveri_Sheet.png', 'format': 'RGBA8888', 'scale': '1', 'size': {'w': size[0], 'h': size[1]}}}
        for name, ims in zip(out, pool.map(save, out, out.values(), [pal]*len(out))):
            for i, im in enumerate(ims):
                x, y = n % COLS*W, n//COLS*H; n += 1; sheet.paste(im, (x, y))
                meta['frames'][f'Kaveri_{name}_{i:02d}'] = dict(frame=dict(x=x,y=y,w=W,h=H), rotated=False, trimmed=False, spriteSourceSize=dict(x=0,y=0,w=W,h=H), sourceSize=dict(w=W,h=H), pivot=dict(x=PX*K/W, y=GROUND*K/H))
    if only: return                                                    # the sheet needs every move
    sheet.save(f'{OUT}/Kaveri_Sheet.png'); json.dump(meta, open(f'{OUT}/Kaveri_Sheet.paper2dsprites', 'w'), indent=1)
    json.dump({'cell': [W, H], 'pivot_px': [PX*K, GROUND*K], 'animations': {k: dict(frames=c, fps=f, loop=l) for k, (_, c, f, l) in MOVES.items()}, 'jump_parts_first_last': JUMP_PARTS}, open(f'{OUT}/Kaveri_Animations.json', 'w'), indent=1)

def save(name, frames, pal):
    """Single frames, a strip and a preview for one move."""
    _, _, fps, loop = MOVES[name]; d = f'{OUT}/Frames/{name}'; os.makedirs(d, exist_ok=True); ims, prev = [], []; strip = Image.new('RGBA', (W*len(frames), H)); up = 60; table = cKDTree(pal)
    for old in os.listdir(d):
        if old.startswith(f'Kaveri_{name}_') and old.endswith('.png'): os.remove(f'{d}/{old}')
    for i, f in enumerate(frames):
        m = f[..., 3] > 0; im = np.zeros_like(f); im[m, :3] = pal[table.query(f[m, :3])[1]]; im[m, 3] = 255; im = Image.fromarray(im); ims.append(im)
        im.save(f'{d}/Kaveri_{name}_{i:02d}.png'); strip.paste(im, (i*W, 0)); lift = 0
        if name == 'Jump' and 5 < i < 26: q = (i-5)/21; lift = round(225*q*(1-q))      # preview only: show the arc
        if 'Summersault' in name and i > 5: q = (i-5)/(len(frames)-5); lift = round(225*q*(1-q))
        bg = Image.new('RGBA', (W, H+up), (44,56,64,255)); bg.paste((96,84,66,255), (0, int(GROUND*K)+up-2, W, H+up)); bg.alpha_composite(im, (0, max(0, up-lift)), (0, max(0, lift-up))); prev.append(bg.convert('RGB'))
    strip.save(f'{OUT}/Kaveri_{name}.png'); t = [round(1000/fps)]*len(prev)
    if not loop: t[-1] = 500
    prev[0].save(f'{OUT}/Preview_{name}.gif', save_all=True, append_images=prev[1:], duration=t, loop=0, disposal=1); return ims

if __name__ == '__main__':
    if len(sys.argv) > 1: OUT = sys.argv[1]
    main(sys.argv[2:])
