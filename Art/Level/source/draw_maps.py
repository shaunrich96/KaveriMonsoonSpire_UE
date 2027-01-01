"""Draws the maps of the levels that go in all directions, from the routes in level_routes.py.

python3 draw_maps.py 12        shows the map of level 12 as it is in the game
python3 draw_maps.py 12:7      shows another one, with the 7th group of dice
python3 draw_maps.py --write   writes the maps of all levels into LevelMaps*.cpp. Changes made there by hand are lost

A climb is only drawn where her jumps reach: three blocks up with one, six with two. What the drawing rules can't see
is found by the tests MapsCanBeClimbed, EveryLevelCanBeCrossed and LaterLevelsCanBeCrossed: if one fails, try other dice."""
import random, sys
from pathlib import Path
from level_routes import P, DICE
W,H=20,10
HERE=Path(__file__).resolve().parent
OUT=HERE.parents[2]/'Source/KaveriMonsoonSpire/Level/Private'
def regions():
    out=[]
    for part in (HERE/'level_rooms.txt').read_text().split('\n== ')[1:]:
        head,_,body=part.partition('\n')
        name,title=head.split(' | ')
        out.append((name,title,[r.split('\n') for r in body.strip().split('\n\n')]))
    return out
REG=regions()
class Bad(Exception): pass
class Cell:
    def __init__(s,x,y,c): s.x,s.y,s.c=x,y,c; s.links={}; s.holes={}
    role=property(lambda s:s.c.lower()); indoor=property(lambda s:s.c.isupper()); open=property(lambda s:s.c=='o')
