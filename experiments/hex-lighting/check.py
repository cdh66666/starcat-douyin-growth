from pathlib import Path
import json, hashlib
import numpy as np
from PIL import Image
p=json.loads(Path('preset.json').read_text())
times=json.loads(Path('build/times.json').read_text())
data={}
w=p['width']
def report(path,size):
    image=Image.open(path)
    assert image.size==size
    a=np.asarray(image.convert('RGB'))
    assert np.std(a)>20
    clipped=round(float((a.min(axis=2)>=253).mean()*100),4)
    assert clipped<3
    return dict(bytes=path.stat().st_size,white_pct=clipped,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
for frame in p['frames']:
    t=times[str(frame)]
    left,top,side=p['crops'][str(frame)]
    assert 0<=left<=w-side and 0<=top<=w*16//9-side
    for k in 'abc':
        file=Path('build/%s%d.png'%(k,frame))
        rec=data[file.name]=report(file,(w,w*16//9))
        if k!='c': assert rec['bytes']==t['embree_bytes' if k=='a' else 'cycles_bytes']
    assert data['a%d.png'%frame]['sha256']!=data['b%d.png'%frame]['sha256']
data['compare.jpg']=report(Path('compare.jpg'),(1376,1732))
Path('measurements.json').write_text(json.dumps(dict(times=times,files=data),indent=2)+'\n')
print({k:(v['bytes'],v['white_pct']) for k,v in data.items()})

