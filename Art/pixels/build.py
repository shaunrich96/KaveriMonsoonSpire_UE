import os; os.environ['OMP_NUM_THREADS']='1'
import sys,json,math,numpy as np; sys.path.insert(0,'/tmp/t')
from concurrent.futures import ProcessPoolExecutor
import px2,head,cu2,en
from px import *
S=4/.6; Z=4
def place(w,h,pv):  # cells and offset so that the pivot falls between two cells
    PX,PY=math.ceil(pv[0]/S)+2,math.ceil(pv[1]/S)+2; return PX,PY,PX+math.ceil((w-pv[0])/S)+2,PY+math.ceil((h-pv[1])/S)+2,pv[0]-PX*S,pv[1]-PY*S
def faces(f):   # head finder on a frame that is not a file
    im=Image.fromarray(f); w,h=im.size; t=np.asarray(Image.fromarray(head.flat(im).astype(np.uint8)).resize((w//2,h//2),Image.BOX)).astype(np.float32); t=np.pad(t,14,constant_values=120); b=(-1,)
    for d in range(-36,37,12):
        r=head.match_template(t,head.T[d]); i=np.unravel_index(r.argmax(),r.shape)
        if r[i]>b[0]: b=(float(r[i]),d,int(i[1]-3)*2,int(i[0]-1)*2)
    return b
def job(a):
    kind,f,pv,extra=a; PX,PY,W,H,ox,oy=place(f.shape[1],f.shape[0],pv)
    if kind=='her': hd=extra if isinstance(extra,list) else faces(f); o=px2.kaveri(f,hd,glow=px2.WL.get(extra) if isinstance(extra,str) else None,W=W,H=H,ox=ox,oy=oy)
    elif kind=='dash': o=px2.kaveri(f,extra,echo=True,W=W,H=H,ox=ox,oy=oy)
    else: o=en.draw(f,extra,S,W,H,ox,oy,cover=.34); m=np.all(o[...,:3]==(44,18,58),-1); o[m]=0
    return o,PX,PY
def trim(r):
    o,PX,PY=r; ys,xs=np.where(o[...,3]>0)
    if not len(ys): return o[:2,:2],PX,PY
    a,b,c,d=max(ys.min()-1,0),ys.max()+2,max(xs.min()-1,0),xs.max()+2; return o[a:b,c:d],PX-c,PY-a
def sheet(res,names,path,image,down=1,icons={}):
    """Frames without their empty edges, tallest first in rows; a drawing that is held for several frames is there once. Every pixel becomes Z x Z"""
    res=[trim(r) for r in res]; key=[(r[0].astype(np.uint8).tobytes(),r[0].shape) for r in res]; first={}
    for i,k in enumerate(key): first.setdefault(k,i)
    x=y=rh=0; W=2000; at={}
    for k,i in sorted(first.items(),key=lambda q:-q[1] if 0 else -res[q[1]][0].shape[0]):
        h,w=res[i][0].shape[0]*Z,res[i][0].shape[1]*Z
        if x+w>W: x=0; y+=rh+4; rh=0
        at[k]=(x,y,w,h); x+=w+4; rh=max(rh,h)
    y+=rh+4; big=np.zeros((y+(max(i.shape[0] for i in icons.values()) if icons else 0),W,4),np.uint8); fr={}; x=0
    for n,i in icons.items():
        h,w=i.shape[:2]; big[y:y+h,x:x+w]=i; fr[n]=dict(frame=dict(x=x,y=y,w=w,h=h),rotated=False,trimmed=False,spriteSourceSize=dict(x=0,y=0,w=w,h=h),sourceSize=dict(w=w,h=h),pivot=dict(x=.5,y=.5)); x+=w+4
    for k,i in first.items(): x,y,w,h=at[k]; big[y:y+h,x:x+w]=np.repeat(np.repeat(res[i][0].astype(np.uint8),Z,0),Z,1)
    for n,k,(o,PX,PY) in zip(names,key,res):
        x,y,w,h=at[k]; fr[n]=dict(frame=dict(x=x,y=y,w=w,h=h),rotated=False,trimmed=False,spriteSourceSize=dict(x=0,y=0,w=w,h=h),sourceSize=dict(w=w,h=h),pivot=dict(x=PX*Z/w,y=(PY+down)*Z/h))
    Image.fromarray(big).save(path+'.png'); json.dump({'frames':fr,'meta':{'app':'match_pixels.py','image':image+'.png','format':'RGBA8888','scale':'1','size':{'w':W,'h':big.shape[0]},'pixels_per_unit':.6}},open(path+'.paper2dsprites','w'),indent=1); print(path,big.shape,len(first),'drawings')
HOLD={'Idle':4,'Sprint':2,'Walk':2,'Crouch':4,'CrouchWalk':2}
def source(p): # the fine drawings, from git, whatever is in the working tree
    import subprocess,io; g=lambda e:subprocess.run(['git','-C',A[:-5],'show','origin/main:Art/'+p+e],capture_output=True,check=True).stdout
    Image.MAX_IMAGE_PIXELS=None; return np.asarray(Image.open(io.BytesIO(g('.png'))).convert('RGBA')),json.loads(g('.paper2dsprites'))['frames']
def cut(im,f): r=f['frame']; return im[r['y']:r['y']+r['h'],r['x']:r['x']+r['w']],(f['pivot']['x']*f['sourceSize']['w'],f['pivot']['y']*f['sourceSize']['h'])
FX=('Arrow','Vajra','Hit','Charge','Summon','Wave','Drop','Splash','Toll','Quake','Petal')
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:
        for what in sys.argv[1:]:
            if what=='Kaveri':
                im,F=source('Kaveri/Kaveri_Sheet'); J=[]
                for n in F:
                    a,i=n[7:].rsplit('_',1); i=int(i); i-=i%HOLD.get(a,1); k=f'Kaveri_{a}_{i:02d}'; f,pv=cut(im,F[k]); J.append(('dash' if a=='Dash' else 'her',f,pv,px2.HEAD[k[7:]]))
                sheet(list(e.map(job,J,chunksize=8)),list(F),A+'Kaveri/Kaveri_Sheet','Kaveri_Sheet')
            elif what=='Cultist':
                o=cu2.make(); sheet([(o[n],30.375,58.05) for n in o],list(o),A+'Enemies/Cultist_Sheet','Cultist_Sheet')
            else:
                im,F=source(f'Weapons/{what}_Sheet'); fx=[n for n in F if any(t in n for t in FX)]; pal=en.palette([cut(im,F[n])[0] for n in fx][::2],14); J=[]
                ic={n:cut(im,F[n])[0] for n in F if 'Icon' in n}; F={n:v for n,v in F.items() if n not in ic}
                for n in F: f,pv=cut(im,F[n]); J.append(('fx',f,pv,pal) if n in fx else ('her',f,pv,what))
                sheet(list(e.map(job,J,chunksize=4)),list(F),A+f'Weapons/{what}_Sheet',f'{what}_Sheet',icons=ic)
