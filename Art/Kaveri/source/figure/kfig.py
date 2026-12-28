"""Kaveri's new look on a soft-jointed figure that speaks the pose language of build_kaveri.py (sheet pixels, degrees)."""
import sys, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/..',HERE+'/../../../Weapons/source']
import build_kaveri as k
import numpy as np, cv2
from PIL import Image
import rig
from rig import S, ss, load, far, grade, pt
k.FLOORLINE=k.GROUND; R=3; Z=k.K                                                             # drawn R times larger; Z: game pixels in a sheet pixel
REACHES=1.2                                                                     # her arms are this much longer than they were drawn
S.update(open=.184*REACHES, arm=S['arm']*REACHES, bow=.150, pull=.2515)
P={n:load(n+'_t',S['body']) for n in('head','headshut','torso0','scarf','flap')}
for n in P: P[n]=grade(P[n])
_f=P['flap']; _y,_x=np.mgrid[0:_f.shape[0],0:_f.shape[1]]/float(R); _fx,_fy=pt(700,900,S['body']); _g=np.exp(-((_x-_fx-3)/13)**2-((_y-_fy+4)/15)**2); _d=ss((_fx-6-_x)/14)+.6*ss((_y-_fy-10)/14); _f[...,:3]=(_f[...,:3]*(1+.20*_g-.20*np.clip(_d,0,1))[...,None]).clip(0,_f[...,3:])
P['leg'],P['legF'],P['sash']=rig.P['leg'],rig.P['legF'],rig.P['sash']
for n,s in(('armS','arm'),('armB','arm'),('openS','open'),('openB','open'),('palm','open')): P[n]=load(n+'_t',S[s]); P[n+'F']=far(P[n] if n=='palm' else load(n+'i_t',S[s]),.8)      # her far arm shows the inside of its hand
def deepen(a,c): a[...,:3]*=np.array(c,np.float32); return a
P['pull']=load('pull_t',S['pull'])
ROT=lambda d: complex(math.cos(math.radians(d)),math.sin(math.radians(d)))      # clockwise on screen
def bend(root, axis, dest, th, L0, L1, n=700):
    """root: a point of the part, axis: the way it runs there (complex). th(s): degrees it has turned clockwise s pixels along it."""
    s=np.linspace(L0,L1,n); a=np.radians(th(s)); e=np.exp(1j*a)*axis; c=np.concatenate([[0],np.cumsum((e[1:]+e[:-1])/2)*(s[1]-s[0])]); c-=np.interp(0,s,c.real)+1j*np.interp(0,s,c.imag)
    def f(X,Y):
        z=(X+1j*Y-root)/axis; u=z.real; A=np.interp(u,s,a); q=np.interp(u,s,c.real)+1j*np.interp(u,s,c.imag)+1j*z.imag*axis*np.exp(1j*A)+dest; return q.real,q.imag
    return f
P['belt']=P['torso0'].copy(); _y=np.arange(P['belt'].shape[0])/R; P['belt'][(_y<pt(0,808,S['body'])[1])|(_y>pt(0,900,S['body'])[1])]=0
SPIN=None                                                                       # (centre, place, degrees clockwise): turns the whole figure in the air
HEADROOM=66; OVER=0                                                             # her own moves get this many more pixels above her, for raised arms
def tall(paint):
    """Draws with the headroom; everything else keeps its places."""
    def f(*a):
        global OVER
        OVER=HEADROOM; k.H+=HEADROOM
        try: return paint(*a)
        finally: OVER=0; k.H-=HEADROOM
    return f
def headroom(c): return c if len(c)>k.H else np.concatenate([np.zeros((HEADROOM,*c.shape[1:]),c.dtype),c])
def draw(cv,img,f,**o):
    rig.W,rig.H=k.W,k.H
    if SPIN:
        a,b,u=SPIN[0],SPIN[1],ROT(SPIN[2]); g=f
        def f(X,Y): x,y=g(X,Y); z=(x+1j*y-a)*u+b; return z.real,z.imag
    if OVER:
        low=f
        def f(X,Y): x,y=low(X,Y); return x,y+OVER
    rig.draw(cv,img,f,**o)
