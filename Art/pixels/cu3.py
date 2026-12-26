from mat import *
import build as b0; im,F=b0.source('Enemies/Cultist_Sheet')
M=[(lambda h,s,v:v<.24,R('1c1030 2c1a3a'),(20,),.85),
   (lambda h,s,v:(h>245)&(h<310)&(s>.3),R('2c1458 44208c 5e2eb4 7c44d4 9c64ec c490fc'),(30,48,64,82,104),1),
   (lambda h,s,v:((h>24)&(h<64)&(s>.7)&(v>.5))|((h>38)&(h<70)&(s>.22)&(v>.8)),R('7a4420 b0681c dc9028 ffc040 ffe27c fff6c4'),(98,124,155,185,212),1.3),
   (lambda h,s,v:(h>14)&(h<42)&(s>.35)&(v>.42),R('5a2c34 844638 a8683e c88c58 e4b07c'),(64,84,108,138),1),
   (lambda h,s,v:h>-1,R('1c1030 3a2030 5a3a40 84606a c8c0d8'),(26,52,90,150),.9)]
def make(S=2/.6,W=122,H=122):
    out={}
    for n in F:
        f=crop(im,F[n]); d='Defeat' in n and int(n[-2:])>1
        # Hit and the first of Defeat flash pale: their colours are close to white, so the plain material counts there
        o=paint(f,M,S,W,H,cover=.36 if d else .45,ink=0); out[n]=o if d else edge(o)
    return out
if __name__=='__main__':
    f=crop(im,F['Cultist_Idle_00']); c=f[...,:3].astype(float); h,s,v=hsv(c); left=(f[...,3]>127)
    for fn,*_ in M:
        m=left&fn(h,s,v); left&=~m; print(m.sum(), np.percentile(lum(c)[m],[5,20,40,60,80,95]).round())
    o=make(); show([o['Cultist_'+k][8:112,28:102] for k in ('Idle_00','Attack_04','Attack_08','Hit_00','Hit_01','Hit_03','Defeat_00','Defeat_05')],'c3.png',4)
    q=Image.new('RGBA',(600*3,420),(120,90,130,255))
    for i,k in enumerate(('Hit_00','Hit_01','Defeat_00')): q.alpha_composite(Image.fromarray(crop(im,F['Cultist_'+k])),(i*600,0))
    q.save('c4.png')
