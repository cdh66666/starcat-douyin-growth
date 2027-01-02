from pathlib import Path
import numpy as np,os,subprocess as sp
from PIL import Image
Path('build').mkdir(exist_ok=True)
if not Path('build/lut.png').exists():
 sp.run('blender -b --factory-startup --python-exit-code 1 -P ../hex-lock/lut.py'.split(),check=True)
np.asarray(Image.open('build/lut.png').convert('RGB'))[::-1].astype('f').tofile('build/lut.bin')
src=Path(os.environ.get("STAGE","../hex-pocket/stage.cpp")).read_text()
src=src[:src.index('Camera stage(')]+Path(os.environ.get("BASE","../ir-remote/remote.h")).read_text().replace("Camera stage(","Camera ir(")+Path('minute.h').read_text()+'\n'+src[src.index('RTCDevice device;'):]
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

