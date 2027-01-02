"""Blender 4.3.2. One scene unit = 100 mm."""
import bpy as B, math, os, sys, json, time
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
from math import pi,cos,sin,sqrt
from pathlib import Path
import numpy as np
out=Path("build")
out.mkdir(exist_ok=True)
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene
s.render.engine='CYCLES'
s.cycles.use_denoising=False
s.cycles.max_bounces=3
s.cycles.glossy_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.sample_clamp_indirect=3
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.055
s.cycles.adaptive_min_samples=6
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.06
s.world=B.data.worlds.new('Hangar')
s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.36,.43,.56,1)
bg.inputs[1].default_value=.39
def mat(name,color,m=0,r=.31,coat=0,emit=0,grain=0):
 a=B.data.materials.new(name)
 a.use_nodes=True
 t=a.node_tree
 p=t.nodes['Principled BSDF'].inputs
 for k,v in [('Base Color',(*color,1)),('Roughness',r),('Metallic',m),('Coat Weight',coat),('Coat Roughness',.16),('Emission Color',(*color,1)),('Emission Strength',emit)]:p[k].default_value=v
 if grain:
  n=t.nodes.new('ShaderNodeTexNoise')
  n.inputs['Scale'].default_value=grain
  n.inputs['Detail'].default_value=2
  b=t.nodes.new('ShaderNodeBump')
  b.inputs['Strength'].default_value=.16
  b.inputs['Distance'].default_value=.002
  t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],n.inputs['Vector'])
  t.links.new(n.outputs['Fac'],b.inputs['Height'])
  t.links.new(b.outputs['Normal'],p['Normal'])
 return a
paint=mat('Papaya lacquer',(.95,.196,.012),.36,.23,.5)
onyx=mat('Obsidian',(.013,.019,.027),.32,.31)
steel=mat('Machined aluminium',(.59,.67,.75),.92,.22)
rim=mat('Graphite',(.067,.084,.115),.79,.26)
glass=mat('Smoked canopy',(.008,.028,.045),.51,.125,.63)
tire=mat('Silica rubber',(.014,.017,.022),0,.57,0,0,154)
white=mat('Bone',(.79,.816,.8),.14,.27,.3)
red=mat('Brake',(.97,.027,.004),0,.22,0,2.4)
led=mat('Ice',(.59,.85,1),0,.22,0,3.2)
cyan=mat('Link',(.012,.59,.77),.13,.24,0,1.5)
bronze=mat('Anodized',(.69,.306,.051),.83,.24)
cell=mat('Cell',(.01,.38,.45),.37,.29)
deck=mat('Slate',(.035,.049,.064),.12,.535,0,0,68)
mark=mat('Inlay',(.22,.28,.32),.45,.38)
def obj(n,data=None,parent=None,loc=(0,0,0),rot=(0,0,0)):
 o=B.data.objects.new(n,data)
 s.collection.objects.link(o)
 o.parent=parent;o.location=loc;o.rotation_euler=rot
 return o
def geo(n,v,f,ma,p=None,l=(0,0,0),r=(0,0,0),smooth=True,b=0):
 mesh=B.data.meshes.new(n)
 mesh.from_pydata(v,[],f);mesh.update()
 mesh.materials.append(ma)
 o=obj(n,mesh,p,l,r)
 if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 if b:
  d=o.modifiers.new('Radius','BEVEL');d.width=b;d.segments=4;d.harden_normals=True
  d=o.modifiers.new('Panel normals','WEIGHTED_NORMAL');d.keep_sharp=True
 return o
def box(p,l,size,ma,b=.018,r=(0,0,0),n='Panel'):
 x,y,z=[v/2 for v in size]
 v=[(i*x,j*y,k*z) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return geo(n,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],ma,p,l,r,True,min(b,min(x,y,z)*.95))
rx=(0,pi/2,0)
ry=(pi/2,0,0)
def cyl(p,l,rad,depth,ma,b=.008,r=(0,0,0),N=40,n='Pin'):
 v=[(rad*cos(2*pi*i/N),rad*sin(2*pi*i/N),z) for z in [-depth/2,depth/2] for i in range(N)]
 f=[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,N*2))]
 return geo(n,v,f,ma,p,l,r,True,min(b,depth*.44))
def rod(p,a,b,rad,ma):
 d=V(b)-V(a)
 return cyl(p,(V(a)+V(b))/2,rad,d.length,ma,rad*.27,d.to_track_quat('Z','Y').to_euler(),16)
