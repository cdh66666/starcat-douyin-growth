from pathlib import Path
import json,subprocess as sp,time,os,sys
from PIL import Image
params=json.loads(Path("preset.json").read_text())
W=params['width'];H=W*16//9
assert W%9==0 and len(params["frames"])<=2
src=Path(os.environ.get('STAGE','../../episodes/hex-pocket/stage.cpp')).resolve()
Path('build').mkdir(exist_ok=True)
flags=['g++','-O3','-march=native','-ffast-math','-fopenmp','-Ibuild/include','-I'+str(src.parent)]
for name,unit in [('baseline',str(src)),('bridge','bridge.cpp')]:
    sp.run(flags+[unit,'-l:libembree4.so.4','-o','build/'+name],check=True)
meta={}
for f in params["frames"]:
    start=time.perf_counter()
    raw=sp.check_output(['build/baseline',str(W),str(params['baseline_samples']),str(f),str(f+1)],env=dict(os.environ,OMP_NUM_THREADS=str(params['threads'])))
    elapsed=time.perf_counter()-start
    path=Path('build/a%d.png'%f)
    Image.frombytes("RGB",(W,H),raw).save(path)
    sp.run(['build/bridge',str(f),'build/%d.bin'%f],check=True)
    meta[f]={'embree_seconds':round(elapsed,3),'embree_bytes':path.stat().st_size}
Path('build/base.json').write_text(json.dumps(meta,indent=2))
print(meta)

