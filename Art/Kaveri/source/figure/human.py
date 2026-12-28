"""Recorded human movement on Kaveri's skeleton."""
import json, os
from kfig import *
DATA=json.load(open(os.path.join(HERE,'motion.json')))
STANDS=12.      # degrees the recorded knee is bent when somebody stands straight
def knee(b):
    """The recorded bend of a knee as she bends it: straight when a person would call the leg straight."""
    b=b-STANDS; return 5*math.log1p(math.exp(b/5)) if b<60 else b
def sample(m,p):
    d=DATA[m]; o={}
    for n,v in d.items():
        if isinstance(v,list): x=p%1*len(v); i=int(x); o[n]=v[i]*(1-x+i)+v[(i+1)%len(v)]*(x-i)
    return o
def legs(o,flat,foot=1.):
    q={}
    for s,n in(('n','legN'),('f','legF')):
        th,b=o[s+'th'],o[s+'th']-o[s+'sh']; k=knee(b); t=th-(b-k)*.35; q[n]=(t,t-k,(o[s+'ft']-flat)*foot+FLAT[n])
    return q
import kfig
def spun(c,q,deg,to,**o):
    """Draws her turned by deg around her centre of mass, which lies at to (pixels of the frame); None leaves it where it is when she stands on the floor."""
    r=figure(None,**q,**o); w=lambda *n: sum(r[a] for a in n)/len(n)*Z
    m=c_(.52*w('P','n')+.08*(w('n')+[4,-28])+.10*w('P','legNk')+.10*w('P','legFk')+.065*w('legNk','legNa')+.065*w('legFk','legFa')+.035*w('hN')+.035*w('hF'))
    kfig.SPIN=(m,m if to is None else to(m),deg); g=k.FLOORLINE; k.FLOORLINE=g if abs(deg)<8 else 9999
    try: return figure(c,**q,**o)
    finally: kfig.SPIN=None; k.FLOORLINE=g
def path(keys,t):
    from scipy.interpolate import PchipInterpolator as I
    f=[a for a,_ in keys]; t=min(max(t,f[0]),f[-1]); full=[{**AIR,**p} for _,p in keys]; o={}
    for n,b in AIR.items(): v=I(f,np.array([np.atleast_1d(p[n]) for p in full],float))(t); o[n]=tuple(v) if isinstance(b,tuple) else float(v[0])
    return o
AIR=dict(turn=0.,lean=-6.,spine=0.,head=6.,legN=(-3.,-6.,0.),legF=(6.,2.,0.),armN=(-13.,-4.),armF=(16.,24.),hair=(-4.,-8.),scarf=(-4.,-8.),tab=0.,twist=0.)
SQUAT=dict(lean=34,spine=8,head=-26,legN=(50,-38,25),legF=(58,-32,45),armN=(-62,-50),armF=(-40,-26),hair=(4,8),scarf=(2,6))
REACH=dict(lean=-2,spine=-6,head=-6,legN=(-14,-20,-35),legF=(-3,-10,-15),armN=(126,160),armF=(140,168),hair=(-26,-44),scarf=(-24,-40))
BALL=dict(lean=12,spine=26,head=16,legN=(118,-14,-22),legF=(112,-20,-2),armN=(14,60),armF=(22,64),tab=20)
DOWN=dict(lean=-7,spine=0,head=9,legN=(-10,-34,-25),legF=(24,-6,10),armN=(-40,-14),armF=(32,60),hair=(22,38),scarf=(24,44))
BACK=[(-1,{}),(1.2,SQUAT),(2.2,{**SQUAT,'armN':(-10,0),'armF':(12,24)}),(4,{**REACH,'turn':-8}),(6.6,dict(turn=-58,lean=-10,spine=-22,head=-14,legN=(-4,-44,-30),legF=(10,-34,-10),armN=(98,130),armF=(80,114),hair=(24,40),scarf=(10,20))),
 (9.4,{**BALL,'turn':-128,'legN':(104,-10,-10),'legF':(98,-16,10),'armN':(66,96),'armF':(72,98),'spine':12,'head':6,'hair':(34,62),'scarf':(24,40)}),(11.5,{**BALL,'turn':-190,'hair':(34,60),'scarf':(18,30)}),(15,{**BALL,'turn':-286,'hair':(30,52),'scarf':(16,26)}),
 (18,dict(turn=-336,lean=14,spine=10,head=-4,legN=(58,-22,-20),legF=(72,0,5),armN=(4,44),armF=(38,72),hair=(22,38),scarf=(20,34))),(21,{**DOWN,'turn':-358,'legN':(8,-34,-25),'legF':(40,-4,10),'armN':(-34,-6)}),(25,{**DOWN,'turn':-360})]