cam=obj('Camera',B.data.cameras.new('Camera'))
s.camera=cam
cam.data.sensor_fit='HORIZONTAL'
cam.data.lens=36*2.68
def look(center,az,el,width):
 right=V((cos(az),sin(az),0))
 d=V((-sin(az)*cos(el),cos(az)*cos(el),-sin(el)))
 cam.matrix_world=Matrix((right,right.cross(d),-d)).transposed().to_4x4()
 cam.matrix_world.translation=V(center)-d*(width*2.68)
def light(name,l,w,h,pow,col):
 a=B.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.energy=pow;a.size=w;a.size_y=h;a.color=col
 o=obj(name,a,loc=l)
 o.rotation_euler=(V((0,0,.37))-V(l)).to_track_quat('-Z','Y').to_euler()
 return o

from mathutils import Quaternion
exec(open('shape.py').read())
rng=np.random.default_rng(727)
skin=mat('Skin | warm studio',(.7,.4,.29),0,.425,.04,0,190)
nd=skin.node_tree
bs=nd.nodes['Principled BSDF']
bs.inputs['Subsurface Weight'].default_value=.23
bs.inputs['Subsurface Scale'].default_value=.014
bs.inputs['Subsurface Radius'].default_value=(1,.46,.28)
def paintattr(ma):
 n=ma.node_tree
 a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='Pigment'
 n.links.new(a.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
def palette(o,cols):
 a=o.data.color_attributes.new('Pigment','FLOAT_COLOR','POINT')
 a.data.foreach_set('color',np.c_[cols,np.ones(len(cols))].astype('f').reshape(-1))
paintattr(skin)
weave=mat('Ecru rib jersey',(.82,.721,.584),0,.72,grain=102)
linen=mat('Sage canvas',(.128,.216,.189),0,.71,grain=147)
cocoa=mat('Brown-black lashes',(.025,.009,.005),0,.53)
hairm=[mat('Chestnut %d'%j,(k,.428*k,.25*k),.015,.556,.018) for j,k in enumerate([.019,.032,.051,.076,.115])]
for m in hairm:m.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value=.21
silver=mat('Silver trim',(.86,.83,.8),.93,.145)
goldthread=mat('Topstitch',(.83,.624,.35),.15,.44)
H=obj('Head accessories')
def curves(name,ma,parent=H,N=4):
 d=B.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=1;d.bevel_resolution=1;d.resolution_u=N
 for m in ma:d.materials.append(m)
 return obj(name,d,parent)
def line(o,a,w,k=0):
 p=o.data.splines.new('NURBS');p.points.add(len(a)-1)
 p.order_u=min(4,len(a));p.use_endpoint_u=True;p.material_index=k
 for j,(u,v) in enumerate(zip(p.points,a)):u.co=(*v,1);u.radius=w[j] if isinstance(w,(list,np.ndarray)) else w
def smooth(o,n=1):
 sub=o.modifiers.new('Surface','SUBSURF');sub.levels=sub.render_levels=n
def sphere(p,l,r,ma):
 B.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32)
 o=B.context.object;o.parent=p;o.location=l;o.scale=r;o.name=ma.name;o.data.materials.append(ma)
 for f in o.data.polygons:f.use_smooth=True
 return o
def skincolors(v):
 x,y,z=v.T;x=np.abs(x)
 col=np.full((len(v),3),(.698,.371,.267))
 def tint(target,weight):
  w=np.clip(weight,0,1)[:,None];col[:]=col*(1-w)+np.array(target)*w
 def patch(u,v,a,b):return np.exp(-((x-u)/a)**2-((z-v)/b)**2)*np.clip((.33-y)*3.3,0,1)
 tint((.72,.234,.19),.67*patch(.375,-.205,.211,.13)+.47*patch(.09,-.349,.091,.069))
 tint((.46,.112,.076),.5*patch(.30,.026,.174,.088))
 tint((.15,.031,.018),.92*patch(.32,.053,.131,.019))
 lip=-.608+.032*(x/.24)**2
 mask=np.clip((1-(np.abs((z-lip)/.083)**2+(x/.244)**2))*3+.08,0,1)*(y<-.13)
 tint((.492,.098,.097),mask)
 tint((.27,.047,.04),.76*mask*np.exp(-((z-lip)/.018)**2))
 tint((.103,.017,.009),patch(.078,-.409,.045,.022)*.91)
 tint((.29,.078,.072),.86*patch(.0,-.61,.26,.18)*(y>-.18))
 return col
