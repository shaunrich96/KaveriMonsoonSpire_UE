"""All of Kaveri's own moves in the new look, with the frame counts and timing of build_kaveri.py."""
from kfig import *
from scipy.interpolate import PchipInterpolator
TAU=2*math.pi; FL=k.GROUND*Z; MX=k.PX*Z
BASE=dict(hx=-2,hh=159,nx=-21,ny=0,nt=0,fx=20,fy=0,ft=0,lean=0,spine=0,head=0,lift=(0,0),armN=(-13,-4),armF=(16,24),hair=(-4,-8),scarf=(-4,-8),tab=0,twist=0,palm=(0,0),hand=0)
def P_(*a,**q):
    p=dict(BASE)
    for x in a: p.update(x)
    p.update(q); return p
def at(keys,t):
    f=[a for a,_ in keys]; t=min(max(t,f[0]),f[-1]); o={}
    for n in BASE: v=np.array([np.atleast_1d(p[n]) for _,p in keys],float); r=PchipInterpolator(f,v)(t); o[n]=tuple(r) if isinstance(BASE[n],tuple) else float(r[0])
    return o
def body(c,p,wave=(2.4,0),floor=None,**o):
    """Her hips and ankles are given; the knees follow."""
    F=(floor if floor is not None else FL)-ANK; hip=complex(MX+p['hx'],F+ANK-p['hh']); g={}
    for n,a,dx in(('legN','n',-4.5),('legF','f',4.5)):
        toe=p[a+'t']; fo=-math.radians(toe); low=max(x*S['leg']*math.sin(fo)+y*S['leg']*math.cos(fo) for x,y in((-42,110),(70,110),(112,104)))-ANK; g[n]=(*planted(hip+dx,complex(MX+p[a+'x'],F-max(p[a+'y'],low if p[a+'y']<1 else low*.6)),toe),toe+FLAT[n])
    h=(hip.real/Z,hip.imag/Z); return figure(c,h,wave=wave,**g,**{n:p[n] for n in('lean','spine','head','lift','armN','armF','hair','scarf','tab','twist','palm')},**o)
def pic(p,i,**o): c=k.canvas(); r=body(c,p,(2.4,i*.42),**o); return c
HALF=P_(hh=122,lean=20,spine=8,head=-14,armN=(-34,-6),armF=(4,40),nx=-34,fx=26,hair=(2,4),scarf=(0,2))
DIP=P_(hh=100,lean=30,spine=12,head=-24,armN=(-56,-28),armF=(-24,14),nx=-36,nt=-16,fx=26,hair=(10,16),scarf=(8,14))
UP=P_(hh=168,lean=8,head=-8,nx=-62,ny=22,nt=-58,fx=24,fy=74,ft=-22,armN=(-50,-14),armF=(74,128),hair=(-22,-36),scarf=(-26,-40))
TOP=P_(hh=170,lean=12,head=-8,nx=-56,ny=66,nt=-62,fx=36,fy=82,ft=-18,armN=(-44,8),armF=(62,104),hair=(-6,-4),scarf=(-6,0))
FALL=P_(hh=168,lean=2,head=6,nx=-34,ny=32,nt=-44,fx=30,fy=52,ft=-24,armN=(-64,-36),armF=(78,96),hair=(24,40),scarf=(26,46))
def jump(i): return pic(at([(-1,P_()),(2,HALF),(4,DIP),(5.2,P_(DIP,hh=132,lean=16,hair=(0,0))),(7,UP),(12,P_(UP,armF=(80,136),hair=(-14,-24))),(16,TOP),(18.5,P_(TOP,hair=(6,10),scarf=(6,12))),(22,FALL),(25.5,P_(FALL,hair=(28,48),scarf=(30,54))),(28,P_(DIP,armN=(-40,-10),armF=(30,58),nt=0,hair=(18,30),scarf=(16,28))),(31,P_(HALF,hair=(-6,-10))),(36,P_())],i),i)
def stride(p):
    """Everything she does in the run at moment p (0 to 1)."""
    bob=4.5*math.cos(4*math.pi*(p-.12)); sw=math.cos(TAU*(p-.02)); q=P_(hx=-7,hh=ANK+114-bob,lean=4+1.5*math.cos(4*math.pi*(p-.2)),spine=2,head=-3,twist=-3*sw,hair=(0,-2-bob),scarf=(2,0-bob),armN=(-12-48*sw,88-60*sw),armF=(-12+48*sw,88+60*sw),tab=16)
    for s,o in(('n',0),('f',.5)): u=(p+o)%1; q[s+'x']=float(rig.ax_(u))-7; q[s+'y']=0 if .02<u<.32 else max(0,float(rig.ay_(u))); q[s+'t']=-math.degrees(float(rig.ft(u)))
    return q