def layer(): return np.zeros((k.H*R,k.W*R,4),np.float32)
def finish(cv): rig.W,rig.H=k.W,k.H; return np.asarray(rig.finish(cv)).astype(np.float32)
def lay(c,f): m=f[...,3]>127; c[m]=f[m]; return c
c_=lambda p: complex(*p)
def src(x,y,s,w=1): return complex(*pt(x,y,S[s] if isinstance(s,str) else s,w))
# ---------- arms ----------
ARM={'armS':(src(44,48,'arm'),src(42,238,'arm'),src(47,440,'arm')),'armB':(src(44,48,'arm'),src(45,243,'arm'),src(222,245,'arm')),
     'openS':(src(52,55,'open'),src(48,275,'open'),src(60,530,'open')),'openB':(src(52,55,'open'),src(48,305,'open'),src(300,325,'open')),'palm':(src(52,55,'open'),src(48,275,'open'),src(60,545,'open'))}
WIDE=.10
# ---------- shoulder: a ball joint. The arm turns about the middle of the round shoulder drawn on her body, whose own picture lies over the joint ----------
NS=src(738,430,'body')
def _tone(p,at,r=5): y,x=np.mgrid[0:p.shape[0],0:p.shape[1]]/float(R); m=(np.hypot(x-at.real,y-at.imag)<r)&(p[...,3]>250); return p[m][:,:3].mean(0)
def _socket():
    p=P['torso0'].copy(); y,x=np.mgrid[0:p.shape[0],0:p.shape[1]]/float(R); P['cap']=p*(1-ss((np.hypot(x-NS.real,y-NS.imag)-6.5)/5.))[...,None]; skin=_tone(P['torso0'],NS)
    for n in ARM:
        a=ARM[n][0]; q=P[n]; y=np.arange(q.shape[0])/float(R); t=1-ss((y-a.imag-9)/4); q[...,:3]*=(1+(skin/_tone(q,a)-1)*t[:,None])[:,None]; q[...,:3]=np.minimum(q[...,:3],q[...,3:])
_socket()
def wide(X,Y,a,sc): return a.real+(X-a.real)*(1+WIDE*(1-ss((Y-a.imag+10*sc)/(75*sc))))      # her shoulder is rounder than the top of the drawn arm
def arm(kind,sh,up,fore,hand=0):
    """kind: fist, open or palm. up and fore: degrees from straight down, + is forward. Returns the picture's name, its map, and her hand."""
    flex=fore-up; bent=int(flex>48 and kind!='palm'); n={'fist':('armS','armB'),'open':('openS','openB'),'palm':('palm','palm')}[kind][bent]; a,e,h=ARM[n]; sc=S['arm' if 'arm' in n else 'open']
    if bent:
        d=math.radians(flex-90); u=np.exp(-1j*math.radians(up))
        def f(X,Y):
            X=wide(X,Y,a,sc); z=X+1j*Y-e; w=ss((z.real+z.imag*.6+16*sc)/(75*sc)); z=e+z*np.exp(-1j*w*d)-a; z=sh+z*u; return z.real,z.imag
    else:
        L=(e-a).imag; wr=(h-a).imag-60*sc; th=lambda s:-(up+flex*ss((s-L+34*sc)/(68*sc)))-hand*ss((s-wr+20*sc)/(40*sc)); g=bend(a,1j,sh,th,-60*sc,(h-a).imag+130*sc); f=lambda X,Y: g(wide(X,Y,a,sc),Y)
    p=f(np.array([h.real]),np.array([h.imag])); return n,f,complex(p[0][0],p[1][0])
class Arm:
    """What the weapon scripts expect of an arm: joints J for its lengths, and paint()."""
    def __init__(s,kind,side): s.kind,s.side=kind,side; s.J=dict(p=np.array([0,0.]),k=np.array([0,28.]),a=np.array([0,57.]),t=np.array([0,68.])); s.art=True
    def paint(s,c,T):
        way=lambda v: math.degrees(math.atan2(v[0],v[1])); n,f,_=arm(s.kind,c_(T['p'])*Z,way(T['k']-T['p']),way(T['a']-T['k'])); cv=layer(); draw(cv,P[n+('F' if s.side=='F' else '')],f); s.side=='N' and 'torso' in LAST and draw(cv,P['cap'],LAST['torso']); return lay(c,finish(cv))
class Part:
    def __init__(s): s.J=dict(p=np.zeros(2),k=np.array([0,43.]),a=np.array([0,85.]),t=np.array([12,100.])); s.art=True
    def paint(s,c,*a): return c