# Weighted deform skeleton and independent eye/lip shape controls.
N=13380
# Proportional adjustment and relaxed closed lip line.
a,b,c=P[:N].T
facezone=np.clip((.11-b)*3.9,0,1)*np.clip((.32-np.abs(a))*12,0,1)
c[:]+=.011*np.tanh((-c-.62)/.012)*np.exp(-((c+.615)/.07)**2)*facezone
c[:]+=.056*np.clip((-c-.67)/.46,0,1)*np.clip((.22-b)*3.4,0,1)

arm=B.data.armatures.new('Studio skeleton')
rig=obj('Starcat | body controls',arm);rig.show_in_front=True;arm.display_type='OCTAHEDRAL'
B.context.view_layer.objects.active=rig;rig.select_set(True);B.ops.object.mode_set(mode='EDIT')
for k,b in bones.items():
 e=arm.edit_bones.new(k);e.head=joint(b['head']);e.tail=joint(b['tail']);e.roll=b.get('roll',0)
for k,b in bones.items():
 if b.get('parent'):arm.edit_bones[k].parent=arm.edit_bones[b['parent']]
B.ops.object.mode_set(mode='OBJECT')
def rigged(o):
 for k,vs in weights.items():
  g=o.vertex_groups.new(name=k)
  for i,w in vs:
   if i<N:g.add([i],w,'REPLACE')
 m=o.modifiers.new('Weighted pose','ARMATURE');m.object=rig;m.use_deform_preserve_volume=True
# Use a single connected dressed surface. No exposed body beneath the workwear.
F=np.array(F);centers=P[F].mean(1)
x,y,z=centers.T
use=z>-6.3
uniform=((z< -1.395)&((abs(x)<1.465)|((abs(x)-1.46)*.676-(z+2.13)*.736<.878)))
mask=uniform[use]
body=geo('Starcat | dressed upper body',P[:N],F[use].tolist(),skin)
body.data.materials.append(weave)
body.data.polygons.foreach_set('material_index',mask.astype('i'))
palette(body,skincolors(P[:N]))
body.shape_key_add(name='Basis')
for t,name in [('mouth-corner-puller','Smile'),('eye-left-closure','Blink.L'),('eye-right-closure','Blink.R')]:
 a=body.shape_key_add(name=name);a.data.foreach_set('co',(P[:N]+xyz(delta('expression/units/asian/'+t))[:N]).astype('f').ravel());a.slider_min=-.16
rigged(body);smooth(body,2)
def pose(n,R):
 b=rig.pose.bones['mixamorig:'+n]
 M=(R@b.bone.matrix_local.to_3x3()).to_4x4()
 M.translation=b.head.copy();b.matrix=M;B.context.view_layer.update()
def aim(n,d):
 old=V(bn(n,'tail')-bn(n))
 return old.rotation_difference(V(d)).to_matrix()
B.context.view_layer.update()
pose('RightArm',aim('RightArm',(-.126,-.409,-.89)))
pose('RightForeArm',aim('RightForeArm',(.503,-.866,.025)))
pose('LeftArm',aim('LeftArm',(.28,-.09,-.934)))
pose('LeftForeArm',aim('LeftForeArm',(.39,-.92,.17)))
def basis(axis,span):
 a=V(axis).normalized();c=a.cross(V(span)).normalized();return Matrix([a,c.cross(a),c]).transposed()
R=basis((.19,-.882,-.411),(.981,.19,.02))@basis(bn('RightHandMiddle3','tail')-bn('RightHand'),bn('RightHandIndex1')-bn('RightHandPinky1')).transposed()
pose('RightHand',R)
for finger in ['Index','Middle','Ring','Pinky','Thumb']:
 for j in range(1,4):
  n='RightHand'+finger+str(j)
  a=R@V(bn(n,'tail')-bn(n))
  if finger=='Index':target=(.19,-.86,-.65)
  elif finger=='Thumb':target=(.58,-.68,-.16)
  else:target=[(-.03,-1,-.13),(.01,-.85,-.47),(.04,-.53,-.61)][j-1]
  pose(n,a.rotation_difference(V(target)).to_matrix()@R)
def evaluated():
 B.context.view_layer.update();return body.evaluated_get(B.context.evaluated_depsgraph_get())
def fingertip():
 ob=evaluated()
 n=body.vertex_groups['mixamorig:RightHandIndex3'].index
 return min([a.co.copy() for a in ob.data.vertices if any(q.group==n and q.weight>.41 for q in a.groups)],key=lambda x:x.z)