def run(i): c=k.canvas(); body(c,stride(i/24),(3.4,4*math.pi*i/24),hands=('fist','fist')); return c
def walk(i,n=24):
    t=i/n; a=TAU*t; q=P_(hx=0,hh=156+2.2*math.cos(2*a-.5),lean=3+.8*math.cos(2*a),head=-2,twist=-2.5*math.cos(a),hair=(-4+2*math.sin(2*a),-8+3*math.sin(2*a-1)),scarf=(-6+3*math.sin(2*a-.5),-12+4*math.sin(2*a-1.4)))
    for s,o in(('n',0),('f',.5)):
        u=(t+o)%1; tilt=float(np.interp(u,[0,.10,.38,.60,.72,.88,1],[14,0,0,-38,-34,4,14])); f=(u-.6)/.4; x=46-98*u/.6 if u<.6 else -3-49*math.cos(math.pi*f); q[s+'x'],q[s+'y'],q[s+'t']=x-2,(0 if u<.6 else 15*math.sin(math.pi*f)**1.4),tilt
    for s,o in(('armN',math.pi),('armF',0)): c=math.cos(a+o); q[s]=(1+22*c,16+30*c+6*math.sin(a+o))
    return pic(q,2*a/.42)
LOW=P_(hx=-16,hh=82,nx=-80,nt=-64,fx=46,lean=30,spine=12,head=-34,armN=(18,58),armF=(28,12),hair=(-4,-10),scarf=(-14,-24),hand=1)
def crouch(i,n=24):
    """On one knee, her near hand resting on the raised one."""
    b=.5-.5*math.cos(TAU*i/n); q=P_(LOW,hh=82-1.6*b,spine=12-2.2*b,head=-34+2*b,armN=(18+1.5*b,58+2*b)); c=k.canvas(); body(c,q,(3,TAU*i/n),hands=('open','open')); return c
def crouch_walk(i,n=20):
    t=i/n; a=TAU*t; q=P_(LOW,hx=-4,hh=106+2*math.cos(2*a-.6),lean=38,spine=12,head=-36,scarf=(-14+3*math.sin(2*a),-20+4*math.sin(2*a-1)),twist=-2*math.cos(a))
    for s,o in(('n',0),('f',.5)): u=(t+o)%1; f=(u-.6)/.4; q[s+'x']=(38-76*u/.6 if u<.6 else -38*math.cos(math.pi*f))+2; q[s+'y']=0 if u<.6 else 13*math.sin(math.pi*f)**1.4; q[s+'t']=float(np.interp(u,[0,.1,.35,.6,.75,.9,1],[6,0,0,-36,-30,0,6]))
    for s,o in(('armN',math.pi),('armF',0)): c=math.cos(a+o); q[s]=(-6+20*c,30+22*c)
    return pic(q,2*a/.42)
def dash(i):
    g=k.GROUND; k.GROUND=g-(8 if i==1 else 0)          # her longer legs would reach under the floor here
    try: return k.dash(i)
    finally: k.GROUND=g
def hit(i):
    BACK=P_(hx=-8,hh=144,nx=-46,fx=22,lean=-13,spine=-8,head=-10,armN=(-30,14),armF=(34,72),hair=(16,26),scarf=(14,24)); return pic(at([(-1,P_()),(1.4,BACK),(4.5,P_(BACK,lean=-10,hair=(6,8))),(10,P_())],i),i)
# ---------- she falls ----------
HANDS=P_(hx=-30,hh=80,nx=-92,nt=-78,fx=-78,ft=-76,lean=62,spine=8,head=-26,armN=(4,8),armF=(14,18),hair=(-20,-46),scarf=(-10,-40),palm=(-8,-18))
FLAT_=P_(hx=-24,hh=34,nx=-146,ny=0,nt=-88,fx=-138,ny_=0,ft=-86,lean=96,spine=14,head=-30,armN=(34,88),armF=(60,88),hair=(-10,-20),scarf=(-4,-14),palm=(0,0)); FLAT_.pop('ny_')
FALLING=[(0,P_()),(3,P_(hx=-8,hh=145,nx=-50,lean=-14,spine=-8,head=-14,armN=(-32,10),armF=(40,74),hair=(18,28),scarf=(14,24))),(8,P_(hx=-14,hh=140,nx=-56,fx=16,lean=-10,spine=-4,head=-8,armN=(-20,14),armF=(30,58),hair=(4,6))),
 (14,P_(hx=-14,hh=112,nx=-52,nt=-26,fx=6,ft=-8,lean=10,spine=12,head=12,armN=(-6,16),armF=(20,46),hair=(14,22),scarf=(14,24))),(20,P_(hx=-20,hh=78,nx=-76,nt=-66,fx=-52,ft=-62,lean=28,spine=16,head=10,armN=(10,34),armF=(30,52),hair=(20,30),scarf=(18,30))),
 (26,P_(HANDS,hair=(6,-6),armN=(8,14),armF=(20,28))),(29,P_(HANDS,hh=77)),(36,P_(HANDS,head=-8,hair=(-26,-56))),(41,P_(HANDS,hx=-30,hh=58,nx=-120,nt=-84,fx=-112,ft=-82,lean=74,spine=6,head=-12,armN=(30,84),armF=(40,88),hair=(-14,-34),palm=(0,0))),(48,P_(FLAT_,hh=38,lean=88,head=-30)),(54,P_(FLAT_,hh=35,head=-22)),(60,FLAT_),(72,FLAT_)]
