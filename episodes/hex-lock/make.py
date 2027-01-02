from pathlib import Path
from PIL import Image
import subprocess as sp,os,time
import numpy as np
sp.run('blender -b --factory-startup --python-exit-code 1 -P lut.py'.split(),check=True)
np.asarray(Image.open('build/lut.png').convert('RGB'))[::-1].astype('f').tofile('build/lut.bin')
src=Path(os.environ.get('STAGE','../hex-pocket/stage.cpp')).read_text()
src=src.replace('auto cam = stage(t);','''float clock=t<2.25?2.24+t*.875:t<4? .13+(t-2.25):t<9?4.25+(t-4):t<11.5?9.25+(t-9)*.796: t<15?11.24+(t-11.5)*.988:14.698+(t-15)*.28;
 auto cam=stage(clock);
 if(t<2.25||(t>=9&&t<11.5))cam={{0,0,-2.04f},-.05f,-1.29f,2.07f,3};
 else if(t>=4&&t<9)cam={{0,0,-2.35f},-.15f,-.76f,3.15f-.24f*ease(t,6.65,8.8),3};
 else cam={{0,0,-1.05f},0,-.033f,2.68f,3};''')
src=src.replace('11.24+(t-11.5)*.988','11.251+(t-11.5)*.985')
src=src.replace('  V color = M.c * dif','''  // Broad underside bounce and matte paint, uniform across all shots.
  if(M.metal<.2f && M.c.y>.10f && M.c.z>.12f && !M.emit) {
    spec=spec*.33f;
    dif=dif+V{.06,.135,.13}*sat(-N.z);
  }
  if(M.metal>.6f && M.c.x>.9f && M.c.z<.13f) {
    float card=pw(sat(-.88f*ref.z+.42f*ref.y-.17f*ref.x),4);
    spec=spec+V{1,.92,.81}*(.20f+.76f*card);
  }
  V color = M.c * dif''')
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
sp.run('g++ -O3 -fopenmp -march=native -ffast-math -I../build/include build/shot.cpp -l:libembree4.so.4 -o build/shot'.split(),check=True)
start=time.perf_counter()
with open('build/raw.rgb','wb') as f:
 sp.run('build/shot 720 2 0 384'.split(),stdout=f,env=dict(os.environ,OMP_NUM_THREADS='8'),check=True)
Path('build/time').write_text(str(round(time.perf_counter()-start,2)))
