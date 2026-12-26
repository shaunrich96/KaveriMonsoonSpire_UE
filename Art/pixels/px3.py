"""Kaveri at 2 units a pixel: a quarter of a level pixel"""
from px import *
import px2
from px2 import CYAN,WL
HAIR=R('4a0838 7a0f58 a81a70 d62a86 f04a9e fc7cb8 ffb4d8'); SKIN=R('5e2834 8e4a40 b86c4c d88e5c eeae78 f8cc98'); BLUE=R('1c1c4c 24387c 2a5aa4 2f7ccc 50a0e4 8cccf8'); GOLD=R('6e3820 a8641e dc9028 ffc040 ffe27c fff6c4')
TH=[(48,72,98,130,162,196),(78,106,134,160,184),(40,62,84,106,136),(88,116,146,176,206)]
C=dict(p='f04a9e',P='a81a70',k='2a1036',B='4a0838',W='fffaf0',i='5a2a30',s='b86c4c',m='d88e5c',l='eeae78',h='f8cc98',r='a03848',R='c85a5c',d='8e4a40',g='ffc040',G='ffe27c',o='a8641e')
def med(k,on,n):  # lone materials join
    return px2.clean(k,on,n)
def kaveri(f,head=None,echo=False,glow=None,S=2/.6,W=120,H=108,ox=0,oy=0,line=(44,18,58)):
    f=np.asarray(f).astype(float); a=f[...,3]>127; c=f[...,:3]; h,s,v=hsv(c); L=lum(c); G_=glow or CYAN
    light=a&np.any([np.abs(c-q).max(-1)<2 for q in G_],0); star=a&(c.min(-1)>244); yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
    if head is not None: star&=np.hypot(xx-head[2],yy-head[3])>16
    light|=star&ni.binary_dilation(light,iterations=6)
    dark=v<.30; hair=((h>300)|(h<4))&(s>.35); blue=(h>185)&(h<260)&(s>.3); warm=~hair&~blue
    gold=warm&(((s>.69)&(h>24)&(h<62)&(v>.42))|((h>40)&(h<62)&(s>.5)&(v>.75)))
    b=(a&~dark)*1.; B=ni.uniform_filter(b,25)+1e-6; hs=ni.uniform_filter(b*hair,25)/B; bs=ni.uniform_filter(b*blue,25)/B; q=warm&(hs>.62)
    face=np.zeros_like(a)
    if head is not None: face=(yy>head[3]-24)&(np.abs(xx-head[2]+2)<22)&(yy<head[3]+40); q&=~face|((yy<head[3]-20)&(hs>.4))|((yy<head[3]-11)&(xx<head[2]+1))
    hair=hair|q; gold=gold&~q|(warm&~gold&~q&(bs>.5)); skin=warm&~q&~gold
    g=lambda x:cells(x*1.,1,S,ox,oy,W,H); body=a&~light; m=np.stack([hair,skin,blue,gold],-1)&body[...,None]&~dark[...,None]
    al=g(body)[...,0]; w=g(m); l=g(m*L[...,None])/(w+1e-6); dk=g(body&dark)[...,0]; li=g(light)[...,0]
    k=(w*np.array([1,1.1,1,1.4])).argmax(-1); on=al>.5
    lab,n=ni.label(on&(k==0),np.ones((3,3)))
    if n>1: z=ni.sum(on,lab,range(1,n+1)); dim=ni.mean((w*l).sum(-1)/(w.sum(-1)+1e-6),lab,range(1,n+1)); k=np.where(np.isin(lab,1+np.where((z<z.max())&((z<40)|(dim<85)))[0]),2,k)
    n4=ni.convolve(on*1,np.array([[0,1,0],[1,0,1],[0,1,0]]),mode='constant'); on&=n4>0
    k=med(k,on,3); tone=np.take_along_axis(l,k[...,None],-1)[...,0]; tone=np.where(tone<1,(l*w).sum(-1)/(w.sum(-1)+1e-6),tone)
    soft=ni.gaussian_filter(tone*on,.7)/(ni.gaussian_filter(on*1.,.7)+1e-6); tone=np.where(k==3,tone,tone*.5+soft*.5); o=np.zeros((H,W,4))
    for j,(R_,t) in enumerate(zip((HAIR,SKIN,BLUE,GOLD),TH)):
        q=np.digitize(tone,t); q=np.where(dk>.45,np.maximum(q-2,0),q); x=(k==j)&on; o[x,:3]=R_[q][x]
    ink=on&(dk>.62); o[ink&(k!=0),:3]=line; o[on,3]=255
    P=np.pad(o[...,:3]@[65536,256,1]*(o[...,3]>0),1).astype(int); nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]],-1); me=P[1:-1,1:-1]
    for y,x in zip(*np.where(on&~(nb==me[...,None]).any(-1)&(k!=3))):
        v_,n_=np.unique(nb[y,x][nb[y,x]>0],return_counts=True)
        if len(v_) and n_.max()>1: t=v_[n_.argmax()]; o[y,x,:3]=(t>>16,t>>8&255,t&255)
    if head is not None and head[0]>.38 and abs(head[1])<=30:
        X,Y=int(np.floor((head[2]-1-ox)/S)),int(np.floor((head[3]-3-oy)/S))
        for r,row in enumerate(FACE):
            for q,ch in enumerate(row):
                if ch!='.': o[Y+r-7,X+q-6]=(*[int(C[ch][i:i+2],16) for i in (0,2,4)],255)
    m=o[...,3]>0; n=ni.binary_dilation(m)&~m; o[n]=(*line,255)
    yy,xx=np.mgrid[0:H,0:W]; b=cells(np.where(light,L,0),1,S,ox,oy,W,H)[...,0]/(li+1e-6); x=(li>(.3 if echo else .2))&(~m|(li>.5)); x&=(not echo)|((yy+xx)%2==0)|(li>.8)
    ramp=np.array(G_[::-1],float); lv=lum(ramp); o[x,:3]=ramp[np.digitize(b,(lv[1:]+lv[:-1])/2)][x]; o[x,3]=255
    return o
FACE="""....pp.......
....ppPmlm...
....pPdmlhl..
.....PBmlhl..
......BBBhh..
...sBBBBmhh..
..mmkkkkmlh..
..mlWWkkmlh..
..mlWWkilhh..
..mllllllhhl.
..smlllllmhl.
..smmllllsm..
..ssmmllRrs..
...ssmmllm...
....dssmm....""".split("\n")
def frame(a,n): return kaveri(Image.open(A+f'Kaveri/Frames/{a}/Kaveri_{a}_{n:02d}.png').convert('RGBA'),px2.HEAD[f'{a}_{n:02d}'],echo=a=='Dash')
if __name__=='__main__':
    show([frame(*q)[2:,10:] for q in [('Idle',0),('Sprint',2),('Attack',8)]],'k3.png',5)
    # the head close up, beside the fine drawing, with the grid position of the eye
    hd=px2.HEAD['Idle_00']; f=Image.open(A+'Kaveri/Frames/Idle/Kaveri_Idle_00.png'); S=2/.6; X,Y=int((hd[2]-1)//S),int((hd[3]-3)//S); o=Image.new('RGBA',(1240,600),(120,90,130,255))
    o.alpha_composite(f.convert('RGBA').crop((round((X-12)*S),round((Y-14)*S),round((X+18)*S),round((Y+16)*S))).resize((600,600),0)); q=Image.fromarray(frame('Idle',0).astype(np.uint8)).crop((X-12,Y-14,X+18,Y+16)).resize((600,600),0); o.alpha_composite(q,(640,0)); o.save('h3.png')
