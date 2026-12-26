from mat import *
import cu
from cu import im,F,at,TM,TL
cu.COL.update(g='c87024',Y='fff0a0',O='ffc040',D='9c5020',k='1c1030',e='ffe878')
MASK="..g.g..|.gOYOg.|gYkkkO.|.OekeOg|gOkkkD.|.OkkkD.|..DOD..".split('|')
LAMP="g..g..g|.gYOOg.|.YkkkO.|gOkkkOg|.OkkkD.|.gODDg.|g..g..g".split('|')
M=[(lambda h,s,v:(h>245)&(h<310)&(s>.3),R('34186c 5a28a8 8444d8 b47cf4'),(38,66,96),1),
   (lambda h,s,v:(h>24)&(h<64)&(s>.7)&(v>.5),R('8a4a2a d88428 ffc83c fff0a0'),(105,150,200),1.35),
   (lambda h,s,v:(h>14)&(h<42)&(s>.35)&(v>.42),R('5e2c3c 94523c c07c50 e4a874'),(70,105,140),1),
   (lambda h,s,v:h>-1,R('2c1230 4e2838 7a4644'),(38,80),.8)]
def make(S=4/.6,W=61,H=61):
    out={}
    for n in F:
        f=crop(im,F[n]); i=int(n[-2:]); d='Defeat' in n and i>1
        if d:   # the particles gather into clumps of whole pixels
            o=paint(f,M,S,W,H,cover=.34); q=o[...,3]>0; lone=ni.convolve(q*1,np.ones((3,3),int),mode='constant')<2; out[n]=o; continue
        o=paint(f,M,S,W,H); lean=int(n[-2:]) if 'Hit' in n else 0
        s,x,y=at(f,TM); s2,x2,y2=at(f,TL)
        if 'Hit' in n or 'Defeat' in n:   # the head tips back: look for the two discs by their black middle, close to where they were
            best=[]
            for x0,y0 in ((201,127),(273,104)):
                blk=(f[...,3]>127)&(f[...,:3].max(-1)<30); c=ni.uniform_filter(blk*1.,17); yy,xx=np.mgrid[0:405,0:405]; c=c-.004*np.hypot(xx-x0-8,yy-y0-2); y_,x_=np.unravel_index(c.argmax(),c.shape); best.append((x_,y_))
            (x,y),(x2,y2)=best
        elif 'Attack' in n and s2<.6:
            glow=(f[...,3]>127)&(f[...,:3].max(-1)<30); c=ni.uniform_filter(glow*1.,17); c[:, :235]=0; c[150:]=0; y2,x2=np.unravel_index(c.argmax(),c.shape)
        cu.stamp(o,MASK,x,y,S,2.2); cu.stamp(o,LAMP,x2,y2,S,2.2); out[n]=edge(o)
    return out
if __name__=='__main__':
    o=make(); show([o['Cultist_'+k] for k in ('Idle_00','Idle_06','Attack_04','Attack_08','Hit_01','Hit_02','Defeat_05')],'c2.png',5)