FRONT=[(-1,{}),(1.2,SQUAT),(2.2,{**SQUAT,'armN':(-10,0),'armF':(12,24)}),(4,{**REACH,'lean':6,'turn':6}),(6.6,dict(turn=52,lean=20,spine=26,head=12,legN=(20,-34,-30),legF=(32,-26,-10),armN=(84,118),armF=(76,110),hair=(-6,-10),scarf=(-8,-14))),
 (9.2,{**BALL,'turn':122,'legN':(112,-22,-10),'legF':(106,-28,10),'armN':(58,88),'armF':(64,92),'hair':(4,14),'scarf':(0,8)}),(11.5,{**BALL,'turn':192,'hair':(6,18),'scarf':(4,14)}),(15,{**BALL,'turn':286,'hair':(6,18),'scarf':(4,14)}),
 (18,dict(turn=334,lean=10,spine=8,head=-2,legN=(56,-20,-20),legF=(70,2,5),armN=(4,44),armF=(38,72),hair=(10,24),scarf=(10,24))),(21,{**DOWN,'turn':357,'legN':(8,-34,-25),'legF':(40,-4,10),'armN':(-34,-6)}),(25,{**DOWN,'turn':360})]
def hold(q,side,t):
    """In the tuck her hands take hold of her shins, however the legs lie."""
    if t<=0: return
    r=figure(None,**q); 
    for arm_,leg_,sh in(('armN','legN','sN'),('armF','legF','sF')):
        knee_,ank=c_(r[leg_+'k'])*Z,c_(r[leg_+'a'])*Z; d=ank-knee_; to=knee_+d*.42+d/abs(d)*-1j*9; v=to-c_(r[sh])*Z; a,e,h_=ARM['armB']; U,W=abs(e-a),abs(h_-e); L=min(max(abs(v),abs(U-W)+4),(U+W)*.995)
        w=math.atan2(v.real,v.imag); up=math.degrees(w-math.acos((U*U+L*L-W*W)/(2*U*L))); fo=math.degrees(w+math.acos((W*W+L*L-U*U)/(2*W*L))); q[arm_]=tuple(np.array(q[arm_])*(1-t)+np.array((up,fo))*t)
@tall
def somersault(i,side):
    q=path(FRONT if side>0 else BACK,i); deg=q.pop('turn'); t=k.ease(min(1,max(0,(i-2.2)/2.4))); c=k.canvas()
    kind=('fist','fist') if i<19 else ('open','open'); hold(q,side,float(np.interp(i,[8.4,10.4,15.4,17.2],[0,1,1,0]))); spun(c,q,deg,lambda m:m*(1-t)+complex(212,float(np.interp(i,[5,7,11,14,17,22],[149,151,158,164,173,172])))*t,wave=(2.6,i*.7),hands=kind); return c
