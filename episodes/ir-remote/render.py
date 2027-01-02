import time,sys,os,subprocess as sp
from pathlib import Path
preview='preview' in sys.argv
w,s,step=(360,1,4) if preview else (720,2,1)
name='preview' if preview else 'remote'
start=time.perf_counter()
with open('build/'+name+'.rgb','wb') as f:
 sp.run(['build/shot',str(w),str(s),'0','432',str(step)],env=dict(os.environ,OMP_NUM_THREADS='8'),stdout=f,check=True)
Path('build/'+name+'.time').write_text(str(round(time.perf_counter()-start,2)))
if preview:
 sp.run('ffmpeg -loglevel error -y -f rawvideo -s 360x640 -pix_fmt rgb24 -r 24 -i build/preview.rgb -an -c:v libx264 -pix_fmt yuv420p build/preview.mp4'.split(),check=True)
 sp.run('ffmpeg -loglevel error -y -i build/preview.mp4 -vf select=not(mod(n\\,7)),scale=144:256,tile=4x4 -frames:v 1 build/preview.jpg'.split(),check=True)
