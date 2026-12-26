import numpy as np,json,os,glob
from PIL import Image
from skimage.feature import match_template
from concurrent.futures import ProcessPoolExecutor
A='/home/user/KaveriMonsoonSpire_UE/Art/Kaveri/Frames/'
ref=Image.open(A+'Idle/Kaveri_Idle_00.png').convert('RGBA'); BOX=(196,60,250,124)   # face
C=((BOX[0]+BOX[2])/2,(BOX[1]+BOX[3])/2)
def flat(im): b=Image.new('RGBA',im.size,(120,120,120,255)); b.alpha_composite(im); return np.asarray(b.convert('RGB')).astype(np.float32)[...,1]
T={}
for d in range(-180,180,12):
    r=ref.rotate(-d,Image.BICUBIC,center=C); T[d]=np.asarray(Image.fromarray(flat(r).astype(np.uint8)).crop((int(C[0]-22),int(C[1]-26),int(C[0]+22),int(C[1]+26))).resize((22,26),Image.BOX)).astype(np.float32)
def find(p):
    im=Image.open(p).convert('RGBA'); s=np.asarray(Image.fromarray(flat(im).astype(np.uint8)).resize((200,180),Image.BOX)).astype(np.float32); s=np.pad(s,((14,14),(14,14)),constant_values=120); best=(-1,)
    for d,t in T.items():
        r=match_template(s,t); i=np.unravel_index(r.argmax(),r.shape); 
        if r[i]>best[0]: best=(float(r[i]),d,int(i[1]+11-14)*2,int(i[0]+13-14)*2)
    return os.path.basename(p)[7:-4],best
if __name__=='__main__':
    P=sorted(glob.glob(A+'*/*.png'))
    with ProcessPoolExecutor(4) as e: r=dict(e.map(find,P,chunksize=8))
    json.dump(r,open('/tmp/t/head.json','w'))
    import collections; g=collections.defaultdict(list)
    for k,v in r.items(): g[k.rsplit('_',1)[0]].append(v)
    for k,v in g.items(): print(k,' '.join('%d:%.2f'%(x[1],x[0]) for x in v[::3]))
    s=Image.new('RGBA',(1200,420),(120,90,130,255)); 
    for i,(a,n) in enumerate([('Idle',0),('Sprint',6),('Attack',12),('Walk',5)]):
        s.paste(Image.open(A+f'{a}/Kaveri_{a}_{n:02d}.png').crop((r[f'{a}_{n:02d}'][2]-30,r[f'{a}_{n:02d}'][3]-42,r[f'{a}_{n:02d}'][2]+30,r[f'{a}_{n:02d}'][3]+42)).resize((300,420),0),(i*300,0))
    s.save('/tmp/t/faces.png')
