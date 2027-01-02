from pathlib import Path
import json,time
from PIL import Image
import numpy as np,subprocess as sp,os
b=Path('build')
b.mkdir(exist_ok=True)
root=Path(os.getenv('SRC','../../episodes'))
if not (b/'lut.png').exists():
 sp.run(['blender','-b','--factory-startup','--python-exit-code','1','-P',str(root/'hex-lock/lut.py')],check=True)
np.asarray(Image.open('build/lut.png').convert('RGB'))[::-1].astype('f').tofile('build/lut.bin')
src=(root/'hex-pocket/stage.cpp').read_text()
body=(root/'ir-remote/remote.h').read_text().replace('Camera stage(','Camera ir(')+(root/'remote-minute/minute.h').read_text().split('Camera stage(')[0]+"""
Camera stage(float t){
 p.clear();n.clear();m.clear();faces.clear();
 floorSet();
 if(t<.5){car(0,0,0,0,0,0,0,false);return {{0,0,.59},2.38,.51,4.6,0};}
 car(0,.46,0,0,0,0,0,false);
 return {{0,0,.49},.20,1.31,3.91,0};
}
"""
src=src[:src.index("Camera stage(")]+body+src[src.index("RTCDevice device;"):]
src=src.replace('int h = w * 16 / 9;', 'int h = w;')
src=src[:src.index('V tone(')]+"""
V lut[65*65*65];
V tone(V a,float){
 int ix=0; V f;
 for(int k=0,r=1;k<3;k++,r*=65){
  float u=clamp((log2f(max(.00024414f,a[k]))+12)*4,0.f,63.999f);
  ix+=int(u)*r;f[k]=u-int(u);
 }
 V c;
 for(int i=0;i<8;i++){
  int offset=(i&1)+((i>>1)&1)*65+(i>>2)*4225;
  c=c+lut[ix+offset]*((i&1?f.x:1-f.x)*(i&2?f.y:1-f.y)*(i&4?f.z:1-f.z));
 }
 float gray=c.dot({.23,.68,.09});
 return c*1.16f-W*(.16f*gray);
}
"""+src[src.index('#ifdef SHORT_STAGE',src.index('V tone(')):]
src=src.replace('device = rtcNewDevice','FILE* l=fopen("build/lut.bin","rb");if(!l||fread(lut,1,sizeof lut,l)!=sizeof lut)return 4;fclose(l);device = rtcNewDevice')
Path('build/shot.cpp').write_text(src)
sp.run('g++ -O3 -fopenmp -march=native -ffast-math -Ibuild/dev/usr/include build/shot.cpp -l:libembree4.so.4 -o build/shot'.split(),check=True)

times=[]
for i in range(2):
 t=time.perf_counter()
 raw=sp.check_output(['build/shot','720','4',str(i*24),str(i*24+1)],env=dict(os.environ,OMP_NUM_THREADS='8'))
 Image.frombytes('RGB',(720,720),raw).save(b/('a%d.png'%i))
 times.append(round(time.perf_counter()-t,3))
(b/'A.json').write_text(json.dumps(times))

