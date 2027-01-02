import bpy as B,math,time
from pathlib import Path
from mathutils import Vector as V,Matrix
from math import sin,cos
s=B.context.scene
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
for ob in s.objects:
 if ob.type=='CURVE' and ob.name in ('Flyaways','Side part | locks'):
  for curve in ob.data.splines:
   if curve.points[-1].co.z< -3.6 and curve.points[-1].co.y<0:
    for p in curve.points:p.co.y-=.442*smooth((-p.co.z-1.26)/1.44)
def camera(n,center,az,el,width,stop):
 o=B.data.objects.new(n,B.data.cameras.new(n));s.collection.objects.link(o)
 o.data.sensor_fit='HORIZONTAL';o.data.lens=36*2.68
 d=V((-sin(az)*cos(el),cos(az)*cos(el),-sin(el)));rt=V((cos(az),sin(az),0))
 o.matrix_world=Matrix((rt,rt.cross(d),-d)).transposed().to_4x4()
 o.matrix_world.translation=V(center)-d*width*2.68
 o.data.dof.use_dof=True;o.data.dof.focus_distance=width*2.68;o.data.dof.aperture_fstop=stop
 return o
cam=camera('01 | Workshop',(0,-1.36,-1.925),.179,.257,6.053,1.28)
camera('02 | Front',(0,-.084,-.452),0,.028,2.452,.49)
camera('03 | Three quarter',(0,.019,-.445),-.785,.037,2.48,.49)
camera('04 | Contact',(-.16338,-2.92871,-4.6788),.48,.226,1.126,.49)
s.camera=cam;s.frame_set(21)
s.render.resolution_x=705;s.render.resolution_y=900;s.cycles.samples=21
B.context.preferences.filepaths.save_version=0
for area in B.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.camera=cam
B.ops.wm.save_as_mainfile(filepath=str(Path('Starcat-Workbench.blend').resolve()),compress=True)
t=time.monotonic();s.render.filepath=str(Path('build/workshop.png').resolve())
B.ops.render.render(write_still=True)
with open('seconds.txt','a') as f:print('workshop',round(time.monotonic()-t,2),file=f)