Q={'armN':Arm('open','N'),'armF':Arm('open','F'),'fistN':Arm('fist','N'),'fistF':Arm('fist','F'),'palmN':Arm('palm','N'),'palmF':Arm('palm','F'),**{n:Part() for n in('legN','legF','kneelN','belt','bowF','body','scarf')}}
# ---------- legs ----------
s=S['leg']; HX,HY,KY,AX,AY,TH,SH=rig.HX,rig.HY,rig.KY,rig.AX,rig.AY,rig.TH,rig.SH; BEND=44*s; ANK=rig.ANK
def rest(v,soft):
    """Cloth and hands that touch the floor flatten on it."""
    a=k.FLOORLINE*Z+1-soft
    if k.FLOORLINE>999: return v
    return np.where(v>a,a+soft*(1-np.exp(-(v-a)/soft)),v)
def rested(f,soft):
    def g(X,Y): u,v=f(X,Y); return u,rest(v,soft)
    return g
JX,JY=pt(64,514,s,rig.WIDE); JTOP,JLOW=pt(0,492,s)[1],pt(0,532,s)[1]            # her ankle bone, and where the skin bends around it
def turned(a,low=-50.,high=32.,soft=9.):
    """How far an ankle can turn: toes down to low, up to high."""
    if a<low+soft: return low+soft*math.exp((a-low-soft)/soft)
    return high-soft*math.exp((high-soft-a)/soft) if a>high-soft else a
def leg(hip,thigh,shin,foot):
    """foot: degrees its toes are raised. Returns the map, knee, ankle, and the lowest point of the sole or knee."""
    foot=shin+turned(foot-shin); th,sh,fo=math.radians(thigh),math.radians(shin),-math.radians(foot); q=np.linspace(-HY-3,AY+70,900); ang=th+(sh-th)*ss((q-(KY-BEND))/(2*BEND)); dq=q[1]-q[0]; kap=np.gradient(ang,dq); cx=np.cumsum(np.sin(ang))*dq; cy=np.cumsum(np.cos(ang))*dq; cx+=hip.real-np.interp(HY,q,cx); cy+=hip.imag-np.interp(HY,q,cy); ax,ay,kx,ky=(float(np.interp(a,q,b)) for a,b in((JY,cx),(JY,cy),(KY,cx),(KY,cy))); c_f,s_f=math.cos(fo),math.sin(fo)
    A=float(np.interp(JY,q,ang)); jx,jy=ax+(JX-AX)*math.cos(A),ay-(JX-AX)*math.sin(A); ax,ay=jx+(AX-JX)*c_f-(AY-JY)*s_f,jy+(AX-JX)*s_f+(AY-JY)*c_f       # the ankle bone stays on the shin; ax, ay: the old measuring point, fixed to the foot
    def f(X,Y):
        A=np.interp(Y,q,ang); lean=(AX-HX)*ss((Y-HY)/(AY-HY)); t=X-HX-lean; t=t+np.minimum(t,0)*.60*np.exp(-((Y-HY-29)/27)**2); t=t*(1-.10*np.sin(np.pi*np.clip((Y-KY+BEND)/(2*BEND),0,1))*min(1,abs(th-sh))); kp=np.maximum(-np.interp(Y,q,kap),0); t=np.where(t<0,t/(1+(t*kp*.9)**6)**(1/6),t); u=np.interp(Y,q,cx)+t*np.cos(A); v=np.interp(Y,q,cy)-t*np.sin(A); v=rest(v,14); w=ss((Y-JTOP)/(JLOW-JTOP)); dx,dy=X-JX,Y-JY; return u*(1-w)+w*(jx+dx*c_f-dy*s_f),v*(1-w)+w*(jy+dx*s_f+dy*c_f)
    sole=[ay+x*s*math.sin(fo)+y*s*math.cos(fo) for x,y in((-42,110),(70,110),(112,104))]; bow=ky+(24 if abs(thigh-shin)>40 else 0); return f,complex(kx,ky),complex(ax,ay),max(sole),bow
