"""Kaveri standing: the whole picture stand.png, softly warped so that she breathes and her hair and scarf wave."""
from rig import *
from scipy import ndimage as N
a=np.asarray(Image.open(f'{HERE}/stand.png').convert('RGB')).astype(int); bg=np.median(a[:20].reshape(-1,3),0)
m=np.abs(a-bg).max(-1)<34; m=N.binary_opening(m); l,k=N.label(m); sz=N.sum(m,l,range(1,k+1)); m=~N.binary_dilation(np.isin(l,np.where(sz>150)[0]+1),iterations=2)
l,k=N.label(m); m=l==np.argmax(N.sum(m,l,range(1,k+1)))+1
near=(np.abs(a-bg).max(-1)<52)&m; y_,x_=np.where(m); Y_=(np.arange(m.shape[0])-y_.min())*295/(y_.max()+1-y_.min()); X_=(np.arange(m.shape[1])-x_.min())*295/(y_.max()+1-y_.min()); z=np.zeros_like(m); z[np.ix_((Y_>76)&(Y_<112),(X_>30)&(X_<85))]=1; z[np.ix_((Y_>132)&(Y_<158),(X_>93)&(X_<106))]=1; near&=z; m&=~N.binary_dilation(near,iterations=1)
ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; sc=295/(y1-y0)
im=np.dstack([a*m[...,None],m*255])[y0:y1,x0:x1].astype(np.float32); im=cv2.copyMakeBorder(im,30,30,30,30,cv2.BORDER_CONSTANT)
im=cv2.resize(im,None,fx=sc*K,fy=sc*K,interpolation=cv2.INTER_AREA); PAD=30*sc
OX=210-128; OY=345-295
def longer(x,y):
    """Her arms and fists are as large as in her other moves. x, y: units of the picture, 295 high."""
    dx=dy=0
    for side,top,end,more,edge,(wx,wy) in((-1,54,162,12,(120,102),(91,150)),(1,92,160,9,(163,172),(181,150))):
        on=ss(((x-np.interp(y,(top,end),edge))*side+5)/8)*(1-ss(((x-np.interp(y,(top,end),edge))*side-34)/40)); fade=1-ss((y-end-2)/62)
        dy=dy+more*np.clip((y-top)/(end-top),0,1)*on*fade
        r=1-ss((np.hypot((x-wx)*1.2,y-wy)-13)/22); dx=dx+(x-wx)*.16*r*on; dy=dy+(y-wy)*.13*r*on
    return dx,dy
def idle(p):
    w=2*np.pi; b=.5-.5*np.cos(w*p); sway=np.sin(w*p)
    def f(X,Y):
        x,y=X-PAD,Y-PAD
        up=ss((128-y)/62); arms=np.maximum(ss((104-x)/8),ss((x-160)/8))*ss((190-y)/50); wt=np.maximum(up,arms*.85)
        lx,ly=longer(x,y); dy=ly-2.2*b*wt; dx=lx+1.3*b*ss(1-abs(y-82)/34)*(x-135)/30*ss(1-abs(x-135)/70)
        dx=dx+sway*(2.6*np.exp(-((y-150)/62)**2)-.9*ss((90-y)/70))          # her weight goes from one leg to the other
        rh=np.clip((106-x)/80,0,1)*ss((104-y)/8); rs=np.clip((82-x)/82,0,1)*(1-ss((104-y)/8))
        e=rh**1.5; dy=dy+e*(5.5*np.sin(w*p-rh*3.6-y*.03)+1.6*np.sin(2*w*p-rh*6)); dx=dx+e*2.2*np.cos(w*p-rh*3)
        e=rs**1.3; dy=dy+e*(6*np.sin(w*p-rs*3.8-1)+1.3*np.sin(2*w*p-rs*6)); dx=dx+e*2*np.cos(w*p-rs*3-1)
        k=ss((y-140)/85)*ss((x-118)/8)*ss((168-x)/8)*ss((262-y)/20); dx=dx+k*2.2*np.sin(w*p-.9-(y-140)*.012)
        return x+OX+dx,y+OY+dy
    cv=np.zeros((H*K,W*K,4),np.float32); draw(cv,im,f,step=9); return finish(cv)
