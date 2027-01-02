from pathlib import Path
import numpy as np,time,subprocess as sp,sys
from PIL import Image
from scipy.ndimage import gaussian_filter
tool=next(Path('.').glob('oidn-*/bin/oidnDenoise'))
Path('clean').mkdir(exist_ok=True)
def shot(i):
    dest=Path('clean/%02d.png'%i)
    if dest.exists():return
    t=time.monotonic()
    img=np.asarray(Image.open('buttons/key%02d.png'%i),dtype='f')[:,:,:3]/255
    h,w,_=img.shape
    with open('build/s.pfm','wb') as f:
        f.write(('PF\n%d %d\n-1.0\n'%(w,h)).encode())
        img[::-1].tofile(f)
    sp.run([str(tool),'-d','cpu','--ldr','build/s.pfm','--srgb','-o','build/d.pfm','--threads','3','--affinity','0','-q','balanced'],stdout=sp.DEVNULL,check=True)
    with open('build/d.pfm','rb') as f:
        for _ in range(3):f.readline()
        d=np.fromfile(f,dtype='f').reshape(h,w,3)[::-1]
    if 27<=i<=47:
        mask=np.maximum(d[:,:,0]-.70,0)*np.maximum(.45-d[:,:,2],0)
        d+=gaussian_filter(mask,12)[:,:,None]*np.array([1.8,.65,.07])
    Image.fromarray(np.uint8(np.clip(d*255+.5,0,255))).save(dest)
    print(i,round(time.monotonic()-t,2),flush=True)
for i in dict.fromkeys([0,35,26,71,*range(72)]):
    while not Path('keytime.txt').exists() or i not in [int(q.split()[0]) for q in Path('keytime.txt').read_text().splitlines() if q.strip()]:
        time.sleep(2)
    shot(i)
