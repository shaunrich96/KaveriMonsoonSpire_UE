"""Kaveri's weapon moves in the new look: build_weapons.py's own poses and light, on the figure of kfig.py."""
import moves as m
from moves import *
import build_weapons as w
RIM=k.outline; w.widen(); k.FLOORLINE=w.FLOOR; m.FL=w.FLOOR*Z; w.TOOLS=w.art.all_weapons()
_turned=w.art.turned; w.art.turned=lambda *a,**o: RIM(_turned(*a,**o))      # tools get their outline here; she has her own
k.outline=lambda f: f
RUN_HH=ANK+114; RUN_AT=(k.PX-7/Z,w.FLOOR-RUN_HH/Z)
def run_legs(i):
    """The legs of the run itself, her hips moving by the formula the game uses for the rest of her."""
    def f(): c=k.canvas(); q=stride(i/24); q['hh']=RUN_HH+w.rise(i/24)*Z; body(c,q,(3.4,4*math.pi*i/24)); return c
    return w.with_only(True,f)
def running(draw):
    keep=w.body; w.body=lambda c,q,air=0,**o: k.figure(c,at=RUN_AT,**{a:b for a,b in q.items() if a not in('w','size','there')},**o)
    try: return w.with_only(False,draw)
    finally: w.body=keep
def hanging(i,at):
    def paint(c,q,t,**o): return figure(c,at,wave=(2.4,i*.35),legN=(30,-52,-14),legF=(74,-30,18),scarf=(-18,-24),hair=(-8,-14),armN=q['armN'],armF=q['armF'],lean=q['lean'],head=q['head'],hands=('fist' if t>.5 else 'open','fist'),**o)
    return paint
def bow_air(i,hip=104.): return bow_shot(i,hanging(i,RUN_AT if hip==w.HIP else (k.PX+4.,w.FLOOR-hip)))
def vajra(i):
    c=shoot(w.VAJRA[i]); g=w.Glow('Bow'); r=on_feet(w.VAJRA[i])(None,dict(armN=(-66,64),armF=(94,95),lean=-1.6,head=0),1); fist=r['hF']*Z; hand=r['sN']*Z+[26,-11]; tip=fist+np.array([70,-10])*Z; tip=hand+(tip-hand)/np.hypot(*(tip-hand))*78*Z; top,foot=((r['hF']-k.GRIP+n)*Z for n in k.NOCK)
    if 2<=i<8:
        p=(i-1)/6; g.bolt(hand,tip,5+6*p,i,3); g.star(tip,12+20*p,i*.5); g.motes(tip,8,74-46*p,18,3,i*.6)
        for n,a in enumerate((top,foot)): g.bolt(a,fist+(tip-fist)*.6,11,i*2+n,1)
        g.ring(tip,52*(1-((i*.37)%1))+8,4,.5,seed=i)
    if 8<=i<12: t=i-8; g.star(fist+[16+10*t,-10],58-13*t,.2); g.ring(fist+[10,-8],26+22*t,10-2*t,t/4,seed=2); [g.bolt(fist+[10,-8],fist+[60+30*math.cos(a),-8+(60+16*t)*math.sin(a)],9,i*7+n,1) for n,a in enumerate((-1.1,-.4,.5,1.2)) if t<3]
    return lay(c,g.c)
MOVES={n:v for n,v in w.MOVES.items()}
for n,f in(('RunLegs',run_legs),('BowRun',lambda i: running(lambda: bow_air(i,w.HIP))),('LotusRunA',lambda i: running(lambda: w.fling(i))),('LotusRunB',lambda i: running(lambda: w.fling(i,True))),('BowAir',bow_air),('BowHeld',vajra)): MOVES[n]=(f,*w.MOVES[n][1:])
def job(a): n,i=a; return MOVES[n][0](i).clip(0,255).astype(np.uint8)