def hurt(i):
    q=at(FALLING,i); c=k.canvas(); body(c,q,(3*(1-min(1,max(0,(i-50)/20)))**1.3,i*.42),shut=i>38,hands=('palm','palm') if 24<=i<39 else ('open','open')); return c
def impaled(i):
    turn=k.whirl; k.whirl=lambda c,a,to,deg: turn(c,a,[to[0],to[1]+6],deg)          # her middle lies on the spikes, as before
    try: return k.impaled(i)
    finally: k.whirl=turn
def flip(i,side):
    if i<5: return pic(at([(-1,P_()),(2.5,HALF),(4.6,DIP)],i),i)
    if i>22: return pic(P_(FALL,hair=(10,18),scarf=(12,22)),i)
    lag=-1 if side>0 else 1; tuck={**k.TUCK,'hair':(-10,-30) if side>0 else (8,26)}
    push=dict(lean=16,head=-6,legN=(-22,-34,-20),legF=(-8,-24,-12),armN=(70,98),armF=(82,108),hair=(-8,-14)) if side>0 else dict(lean=-20,head=-16,legN=(4,-10,-16),legF=(14,-4,-10),armN=(150,166),armF=(158,170),hair=(-18,-30))
    out=dict(lean=2,legN=(-6,-40,-10),legF=(52,-34,16),armN=(-50,-10),armF=(60,90),hair=(-10,-4) if side>0 else (10,14),scarf=(8,14)); F=[(5,push),(6.5,push),(10,tuck),(16,tuck),(21,out),(23,out)]
    for(f,A),(g,B) in zip(F,F[1:]):
        if i<=g: pose=k.blend(A,B,k.ease((i-f)/(g-f))); break
    pose['wave']=(2.2,i*.6*-lag); c=k.canvas(); a=np.array([k.PX+4.,k.GROUND-96.]); figure(c,a,**pose); curl=pose['legN'][0]/116; mid=a+[4+12*max(curl,0),-20]; deg=side*float(np.interp(i,[5,7,10,16,19,21.5],[4,24,96,268,338,360])); return k.whirl(c,mid,[k.PX+8,k.GROUND-120],deg)
