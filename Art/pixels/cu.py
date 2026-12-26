from en import *
from skimage.feature import match_template
COL=dict(g='dc8c28',Y='fff0a0',O='ffcc48',D='b4601c',k='1c1030',e='ffe060')
MASK=".g.g.g.|g.YYY.g|.YkkkO.|gYekeOg|.YkkkO.|.YkkkO.|..OOD..".split('|'); LAMP="..g.g..|.gYYYg.|gYkkkOg|.YkkkO.|gOkkkDg|.gODDg.|..g.g..".split('|')
im,F=sheet('Enemies/Cultist'); g=lambda f:np.where(f[...,3]>127,f[...,1],120).astype(np.float32); ref=g(crop(im,F['Cultist_Idle_00']))
def tpl(cx,cy,r=20): return ref[cy-r:cy+r,cx-r:cx+r]
TM,TL=tpl(201,127),tpl(273,104)
def at(f,t):
    r=match_template(g(f),t,pad_input=True); y,x=np.unravel_index(r.argmax(),r.shape); return r.max(),x,y
def stamp(o,s,x,y,S,clear):
    X,Y=int(np.floor(x/S)),int(np.floor(y/S))
    yy,xx=np.mgrid[0:o.shape[0],0:o.shape[1]]; o[np.hypot(xx-X,yy-Y)<clear]=0
    for r,row in enumerate(s):
        for q,ch in enumerate(row):
            if ch!='.': o[Y+r-3,X+q-3]=(*[int(COL[ch][i:i+2],16) for i in (0,2,4)],255)
def make(S=4/.6,W=61,H=61):
    pal=palette([crop(im,v) for k,v in F.items() if 'Defeat' not in k][::4],16); out={}
    for n in F:
        f=crop(im,F[n]); d='Defeat' in n and int(n[-2:])>1; o=draw(f,pal,S,W,H,0,0,cover=.3 if d else .5); m=np.all(o[...,:3]==(44,18,58),-1); 
        if d: o[m]=0; out[n]=o; continue
        o[m]=0; s,x,y=at(f,TM); s2,x2,y2=at(f,TL)
        if s>.5: stamp(o,MASK,x,y,S,2.4)
        if s2>.5: stamp(o,LAMP,x2,y2,S,2.4)
        q=o[...,3]>0; z=ni.binary_dilation(q)&~q; o[z]=(44,18,58,255); out[n]=o
        if n.endswith(('00','08')): print(n,round(float(s),2),x,y,round(float(s2),2),x2,y2)
    return out
if __name__=='__main__':
    o=make(); show([o['Cultist_'+k] for k in ('Idle_00','Idle_06','Attack_08','Hit_02','Defeat_05')],'c2.png',6)
