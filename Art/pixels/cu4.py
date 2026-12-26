from mat import *
import build as b0; im,F=b0.source('Enemies/Cultist_Sheet')
M=[(lambda h,s,v:v<.24,R('1c1030 2c1a3a'),(20,),.85),
   (lambda h,s,v:(h>245)&(h<310)&(s>.3),R('2c1458 44208c 5e2eb4 7c44d4 9c64ec c490fc'),(30,48,64,82,104),1),
   (lambda h,s,v:((h>24)&(h<64)&(s>.7)&(v>.5))|((h>38)&(h<70)&(s>.22)&(v>.8)),R('7a4420 b0681c dc9028 ffc040 ffe27c fff6c4'),(98,124,155,185,212),1.3),
   (lambda h,s,v:(h>14)&(h<42)&(s>.35)&(v>.42),R('5a2c34 844638 a8683e c88c58 e4b07c'),(64,84,108,138),1),
   (lambda h,s,v:h>-1,R('1c1030 3a2030 5a3a40 84606a c8c0d8'),(26,52,90,150),.9)]
from px4 import fine,LINE
import px4
MF=[(M[0][1],M[0][2]),fine(M[1][1],M[1][2],8),fine(M[2][1],M[2][2],8),fine(M[3][1],M[3][2],7),(M[4][1],M[4][2])]
def make(S=1/.6,W=243,H=243):
    out={}
    for n in F:
        f=crop(im,F[n]); d='Defeat' in n and int(n[-2:])>1; a=f[...,3]>127; c=f[...,:3].astype(float); h,s,v=hsv(c); left=a.copy(); cl=[]
        for fn,*_ in M: m=left&fn(h,s,v); cl.append(m); left&=~m
        o,k,on=px4.paint(cl,[.85,1,1.2,1,.9],lum(c),a,S,W,H,0,0,MF,cover=.45)
        if not d: rim=on&~ni.binary_erosion(on); o[rim,:3]=LINE
        out[n]=o
    return out
if __name__=='__main__':
    o=make(); show([o['Cultist_'+k][36:240,80:190] for k in ('Idle_00','Attack_04','Attack_08','Hit_00','Hit_01','Hit_03','Defeat_00','Defeat_05')],'c5.png',2)