tip=fingertip()
restob=evaluated()
resttree=BVHTree.FromPolygons([v.co[:] for v in restob.data.vertices],[tuple(f.vertices) for f in restob.data.polygons])
pose('Head',Euler((.06,-.084,-.066)).to_matrix())
hb=rig.pose.bones['mixamorig:Head']
H.matrix_world=hb.matrix@hb.bone.matrix_local.inverted()
B.context.view_layer.update()
print('CONTACT',list(tip),flush=True)
# Sample front surfaces for brows and textiles
ob=evaluated()
tree=BVHTree.FromPolygons([v.co[:] for v in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons])
def front(x,z):
 p=resttree.ray_cast((x,-1.3,z),(0,1,0))[0]
 return p.y if p else 0

# Corneal dome with radial iris fibers, sclera and limbal band in a single continuous surface
eye=mat('Eyes | chestnut',(.3,.16,.07),0,.18,.53);paintattr(eye)
lash=curves('Lid line and lashes',[cocoa])
brow=curves('Hand groomed brows',hairm)
for side in [-1,1]:
 v=[];f=[];c=[];ns=108
 A=[.001,.06,.14,.168,.19,.211,.23,.255,.276,.30,.32,.34,.37,.405,.432,.458,.47,.48,.50,.535,.57,.61,.70,.86,1.12,1.4,1.8,2.2,2.62,3.14]
 for j,t in enumerate(A):
  for i in range(ns):
   a=2*pi*i/ns
   px=sin(t)*cos(a);pz=sin(t)*sin(a)
   v.append((.277*side+.141*px,-.138*cos(t)-.005*max(0,1-t*t/.24),-.004+.137*pz))
   rgb=(.828,.749,.683)
   if t<.207:rgb=(.003,.002,.002)
   elif t<.46:
    h=(.73+.2*sin(a*31)+.23*sin(a*15)+rng.uniform(-.18,.18))*(1-.42*sin(a))
    rgb=(.138*h,.061*h,.022*h)
   elif t<.49:rgb=(.023,.009,.005)
   elif t<.522:rgb=(.196,.132,.105)
   c.append(rgb)
   if j:
    u=(j-1)*ns+i;w=(j-1)*ns+(i+1)%ns;f.append((u,u+ns,w+ns,w))
 o=geo('Iris and cornea',v,f,eye,H);palette(o,c);smooth(o)
 for top in [True,False]:
  ps=P[sorted(groups['helper-l-eyelashes-'+('2' if top else '1')])[:13 if top else 10]]
  ps=ps[np.argsort(ps[:,0])][1:] if top else ps[np.argsort(ps[:,0])]
  def loc(t):
   coord=np.array([np.interp(t,ps[:,0],a) for a in ps.T]);coord[0]*=side
   coord[1]-=.013
   return coord
  if top:
   line(lash,[loc(t) for t in np.linspace(.17,.391,19)]+[(.434*side,-.080,.029)],list(np.linspace(.001,.007,19))+[.0001])
  for j in range(53 if top else 26):
   t=rng.uniform(.181,.387);u=(t-.18)/.21
   p=loc(t);l=(.38+.57*u)*rng.uniform(.64,1.095)*(.088 if top else .044)
   line(lash,[p,p+l*np.array([.18*side,-.42,-.14]),p+l*np.array([.33*u*side,-.8,.12 if top else -.53]),p+l*np.array([(u-.22)*side,-.92,.54 if top else -.92])],[.0016,.00155,.0011,.00009])
 for j in range(205):
  t=rng.random()
  def arc(k):
   x=.118+.367*k;z=.131+.036*sin(2.85*k)-.042*k**4
   return x,z
  dz=rng.normal(0,.009)*(1-.51*t)
  line(brow,[(side*x,front(side*x,z+e)-.006,z+e) for k in range(3) for x,z in [arc(t+.073*k)] for e in [dz+.017*(k-1)*(1-t)]],[.00165,.0022,.00014],rng.choice(4))
def star(p,x,y,z,size,material=silver):
 ps=[]
 for i in range(10):
  a=pi/2+i*pi/5+.12
  r=size*(.53 if i%2 else 1)
  ps.append((x+r*cos(a),y,z+r*sin(a)))
 for i in range(10):rod(p,ps[i-1],ps[i],size*.078,material)
for x,z,r in [(-.308,-.219,.0045),(-.44,-.254,.0028),(-.102,.304,.002)]:
 sphere(H,(x,front(x,z),z),(r,r,r),hairm[2])
