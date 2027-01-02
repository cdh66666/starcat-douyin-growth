"""Blender 4.3.2. One scene unit = 50 mm."""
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
def loft(p,rows,ma,name='Monocoque',exp=.50):
 v=[];f=[];N=56
 def powr(t):return math.copysign(abs(t)**exp,t)
 for j,(y,w,lo,hi) in enumerate(rows):
  for k in range(N):
   a=2*pi*k/N
   v.append((w*powr(cos(a)),y,(lo+hi)/2+powr(sin(a))*(hi-lo)/2))
   if j:
    i=(j-1)*N+k;q=(j-1)*N+(k+1)%N
    f.append((i,i+N,q+N,q))
 f.extend([tuple(range(N)),tuple(reversed(range(len(v)-N,len(v))))])
 o=geo(name,v,f,ma,p)
 d=o.modifiers.new('Fairing','SUBSURF');d.levels=d.render_levels=2
 return o
# Closed, U-section pneumatic tire on X. Grooves are recessed, never protrude.
def turned(p,profile,ma,n,slots=False):
 v=[];f=[];N=192 if slots else 80
 for j,(x,r) in enumerate(profile):
  for k in range(N):
   a=2*pi*k/N
   rad=r-(.009 if slots and r>.37 and abs(x)>.074 and (k+round(abs(x)*27))%6==0 else 0)
   v.append((x,rad*cos(a),rad*sin(a)))
   i=j*N+k;q=j*N+(k+1)%N
   f.append((i,q,(q+N)%(N*len(profile)),(i+N)%(N*len(profile))))
 return geo(n,v,f,ma,p)
def wheel(parent,side,ax):
 pivot=obj('Kingpin',None,parent,(side*.72,ax,.415))
 shaft=cyl(pivot,(side*.15,0,0),.048,.30,steel,.005,rx,n='Spindle')
 rotor=obj('Rotating group',None,pivot,(side*.30,0,0))
 profile=[(-.171,.268),(-.18,.282),(-.18,.326),(-.176,.36),(-.165,.385),(-.15,.403),(-.128,.413),(-.108,.415),(-.093,.415),(-.089,.403),(-.078,.403),(-.074,.415),(-.027,.415),(-.024,.400),(-.014,.400),(-.011,.415)]
 tyre=turned(rotor,profile+[(-x,r) for x,r in profile[::-1]],tire,'Tire',True)
 # Inner barrel, bead lips, brake rotor, rotor cap
 turned(rotor,[(-.171,.231),(-.171,.262),(-.16,.268),(.16,.268),(.171,.262),(.171,.231)],rim,'Rim')
 cyl(rotor,(0,0,0),.088,.344,rim,.011,rx)
 cyl(rotor,(.044*side,0,0),.202,.024,steel,.004,rx)
 for s1 in [-1,1]:
  turned(rotor,[(s1*.164,.239),(s1*.164,.258),(s1*.179,.258),(s1*.179,.239)],steel,'Lip')
 cyl(rotor,(side*.18,0,0),.067,.032,bronze,.005,rx,6)
 for k in range(10):
  a=k*pi/5
  box(rotor,(side*.127,.151*cos(a),.151*sin(a)),(.049,.204,.04),rim,.009,(a+.18,0,0),'Spoke')
  if k%2==0:cyl(rotor,(side*.163,.107*cos(a),.107*sin(a)),.012,.026,steel,.002,rx,8)
 box(rotor,(side*.181,.25,0),(.009,.028,.063),paint,.002,n='Wheel index')
 return pivot,shaft,rotor,tyre
car=obj('SC 04')
pods=[]
for ax in [-1.075,1.075]:
 for side in [-1,1]:
  pods.append(wheel(car,side,ax))
  cyl(car,(side*.633,ax,.415),.066,.174,rim,.008,rx,n='Fixed knuckle')
  for dy in [-.204,.204]:rod(car,(side*.514,ax+dy,.337),(side*.709,ax,.415),.025,steel)