class Level:
    def __init__(s,n,seed):
        s.n=n; s.r=random.Random(n*1000+seed); s.d=(n-1)/49
        s.name,s.title,s.rooms=REG[n-1]
        rows,s.down=P[n]
        cellrows=rows[0::2]; linkrows=rows[1::2]
        s.hgt=len(cellrows); s.wid=max((len(r)+1)//2 for r in cellrows)
        s.cells={}; s.fill={}
        for i,r in enumerate(cellrows):
            y=s.hgt-1-i; r=r.ljust(2*s.wid)
            for x in range(s.wid):
                c=r[2*x]
                if c in '.# w': s.fill[x,y]=c if c in '#w' else '.'
                else: s.cells[x,y]=Cell(x,y,c)
        for i,r in enumerate(cellrows):
            y=s.hgt-1-i; r=r.ljust(2*s.wid)
            for x in range(s.wid-1):
                k=r[2*x+1]
                if k in '-=': s.cells[x,y].links['R']=k; s.cells[x+1,y].links['L']=k
        for i,r in enumerate(linkrows):
            y=s.hgt-2-i; r=r.ljust(2*s.wid)
            for x in range(s.wid):
                if r[2*x]=='|':
                    s.cells[x,y].links['U']='|'; s.cells[x,y+1].links['D']='|'
        # which side of the gate
        st=next(c for c in s.cells.values() if c.role=='s'); s.start=st
        s.near=s.flood(st)
        t=' '.join(''.join(r) for r in s.rooms)
        s.pal={m:t.count(m) for m in 't^fok~ML'}
        s.g={}   # the whole level as one drawing
        s.decide()
        s.alts={}
    def nb(s,c,d): dx,dy={'L':(-1,0),'R':(1,0),'U':(0,1),'D':(0,-1)}[d]; return s.cells.get((c.x+dx,c.y+dy))
    def flood(s,st):
        seen={(st.x,st.y)}; op=[st]
        while op:
            c=op.pop()
            for d,k in c.links.items():
                n=s.nb(c,d)
                if k!='=' and (n.x,n.y) not in seen: seen.add((n.x,n.y)); op.append(n)
        return seen
    def decide(s):
        # holes between storeys, never above one another's climb
        for (x,y),c in sorted(s.cells.items(),key=lambda a:(a[0][0],a[0][1])):
            if 'U' in c.links and not s.nb(c,'U').open:
                opts=[4,8,12]
                h=c.holes.get('D')
                if h is not None: opts=[12] if h==4 else [4] if h==12 else [4,12]
                up=s.nb(c,'U')
                if 'U' in up.links and not s.nb(up,'U').open and h is None: opts=[4,12]
                v=s.r.choice(opts); c.holes['U']=v; s.nb(c,'U').holes['D']=v
    # ---------------------------------------------------------------- shell
    def shell(s,c):
        g={}
        def put(x,z,m): g[x,z]=m
        if not c.open:
            fl='#' if c.y==0 else '='
            for x in range(W): put(x,0,fl)
            if 'D' in c.links:
                lo=s.nb(c,'D')
                if 'D' not in c.holes: c.holes['D']=s.r.choice([4,12])   # above open air
                for x in range(c.holes['D'],c.holes['D']+4): put(x,0,'.')
        left=s.cells.get((c.x-1,c.y)); k=c.links.get('L')
        if left:
            if k=='-':
                if c.indoor or left.indoor:
                    for z in range(5,H): put(0,z,'#')
                    if c.open: put(0,0,'#')
            else:
                for z in range(0 if c.open else 1,H): put(0,z,'G' if k=='=' and z<=4 else '#')
        elif c.x>0 and s.fill[c.x-1,c.y] in '.w' and c.indoor:
            for z in range(1,H): put(0,z,'#')
        right=(c.x+1,c.y)
        if c.x+1<s.wid and s.fill.get(right,'#') in '.w' and c.indoor:
            for z in range(1,H): put(19,z,'#')
        if c.indoor and (c.x,c.y+1) not in s.cells and s.fill.get((c.x,c.y+1),'.') in '.w':
            for x in range(W): put(x,9,'#')
        return g
    # ---------------------------------------------------------------- what is in a floored cell
    def hazards(s): return [m for m in 't^fok' for _ in range(s.pal[m])] or ['t','^']
    def climb(s,c,g):
        r=s.r; h=c.holes['U']; d=c.holes.get('D'); used=set()
        left = h==4 or (h==8 and r.random()<.5)
        f=(lambda x:x) if left else (lambda x:19-x)
        hh=h if left else 16-h       # mirrored hole
        def ledge(a,b,z,m='#'):
            for x in range(a,b+1):
                X=f(x)
                if not 1<=X<=18: raise Bad('ledge')
                g[X,z]=m; used.add(X)
        kinds=['stairs','crumble','lift','swing','swing','blocks'] if d is None else ['two','two','lift','twoc']
        k=r.choice([q for q in kinds if q!='lift' or c.role!='b'])
        k=getattr(s,'force',k)
        if k=='lift':
            X=f(hh-1); X=min(X,f(hh-2)) 
            g[X,1]='L'
            for z in range(2,8): g[X,z]='|'
            used.update((X,X+1,X-1,X+2))
            return used,k
        ledge(hh-3,hh,7)
        if c.role=='b': g[f(hh-2),9]='B'
        if k=='stairs': ledge(hh+3,hh+5,5); ledge(hh+7,hh+9,3)
        if k=='crumble': ledge(hh+3,hh+5,5,'~'); ledge(hh+7,hh+9,3)
        if k=='two': ledge(hh+3,hh+5,4)
        if k=='twoc': ledge(hh+3,hh+6,4,'~')
        if k=='swing':
            X=f(hh+7); g[X,9]='S'
            for z in range(4,9): g[X,z]='!'
            used.update(range(X-4,X+5))
            if r.random()<.5+s.d/2 and s.pal['^']+s.pal['t']>=0:
                for x in range(hh+5,hh+10): g[f(x),1]='^'
        if k=='blocks':
            for x in range(hh+3,hh+6):
                for z in range(1,5): g[f(x),z]='#'
            for x in range(hh+6,hh+8):
                for z in range(1,3): g[f(x),z]='#'
            used.update(f(x) for x in range(hh+4,hh+11))
        return used,k
    def free(s,g,a,b,lo=1,hi=6): return all((x,z) not in g for x in range(a,b+1) for z in range(lo,hi+1))
    def module(s,g,a,b,c):
        "something in an empty stretch of floor, columns a to b"
        r=s.r; n=b-a+1
        if n<5: return
        k=r.random()
        if n>=7 and k<.22:      # a chest or drops on a ledge
            x=r.randint(a+1,b-4)
            w=r.choice((3,4))
            for i in range(w): g[x+i,3]='~' if s.pal['~'] and r.random()<.3 else '#'
            if any(g[x+i,3]=='~' for i in range(w)):
                for i in range(w): g[x+i,3]='~'
                g[x+1,4]='r'; g[x+2,4]='r'
            else: g[x+1,4]=r.choice('ccrp')
            if r.random()<.4+s.d/2: g[x+1,1]=r.choice('t^t')
            return
        if k<.22+.45+.25*s.d:
            m=r.choice(s.hazards()); mid=(a+b)//2
            if m=='^':
                x=r.randint(a+1,b-3); w=r.choice((2,2,3)) 
                for i in range(w): g[x+i,1]='^'
                g[x+w//2,4]='r'
            elif m=='t':
                x=r.randint(a+1,b-1); g[x,1]='t'
                if n>=7 and r.random()<.3+s.d: g[x+3 if x+3<=b else x-3,1]='t'
            elif m=='f':
                x=r.randint(a+1,b-1); g[x,1]='f'
                if n>=9 and r.random()<s.d: g[x+4 if x+4<=b else x-4,1]='f'
            elif m=='o': g[mid,6]='o'
            elif m=='k':
                g[mid-1,6]='k'
                if n>=7 and r.random()<.3+s.d: g[mid+2,6]='k'
            if n>=8 and m in 'tf' and r.random()<.5: s.stand(g,a,b,'e')
            return
        s.stand(g,a,b,r.choice('pep'))
        if r.random()<.5: s.stand(g,a,b,'p')
    def lamps(s,c,g):
        if not c.indoor or s.r.random()>.75: return
        for x in s.r.sample(range(3,17),14):
            if all((x+i,z) not in g for i in (-1,0,1) for z in range(4,10)):
                g[x,s.r.choice((6,7))]='l'
                if s.r.random()<.6: return
    def stand(s,g,a,b,m):
        xs=[x for x in range(a,b+1) if all((x+i,z) not in g for i in (-1,0,1) for z in (1,2)) and all(g.get((x+i,0)) in '#=' for i in (-1,0,1) if 0<=x+i<W)]
        if xs: g[s.r.choice(xs),1]=m
    def room(s,c,g,rooms):
        "one of the region's own stretches as a hall"
        rows=s.r.choice(rooms); hh=len(rows)
        if s.r.random()<.5 and not any(m in ''.join(rows) for m in 'ML'): rows=[q[::-1] for q in rows]
        low=''.join(rows[-1])
        below=s.nb(c,'D') or s.cells.get((c.x,c.y-1))
        need=[]
        for z in range(hh):
            for x,m in enumerate(rows[hh-1-z]):
                if z==0:
                    if m=='#': continue
                    if c.y==0: g[x,0]=m
                    elif '~' in low or 'M' in low or 'L' in low: need.append('fall'); g[x,0]=m
                    else: g[x,0]='x'; need.append('trough')
                elif m!='.': 
                    if (x,z) in g: raise Bad('room in wall')
                    g[x,z]=m
        if 'fall' in need:
            b=s.cells.get((c.x,c.y-1))
            if not b or b.open or ((b.x,b.y) in s.near)!=((c.x,c.y) in s.near): raise Bad('fall')
            if 'U' in b.links or b.role in 'xes': raise Bad('fall')
            b.sky=True
        if 'trough' in need:
            b=s.cells.get((c.x,c.y-1))
            f=s.fill.get((c.x,c.y-1))
            if b:
                if b.open or 'U' in b.links: raise Bad('trough')
                b.trough=getattr(b,'trough',set())|{x for x in range(W) if g.get((x,0))=='x'}
            elif f!='#': raise Bad('trough')
            else: s.rockpits=getattr(s,'rockpits',{}); s.rockpits.setdefault((c.x,c.y-1),set()).update(x for x in range(W) if g.get((x,0))=='x')
    def hall(s,c,g):
        r=s.r; d='D' in c.links
        k=r.random()
        tries=getattr(c,'pick',None)
        if not d and k<.62:
            keep=dict(g)
            for _ in range(6):
                try: s.room(c,g,s.rooms); return 'room'
                except Bad: g.clear(); g.update(keep)
        if not d and k<.74 and not getattr(c,'trough',None):
            lo=r.randint(5,7); hi=19-lo
            for x in range(lo,hi+1): g[x,1]='^'
            z=8; g[10,z]='S'
            for i in range(3,8): g[10,i]='!'
            return 'swing'
        if not d and k<.84:
            lo=5
            for x in range(lo,15): g[x,1]='^' if r.random()<.5+s.d or x in(7,8,9,10,11) else '.'
            for x in range(lo,15):
                if g[x,1]=='.': g[x,1]='^'
            g[lo,3]='M'
            for x in range(lo+1,15): g[x,3]='>'
            return 'raft'
        if not d and k<.93 and not getattr(c,'trough',None):   # two storeys in one hall
            a=r.randint(3,5); m='~' if r.random()<.4 and not c.indoor is None else '#'
            for x in range(a,a+4): g[x,3]='#'
            for x in range(a+6,a+12): g[x,5]=m
            if m=='#': g[a+8,6]=r.choice('cec'); g[a+10,6]=r.choice('t.r')
            else: g[a+8,6]='r'; g[a+10,6]='r'
            s.module(g,a+5,17,c)
            return 'gallery'
        s.spare(c,g); return 'modules'
    def spare(s,c,g,used=()):
        busy={x for (x,z) in g if 1<=z<=8}|set(used)
        h=c.holes.get('D')
        if h is not None: busy|=set(range(h-2,h+6))
        busy|={0,1,18,19}
        x=0
        while x<W:
            if x in busy: x+=1; continue
            e=x
            while e+1<W and e+1 not in busy and e-x<10: e+=1
            s.module(g,x,e,c); x=e+1
    def bell(s,c,g):
        r=s.r; h=c.holes.get('D')
        if h==4 or (h is None and r.random()<.5): a=11
        else: a=3
        if h==8: a=13
        w=5
        for x in range(a,a+w): g[x,5]='#'
        g[a+2,7]='B'
        lo=a-5 if a>9 else a+w+2
        if h is None or not (set(range(lo,lo+3))&set(range(h-1,h+5))):
            m='~' if r.random()<s.d*.6 else '#'
            for x in range(lo,lo+3): g[x,3]=m
        used=set(range(min(a,lo),max(a+w,lo+3)+1))
        if r.random()<.35+.6*s.d:
            g[a+r.choice((1,3)),1]=r.choice([m for m in s.hazards() if m in 't^f'] or ['t'])
        if r.random()<.4+.5*s.d: s.stand(g,a,a+w-1,'e')
        s.spare(c,g,used)
    def spring(s,c,g):
        h=c.holes.get('D'); used=set()
        if 'U' in c.holes: used,_=s.climb(c,g)
        if h is not None: used|=set(range(h-2,h+6))
        m=s.r.random()<.5
        ok=[a for a in range(3,13) if not used&set(range(a-2,a+7))]
        if not ok: raise Bad('spring')
        a=s.r.choice(ok)
        for x in range(a,a+5): g[x,3]='#'
        b,w=(a,a+4) if m else (a+4,a)
        for z in (1,2): g[b,z]='b'; g[w,z]='#'
        g[a+2,1]='s'
        s.spare(c,g,set(range(a-2,a+7))|used)
    def content(s,c,springy=False):
        for _ in range(60):
            g=s.shell(c)
            try:
                if springy: s.spring(c,g) 
                elif c.role=='s':
                    X=2 if 'L' not in c.links else 17 if 'R' not in c.links else 10
                    if c.holes.get('D') is not None and abs(c.holes['D']+1.5-X)<4: X=10
                    if 'U' in c.holes: s.climb(c,g)
                    if (X,1) in g: raise Bad('start')
                    g[X,1]='@'
                    for z in range(2,5):
                        if (X,z) in g: raise Bad('start')
                    a,b=(7,17) if X<9 else (2,12) if X>11 else (14,17)
                    if 'U' not in c.holes and 'D' not in c.holes: s.module(g,a,b,c)
                    s.stand(g,min(X+2,16),17,'p')
                elif c.role=='x':
                    X=17 if 'L' in c.links else 2
                    if 'L' not in c.links and 'R' not in c.links: X=4 if c.holes.get('D')==12 else 15
                    if 'U' in c.holes: raise Exception('exit with climb')
                    g[X,1]='X'
                    a,b=(4,12) if X>9 else (7,16)
                    if 'D' not in c.holes: s.stand(g,a,b,'p'); s.r.random()<s.d and s.stand(g,a,b,'e')
                    if c.indoor: g[a+3,6]='l'
                elif c.role=='e': s.module(g,4,12,c)
                elif c.role=='b' and 'U' not in c.holes: s.bell(c,g)
                elif 'U' in c.holes:
                    used,k=s.climb(c,g); s.spare(c,g,used)
                    if c.role=='b': pass
                else: s.hall(c,g)
                if not getattr(c,'trough',None): s.lamps(c,g)
                else:
                    t=c.trough
                    for x in t:
                        if g.get((x,7)) or g.get((x,6)) or (g.get((x,5)) and g[x,5] not in 'l'): raise Bad('under trough')
                    for x in range(min(t)-1,max(t)+2):
                        g[x,8]='='; 
                        if x not in t: g[x,9]='='
                return g
            except Bad as e: last=e
        raise Bad('cell %s %s'%(c.c,last))
    # ---------------------------------------------------------------- open air
    def headroom(s,p,q):
        "whether she can take off from the lower of two platforms without hitting her head"
        A=s.air; lo,hi=(p,q) if p[2]<=q[2] else (q,p)
        dr=1 if hi[0]>lo[0] else -1
        for x in range(lo[0],lo[1]+1):
            way=range(x,hi[0] if dr>0 else hi[1],dr)
            if all(A.get((a,z),'r') in 'rpcet' for a in list(way)[:3]+[x] for z in range(lo[2]+1,lo[2]+(8 if hi[2]-lo[2]>1 else 5))): return True
        return False
    def canopy(s):
        "platforms one after the other through the cells without a floor"
        r=s.r; A=s.air={}   # blocks in the air, level coordinates
        opens=[c for c in s.cells.values() if c.open]
        if not opens: return
        def inside(x,z):
            c=s.cells.get((x//W,z//H)); return c is not None and (c.open or ('U' in c.links and s.nb(c,'U').open and z%H<9))
        def clear(x0,x1,z,skip=()):
            for x in range(x0-1,x1+2):
                for y in range(z-5,z+6):
                    if (x,y) in A and (x,y) not in skip: return False
            return all(inside(x,z) and inside(x,z+2 if inside(x,z+2) else z) for x in range(x0,x1+1))
        def lay(x0,x1,z,m): 
            for x in range(x0,x1+1): A[x,z]=m
        laid=[]; edges=[]
        def walk(p,goal,stop):
            near=sorted((q for q in laid if abs((q[0]+q[1])/2-goal[0])<25 and abs(q[2]-goal[1])<9),key=lambda q:abs((q[0]+q[1])/2-goal[0])+2*abs(q[2]-goal[1]))[:6]
            for q in near:
                if stop(q): return [q]
            for t in range(40):
                keep=dict(A)
                try: out=walk1(p if t<15 or not near else near[t%len(near)],goal,stop); laid.extend(out[1:]); edges.extend(zip(out,out[1:])); return out
                except Bad as e: A.clear(); A.update(keep); last=e
            raise last
        def walk1(p,goal,stop):
            "from platform p towards goal until stop(p)"
            dirn=r.choice((-1,1)); out=[p]
            for step in range(40):
                x0,x1,z=p
                if stop(p): return out
                gx,gz=goal; cx=(x0+x1)/2
                need=gz-z; away=gx-cx
                for t in range(60):
                    if abs(away)>7: dr=1 if away>0 else -1
                    else: dr=dirn if t<30 else -dirn
                    w=r.choice((3,3,4,5))
                    if need>1: dz=min(need,r.choice((2,3,3,4)+((4,5) if s.d>.25 and r.random()<.35 else ())))
                    elif need<-1: dz=-r.choice((2,3,3,4))
                    else: dz=r.choice((-1,0,1,2)) if abs(away)>7 else need
                    gap=r.choice((1,2)) if abs(dz)>=3 else r.choice((2,3,4)) if dz<2 else r.choice((1,2,3,4))
                    special=r.random()
                    if dz in(-1,0,1) and abs(away)>14 and special<.45:
                        # a swing or a raft on the way
                        if special<.25:
                            c0=(x1 if dr>0 else x0)+dr*6; n0=c0+dr*5; a0,b0=(n0,n0+w-1) if dr>0 else (n0-w+1,n0)
                            if clear(a0,b0,z,()) and clear(min(c0,c0)-4,c0+4,z+1,set((x,z) for x in range(x0,x1+1))) and inside(c0,z+5):
                                A[c0,z+5]='S'
                                for y in range(z,z+5): A[c0,y]='!'
                                lay(a0,b0,z,'#'); p=(a0,b0,z); out.append(p); break
                            continue
                        n=r.randint(6,9); a=(x1+1 if dr>0 else x0-n); e=a+n-1; a0,b0=(e+1,e+w) if dr>0 else (a-w,a-1)
                        if clear(min(a,a0),max(e,b0),z,set((x,z) for x in range(x0,x1+1))):
                            A[a,z]='M'
                            for x in range(a+1,e+1): A[x,z]='>'
                            lay(a0,b0,z,'#'); p=(a0,b0,z); out.append(p); break
                        continue
                    if dz>=4: gap=r.choice((1,2))
                    a0=x1+1+gap if dr>0 else x0-gap-w; b0=a0+w-1
                    if z+dz<1: continue
                    if not clear(a0,b0,z+dz,set((x,z) for x in range(x0,x1+1))): continue
                    if not s.headroom((x0,x1,z),(a0,b0,z+dz)): continue
                    m='~' if r.random()<.1+.15*s.d+(.15 if s.pal['~'] else 0) and len(out)>1 else '#'
                    keep=dict(A); lay(a0,b0,z+dz,m); q=(a0,b0,z+dz)
                    if not all(s.headroom(*e) for e in edges+list(zip(out,out[1:]))): A.clear(); A.update(keep); continue
                    p=q; out.append(p); dirn=-dr if abs(away)<=7 else dirn; break
                else: raise Bad('canopy stuck')
            raise Bad('canopy long')
        # breadth first from the floors, along the links
        seen=set(); todo=[]
        for c in sorted(s.cells.values(),key=lambda c:(c.y,c.x)):
            if c.open: continue
            if 'U' in c.links and s.nb(c,'U').open:
                x=c.x*W+r.choice((6,9,12)); todo.append((c,(x-1,x+1,c.y*H),'U'))
            for d in 'LR':
                if d in c.links and s.nb(c,d).open:
                    x=c.x*W+(18 if d=='R' else 1); todo.append((c,(x-1,x+1,c.y*H),d))
        todo.sort(key=lambda t:(t[0] is not s.start, (t[0].x,t[0].y) not in s.near))
        queue=[]; pend=[]
        while queue or todo:
            c,p,d=queue.pop(0) if queue else todo.pop(0); n=s.nb(c,d); key=(n.x,n.y)
            if not n.open: continue
            if key in seen: continue
            seen.add(key)
            goal=(n.x*W+r.randint(7,12),n.y*H+r.randint(3,6))
            stop=lambda q,n=n,goal=goal:(abs((q[0]+q[1])/2-goal[0])<6 and abs(q[2]-goal[1])<=2)
            out=walk(p,goal,stop); q=out[-1]; n.plats=out[1:]
            if 'D' in n.links and not s.nb(n,'D').open and d!='U': pass
            for d2 in 'LRUD':
                if d2 in n.links:
                    m=s.nb(n,d2)
                    if m.open: queue.append((n,q,d2))
                    elif m is not c: pend.append((n,q,d2,m))
        for n,q,d,m in pend:
            if d=='D':
                walk(q,(n.x*W+10,m.y*H+3),lambda p:p[2]<=m.y*H+3); continue
            if d in 'LR':
                edge=n.x*W+(17 if d=='R' else 2); z=n.y*H
                walk(q,(edge,z),lambda p:(1<=n.x*W+20-p[1]<=4 if d=='R' else 0<=p[0]-n.x*W<=3) and -2<=p[2]-z<=2)
            if d=='U':
                hx=m.holes['D']; left=r.random()<.5 if 4<=hx<=12 else hx<8
                X=n.x*W+hx; z=n.y*H+7
                t=(X-3,X,z) if left else (X+3,X+6,z)
                if not clear(*t): raise Bad('canopy top')
                lay(t[0],t[1],t[2],'#')
                top=t
                out=walk(q,((t[0]+t[1])/2+(8 if left else -8),z-2),lambda p:abs((p[0]+p[1])/2-(t[0]+t[1])/2)<=8 and 2<=z-p[2]<=3 and (2<=p[0]-t[1]<=3 or 2<=t[0]-p[1]<=3))
        if not all(s.headroom(p,q) for p,q in edges): raise Bad('headroom')
        # branches aside, with something to find
        for c in opens:
            for p in r.sample(getattr(c,'plats',[]),min(2,len(getattr(c,'plats',[])))):
                x0,x1,z=p
                for t in range(12):
                    dr=r.choice((-1,1)); gap=r.choice((1,2)); w=r.choice((3,3,4)); dz=r.choice((1,2,3))
                    a0=x1+1+gap if dr>0 else x0-gap-w; b0=a0+w-1
                    if clear(a0,b0,z+dz,set((x,z) for x in range(x0,x1+1))) and (a0//W,(z+dz)//H)==(b0//W,(z+dz)//H)==(c.x,c.y):
                        keep=dict(A); lay(a0,b0,z+dz,'#')
                        if not (s.headroom(p,(a0,b0,z+dz)) and all(s.headroom(p,q) for p,q in edges)): A.clear(); A.update(keep); continue
                        A[a0+1,z+dz+1]=r.choice('ccrrp')
                        if A[a0+1,z+dz+1]=='r': A[a0+2,z+dz+1]='r'
                        break
        # decoration
        for c in opens:
            for p in getattr(c,'plats',[]):
                x0,x1,z=p
                if A.get((x0,z))=='#' and x1-x0>=3 and r.random()<.5:
                    A[x0+1+r.randint(0,1),z+1]=r.choice('ppr'+('e' if x1-x0>=4 else 'p')+('c' if r.random()<.3 else 'r'))
                elif A.get((x0,z))=='~': A[x0+1,z+1]='r'
    # ----------------------------------------------------------------
    def make(s,variants=2):
        # lower cells last, since what is above decides their ceilings
        s.air={}
        for c in s.cells.values():
            if 'D' in c.links and 'D' not in c.holes and not c.open: c.holes['D']=s.r.choice([4,12]) if c.role!='b' else 12
        s.canopy()
        boxes={}
        for c in sorted(s.cells.values(),key=lambda c:-c.y):
            if c.open: g=s.shell(c); boxes[c.x,c.y]=[g]
            else:
                one=s.content(c); boxes[c.x,c.y]=[one]
                alt=c.role in 'hp' and variants>1
                t=getattr(c,'trough',None)
                if alt:
                    # its ceiling is fixed by now; its own floor must not ask more of the cell under it
                    under=s.cells.get((c.x,c.y-1)); had=(getattr(under,'trough',None),) if under else None
                    for _ in range(12):
                        rp=dict(getattr(s,'rockpits',{}))
                        try: two=s.content(c)
                        except Bad: break
                        if any(two.get((x,0))=='x' for x in range(W)) or any(one.get((x,0))=='x' for x in range(W)):
                            if c.y and under is None: s.rockpits=rp
                            continue
                        if two!=one: boxes[c.x,c.y].append(two); break
                if c.role=='p': boxes[c.x,c.y].append(s.content(c,True))
        for (x,y),t in getattr(s,'rockpits',{}).items():
            g={(a,b):'#' for a in range(W) for b in range(H)}
            for a in t: g[a,9]='.'
            boxes[x,y]=[g]
        for (x,y),f in s.fill.items():
            if f=='w':
                # a buttress, steep on her side
                cols=[10,10,10,10,8,8,6,4,4,2] if s.fill.get((x,y+1))!='w' else [10]*10
                boxes[x,y]=[{(a,z):'#' for a,t in enumerate(cols) for z in range(t)}]
            if f=='.' and y==0: boxes[x,y]=[{(a,0):'#' for a in range(W)}]
        # nothing in the air may squeeze what is on the floor under it
        for (X,Z),m in s.air.items():
            if m in '#~':
                for g in boxes.get((X//W,Z//H),[]):
                    if any(g.get((X%W,Z%H+i),'.') in 'M>S!L|#~^o' for i in range(-3,4) if Z%H+i>=1): raise Bad('squeezed')
        # open air over everything
        for (X,Z),m in s.air.items():
            k=(X//W,Z//H)
            if k not in boxes: raise Bad('air outside')
            for g in boxes[k]:
                x,z=X%W,Z%H
                if g.get((x,z),'.') not in '.': 
                    if m in '!|' : raise Bad('air in wall')
                    if g[x,z] in '#=' and m=='#': continue
                    raise Bad('air in something')
                g[x,z]=m
            s.cells.get(k)
        if not any('S' in gs[0].values() for gs in boxes.values()): raise Bad('no swing')
        s.boxes=boxes
        s.treasure()
        return s
    def treasure(s):
        "a chest at the end of every side path, and one in every level"
        r=random.Random(s.n); some=False
        def give(c):
            for g in s.boxes[c.x,c.y]:
                if 'c' in g.values(): continue
                spots=[k for k,m in g.items() if m=='p'] or [k for k,m in g.items() if m=='r' and g.get((k[0],k[1]-1),'.') in '#='] 
                if not spots: spots=[(x,1) for x in range(2,18) if all((x+i,z) not in g for i in (-1,0,1) for z in (1,2)) and g.get((x,0),'.') in '#=']
                if spots: g[r.choice(spots)]='c'
        ends=[c for c in s.cells.values() if c.role in 'hp' and len(c.links)==1 and not c.open]
        for c in ends: give(c)
        if not any('c' in gs[0].values() for gs in s.boxes.values()):
            give(r.choice([c for c in s.cells.values() if c.role in 'hpb' and not c.open]))
    def emit(s):
        up=iter('ABCDEFGHIJKLMNOPQRSTUVWXYZ'); lo=iter('abcdefghijklmnopqrstuvwxyz')
        plan=[]; ch=[]
        for v in s.boxes.values(): # an enemy can be two blocks tall
            for g in v:
                for (a,z),m in list(g.items()):
                    if m=='e' and g.get((a,z+1),'.') in '#=~': g[a,z]='.'
        for y in range(s.hgt-1,-1,-1):
            row=''
            for x in range(s.wid):
                if (x,y) not in s.boxes:
                    row+=s.fill[x,y]; continue
                c=s.cells.get((x,y)); ind=c.indoor if c else s.fill[x,y]=='#'
                rows=[[''.join(g.get((a,z),'.') for a in range(W)) for z in range(H-1,-1,-1)] for g in s.boxes[x,y]]
                l=next(up if ind else lo); row+=l; ch.append((l,rows))
            plan.append(row)
        s.plan=plan; s.ch=ch
        return plan,ch
def level(n,seed):
    "the seed-th drawing that the rules allow"
    k=seed*200; why={}
    while k<seed*200+1500:
        try: l=Level(n,k); l.make(); l.emit(); l.seed=k; return l
        except Bad as e: why[str(e)]=why.get(str(e),0)+1; k+=1
    raise Exception('level %d: %s'%(n,why))
def show(l,pick=0):
    out=[]
    d=dict(l.ch)
    for i,row in enumerate(l.plan):
        for z in range(H):
            out.append('%2d '%((l.hgt-i)*H-1-z)+''.join('#'*W if c=='#' else '.'*W if c=='.' else d[c][min(pick,len(d[c])-1)][z] for c in row))
    return '\n'.join(out)
def cpp(l,say):
    o='\n\t// %d. %s\n\t{\n\t\tFLevelMap& Map = Regions[%d].Map;\n\t\tMap.Plan = { %s };\n'%(l.n,say,l.n-1,', '.join('TEXT("%s")'%p for p in l.plan))
    if l.down: o+='\t\tMap.RowsBelow = %d;\n'%l.down
    for c,vs in l.ch:
        for v in vs: o+="\t\tMap.Chambers.FindOrAdd(TEXT('%s')).Add({{\n"%c+',\n'.join('\t\t\tTEXT("%s")'%q for q in v)+'}});\n'
    return o+'\t}\n'
def given(n):
    "the map that is in the game"
    l=Level(n,DICE[n]); l.make(); l.emit(); l.seed=DICE[n]; return l
def write():
    for g,a in (('Dry',0),('Water',10),('Hill',20),('Festival',30),('Eclipse',40)):
        o='#include "LevelRegionGroups.h"\n\n// Maps of levels %d to %d, drawn by Art/Level/source/draw_maps.py from the routes in level_routes.py\nvoid Add%sMaps(TArray<FLevelRegion>& Regions)\n{'%(a+1,a+10,g)
        for n in range(a+1,a+11):
            if n in DICE: l=given(n); o+=cpp(l,l.title)
        (OUT/('LevelMaps%s.cpp'%g)).write_text(o.replace('{\n\n\t//','{\n\t//')+'}\n')
if __name__=='__main__':
    if sys.argv[1:]==['--write']: write()
    elif not sys.argv[1:]: print(__doc__)
    else:
        for a in sys.argv[1:]:
            n,c,sd=a.partition(':'); l=level(int(n),int(sd)) if c else given(int(n)); print(l.n,l.name,l.seed,l.plan); print(show(l))