for j in [-1,1]:
 rod(H,(.684*j,.51,-.344),(.703*j,.468,-.489),.006,silver)
 star(H,.70*j,.465,-.52,.045)

# Groom. Scalp cap follows shaped cranium, with asymmetric swept locks and fine flyaways.
pts=P[:N]
q=centers
hc=(q[:,2]>.59-.39*np.clip((abs(q[:,0])-.22)/.42,0,1)**2-.93*np.clip((q[:,1]-.17)/.68,0,1))&(q[:,2]>-.69)&((q[:,2]>.067)|(abs(q[:,0])<.617)|(q[:,1]>.794))
ids,ff=np.unique(F[hc],return_inverse=True)
v=pts[ids].copy()
v=(v-(0,.61,.11))*1.058+(0,.61,.11)
hat=geo('Hair foundation',v,ff.reshape(-1,4).tolist(),hairm[0],H);smooth(hat,1)
flow=curves('Side part | locks',hairm,H,4);flow.data.bevel_resolution=0
fine=curves('Flyaways',hairm,H,5);fine.data.bevel_resolution=0
def tuft(coords,count,rad,jitter):
 a=np.array(coords);m=len(a)
 for j in range(count):
  fly=j%6==0
  noise=rng.normal(0,1,(m,3))*jitter*(1.3 if fly else .48)
  noise+=rng.normal(0,jitter*.57,(1,3))
  b=a+noise
  r=rad*rng.uniform(.61,1.4) if not fly else .00114
  line(fine if fly else flow,b,np.array([.63]+[1.]*(m-3)+[.53,.027])*r,int(rng.choice(5,p=[.28,.37,.21,.104,.036])))
for side in [-1,1]:
 for k in range(39):
  t=k/38;u=side;h=.062+.08*cos(4*t)
  a=[[.08,.015+.94*t,.62+.421*sin(t*1.97)],[.087+.143*u,-.15+.999*t,.84+.33*sin(1.74*t)],
    [.47*u,-.19+.98*t,.855+.23*sin(1.91*t)],[.626*u,-.098+.987*t,.644+.212*t],[.705*u,.118+1.025*t,.378+.35*t],[.743*u,.412+.96*t,.032+.221*t],[.648*u,.713+.699*t,-.314],[.585*u,1.02+.299*t,-.75],[.363*u,1.25,-1.26]]
  tuft(a,31,.0065,.045)
 for k in range(23):
  t=k/22;u=side
  tuft([[.031*u,.72+.38*t,.82],[.42*u,1.39,.91],[u*.635,1.61,.187],[u*(.57+.19*t),1.37,-.45],[u*(.51+.18*t),1.41,-1.285],[u*(.67+.26*t),1.95,-2.12],[u*(.68+.31*t),2.04,-3.62]],11,.018,.086)
 for k in range(11):
  t=k/10;u=side
  tuft([[.078,.166,.71],[.36*u,-.243,.69],[.59*u,-.152,.35],[u*(.57+.109*t),.007,.004],[u*(.62+.061*t),.137,-.47],[u*(.521+.078*t),.005,-.827],[.473*u,.204,-1.184]],7,.0026,.031)
 for j in range(39):
  a=rng.uniform(-.16,.28)
  tuft([[.074,.12,.66],[.32*side,-.105,.959],[.58*side,-.09+a,.94],[.88*side,.44+a,.44],[.912*side,.53,-.12],[side*.78,.88,-.26]],1,.001,.104)
for k in range(26):
 t=k/25
 tuft([[-.41,.869,.034],[-.69,.79,-.52],[-.79,.447,-1.02],[-.821,.158,-1.431],[-.863,-.115,-1.919],[-.714-.37*t,-.385,-2.447],[-.634-.356*t,-.552,-2.931],[-.921-.25*t,-.441,-3.51],[-.956-.155*t,-.512,-4.09]],26,.008,.075)
for j in range(7):
 tuft([[.067,.113,.69],[-.112,-.265,.66],[-.163,-.254,.433],[.062,-.244,.305],[.175,-.205,.289]],1,.001,.052)
for side in (-1,1):
 for n in range(12):
  u=n/12
  tuft([[.093,.313,.811],[.022,-.071,.86],[.012*side,-.214,.70],[.21*side,-.238,.551+.18*u],[.46*side,-.15,.443+.22*u],[.627*side,-.051,.239+.27*u],[.66*side,.235,-.247+.33*u]],7,.004,.033)
