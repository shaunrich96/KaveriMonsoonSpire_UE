"""Kaveri at 1 unit a pixel: today's drawing in the levels' colours, flat tones and violet outline"""
from px import *
import px2
from px2 import CYAN
LINE=(44,18,58)
def fine(R_,t,n):   # more steps between the tones of a ramp
    x=np.linspace(0,len(R_)-1,n); c=np.stack([np.interp(x,range(len(R_)),R_[:,i]) for i in range(3)],-1).round(); y=np.linspace(-.5,len(R_)-.5,n+1)[1:-1]; return c,np.interp(y,np.arange(len(t))+.5,t)
import px3
INK=(R('2c123a 3e1a44'),(26,))
MAT=[fine(px3.HAIR,px3.TH[0],9),fine(px3.SKIN,px3.TH[1],8),fine(px3.BLUE,px3.TH[2],8),fine(px3.GOLD,px3.TH[3],7),INK,(R('d8c8d0 fffaf0'),(215,))]
def paint(classes,W_,L,body,S,W,H,ox,oy,mats,cover=.5):
    m=np.stack(classes,-1)&body[...,None]; w=cells(m*1.,1,S,ox,oy,W,H); l=cells(m*L[...,None],1,S,ox,oy,W,H)/(w+1e-6); on=cells(body*1.,1,S,ox,oy,W,H)[...,0]>cover
    k=(w*np.array(W_)).argmax(-1); lab,n=ni.label(on,np.ones((3,3)))
    c=np.stack([ni.convolve(((k==j)&on)*1,np.ones((3,3),int),mode='constant') for j in range(len(mats))],-1); me=np.take_along_axis(c,k[...,None],-1)[...,0]; k=np.where(on&(me<2)&(k<3),c.argmax(-1),k)
    t=np.take_along_axis(l,k[...,None],-1)[...,0]; t=np.where(t<1,(l*w).sum(-1)/(w.sum(-1)+1e-6),t)
    same=lambda j:ni.gaussian_filter(t*((k==j)&on),.8)/(ni.gaussian_filter(((k==j)&on)*1.,.8)+1e-6); o=np.zeros((H,W,4))
    for j,(r,lim) in enumerate(mats): x=(k==j)&on; q=np.digitize(t if j>2 else t*.45+same(j)*.55,lim); o[x,:3]=np.asarray(r)[q][x]
    o[on,3]=255; return o,k,on
def kaveri(f,head=None,echo=False,glow=None,S=1/.6,W=240,H=216,ox=0,oy=0):
    f=np.asarray(f).astype(float); a=f[...,3]>127; c=f[...,:3]; h,s,v=hsv(c); L=lum(c); G_=glow or CYAN
    light=a&np.any([np.abs(c-q).max(-1)<2 for q in G_],0); star=a&(c.min(-1)>244); yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; nearface=np.zeros_like(a); d=99
    if head is not None: d=np.hypot(xx-head[2],yy-head[3]); nearface=d<26; star&=d>16
    light|=star&ni.binary_dilation(light,iterations=6)
    if head is not None and head[0]>.38 and abs(head[1])<=30: light&=~((np.abs(xx-head[2]+3)<8)&(np.abs(yy-head[3]+2)<6)&(c.min(-1)>225))      # the white of her eye
    body=a&~light
    ink=v<.27; white=nearface&(c.min(-1)>150)&(s<.25)&(head is not None and head[0]>.38); hair=((h>300)|(h<4))&(s>.35); blue=(h>185)&(h<260)&(s>.3); warm=~hair&~blue
    gold=warm&(((s>.69)&(h>24)&(h<62)&(v>.42))|((h>40)&(h<62)&(s>.5)&(v>.75)))
    b=(a&~ink)*1.; B=ni.uniform_filter(b,25)+1e-6; hs=ni.uniform_filter(b*hair,25)/B; bs=ni.uniform_filter(b*blue,25)/B; q=warm&(hs>.62)
    if head is not None: fa=(yy>head[3]-24)&(np.abs(xx-head[2]+2)<22)&(yy<head[3]+40); q=(q&~fa)|(warm&fa&(((yy<head[3]-20)&(hs>.4))|((yy<head[3]-14)&(xx<head[2]-1))))|(warm&(yy<head[3]-14)&(yy>head[3]-50)&(xx<head[2]+3)&(yy<head[3]-19)); gold&=~((d<17)&(xx>head[2]-13))&~((yy>head[3]+16)&(yy<head[3]+32)&(xx>head[2]-13)&(xx<head[2]+4)&(v<.95))
    hair|=q; gold=gold&~q|(warm&~gold&~q&(bs>.5)); skin=warm&~q&~gold; ink=ink&~white; r=~ink&~white
    o,k,on=paint([hair&r,skin&r,blue&r,gold&r,ink,white],[1,1.05,1,1.25,.85,1.5],L,body,S,W,H,ox,oy,MAT)
    # red of her lips
    if head is not None and head[0]>.38: lips=body&(v>.18)&((h>300)|(h<8))&(yy>head[3]+8)&(yy<head[3]+18)&(xx>head[2])&(xx<head[2]+11); x=(cells(lips*1.,1,S,ox,oy,W,H)[...,0]>.4)&on; o[x,:3]=(150,44,72)
    rim=on&~ni.binary_erosion(on); o[rim,:3]=LINE
    li=cells(light*1.,1,S,ox,oy,W,H)[...,0]; b=cells(np.where(light,L,0),1,S,ox,oy,W,H)[...,0]/(li+1e-6); Y,X=np.mgrid[0:H,0:W]; x=(li>.35)&(~on|(li>.5)); x&=(not echo)|((Y+X)%2==0)|(li>.95)
    ramp=np.array(G_[::-1],float); lv=lum(ramp); o[x,:3]=ramp[np.digitize(b,(lv[1:]+lv[:-1])/2)][x]; o[x,3]=255
    return o
def frame(a,n): return kaveri(Image.open(A+f'Kaveri/Frames/{a}/Kaveri_{a}_{n:02d}.png').convert('RGBA'),px2.HEAD[f'{a}_{n:02d}'],echo=a=='Dash')
if __name__=='__main__':
    show([frame(*q)[4:,30:] for q in [('Idle',0),('Sprint',2),('Attack',8)]],'k4.png',3)
    hd=px2.HEAD['Idle_00']; f=Image.open(A+'Kaveri/Frames/Idle/Kaveri_Idle_00.png').convert('RGBA'); S=1/.6; X,Y=int(hd[2]//S),int(hd[3]//S); o=Image.new('RGBA',(1240,600),(120,90,130,255))
    o.alpha_composite(f.crop((round((X-25)*S),round((Y-28)*S),round((X+25)*S),round((Y+22)*S))).resize((600,600),0)); o.alpha_composite(Image.fromarray(frame('Idle',0).astype(np.uint8)).crop((X-25,Y-28,X+25,Y+22)).resize((600,600),0),(640,0)); o.save('h4.png')
