"""Kaveri in the new look, moved with soft joints. Units: game pixels; drawn 3 times larger, then shrunk."""
import os
from PIL import Image
import numpy as np, cv2
from scipy.interpolate import CubicSpline
HERE=os.path.dirname(os.path.abspath(__file__))
K=3; W,H=400,360
S=dict(body=.164,leg=.302,arm=.217,sash=.245)
def load(n,s,wide=1):
    a=np.asarray(Image.open(f'{HERE}/parts/{n}.png').convert('RGBA')).astype(np.float32)
    a[...,:3]*=a[...,3:]/255
    a=cv2.copyMakeBorder(a,12,12,12,12,cv2.BORDER_CONSTANT)
    h,w=a.shape[:2]
    return cv2.resize(a,(round(w*s*K*wide),round(h*s*K)),interpolation=cv2.INTER_AREA)
WIDE=1.12
P={'leg':load('legS_t',S['leg'],WIDE),'sash':load('sash_t',S['sash'])}
def kinds(rgb):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    return {'hair':(r>b*1.02)&(b>g*1.12)&(r>g*1.35),'blue':(b>r*1.25)&(b>g*1.05)}
def grade(a):
    from scipy import ndimage as N
    al=np.maximum(a[...,3:],1)/255; rgb=a[...,:3]/al; o=rgb.copy()
    for n,k in kinds(rgb).items():
        w=N.gaussian_filter((k&(a[...,3]>0)).astype(float),.7)[...,None]
        o=o*(1-w)+w*(o*GR[n]) 
    b=a.copy(); b[...,:3]=np.minimum(o,255)*al*(a[...,3:]>0); return b
def blue_hip(a):                       # the bare hip at the top of the leg becomes trouser cloth
    h=round(95*S['leg']*K); t=a[:h]; r,b=t[...,0],t[...,2]; m=(r>b)&(t[...,3]>0)
    l=t.max(-1,initial=0,where=np.array([1,1,1,0],bool))/255
    for c,(lo,hi) in enumerate(((8,28),(30,120),(70,205))): t[...,c]=np.where(m,(lo+(hi-lo)*l)*t[...,3]/255,t[...,c])
blue_hip(P['leg'])
GR={'hair':np.array([0.7993814260471147, 0.9033860070610872, 0.8559038534435219],np.float64), 'blue':np.array([1.25, 0.9122732225794982, 0.8910564399050058],np.float64)}      # makes her hair and blue the tones of stand.png
P['leg']=grade(P['leg'])
def far(a,k=.72):
    b=a.copy(); b[...,:3]*=np.array([k*.95,k*.95,k*1.06],np.float32); return b
P['legF']=far(P['leg'])
def draw(cv,img,f,step=7,rev=False):
    """f maps part coordinates (game px, from the part's own corner) to the frame."""
    h,w=img.shape[:2]; xs=np.unique(np.r_[np.arange(0,w,step),w-1]); ys=np.unique(np.r_[np.arange(0,h,step),h-1])
    X,Y=np.meshgrid(xs,ys); U,V=f(X/K,Y/K); U=U*K; V=V*K
    mu=np.full((H*K,W*K),-9,np.float32); mv=mu.copy(); al=img[...,3]
    rows=range(len(ys)-1); rows=reversed(rows) if rev else rows
    for j in rows:
        for i in range(len(xs)-1):
            if not al[ys[j]:ys[j+1]+1,xs[i]:xs[i+1]+1].any(): continue
            for T in (((j,i),(j,i+1),(j+1,i)),((j+1,i+1),(j,i+1),(j+1,i))):
                p=[(U[t],V[t]) for t in T]; (x0,y0),(x1,y1),(x2,y2)=p
                a=max(int(min(x0,x1,x2)),0);b=min(int(max(x0,x1,x2))+2,W*K);c=max(int(min(y0,y1,y2)),0);d=min(int(max(y0,y1,y2))+2,H*K)
                if a>=b or c>=d: continue
                D=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
                if abs(D)<1e-6: continue
                gx=np.arange(a,b)[None]; gy=np.arange(c,d)[:,None]
                A=((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/D; B=((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/D; C=1-A-B
                m=(A>=-.02)&(B>=-.02)&(C>=-.02)
                su=A*X[T[0]]+B*X[T[1]]+C*X[T[2]]; sv=A*Y[T[0]]+B*Y[T[1]]+C*Y[T[2]]
                mu[c:d,a:b][m]=su[m]; mv[c:d,a:b][m]=sv[m]
    o=cv2.remap(img,mu,mv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    cv[:]=o+cv*(1-o[...,3:]/255)
def pt(x,y,s,w=1): return ((x+12)*s*w,(y+12)*s)
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
# --- leg: a centre line that curves at the knee
s=S['leg']; HX,HY=pt(92,50,s,WIDE); KY=pt(0,262,s)[1]; AX,AY=pt(80,470,s,WIDE)
TH=KY-HY; SH=AY-KY
# --- the sash, from its knot
s=S['sash']; QX,QY=pt(84,8,s)
def finish(cv):
    a=cv.reshape(H,K,W,K,4).mean((1,3)); al=a[...,3]
    rgb=np.where(al[...,None]>1,a[...,:3]/np.maximum(al[...,None],1)*255,0).clip(0,255)
    m=al>127
    rgb=np.where((al<250)[...,None]&m[...,None],rgb*.8,rgb)
    return Image.fromarray(np.dstack([rgb*m[...,None],m*255]).astype(np.uint8))
# --- the run: where the ankle is through a stride, and how the foot tilts
ANK=(580-470)*S['leg']            # ankle above the sole
def per(t,x): t=np.array(t+[t[0]+1]); x=np.array(x+[x[0]]); return CubicSpline(t,x,bc_type='periodic')
_t=[0,.10,.20,.30,.40,.52,.64,.76,.88]
ax_=per(_t,[56,14,-29,-70,-90,-66,2,64,80]); ay_=per(_t,[0,0,2,17,42,56,48,36,14])
ft=per([0,.08,.18,.30,.42,.55,.68,.80,.92],np.radians([-10,0,6,46,78,72,42,8,-14]).tolist())