for side in (-1,1):
 for t in np.linspace(0,1,17):
  tuft([[.041,.561,.961],[.055+side*.018,.467,1.092],[.052+side*.16,.284,1.182],[.31*side,-.022+t*.546,1.113],[.56*side,.002+t*.47,.82],[.712*side,.149+t*.533,.567],[.754*side,.479+t*.46,.12],[.699*side,.703+t*.4,-.244]],9,.007,.043)
star(H,-.55,-.178,.506,.085)
rod(H,(-.55,-.178,.506),(-.55,.026,.506),.015,silver)

wood=mat('Walnut',(.188,.074,.028),.04,.406,grain=16)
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
def key_star(r,z,ma):
 pts=[]
 for k in range(10):
  a=pi/2+k*pi/5
  rad=r if k%2==0 else r*.51
  pts.append((rad*cos(a),rad*sin(a),z))
 vv=[];ff=[]
 for x,y,h in pts:
  vv.extend([(x,y,h),(x*.818,y*.818,h)])
 for j in range(10):ff.append((j*2,(j*2+2)%20,(j*2+3)%20,j*2+1))
 geo('Flush star inlay',vv,ff,ma,button,smooth=False)
key_star(.451,.32224,core)
# One continuous helix. Closed pitch > wire diameter.
c=B.data.curves.new('Return spring','CURVE');c.dimensions='3D';c.bevel_depth=.031;c.bevel_resolution=4
spline=c.splines.new('POLY');spline.points.add(279)
spring=obj('Return spring',c)
c.materials.append(steel)
for j in [-1,1]:
 for i in range(4):
  cyl(panel,((i-1.5)*.183,j*.87,.311),.063,.09,core if j>0 else steel,.012)

down=1.
z=.693
button.location.z=z
for k,p in enumerate(spline.points):
 u=k/279;a=2*pi*3.5*u
 p.co=(.394*cos(a),.394*sin(a),.347+(z-.031-.347)*u,1)
for mat0,mul in [(core,6),(opal,4.9)]:
 bs0=mat0.node_tree.nodes['Principled BSDF']
 bs0.inputs['Emission Color'].default_value=(1,.31,.036,1)
 bs0.inputs['Emission Strength'].default_value=mul
board=obj('Star switch | 34 mm')
for o in (panel,spring,button):o.parent=board
sc=.232;board.scale=(sc,)*3
board.location=tip-V((0,0,sc*(z+.322)+.000002))
deskZ=board.location.z+.023*sc
table=box(None,(0,-3.614,deskZ-.21),(10.61,5.49,.42),wood,.092)
for i in [-1,1]:
 cyl(None,(1.7*i,-3.388,deskZ+.076),.397,.152,rim,.027)
 cyl(None,(1.7*i,-3.388,deskZ+.12),.31,.088,bronze,.018)

# Apron, bound inside a fixed shoulder and torso island
def fabric(x,z):
 return front(x,z)-.032
VEST=curves('Apron binding',[linen,goldthread],None)
for i in (-1,1):
 for u in [-.64,-.622,-.604,-.586,-.568,-.55,-.532,-.514]:
  x=abs(u)*i
  line(VEST,[(x,1.13,-1.86),(x,.954,-1.43),(x,.661,-1.455),(x,.413,-1.64),(x,.142,-1.91),(x,.022,-2.18),(x,-.32,-2.38),(x,-.401,-2.561)],.016)
 box(None,(i*.57,-.273,-2.332),(.199,.052,.129),bronze,.014)
 box(None,(i*.57,-.297,-2.33),(.15,.024,.069),linen,.009)
vv=[];faces=[]
for j in range(28):
 t=j/27;z=-2.398-3.36*t
 for i in range(39):
  x=(i-19)/19*(.723+.49*min(1,t*3.6)**2)
  y=-.334-.213*math.exp(-((z+3.16)/.625)**2)+.126*x**2-.011*cos(18*x+t)
  vv.append((x,y,z))
  l=len(vv)-1
  if i*j:faces.append((l-40,l-1,l,l-39))
apron=geo('Tailored work bib',vv,faces,linen);smooth(apron,2)
apron.modifiers.new('Canvas','SOLIDIFY').thickness=.016
line(VEST,vv[:39],.019)
line(VEST,[(x,y-.019,z-.029) for x,y,z in vv[:39]],.003,1)
for j in [-1,1]:line(VEST,vv[0 if j==-1 else 38::39],.021)
star(None,0,-.572,-2.972,.133,goldthread)
for i in [-1,1]:
 cyl(None,(.578*i,-.407,-2.461),.034,.08,bronze,.004,ry)
