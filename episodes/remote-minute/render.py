import subprocess as sp,os,time,sys
from pathlib import Path
pre='test' in sys.argv
w,step,name=(270,4,'test') if pre else (540,1,'full')
start=time.perf_counter()
with open('build/'+name+'.rgb','wb') as f:
 sp.run(['build/shot',str(w),'2','0','1632',str(step)],env=dict(os.environ,OMP_NUM_THREADS='8'),stdout=f,check=True)
Path('build/'+name+'.time').write_text(str(round(time.perf_counter()-start,2)))

