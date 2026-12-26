from px import *
from scipy.spatial import cKDTree
HEAD=json.load(open('/tmp/t/head.json')); LIGHT=R('3090b8 4ac8e8 b0f4ff f4ffff'); CYAN=[(236,255,255),(150,236,244),(74,184,212),(34,104,140)]
WL={'Blade':[(255,253,232),(255,226,128),(242,168,50),(150,84,22)],'Bow':CYAN,'Gourd':[(232,255,250),(128,240,224),(36,186,180),(14,100,118)],'Bell':[(255,247,222),(255,200,110),(238,128,44),(142,56,22)],'Lotus':[(255,240,250),(255,170,222),(226,80,170),(126,30,108)]}
COL=dict(L='f4bc84',S='dc9460',D='b46848',W='fff6ec',K='2a1036',B='5a0a4a',M='a03050',G='ffcc48',H='9a1468',P='d62a86',e='8a4a2a')
FACE=[ # columns -3..+3 round the eye, rows -2..+4
 "...SLS.",
 "..BBSB.",
 "DSWKSS.",
 "GSWKSS.",
 "eSSSLS.",
 ".DSSMS.",
 "..DSS.."]
def clean(k,on,n=3):
    """a lone cell of one material among others joins them"""
    for _ in range(2):
        c=np.stack([ni.convolve(((k==j)&on)*1,np.ones((3,3),int),mode='constant') for j in range(n)],-1); me=np.take_along_axis(c,np.minimum(k,n-1)[...,None],-1)[...,0]
        k=np.where((k<n)&on&(me<2),c.argmax(-1),k)
    return k