# Open wheel wells, explicitly inset the load-bearing body at both axles
box(car,(0,0,.206),(1.12,3.20,.116),onyx,.053,n='Floorpan')
skin=obj('Canopy lift',None,car)
loft(skin,[(-1.66,.38,.33,.49),(-1.63,.54,.26,.55),(-1.51,.578,.225,.626),(-.97,.588,.23,.69),(-.54,.59,.23,.724),(-.478,.59,.23,.722),(-.341,.831,.19,.726),(.24,.83,.19,.67),(.415,.66,.22,.64),(.47,.586,.24,.63),(.595,.58,.23,.68),(1.27,.59,.225,.633),(1.57,.536,.265,.546),(1.68,.411,.323,.468)],paint)
loft(skin,[(-.99,.25,.584,.62),(-.84,.40,.61,.791),(-.40,.50,.619,.965),(-.17,.493,.64,.995),(.22,.459,.59,.948),(.76,.345,.606,.687),(.82,.279,.59,.636)],glass,'Canopy',.72)
loft(skin,[(-.65,.22,.815,.86),(-.44,.327,.91,.974),(-.19,.336,.951,1.014),(.037,.31,.955,1.002),(.136,.283,.904,.953)],paint,'Roof',.54)
for k in [-1,1]:
 box(skin,(k*.512,0,.234),(.453,.72,.097),onyx,.04)
 for i in range(5):box(skin,(k*.736,-.251+.08*i,.429),(.058,.036,.253),rim,.012,(.27,0,0))
 box(skin,(k*.295,1.543,.532),(.30,.092,.066),onyx,.031,(.18,0,0))
 box(skin,(k*.295,1.587,.543),(.239,.016,.022),led,.007)
 box(skin,(k*.271,-1.636,.487),(.359,.039,.034),red,.014)
 box(skin,(k*.327,-1.39,.685),(.045,.144,.322),onyx,.016,(-.31,0,0))
 box(skin,(k*.612,-1.462,.857),(.037,.326,.135),paint,.018)
 for j in range(4):box(skin,(k*.241,-1.026-j*.083,.67-j*.009),(.214,.039,.026),onyx,.011)
box(skin,(0,-1.462,.837),(1.207,.23,.054),rim,.024,(-.116,0,0))
box(skin,(0,1.628,.273),(1.141,.225,.061),rim,.028)
box(skin,(0,1.656,.375),(.687,.093,.108),onyx,.04)
box(skin,(0,-1.643,.336),(.849,.077,.102),onyx,.023)
# Internal representation, visible with top moulding suppressed
for k in [-1,1]:
 cyl(car,(k*.167,-.058,.413),.138,1.19,cell,.019,ry)
 cyl(car,(k*.167,-.562,.413),.141,.116,onyx,.006,ry)
 cyl(car,(k*.167,.543,.413),.08,.038,steel,.006,ry)
 for j in [-1,1]:box(car,(k*.405,j*.193,.355),(.057,.62,.14),rim,.022)
cyl(car,(0,-1.075,.415),.149,.854,bronze,.021,rx)
for k in range(-5,6):cyl(car,(k*.056,-1.075,.415),.16,.027,rim,.005,rx)
for k in [-1,1]:cyl(car,(k*.484,-1.075,.415),.084,.124,steel,.012,rx)
box(car,(0,1.043,.383),(.971,.517,.208),onyx,.044)
box(car,(0,1.04,.512),(.827,.434,.051),cell,.011)
box(car,(0,1.04,.569),(.254,.26,.062),onyx,.009)
for k in [-1,1]:
 for j in range(-3,4):box(car,(k*.155,1.04+j*.032,.544),(.063,.018,.023),steel,.003)
 for j in range(3):box(car,(k*.294,.911+j*.113,.552),(.065,.08,.044),bronze,.004)
 rod(car,(k*.32,-.603,.45),(k*.38,-.966,.45),.021,paint if k>0 else onyx)
 rod(car,(k*.32,.48,.411),(k*.397,.89,.456),.018,paint if k>0 else onyx)
def pose(angle,travel=0):
 car.location.y=travel
 for p,shaft,r,tyre in pods:
  p.rotation_euler.z=angle if p.location.y>0 else 0
  r.rotation_euler.x=-travel/.415
 B.context.view_layer.update()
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
light('Softbox',(-3.8,2.5,5.1),4,2.4,490,(1,.87,.69))
light('Strip',(1.8,-3.3,3.7),5,.71,610,(.60,.79,1))
light('Fill',(4.6,3.25,1.85),1.2,3.5,189,(1,.93,.87))
light('Sky',(-.8,-.65,6.4),2.1,4.7,178,(.79,.89,1))
floor=box(None,(0,0,-.08),(44,44,.16),deck,0,n='Ground')
def render(name,w,h,spp):
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.render.image_settings.color_mode='RGB';s.render.image_settings.file_format='PNG'
 s.cycles.samples=spp
 s.render.filepath=str((out/(name+'.png')).resolve())
 start=time.perf_counter()
 B.ops.render.render(write_still=True)
 return round(time.perf_counter()-start,3)
def compare():
 t={}
 for j,(z,a,e,w) in enumerate([(.59,2.38,.51,4.6),(.49,.20,1.31,3.91)]):
  pose(.46*j)
  look((0,0,z),a,e,w)
  t[str(j)]=render('b'+str(j),720,720,22)
 (out/'B.json').write_text(json.dumps(t))
if 'compare' in sys.argv:compare()
if 'eevee' in sys.argv:
 s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.taa_render_samples=8
 pose(0);look((0,0,.59),2.38,.51,4.6)
 (out/'eevee.json').write_text(json.dumps(render('eevee',720,720,8)))