LEG=TH+SH; MX=(k.PX-1)*Z
def gait(m,n,flat,lean,knuckles,longer=1.,foot=1.,swing=1.):
    """All frames of a walk or run: her hips rise and fall as recorded, but no foot goes through the floor."""
    F=[]
    for i in range(n):
        o=sample(m,i/n)
        for s in 'nf': more=(longer-1)*(o[s+'th']-np.mean(DATA[m][s+'th'])); o[s+'th']+=more; o[s+'sh']+=more; o[s+'ft']+=more*.5       # a longer stride with the same knee
        q=legs(o,flat,foot); q['lean']=lean+o['trunk']-np.mean(DATA[m]['trunk']); q['head']=-q['lean']*(.6 if q['lean']>0 else 1); q['twist']=(o['nsx']-o['fsx'])*85
        q['armN'],q['armF']=((o[s+'up']*swing,o[s+'up']*swing+(o[s+'fo']-o[s+'up'])*(.55+.45*swing)) for s in 'nf'); F.append((q,o['hipy']*LEG))
    stand=[figure(None,None,**q)['P'][1]*Z for q,_ in F]; over=[y+h for (_,h),y in zip(F,stand)]; low=min(over); smooth=np.fft.rfft([y-(v-low) for y,v in zip(stand,over)]); smooth[5:]=0; hip=np.fft.irfft(smooth,n)
    hip=np.minimum(hip,stand); v=np.gradient(np.r_[hip[-2:],hip,hip[:2]])[2:-2]; mid=hip.mean()
    for i,(q,_) in enumerate(F):
        q['at']=(MX/Z,hip[i]/Z); late=v[(i-2)%n]; q['hair']=(-2-1.6*late,-4-3.4*late); q['scarf']=(-1-1.6*late,-6-3.4*late); q['wave']=((2.6 if m=='walk' else 3.4),4*math.pi*i/n); q['hands']=(knuckles,)*2; q['tab']=3 if m=='walk' else 14
    return F
GAITS=dict(run=(24,-19,7,'fist',1.22),walk=(24,-18,-9,'open',.95,.72,.85)); _drawn={}
def frames(m):
    if m not in _drawn: _drawn[m]=[q for q,_ in gait(m,*GAITS[m])]
    return _drawn[m]
def step(m,i): c=k.canvas(); figure(c,**frames(m)[i]); return c
def run(i): return step('run',i)
def walk(i): return step('walk',i)
DEEP=dict(lean=30,spine=8,head=-22,legN=(52,-36,25),legF=(60,-30,45),armN=(-58,-44),armF=(-34,-20),hair=(8,14),scarf=(8,14))
OFF=dict(lean=4,spine=-4,head=-6,legN=(-12,-16,-38),legF=(4,-6,-22),armN=(114,152),armF=(140,168),hair=(-24,-40),scarf=(-26,-42))
SOAR=dict(lean=-3,spine=-2,head=3,legN=(-20,-38,-40),legF=(38,-6,-15),armN=(114,150),armF=(136,164),hair=(-12,-20),scarf=(-14,-22))
HANG=dict(lean=-4,spine=0,head=6,legN=(-14,-34,-30),legF=(34,2,5),armN=(100,136),armF=(118,148),hair=(4,8),scarf=(4,8))
LAND=dict(lean=-7,spine=0,head=12,legN=(-4,-14,5),legF=(16,4,30),armN=(16,48),armF=(38,66),hair=(26,46),scarf=(28,50))
LEAP=[(-1,{}),(3.2,DEEP),(4.4,{**DEEP,'armN':(4,24),'armF':(24,48)}),(6.6,OFF),(11,{**OFF,'legN':(-16,-30,-45),'legF':(22,-4,-20),'armN':(118,154),'armF':(146,172)}),(15.5,SOAR),(19,HANG),(24,LAND),(26,LAND),(28.6,{**DEEP,'armN':(-20,8),'armF':(22,48),'hair':(16,28),'scarf':(14,26)}),(31.5,dict(lean=12,spine=4,head=-8,legN=(18,-20,25),legF=(26,-10,45),armN=(-22,-2),armF=(16,34),hair=(-6,-10),scarf=(-6,-10))),(36,{})]
@tall
def jump(i):
    q=path(LEAP,i); q.pop('turn'); hip=figure(None,None,**q)['P']; air=1-min(1,max(0,(i-26)/1.5)) if i>20 else k.ease(min(1,max(0,(i-5)/3))); y=hip[1]*(1-air)+(k.GROUND-168/Z-3)*air; c=k.canvas()
    figure(c,(hip[0],min(hip[1],y) if not 6<i<26.1 else y),wave=(2.6,i*.5),hands=('fist','fist'),**q); return c
