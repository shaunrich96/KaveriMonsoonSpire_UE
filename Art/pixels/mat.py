from en import *
def cells2(x,S,W,H): return cells(x*1.,1,S,0,0,W,H)
def paint(f,mats,S,W,H,cover=.5,line=(44,18,58),ink=.33):
    """mats: list of (mask function(h,s,v), ramp, tone limits, weight). The first one that claims a pixel has it."""
    a=f[...,3]>127; c=f[...,:3].astype(float); h,s,v=hsv(c); L=lum(c); dark=v<ink; left=a.copy(); ms=[]
    for fn,*_ in mats: m=left&fn(h,s,v); ms.append(m); left&=~m
    m=np.stack(ms,-1); lit=m&~dark[...,None]; w=cells2(lit,S,W,H); w0=cells2(m,S,W,H); l=cells2(m*L[...,None],S,W,H)/(w0+1e-6); al=cells2(a,S,W,H)[...,0]; dk=cells2(a&dark,S,W,H)[...,0]
    on=al>cover; k=((w+.35*(w0-w))*np.array([x[3] for x in mats])).argmax(-1); tone=np.take_along_axis(l,k[...,None],-1)[...,0]; o=np.zeros((H,W,4)); q=np.zeros((H,W),int)
    for j,x in enumerate(mats): z=k==j; q[z]=np.digitize(tone[z],x[2])
    for _ in range(2):       # flat areas: a tone alone among its own material joins its neighbours
        P=np.pad(np.where(on,k*10+q,-1),1,constant_values=-1); nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]],-1); me=P[1:-1,1:-1]; same=(nb//10==k[...,None])&(nb>=0); alone=on&~(nb==me[...,None]).any(-1)&(same.sum(-1)>=2)
        for y,x in zip(*np.where(alone)): t=nb[y,x][same[y,x]]%10; q[y,x]=int(np.median(t))
    for j,x in enumerate(mats): z=on&(k==j); o[z,:3]=x[1][q[z].clip(0,len(x[1])-1)]
    o[on&(dk>.66),:3]=line; o[on,3]=255; return o
def edge(o,line=(44,18,58)): q=o[...,3]>0; z=ni.binary_dilation(q)&~q; o[z]=(*line,255); return o
