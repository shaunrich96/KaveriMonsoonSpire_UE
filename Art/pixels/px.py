import json,sys,numpy as np,scipy.ndimage as ni
from PIL import Image
A='/home/user/KaveriMonsoonSpire_UE/Art/'
R=lambda t:np.array([[int(h[i:i+2],16) for i in (0,2,4)] for h in t.split()],float)
HAIR=R('5a0a4a 9a1468 d62a86 f860a8 ffa8d0'); SKIN=R('7a3440 b46848 dc9460 f4bc84'); BLUE=R('22205c 28489a 2f78cc 62b4f0'); GOLD=R('8a4a2a dc8c28 ffcc48 fff0a0')
def hsv(c):
    mx,mn=c.max(-1),c.min(-1);d=mx-mn+1e-6;r,g,b=c[...,0],c[...,1],c[...,2]
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60;return h,d/(mx+1e-6),mx/255
lum=lambda c:c@np.array([.35,.5,.15])
def cells(a,n,S,ox,oy,W,H):
    """mean of a over cells of S source pixels"""
    q=8; Y=((np.arange(H*q)+.5)/q*S+oy); X=((np.arange(W*q)+.5)/q*S+ox); yi,xi=np.floor(Y).astype(int),np.floor(X).astype(int)
    ok=((yi>=0)&(yi<a.shape[0]))[:,None]&((xi>=0)&(xi<a.shape[1])); b=a[yi.clip(0,a.shape[0]-1)][:,xi.clip(0,a.shape[1]-1)]*(ok[...,None] if a.ndim==3 else ok)
    return b.reshape(H,q,W,q,-1).mean((1,3))
def kaveri(f,S=4/.6,W=60,H=54,ox=0,oy=0):
    f=np.asarray(f).astype(float); a=f[...,3]>127; c=f[...,:3]; h,s,v=hsv(c); L=lum(c)
    dark=v<.33
    hair=((h>300)|(h<4))&(s>.35); blue=(h>185)&(h<260)&(s>.3); gold=(h>30)&(h<62)&(s>.55)&(v>.6); skin=~hair&~blue&~gold
    m=np.stack([hair,skin,blue,gold],-1)&a[...,None]&~dark[...,None]
    al=cells(a*1.,1,S,ox,oy,W,H)[...,0]; w=cells(m*1.,4,S,ox,oy,W,H); l=cells(m*L[...,None],4,S,ox,oy,W,H)/(w+1e-6); dk=cells((a&dark)*1.,1,S,ox,oy,W,H)[...,0]
    k=(w*np.array([1,1.15,1,1.5])).argmax(-1); tone=np.take_along_axis(l,k[...,None],-1)[...,0]
    out=np.zeros((H,W,4)); on=al>.5
    TH=[(62,100,138,178),(105,140,172),(50,82,125),(120,165,205)]
    for j,(R_,t) in enumerate(zip((HAIR,SKIN,BLUE,GOLD),TH)):
        q=np.digitize(tone,t); q=np.where(dk>.42,0,q); g=k==j; out[g&on,:3]=R_[q][g&on]
    out[on,3]=255; return out,k,on
def outline(o,c=(44,18,58)):
    m=o[...,3]>0; n=ni.binary_dilation(m)&~m; o=o.copy(); o[n]=(*c,255); return o
def show(ims,path,z=8,bg=(120,90,130)):
    h,w=ims[0].shape[:2]; s=Image.new('RGBA',(w*len(ims),h),(*bg,255))
    for i,x in enumerate(ims): s.alpha_composite(Image.fromarray(x.astype(np.uint8),'RGBA'),(i*w,0))
    s.resize((s.width*z,s.height*z),0).save(path)
if __name__=='__main__':
    F=[Image.open(A+f'Kaveri/Frames/{a}/Kaveri_{a}_{n:02d}.png').convert('RGBA') for a,n in [('Idle',0),('Sprint',6),('Attack',12)]]
    show([outline(kaveri(f)[0]) for f in F],'/tmp/t/k1.png')
