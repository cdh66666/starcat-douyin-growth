"""Run Blender from this folder. Uses Starcat's own shared light and mesh library."""
from pathlib import Path
model=Path('../../experiments/remote-proof/model.py')
if not model.exists():model=Path('../model.py')
exec(model.read_text())
s.cycles.max_bounces=2
s.cycles.sample_clamp_direct=4
s.cycles.sample_clamp_indirect=1.2
s.cycles.blur_glossy=1.3
out=Path('buttons');out.mkdir(exist_ok=True)
for o in car.children_recursive:o.hide_render=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.52,.42,.32,1)
B.data.lights['Strip'].color=(1,.87,.73)
B.data.lights['Sky'].color=(.66,.85,1)
B.data.lights['Softbox'].color=(1,.65,.34)
light('Sun',(-1,3,3),1.2,3,170,(1,.57,.24))
pcb=mat('Satin enamel',(.012,.062,.061),.28,.325,.3,grain=84)
copper=mat('Mask',(.018,.115,.101),.46,.26)
gold=mat('Warm gold',(.965,.525,.129),.88,.21)
cream=mat('Cream porcelain',(.92,.76,.55),.1,.19,.48)
opal=mat('Amber enamel',(.14,.066,.02),.2,.25,.18)
core=mat('Light guide',(.51,.38,.24),.11,.18,.22)
panel=obj('Board')
box(panel,(0,0,.143),(3.93,5.6,.24),pcb,.053)
for side in [-1,1]:
 for j in [-1,1]:
  if j==1:box(panel,(side*.151,0,.283),(.24,.36,.04),gold,.006)
  for k in range(5):
   x=side*(.87+.089*k)
   box(panel,(x,j*1.08,.265),(.026,1.63,.004),copper,.001)
   cyl(panel,(x,j*1.914,.27),.026,.014,gold,.003)
   cyl(panel,(x,j*1.914,.277),.016,.004,onyx,.002)
  for row in range(3):
   x=side*.75
   y=j*(1.043+.16*row)
   box(panel,(x,y,.30),(.286,.082,.065),onyx,.006)
   for k in [-1,1]:
    box(panel,(x+k*.125,y,.305),(.054,.087,.077),steel,.006)
 box(panel,(side*1.387,0,.341),(.345,1.281,.146),onyx,.025)
 for i in range(9):
  for k in [-1,1]:
   box(panel,(side*1.387+k*.226,(i-4)*.137,.307),(.129,.056,.062),steel,.009)
 box(panel,(side*.58,0,.267),(.70,.067,.008),gold,.002)
 for k in range(4):
  x=side*(.99+k*.071)
  box(panel,(x,0,.267),(.024,.302,.007),steel,.002)
for y in (-1,1):
 box(panel,(0,y*1.9,.334),(.877,.50,.139),onyx,.027)
 for i in range(6):
  for k in (-1,1): box(panel,((i-2.5)*.133,y*1.9+k*.292,.312),(.062,.163,.071),steel,.008)
 for j in (-1,1):cyl(panel,(j*.29,y*1.30,.268),.113,.012,cream,.004)
# Annular spring seat and PCB contact pair
def ring(o,z,r,w,h,ma):
 n=96
 v=[];ff=[]
 for j in range(n):
  a=2*pi*j/n
  for rad,dz in [(r-w,-h),(r,-h),(r,h),(r-w,h)]:
   v.append((rad*cos(a),rad*sin(a),z+dz))
 for j in range(n):
  for k in range(4):
   u=4*j;v2=(u+4)%(n*4);k2=(k+1)%4
   ff.append((u+k,v2+k,v2+k2,u+k2))
 return geo('Seat',v,ff,ma,o,b=.008)
ring(panel,.291,.483,.165,.025,rim)
ring(panel,.322,.485,.033,.009,gold)
button=obj('Key')
cyl(button,(0,0,-.345),.244,.09,tire,.014,N=80)
cyl(button,(0,0,-.15),.223,.30,steel,.017,N=80)
cyl(button,(0,0,.063),.689,.126,rim,.031,N=108)
cyl(button,(0,0,.144),.716,.056,opal,.012,N=108)
cyl(button,(0,0,.234),.736,.147,onyx,.053,N=128)
cyl(button,(0,0,.304),.639,.036,rim,.017,N=108)
ring(button,.324,.603,.015,.005,gold)
def star(r,z,ma):
 pts=[]
 for k in range(10):
  a=pi/2+k*pi/5
  rad=r if k%2==0 else r*.51
  pts.append((rad*cos(a),rad*sin(a),z))
 for k in range(10):
  rod(button,pts[k-1],pts[k],.027,ma)
star(.428,.338,core)
# One continuous helix. Closed pitch > wire diameter.
c=B.data.curves.new('Return spring','CURVE');c.dimensions='3D';c.bevel_depth=.031;c.bevel_resolution=4
spline=c.splines.new('POLY');spline.points.add(279)
spring=obj('Return spring',c)
c.materials.append(steel)
for j in [-1,1]:
 for i in range(4):
  cyl(panel,((i-1.5)*.183,j*.87,.311),.063,.09,core if j>0 else steel,.012)
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=.97;cam.data.dof.aperture_blades=8
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def shoot(i):
 down=smooth((i-18)/9)*(1-smooth((i-47)/10))
 z=1.094-.401*down
 assert z-.39>=.303-1e-6
 button.location.z=z
 for k,p in enumerate(spline.points):
  u=k/279;a=2*pi*3.5*u
  p.co=(.394*cos(a),.394*sin(a),.347+(z-.031-.347)*u,1)
 for mat0,mul in [(core,6.0),(opal,4.9)]:
  mat0.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.31,.036,1)
  mat0.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.045+(mul if 27<=i<=47 else 0)
 a=smooth(i/24);b=smooth((i-28)/43)
 look((0,0,1.185-.558*a+.445*b),-.52+.55*a+.68*b,.88-.614*a+.886*b,2.24-.13*a+.365*b)
 cam.data.dof.focus_distance=cam.location.length
 cam.data.dof.focus_distance=(cam.location-V((0,0,z+.30 if i<14 or i>45 else .509))).length
 fn='key%02d'%i
 if not (out/(fn+'.png')).exists():
  elapsed=render(fn,432,768,6)
  with open('keytime.txt','a') as stream:print(i,elapsed,file=stream)
for i in dict.fromkeys([0,26,35,71,*range(72)]):shoot(i)

