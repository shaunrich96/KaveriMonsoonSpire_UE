from px import *
from scipy.cluster.vq import kmeans2
from skimage.color import rgb2lab
def sheet(p):
    im=np.asarray(Image.open(A+p+'_Sheet.png').convert('RGBA')); return im,json.load(open(A+p+'_Sheet.paper2dsprites'))['frames']
def crop(im,f): f=f['frame']; return im[f['y']:f['y']+f['h'],f['x']:f['x']+f['w']]
def palette(frames,n=18,seed=2):
    """flat tones for one character, chosen from cell averages so that they are the colours one sees from afar"""
    px=[]
    for f in frames:
        m=f[...,3]>127; c=f[...,:3].astype(float); s=ni.uniform_filter(c*m[...,None],(5,5,1))/(ni.uniform_filter(m*1.,5)[...,None]+1e-6); px.append(s[m][::7])
    px=np.concatenate(px); q,d=hsv(px)[1],lum(px)
    # vivid colours count for more: they are the small bright things (eyes, jewels, fire)
    lab=rgb2lab(px/255.); ch=np.hypot(lab[:,1],lab[:,2]); r=np.random.default_rng(seed); i=r.choice(len(px),40000,p=(.3+ch/40)/(.3+ch/40).sum())
    k,_=kmeans2(lab[i]*[1,1.2,1.2],n,minit='++',seed=seed,iter=30); _,l=kmeans2(lab[i]*[1,1.2,1.2],k,minit='matrix',iter=1)
    P=np.array([px[i][l==j].mean(0) for j in range(n) if (l==j).any()]); g=P.mean(-1,keepdims=True); return ((P-g)*1.18+(P-128)*.12+g).clip(8,252),P
def draw(f,pal,S,W,H,ox,oy,line=(44,18,58),cover=.5):
    show_,ref=pal; a=f[...,3]>127; c=f[...,:3].astype(float); m=a*1.
    s=ni.uniform_filter(c*m[...,None],(3,3,1))/(ni.uniform_filter(m,3)[...,None]+1e-6); s=s+.5*(s-ni.gaussian_filter(s,(4,4,0)))
    d=((rgb2lab(s.clip(0,255)/255.)[...,None,:]-rgb2lab(ref/255.))**2).sum(-1); k=d.argmin(-1); hot=np.eye(len(ref))[k]*m[...,None]
    w=cells(hot,1,S,ox,oy,W,H); al=w.sum(-1); L=lum(ref); lab=rgb2lab(ref/255.); ch=np.hypot(lab[:,1],lab[:,2])
    # ink counts for less and bright, vivid things for more; the average decides between close tones
    weight=np.where(L<45,.55,1)*(1+np.clip(ch-35,0,40)/80)*(1+np.clip(L-190,0,60)/120)
    mean=cells(s*m[...,None],3,S,ox,oy,W,H)/(al[...,None]+1e-6); near=((rgb2lab(mean.clip(0,255)/255.)[...,None,:]-rgb2lab(ref/255.))**2).sum(-1)
    score=w*weight+.35*np.exp(-near/220); i=score.argmax(-1); on=al>cover
    for _ in range(2):
        P=np.pad(np.where(on,i,-1),1,constant_values=-1); nb=np.stack([P[:-2,1:-1],P[2:,1:-1],P[1:-1,:-2],P[1:-1,2:]],-1); alone=on&~(nb==i[...,None]).any(-1)&(ch[i]<45)&(L[i]<200)
        for y,x in zip(*np.where(alone)):
            v,n=np.unique(nb[y,x][nb[y,x]>=0],return_counts=True)
            if len(v): t=v[np.argmin(((ref[v]-ref[i[y,x]])**2).sum(-1)-n*400)]; i[y,x]=t
    o=np.zeros((H,W,4)); o[on,:3]=show_[i][on]; o[on,3]=255; z=ni.binary_dilation(on)&~on; o[z]=(*line,255); return o
def character(p,names,n=18,scale=.6):
    im,F=sheet(p); fr=[crop(im,F[k]) for k in names]; pal=palette([crop(im,v) for v in list(F.values())[::6]],n); S=4/scale; out=[]
    for f in fr:
        h,w=f.shape[:2]; out.append(draw(f,pal,S,int(np.ceil(w/S)),int(np.ceil(h/S)),0,0))
    return fr,out
if __name__=='__main__':
    H_,W_=78,75; s=Image.new('RGBA',(W_*4*4,H_*4*2),(120,90,130,255))
    for i,(p,a) in enumerate([('Guard','Attack_07'),('Cultist','Idle_00'),('Imp','Idle_00'),('Naga','Idle_00')]):
        fr,o=character('Enemies/'+p,[p+'_'+a]); q=Image.fromarray(o[0].astype(np.uint8),'RGBA'); s.alpha_composite(q.resize((q.width*4,q.height*4),0),(i*W_*4,H_*4)); f=Image.fromarray(fr[0]); s.alpha_composite(f.resize((q.width*4,q.height*4)),(i*W_*4,0))
    s.save('en.png')