k.HUES=[[(255,176,170),(236,96,122),(196,56,98),(142,32,74),(78,16,46)],[(120,196,240),(38,134,206),(22,96,170),(14,62,122),(10,30,66)],[(255,236,160),(246,190,84),(206,136,46),(140,82,28),(84,44,22)]]
# ---------- the bow ----------
_s=S['bow']; _im=load('bow_t',_s); _h,_w=_im.shape[:2]; _im=cv2.resize(_im,(_w//R,_h//R),interpolation=cv2.INTER_AREA); _a=_im[...,3:]; _im[...,:3]=np.where(_a>1,_im[...,:3]/np.maximum(_a,1)*255,0).clip(0,255); _im[...,3]=(_im[...,3]>120)*255
k.BOWART=rim(_im.astype(np.float32)); b_=lambda x,y: np.array([(x+12)*_s,(y+12)*_s])/Z; k.GRIP=b_(240,622); k.NOCK=(b_(30,60),b_(30,1160))
PH=pt(602-330,363-330,S['pull'])
def pull_arm(c,r,back):
    """Her drawing arm comes whole from the bow picture: it hides behind its own elbow there. back: how far the string is drawn."""
    hand=c_(r['sN'])*Z+complex(24,-11)+complex((1-back)*13,(1-back)*2); cv=layer(); draw(cv,P['pull'],lambda X,Y:(X-PH[0]+hand.real,Y-PH[1]+hand.imag)); lay(c,finish(cv)); return np.array([hand.real+2,hand.imag])/Z
def lower_limb(c,fist,there,i):
    b=k.canvas(); k.draw_bow(b,fist,there,i); b[:int(fist[1]*Z+22)]=0; lay(c,b)
def bow_shot(i,paint,shots=1,front=False):
    """paint(c, arms and lean, **options) draws her with whatever her legs do. Same frames as before: the arrow leaves on 12."""
    e=7+9*shots; there=k.forming(i,e); aim=7<=i<e+3; c=k.canvas(); REACH=dict(armN=(-20,14),armF=(48,70),lean=6,head=-4); RAISE=dict(armN=(-46,20),armF=(94,95),lean=0,head=0); PULLED=dict(armN=(-66,64),armF=(94,95),lean=0,head=0)
    if not aim:
        j=i if i<7 else e+9-i; F=[(-1,dict(armN=(-13,-4),armF=(16,24),lean=0,head=0)),(2.4,REACH),(5,RAISE),(7,PULLED)]
        for(f,A),(g,B) in zip(F,F[1:]):
            if j<=g: u=k.ease(max(0,j-f)/(g-f)); q={n:tuple(np.array(A[n])*(1-u)+np.array(B[n])*u) if isinstance(A[n],tuple) else A[n]*(1-u)+B[n]*u for n in A}; break
        r=paint(None,q,min(1,max(0,j+1)/6)); 
        if there>0: k.draw_bow(c,r['hF'],there,i)
        paint(c,q,min(1,max(0,j+1)/6)); front and there>0 and lower_limb(c,r['hF'],there,i); there>0 and k.star(c,r['hF']+[2,-1],3+18*there*(1-there),i*.4); return c
    n=(i-7)%9 if i<e else 9+i-e; back=k.PULL[n]; q=dict(PULLED,lean=[0,-.6,-1.2,-1.6,-1.6,1.4,.8,.2,0,0,0,0][n]); r=paint(None,q,1); k.draw_bow(c,r['hF'],there,i); paint(c,q,1,near=False); front and lower_limb(c,r['hF'],there,i); hand=pull_arm(c,r,back); return k.loose(c,n,there==1,r['hF'],hand,r['hF']+[70,-10])
AIM=dict(hx=-4,hh=138,nx=-46,fx=36,hair=(-2,-6),scarf=(-6,-10))
def on_feet(i):
    def paint(c,q,t,**o): p=P_(**{n:(tuple(np.array(BASE[n])+(np.array(v)-np.array(BASE[n]))*t) if isinstance(v,tuple) else BASE[n]+(v-BASE[n])*t) for n,v in AIM.items()}); p.update(armN=q['armN'],armF=q['armF'],lean=q['lean'],head=q['head']); return body(c,p,(2.4,i*.35),hands=('fist' if t>.5 else 'open','fist'),**o)
    return paint
def kneeling(i):
    KN=P_(hx=-16,hh=88,nx=-78,nt=-62,fx=44,ft=0,hair=(-2,-8),scarf=(-10,-16))
    def paint(c,q,t,**o): t=k.ease(t); p={n:(tuple(np.array(LOW[n])+(np.array(KN[n])-np.array(LOW[n]))*t) if isinstance(LOW[n],tuple) else LOW[n]+(KN[n]-LOW[n])*t) for n in KN}; m=lambda n:tuple(np.array(LOW[n])*(1-t)+np.array(q[n])*t); p.update(armN=m('armN'),armF=m('armF'),lean=LOW['lean']*(1-t)+q['lean']*t,head=LOW['head']*(1-t)+q['head']*t); return body(c,p,(2.4,i*.35),hands=('fist' if t>.5 else 'open','fist'),**o)
    return paint
def shoot(i,shots=1): return bow_shot(i,on_feet(i),shots)
def crouch_shot(i): return crouch(0) if i in (0,25) else bow_shot(i,kneeling(i),front=True)
def swirled(i,s): return k.swirl(flip(i,s),i,s)
MOVES={'Sprint':(run,24,30,True),'Jump':(jump,36,36,False),'Attack':(shoot,26,30,False),'Dash':(dash,8,30,False),'Hurt':(hurt,73,24,False),'JumpSummersaultForward':(lambda i:swirled(i,1),26,30,False),'JumpSummersaultBackward':(lambda i:swirled(i,-1),26,30,False),'Walk':(walk,24,24,True),'Crouch':(crouch,24,12,True),'CrouchWalk':(crouch_walk,20,18,True),'CrouchAttack':(crouch_shot,26,30,False),'Combo':(lambda i:shoot(i,3),44,30,False),'Hit':(hit,10,24,False),'Impaled':(impaled,26,24,False)}
def job(a): n,i=a; return MOVES[n][0](i).clip(0,255).astype(np.uint8)