# Warm workshop: silhouettes, two rails of component bins and a practical lamp.

wall=mat('Studio clay',(.082,.061,.05),.02,.76)
lamp=mat('Desk light',(1,.591,.198),0,.29,0,5)
box(None,(0,5,0),(21,.22,17),wall)
for z in [-3.4,-1.14,1.16]:
 box(None,(0,4.15,z),(16,1.51,.123),wood)
 for j in range(-8,9):
  if -2<=j<=2 and z>0:continue
  h=rng.uniform(.4,1.21)
  box(None,(j*.806,4,z+.063+h/2),(.745,.8,h),[rim,linen,bronze,wood][int(rng.integers(4))],.046)
  box(None,(j*.806,3.581,z+.31),(.38,.046,.166),cream)
for j in range(15):
 x=-6.5+j*.86;z=1.006+.283*sin(2.5*x)
 sphere(None,(x,3.065,z),(.061,)*3,lamp)
cyl(None,(1.821,1.85,-.434),.426,.328,bronze,.065)
cyl(None,(1.821,1.85,-.598),.385,.055,lamp)
rod(None,(1.821,1.85,-.31),(3.068,1.98,1.748),.047,rim)
rod(None,(3.068,1.98,1.748),(3.389,2.198,-5),.057,rim)

# Rigged collar and sleeve edge binding.
g=curves("Ribbed neck and sleeve binding",[weave],None,4)
for side in (-1,0,1):
 if side:
  name='RightArm' if side<0 else 'LeftArm'
  a=rig.pose.bones['mixamorig:'+name];center=a.head.lerp(a.tail,.40)
  direction=(a.tail-a.head).normalized()
  ax=direction.cross(V((0,1,0))).normalized();ay=direction.cross(ax)
 else:center=V((0,.892,-1.412));ax=V((1,0,0));ay=V((0,1,0));direction=V((0,0,-1))
 for row in range(6):
  pp=[]
  for j in range(65):
   a=2*pi*j/64
   v=ax*cos(a)+ay*sin(a)
   start=center+direction*((row-2.5)*.022)
   pos=tree.ray_cast(start,v,1.05)[0]
   pp.append(pos+v*.015 if pos else start+v*.412)
  line(g,pp,.018)

s.world.node_tree.nodes['Background'].inputs[1].default_value=.177
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.92,.777,.624,1)
light('Window',(-3.65,-4.8,3.3),4,3.9,362,(1,.833,.698))
light('Bounce',(3.1,-4,1.15),2.1,2.15,177,(.725,.85,1))
light('Setting sun',(-2.13,3,2.95),1.3,2.14,510,(1,.526,.226))
light('Hairlight',(2.88,1.765,2.448),1.2,1.46,404,(1,.75,.44))
s.cycles.sample_clamp_indirect=2
s.cycles.sample_clamp_direct=7
s.cycles.max_bounces=4
def take(name,target,az,el,w,W,h,samp):
 look(target,az,el,w)
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-V(target)).length;cam.data.dof.aperture_fstop=.49
 s.render.resolution_x=W;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.cycles.samples=samp;s.render.filepath=str((out/(name+'.png')).resolve())
 t=time.monotonic();B.ops.render.render(write_still=True)
 with open('seconds.txt','a') as stream:print(name,round(time.monotonic()-t,2),file=stream)
if 'test' in sys.argv:
 take('probe',(0,-.08,-.19),0,.01,1.97,390,500,7)

def mesh(ob):
 ob=ob.evaluated_get(B.context.evaluated_depsgraph_get())
 a=ob.data
 return ([tuple(ob.matrix_world@v.co) for v in a.vertices],[tuple(f.vertices) for f in a.polygons])
B.context.view_layer.update()
def hits(os):
 d={}
 for o in os:
  if o.type!='MESH':continue
  a,b=mesh(o)
  n=len(tree.overlap(BVHTree.FromPolygons(a,b)))
  if n:d[o.name]=n
 return d
ob=evaluated()
pos=np.array([v.co[:] for v in ob.data.vertices])
near=pos[(pos[:,1]<-2.25)&(np.abs(pos[:,0])<.96)]
print('TIP',tip,near[near[:,2].argmin()],flush=True)
for o in button.children:
 if abs(o.location.z-.304)<.001:o.name='Keycap | contact face'
