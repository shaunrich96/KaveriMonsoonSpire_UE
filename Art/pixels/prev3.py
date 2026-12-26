import sys; sys.path.insert(0,'/tmp/t')
from build import *
import io,subprocess
G=lambda p,r:(np.asarray(Image.open(io.BytesIO(subprocess.run(['git','-C',A[:-5],'show',f'{r}:Art/{p}.png'],capture_output=True).stdout)).convert('RGBA')),json.loads(subprocess.run(['git','-C',A[:-5],'show',f'{r}:Art/{p}.paper2dsprites'],capture_output=True).stdout)['frames'])
K,Cu='Kaveri/Kaveri_Sheet','Enemies/Cultist_Sheet'; S=[(G(K,r),G(Cu,r),q) for r,q in (('origin/main',.6),('HEAD',1.))]
S.insert(1,((np.asarray(Image.open(A+K+'.png').convert('RGBA')),json.load(open(A+K+'.paper2dsprites'))['frames']),(np.asarray(Image.open(A+Cu+'.png').convert('RGBA')),json.load(open(A+Cu+'.paper2dsprites'))['frames']),1.))
from PIL import ImageFont,ImageDraw
font=ImageFont.truetype('/home/user/KaveriMonsoonSpire_UE/Content/Slate/Fonts/KaveriPixel.ttf',32)
def put(c,src,n,x,y,s):
    im,F=src; r=F[n]['frame']; q=Image.fromarray(im[r['y']:r['y']+r['h'],r['x']:r['x']+r['w']]).resize((round(r['w']*s),round(r['h']*s)),0); c.alpha_composite(q,(int(x-F[n]['pivot']['x']*q.width),int(y-F[n]['pivot']['y']*q.height)))
fr=[]
for t in range(48):
    c=Image.new('RGBA',(1440,1350),(92,74,120,255)); d=ImageDraw.Draw(c)
    for row,(k,cu,q) in enumerate(S):
        y=440+row*450; d.text((24,y-410),('TODAY','NEW SAMPLE','SECOND SAMPLE')[row],font=font,fill=(255,226,124))
        for j,(a,n,f) in enumerate((('Idle',36,18),('Sprint',24,30),('Walk',24,24),('Attack',26,30))): put(c,k,f'Kaveri_{a}_{int(t/12*f)%n if a!="Attack" else min(int((t%24)/12*15),25):02d}',190+j*290,y,q*2)
        put(c,cu,f'Cultist_Idle_{int(t/12*10)%12:02d}',1290,y,q*2)
    fr.append(c.convert('RGB'))
fr[10].save('prev3.png'); p=fr[10].quantize(255); q=[f.quantize(palette=p,dither=0) for f in fr]; q[0].save('/mnt/project-files/bigger-pixels/third-sample-moves.gif',save_all=True,append_images=q[1:],duration=83,loop=0)