def kaveri(f,head=None,echo=False,glow=None,S=4/.6,W=60,H=54,ox=0,oy=0,line=(44,18,58)):
    f=np.asarray(f).astype(float); a=f[...,3]>127; c=f[...,:3]; h,s,v=hsv(c); L=lum(c)
    light=a&np.any([np.abs(c-q).max(-1)<2 for q in (glow or CYAN)],0); star=a&(c.min(-1)>244)
    if head is not None: yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; star&=np.hypot(xx-head[2],yy-head[3])>16
    light|=star&ni.binary_dilation(light,iterations=6)
    dark=v<.33; hair=((h>300)|(h<4))&(s>.35); blue=(h>185)&(h<260)&(s>.3); warm=~hair&~blue
    gold=warm&(((s>.69)&(h>24)&(h<62)&(v>.42))|((h>40)&(h<62)&(s>.5)&(v>.75))); skin=warm&~gold
    # peach glints inside her hair are shine; warm bits deep inside the cloth are trim
    b=(a&~dark)*1.; B=ni.uniform_filter(b,25)+1e-6; hs=ni.uniform_filter(b*hair,25)/B; bs=ni.uniform_filter(b*blue,25)/B
    q=warm&(hs>.62)
    if head is not None: q&=~((yy>head[3]-24)&(np.abs(xx-head[2]+2)<22)&(yy<head[3]+40))|((yy<head[3]-20)&(hs>.4))
    hair=hair|q; gold=gold&~q|(skin&~q&(bs>.5)); skin=skin&~q&~gold
    g=lambda x:cells(x*1.,1,S,ox,oy,W,H)
    body=a&~light; m=np.stack([hair,skin,blue,gold],-1)&body[...,None]&~dark[...,None]
    al=g(body)[...,0]; w=g(m); l=g(m*L[...,None])/(w+1e-6); dk=g(body&dark)[...,0]; li=g(light)[...,0]
    k=(w*np.array([1,1.15,1,1.45])).argmax(-1); locks=(w[...,0]+dk*.5>al*.6)&(w[...,0]>0); on=(al>.5)|(locks&(al>.4))
    lab,n=ni.label(on&(k==0),np.ones((3,3)))
    if n>1: z=ni.sum(on,lab,range(1,n+1)); dim=ni.mean((w*l).sum(-1)/(w.sum(-1)+1e-6),lab,range(1,n+1)); stray=np.isin(lab,1+np.where((z<z.max())&((z<14)|(dim<85)))[0]); k=np.where(stray,2,k)
    for _ in range(2):   # no single cells sticking out
        n4=ni.convolve(on*1,np.array([[0,1,0],[1,0,1],[0,1,0]]),mode='constant'); keep=locks&(np.arange(H)[:,None]>((head[3]-oy)/S-2 if head is not None else 0)); on&=(n4>1)|(keep&(n4>0)); on|=(n4>=3)&(al>.3)
    k=clean(k,on); tone=np.take_along_axis(l,k[...,None],-1)[...,0]; tone=np.where(tone<1,(l*w).sum(-1)/(w.sum(-1)+1e-6),tone)
    TH=[(62,100,138,176),(108,138,170),(48,80,122),(105,150,195)]; o=np.zeros((H,W,4))
    for j,(R_,t) in enumerate(zip((HAIR,SKIN,BLUE,GOLD),TH)):
        q=np.digitize(tone,t); q=np.where(dk>.5,0,q); x=(k==j)&on; o[x,:3]=R_[q][x]
    lone=on&(dk>.62); o[lone&(k!=0),:3]=line       # the ink between two limbs
    o[on,3]=255; m=on.copy()
    # smooth lone tones: a cell that matches no neighbour takes the commonest one beside it
    P=np.pad(o[...,:3]@[65536,256,1]*(o[...,3]>0),1).astype(int); nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]],-1); me=P[1:-1,1:-1]
    alone=on&~(nb==me[...,None]).any(-1)&(k!=3)
    for y,x in zip(*np.where(alone)):
        v_,n_=np.unique(nb[y,x][nb[y,x]>0],return_counts=True)
        if len(v_) and n_.max()>1: t=v_[n_.argmax()]; o[y,x,:3]=(t>>16,t>>8&255,t&255)
    if head is not None and head[0]>.38:
        cx,cy=(head[2]-1-ox)/S,(head[3]-3-oy)/S; d=head[1]
        if abs(d)<=30:
            X,Y=int(np.floor(cx)),int(np.floor(cy))
            for r,row in enumerate(FACE):
                for q,ch in enumerate(row):
                    if ch!='.' : o[Y+r-2,X+q-3]=(*[int(COL[ch][i:i+2],16) for i in (0,2,4)],255)
        else:
            y,x=int(cy),int(cx); 
            if 0<=y<H and 0<=x<W and o[y,x,3]: o[y,x,:3]=(42,16,54)
    m=o[...,3]>0; n=ni.binary_dilation(m)&~m; o[n]=(*line,255)
    yy,xx=np.mgrid[0:H,0:W]; b=cells(np.where(light,L,0),1,S,ox,oy,W,H)[...,0]/(li+1e-6)
    x=(li>(.2 if echo else .1))&(~m|(li>.5)); x&=(not echo)|((yy+xx)%2==0)|(li>.7)
    ramp=LIGHT if not glow or glow is CYAN else np.array(glow[::-1],float); lv=[lum(q) for q in np.array((glow or CYAN)[::-1],float)]; o[x,:3]=ramp[np.digitize(b,[(p+q)/2 for p,q in zip(lv,lv[1:])])][x]; o[x,3]=255
    return o
def frame(a,n): return kaveri(Image.open(A+f'Kaveri/Frames/{a}/Kaveri_{a}_{n:02d}.png').convert('RGBA'),HEAD[f'{a}_{n:02d}'],echo=a=='Dash',oy=0,ox=0)
if __name__=='__main__':
    L=[('Idle',0),('Idle',18),('Sprint',2),('Sprint',8),('Attack',12),('Walk',5),('Attack',8),('Combo',20),('Dash',4),('Crouch',0),('Hurt',30),('Hurt',72)]
    F=[frame(*q) for q in L]; show(F[:6],'k2a.png',6); show(F[6:],'k2b.png',6)
    s=[Image.open('k2a.png'),Image.open('k2b.png')]; o=Image.new('RGB',(s[0].width,s[0].height*2)); o.paste(s[0]); o.paste(s[1],(0,s[0].height)); o.save('k2.png')