stat=hits(list(board.children_recursive)+[table,apron])
print('CONTACT-CHECK',stat,flush=True)
# Move the accessories with the head bone after the initial fit.
hm=H.matrix_world.copy();H.parent=rig;H.parent_type='BONE';H.parent_bone=hb.name
B.context.view_layer.update();H.matrix_world=hm
B.context.view_layer.update()
# Save reproducible inspection poses and coordinates.
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.1
s.frame_start=1;s.frame_end=21
s.render.fps=24
s.render.image_settings.file_format='PNG'
fore=rig.pose.bones['mixamorig:RightForeArm']
endpose=fore.matrix.copy()
def mechanism(i,ang):
 s.frame_set(i)
 m=Matrix.Rotation(-ang,4,'X')@endpose;m.translation=endpose.translation
 fore.matrix=m;fore.keyframe_insert(data_path='rotation_quaternion',frame=i)
 B.context.view_layer.update()
 objbody=evaluated()
 buf=np.empty(len(objbody.data.vertices)*3,'f')
 objbody.data.vertices.foreach_get('co',buf)
 xyz=buf.reshape(-1,3)
 region=xyz[(xyz[:,1]<-2.25)&(np.abs(xyz[:,0])<.97)]
 pt=region[region[:,2].argmin()]
 lift=float(pt[2]-tip.z)
 dz=min(.401,max(0,lift/sc))
 button.location.z=.693+dz
 button.keyframe_insert('location',frame=i)
 for k,p in enumerate(spline.points):
  u=k/279;hx=2*pi*3.5*u
  p.co=(.394*cos(hx),.394*sin(hx),.347+(.693+dz-.031-.347)*u,1)
  p.keyframe_insert('co',frame=i)
 for mat0,mul in [(core,6),(opal,4.9)]:
  power=mat0.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
  power.default_value=mul if i==21 else .035
  power.keyframe_insert('default_value',frame=i)
 gap=(float(pt[2])-board.location.z-sc*(button.location.z+.322))*100
 print('ACTUATION',i,pt,button.location.z,gap,flush=True)
 return dict(frame=i,point=pt.tolist(),gap_mm=round(gap,6),travel_mm=round((.401-dz)*sc*100,4))
poses=[mechanism(i,a) for i,a in [(1,.114),(11,.029),(21,0)]]
s.frame_set(21);B.context.view_layer.update()
for tag,i in [('Approach',1),('In contact',11),('On',21)]:s.timeline_markers.new(tag,frame=i)
s.render.resolution_percentage=100
s.render.resolution_x=720;s.render.resolution_y=960;s.cycles.samples=24
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=1.35
look((0,-1.34,-1.91),.20,.236,5.97)
cam.data.dof.focus_distance=(cam.location-V((0,-1.34,-1.91))).length
s.render.filepath='//review/'
rig['Notes']='Pose checks only. Frames 1 / 11 / 21. Holdout clothing and eyelids require further work.'
for area in B.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.overlay.show_overlays=False
  area.spaces.active.shading.color_type='MATERIAL'
for ma in B.data.materials:
 if ma.use_nodes and ma.node_tree.nodes.get('Principled BSDF'):
  ma.diffuse_color=ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
skin.diffuse_color=(.73,.41,.29,1)
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(Path('Starcat-Studio.blend').resolve()),compress=True)
q=json.loads('{}')
q.update(states=poses,body_quads=len(body.data.polygons),bones=len(arm.bones),check_pressed=stat,curves=sum(len(o.data.splines) for o in s.objects if o.type=='CURVE'))
Path('dimensions.json').write_text(json.dumps(q,indent=2))
# For topology projection, use the actual weighted control cage.
for m in body.modifiers:
 if m.type=='SUBSURF':m.show_viewport=False
v0,f0=mesh(body)
bone_lines=[[list(b.head),list(b.tail)] for b in rig.pose.bones]
(out/'wire.json').write_text(json.dumps([v0,f0,bone_lines,tuple(tip)]))
for m in body.modifiers:
 if m.type=='SUBSURF':m.show_viewport=True
B.context.view_layer.update()

take('studio',(0,-1.34,-1.94),.214,.242,5.96,660,840,16)
take('front',(0,-.084,-.452),0,.028,2.452,630,816,22)
take('angle',(0,.019,-.445),-.785,.037,2.48,630,816,21)
take('press',tip,.48,.226,1.126,552,468,14)
s.frame_set(1);take('reach',tip,.48,.226,1.126,552,468,14)
s.frame_set(11);take('touch',tip,.48,.226,1.126,552,468,14)
