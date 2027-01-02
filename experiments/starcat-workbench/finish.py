from pathlib import Path
import numpy as np,time,subprocess as sp,sys
from PIL import Image
from scipy.ndimage import gaussian_filter
tool=next(Path('.').glob('oidn-*/bin/oidnDenoise'))
Path('clean').mkdir(exist_ok=True)
def shot(i):
    dest=Path('sc-'+i+'.jpg')

    t=time.monotonic()
    img=np.asarray(Image.open('build/'+i+'.png'),dtype='f')[:,:,:3]/255
    h,w,_=img.shape
    with open('build/s.pfm','wb') as f:
        f.write(('PF\n%d %d\n-1.0\n'%(w,h)).encode())
        img[::-1].tofile(f)
    sp.run([str(tool),'-d','cpu','--ldr','build/s.pfm','--srgb','-o','build/d.pfm','--threads','3','--affinity','0','-q','high'],stdout=sp.DEVNULL,check=True)
    with open('build/d.pfm','rb') as f:
        for _ in range(3):f.readline()
        d=np.fromfile(f,dtype='f').reshape(h,w,3)[::-1]
    d=.95*d+.05*img
    Image.fromarray(np.uint8(np.clip(d*255+.5,0,255))).save(dest,quality=96,subsampling=0)
    print(i,round(time.monotonic()-t,2),flush=True)
for i in sys.argv[1:]:shot(i)

