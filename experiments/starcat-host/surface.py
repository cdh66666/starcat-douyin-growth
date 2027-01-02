"""Render the neural take. Motion comes entirely from LivePortrait's per-frame 3D feature volume and SPADE decoder. The optional detail pass adds subpixel reference texture only."""
import numpy as np,sys,time
from scipy.ndimage import gaussian_filter as blur,map_coordinates,zoom
from PIL import Image
from pathlib import Path
def texture():
    im=Image.open('identity.png').convert('RGB')
    p=(1280-im.width)//2
    square=np.pad(np.array(im)[:1280],((0,0),(p,1280-p-im.width),(0,0)),mode='edge')
    y=np.asarray(Image.fromarray(square).resize((960,960),Image.Resampling.LANCZOS).convert('L'),dtype='f')
    return np.clip(y-blur(y,1.17),-23,23)
grain=texture()
def draw(i,details=True):
    with np.load('takes/%02d.npz'%i) as r:
        feature=r['vol'].astype('f')
        raw=r['rgb']
    pic=Image.fromarray(raw[:,112:400]).resize((540,960),Image.Resampling.LANCZOS)
    rgb=np.asarray(pic,dtype='f')
    if not details:return pic
    Y,X=np.mgrid[-1:1:64j,-1:1:64j].astype('f')
    delta=(feature[:,:,:,:2]-np.stack([X,Y],-1)[None])*480
    disp=delta[3:12].mean(0)
    yr,xr=np.mgrid[0:960,210:750].astype('f')
    loc=np.stack([(yr+.5)/15-.5,(xr+.5)/15-.5])
    v=yr+map_coordinates(disp[:,:,1],loc,order=1,mode='nearest')
    u=xr+map_coordinates(disp[:,:,0],loc,order=1,mode='nearest')
    # Never transfer detail into eyelid, iris or lip surfaces that uncover during motion.
    safe=np.ones_like(yr)
    for x,y,w,h in [(256,202,53,65),(298,556,30,40),(359,432,98,53),(565,395,97,52),(520,597,119,52)]:
        safe*=np.clip((((u-x)/w)**2+((v-y)/h)**2-.8)*1.34,0,1)
    hi=map_coordinates(grain,[v,u],order=1,mode='nearest')
    # Stable microcontrast applied to the model-generated RGB, no synthetic mouth.
    rgb+=.53*(rgb-blur(rgb,(1.22,1.22,0)))
    rgb+=(hi*.51*safe)[:,:,None]
    return Image.fromarray(np.uint8(np.clip(rgb+.5,0,255)))
if __name__=='__main__':
    Path('detail').mkdir(exist_ok=True)
    for i in ([12,16,33,0,25] if 'test' in sys.argv else range(34)):
        f=Path('detail/face%02d.png'%i)
        while not Path('takes/%02d.png'%i).exists():time.sleep(1)
        if not f.exists():draw(i).save(f)