SEAT=17.
_e=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); _open,_close,_line=_e(6),_e(22),_e(3)
def cloth(cv,img,f):
    """Draws a leg and mends the back of the knee: ragged ends go, and the tight crease becomes a shaded fold."""
    from scipy import ndimage as ni
    l=layer(); draw(l,img,f); m=(l[...,3]>127).astype(np.uint8)
    if not m.any(): return
    m=np.pad(m,40); a=cv2.morphologyEx(m,cv2.MORPH_OPEN,_open); b=cv2.morphologyEx(a,cv2.MORPH_CLOSE,_close); foot=np.zeros_like(m)
    skin=np.pad((l[...,0]>l[...,2]+15).astype(np.uint8),40); near=cv2.dilate(skin&a,_e(9)); keep=np.where(near>0,m,b); keep=keep[40:-40,40:-40]>0; m=m[40:-40,40:-40]>0; new=keep&~m
    if new.any():
        ix=ni.distance_transform_edt(~(cv2.erode((m&~(l[...,0]>l[...,2]+15)).astype(np.uint8),_e(8))>0),return_distances=False,return_indices=True); l[new,:3]=cv2.GaussianBlur(l[ix[0],ix[1]][...,:3],(0,0),4)[new]*.62
    e=keep&(cv2.erode(keep.astype(np.uint8),_line)==0)&(cv2.dilate((new|(m&~keep)).astype(np.uint8),_e(4))>0); l[e,:3]=[14,22,48]; l[...,3]=keep*255; cv[keep]=l[keep]
FLAT=dict(legN=25,legF=45,kneelN=25)
def reach(hip,ankle):
    """Thigh and shin angles that put the ankle there, knee forward."""
    v=ankle-hip; d=min(max(abs(v),20),(TH+SH)*.985); w=math.atan2(v.real,v.imag); a=math.acos(max(-1,min(1,(TH*TH+d*d-SH*SH)/(2*TH*d)))); b=math.acos(max(-1,min(1,(SH*SH+d*d-TH*TH)/(2*SH*d)))); return math.degrees(w+a),math.degrees(w-b)
def planted(hip,ankle,foot):
    """As reach(), corrected for the rounding of the soft knee."""
    aim=ankle
    for _ in range(6): t=reach(hip,aim); aim+=ankle-leg(hip,*t,foot)[2]
    return t
# ---------- the figure ----------
HIP,NECK,NS,FS,GEM,SC,FL=(src(*p,'body') for p in((735,880),(850,385),(738,430),(925,440),(868,850),(716,585),(745,800))); HEAD=src(800,230,'body'); QX,QY=rig.QX,rig.QY
OPT=dict(shut=False,hands=('open','open'),waist=0.,order='')
LAST={}
def figure(c,at=None,floor=k.GROUND-1,bow=False,near=True,kneel=False,hips=None,hands=None,shut=False,twist=0,sashy=None,palm=(0,0),spine=0,**q):
    q={**k.POSE,**q}; lean=q['lean']; arch=10.*float(1-ss((abs(lean)-35)/30)); lean+=arch*.6; spine-=arch*1.6; q['head']+=arch*1.0; amp,ph=q['wave']; amp*=Z*1.5; hip={'legN':(-3,0),'legF':(3,0)}; shown=lambda n: getattr(k.Q[n],'art',False)
    legs=lambda O: {n:leg(O+c_(v)*Z,*q[n][:2],q[n][2]-FLAT[n]) for n,v in hip.items()}; O=c_(at)*Z if at is not None else complex((k.PX+(-1))*Z,0)
    L=legs(O)
    if at is None: O+=1j*((floor+1)*Z-max(max(l[3],l[4]) for l in L.values())); L=legs(O)
    # spine: bends over its whole length, most of it above the waist
    top=(HIP-NECK).imag; th=lambda s: lean*(.45+.55*ss((s-8)/(top*.62)))+spine*ss((s-20)/top); torso=bend(HIP,-1j,O,th,-60,top+40)
    here=lambda z,f=torso: complex(*(float(v[0]) for v in f(np.array([z.real]),np.array([z.imag])))); chest=lean+spine; n=here(NECK)+c_(q['lift'])*Z; hd=lean+q['head']+spine; H=n+ROT(hd)*(HEAD-NECK)
    N_,F_=here(NS),here(FS); LAST.update(torso=torso,spin=SPIN); hair=q['hair']; tail=src(90,230,'body'); LL=(HEAD-tail).real
    ht=lambda s: np.interp(s,[-200,0,LL*.42,LL],[hd,hd,hair[0]+hd*.12,hair[1]+hd*.05]); hb=bend(HEAD,-1,H,ht,-60,LL+30)
    def hm(X,Y):
        r=np.clip((HEAD.real-X)/LL,0,1.1); e=r**1.5; p=ph*1.0-r*4.2-Y*.035; return hb(X+e*amp*.4*np.cos(p-.8),Y+e*amp*(np.sin(p)+.3*np.sin(.5*p+1)))
    so=here(SC); SL=(SC-src(10,585,'body')).real; st=lambda s: np.interp(s,[-60,0,SL*.4,SL],[lean*.6,lean*.5,q['scarf'][0],q['scarf'][1]]); sb=bend(SC,-1,so,st,-60,SL+30)
    def sm(X,Y): r=np.clip((SC.real-X)/SL,0,1.1); e=r**1.3; p=ph-r*4.2-2; return sb(X+e*amp*.35*np.cos(p-.8),Y+e*amp*1.1*np.sin(p))
    tn,tf=q['legN'][0],q['legF'][0]; fo=here(FL); lie=float(ss((lean-45)/35)); ft=lambda s: np.interp(s,[-40,0,40],[lean*.5,lean*.45+lie*30,lie*55+q['tab']-np.clip(tn,-60,50)*.55+3*np.sin(ph-1)]); fb0=bend(FL,1j,fo,ft,-40,90); fb=lambda X,Y: fb0(X-SEAT*np.clip((FL.real+6-X)/22,0,1.1)*np.exp(-((Y-FL.imag-17)/21)**2),Y)
    go=here(GEM); mid=(tn+tf)/2 if sashy is None else sashy; gt=lambda s: lie*62*ss(s/25)+q['tab']*.8+lean*.2-mid*.35*ss(s/40)+(12+amp*1.6)*np.clip(s/95,0,1.1)*(.35+np.sin(ph-s*.026)*.75); gb=bend(complex(QX,QY),1j,go-1-3j,gt,-8,115)
    hands=hands or tuple(getattr(k.Q['arm'+s],'kind',None) for s in 'NF')
    if bow: hands=(hands[0],'fist')
    A={}
    for s,sh,o in(('N',N_,q['armN']),('F',F_,q['armF'])): A[s]=arm(hands['NF'.index(s)] or 'fist',sh,o[0],o[1],palm['NF'.index(s)])
    if c is not None:
        cv=layer(); up=shown('body'); lg=shown('legN')
        if up and shown('armF'): draw(cv,P[A['F'][0]+'F'],rested(A['F'][1],3))
        if up: draw(cv,P['scarf'],rested(sm,12)); draw(cv,P['headshut' if shut else 'head'],rested(hm,5))
        if lg: cloth(cv,P['legF'],L['legF'][0])
        front=q['legN'][0]>92; sashon=lg if not (up and not lg) else False
        if sashon: draw(cv,P['sash'],rested(gb,16))
        if lg and not front: cloth(cv,P['leg'],L['legN'][0])
        if up: draw(cv,P['flap'],rested(fb,8)); draw(cv,P['torso0'],torso)
        if lg and front:
            cloth(cv,P['leg'],L['legN'][0])
            if SPIN and up: draw(cv,P['flap'],rested(fb,8)); draw(cv,P['belt'],torso)     # her sash stays around the hip of the raised leg
        if up and near and shown('armN'): draw(cv,P[A['N'][0]],rested(A['N'][1],3)); draw(cv,P['cap'],torso)
        lay(c,finish(cv))
    v=lambda z: np.array([z.real,z.imag])/Z; r=dict(P=v(O),on=lambda x,y: v(N_)-np.array(q['lift'])*[.3,.7],hF=v(A['F'][2]),hN=v(A['N'][2]),n=v(n),sN=v(N_),sF=v(F_),chest=chest)
    for n_,l in L.items(): r.update({n_+'p':v(O+c_(hip[n_])*Z),n_+'k':v(l[1]),n_+'a':v(l[2]),n_+'t':v(l[2])+[10,15]})
    return r
def rim(f):
    """The pictures carry their own outline; only weapons and light get one more pixel."""
    from scipy import ndimage as ni
    a=f[...,3]>127; e=a&~ni.binary_erosion(a); o=f.copy(); o[...,3]=a*255; o[~a]=0; o[e,:3]*=.72; return o
k.figure=figure; k.Q=Q
