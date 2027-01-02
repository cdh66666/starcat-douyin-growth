"""Starcat / Last delivery. Run in Blender 4.3, metric coordinates, Z up."""
import bpy as b,math,random,sys,os,time,json
from math import sin,cos,pi,radians
from mathutils import Vector as V
from pathlib import Path
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene; S.render.engine='CYCLES'; C=S.cycles
C.use_denoising=False;C.samples=6;C.max_bounces=2;C.diffuse_bounces=1;C.glossy_bounces=2;C.transparent_max_bounces=8
C.use_adaptive_sampling=False;C.sample_clamp_indirect=2.0;C.seed=21
S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=12
S.render.resolution_percentage=100;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('Blue hour');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.34,.46,.69,1)
S.world.node_tree.nodes['Background'].inputs[1].default_value=.54
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['test']
base='base' in args; random.seed(172);R=random.uniform
fps=18;S.render.fps=fps; S.frame_start=1;S.frame_end=252
def rgb(h):return tuple((i/255)**2.2 for i in bytes.fromhex(h))+(1,)
def mat(name,h,r=.4,m=0,light=0,bump=0):
 a=b.data.materials.new(name);a.use_nodes=True;T=a.node_tree;n=T.nodes.new;p=T.nodes.get('Principled BSDF');i=p.inputs
 a.diffuse_color=i[0].default_value=rgb(h);i['Roughness'].default_value=r;i['Metallic'].default_value=m
 if light:
  i['Emission Color'].default_value=rgb(h);i['Emission Strength'].default_value=light;a.cycles.emission_sampling='NONE'
 if bump and not base:
  t=n('ShaderNodeTexNoise');t.inputs['Scale'].default_value=bump;t.inputs['Detail'].default_value=2;T.links.new(n('ShaderNodeTexCoord').outputs['Object'],t.inputs[0])
  q=n('ShaderNodeBump');q.inputs['Strength'].default_value=.37;q.inputs['Distance'].default_value=.03/bump
  T.links.new(t.outputs[0],q.inputs['Height']);T.links.new(q.outputs[0],i['Normal'])
  u=n('ShaderNodeMapRange');u.inputs['To Min'].default_value=r-.19;u.inputs['To Max'].default_value=r+.19;T.links.new(t.outputs[0],u.inputs[0]);T.links.new(u.outputs[0],i['Roughness'])
 return a
def sheet(name,h,strength,mirror=False):
 a=mat(name,h);t=a.node_tree;n=t.nodes.new;link=t.links.new
 p=n('ShaderNodeBsdfTransparent');p.inputs[0].default_value=rgb(h) if mirror else (1,1,1,1)
 mix=n('ShaderNodeMixShader');mix.inputs[0].default_value=strength
 k=n('ShaderNodeBsdfAnisotropic') if mirror else n('ShaderNodeEmission')
 if mirror:
  k.inputs['Roughness'].default_value=.045
  fr=n('ShaderNodeFresnel');fr.inputs[0].default_value=1.67
  if not base:link(fr.outputs[0],mix.inputs[0])
 else:
  k.inputs[0].default_value=rgb(h);k.inputs[1].default_value=2
 link(p.outputs[0],mix.inputs[1]);link(k.outputs[0],mix.inputs[2]);link(mix.outputs[0],t.nodes['Material Output'].inputs[0])
 a.cycles.emission_sampling='NONE';return a
spr=mat('Spruce enamel','18464A',.31,.38,bump=145)
dk=mat('Steel blue','11252C',.27,.68);rub=mat('Seal','192129',.58,bump=188)
black=mat('Onyx display','081322',.14,.41);brass=mat('Satin champagne','E8B574',.28,.78,bump=215)
metal=mat('Titanium','9EA4A4',.29,.83);teak=mat('Cherry','99512C',.37,bump=36)
wal=mat('Warm brick','BD7546',.5,bump=90);iv=mat('Biscuit','F8E4BB',.31,.12)
orange=mat('Courier yellow','FF861D',.24,.21,bump=196)
pipe=mat('Ivory lacquer','FFEBD1',.22,.13);sill=mat('Basalt','49515A',.48,bump=68)
glass=sheet('Smoked clear glass','E6F8FB',.0,True);beam=sheet('Field visualization','FF4717',.065)
amber=mat('Gold neon','FFBC65',.26,.25,4);white=mat('Warm led','FFDB9A',.3,.1,5);cool=mat('Mint LED','6BF4F8',.22,.12,3.8)
red=mat('Detection','FF4311',.24,.1,5);leaf=[mat('Fern',x,.37) for x in ['638C54','2F674A','9ABA5C','407753']]
tiles=[mat('Terrazzo',h,.41,.09,0,53) for h in ['9A9286','888481','A29A90','928F89']]
def obj(o,ma,par,name):
 o.name=name or ma.name;o.parent=par
 if ma:o.data.materials.append(ma)
 return o
def group(name,xyz=(0,0,0),par=None):
 o=b.data.objects.new(name,None);S.collection.objects.link(o);o.location=xyz;o.parent=par;return o
def mesh(name,v,f,ma,par=None):
 d=b.data.meshes.new(name);d.from_pydata(v,[],f);d.update()
 o=b.data.objects.new(name,d);S.collection.objects.link(o);return obj(o,ma,par,name)
def bevel(o,q,segs=4):
 if q:
  for p in o.data.polygons:p.use_smooth=True
  md=o.modifiers.new('Edge glint','BEVEL');md.width=q;md.segments=segs;md.harden_normals=True
  o.modifiers.new('Planar faces','WEIGHTED_NORMAL')
 return o
faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
def box(x,y,z,w,d,h,ma,q=.004,pa=None,n='',rot=0,segs=4):
 v=[(a*w/2,c*d/2,e*h/2) for e in [-1,1] for c in [-1,1] for a in [-1,1]]
 o=mesh(n or ma.name,v,faces,ma,pa);o.location=x,y,z;o.rotation_euler.y=rot
 return bevel(o,min(q,.49*min(w,d,h)),segs)
def disk(x,y,z,r,h,ma,ax='Z',pa=None,n='',q=.003,N=36):
 b.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=h,location=(x,y,z))
 o=obj(b.context.object,ma,pa,n);o.rotation_euler=(pi/2 if ax=='Y' else 0,pi/2 if ax=='X' else 0,0)
 return bevel(o,q,3)
def ball(x,y,z,w,d,h,ma,pa=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=14,location=(x,y,z))
 o=obj(b.context.object,ma,pa,'');o.scale=(w,d,h)
 for p in o.data.polygons:p.use_smooth=True
 return o
def line(points,rad,ma,pa=None,close=False):
 d=b.data.curves.new('Sweep','CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=2;d.use_fill_caps=True
 spl=d.splines.new('POLY');spl.points.add(len(points)-1)
 for p,v in zip(spl.points,points):p.co=(*v,1)
 spl.use_cyclic_u=close;o=b.data.objects.new('Line',d);S.collection.objects.link(o);return obj(o,ma,pa,'')
def star(x,y,z,r,ma,pa=None,q=.007):
 line([(x+sin(j*pi/5)*r*(.49 if j%2 else 1),y,z+cos(j*pi/5)*r*(.49 if j%2 else 1)) for j in range(10)],q,ma,pa,True)
def label(t,x,y,z,size,ma,pa=None,space=1.18):
 d=b.data.curves.new('Engraving','FONT');d.align_x=d.align_y='CENTER';d.body=t;d.size=size;d.space_character=space;d.extrude=.0015;d.bevel_depth=.00055
 o=b.data.objects.new(t,d);S.collection.objects.link(o);o.location=x,y,z;o.rotation_euler.x=pi/2;return obj(o,ma,pa,t)
def look(o,target):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(pos,target,power,w,h,col):
 l=b.data.lights.new('Softbox','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.color=rgb(col)[:3];l.energy=power
 o=b.data.objects.new('Studio',l);S.collection.objects.link(o);o.location=pos;look(o,target);return o
light((-3,-4,5.4),(0,0,1),560,3,3.8,'FFE2BC')
light((3.6,-2.4,3),(0,0,1.4),245,1.3,3.6,'B7E7FF')
light((0,1.7,2.65),(0,1,0),265,2.7,1.6,'FFBE81')
if not base:
 light((-1.6,1,1.9),(0,.35,.4),125,1.1,1.5,'FFAE63')
 light((0,2.45,1.95),(0,2.85,1),58,2,.25,'FFCF82')
 light((0,-.36,2.18),(0,-.05,0),58,1.9,.19,'FFDEB1')
 light((-2.5,-1.2,3.75),(.7,0,1.2),235,.48,.55,'FFDBA4')
 for t in [-1,1]:
  o=box(2.4*t,-4.4,2.6,1.15,.05,4,white)
  o.visible_camera=o.visible_shadow=o.visible_diffuse=False
# Store envelope
box(0,1.45,3.62,9,3.6,.15,dk)
box(0,3.1,1.8,9,.15,3.6,wal)
box(0,0,-.118,15,15,.12,dk)
for i in range(-4,5):
 for j in range(-5,4):box(i*.81,j*.75,-.03,.806,.746,.06,tiles[(71*i+3*j+i*j)%4] if not base else tiles[0],.003)
for a in [-1,1]:
 box(a*2.41,1.6,1.8,.14,3.6,3.6,spr)
 box(a*2.34,.11,1.68,2.1,.12,3.36,spr,.012)
 box(a*1.234,.105,1.12,.122,.1,2.24,dk)
 box(a*1.018,.108,1.115,.31,.035,2.23,glass,0)
 box(a*.829,.099,1.11,.064,.066,2.22,spr)
 if not base:
  for j in range(12):box(a*(1.318+.066*j),.033,1.45,.045,.06,2.9,brass if j==0 else spr)
  box(a*1.241,-.148,1.112,.092,.094,2.225,spr,.009)
  box(a*1.21,-.20,1.112,.009,.016,2.21,brass)
  for z in [.14,2.06]:box(a*1.244,-.20,z,.1,.017,.041,brass)
box(0,.058,2.94,5,.23,1.48,spr,.02)
box(0,-.116,2.977,4,.145,.85,spr,.025)
label('S T A R C A T',.135,-.195,2.951,.237,white,space=1.05);star(-.853,-.206,2.959,.133,amber,q=.013)
if not base:
 label('M A K E R     S T U D I O',.13,-.195,2.773,.057,brass)
 for z in [2.609,3.18]:box(0,-.196,z,4,.017,.011,brass)
 for z in [2.66,3.233]:box(0,-.186,z,4,.006,.005,wal)
 for i in range(-5,6):box(0,-.068,3.43+i*.035,5,.14,.021,dk)
 for a in [-1,1]:
  for j in range(3):box(a*(1.12+j*.045),-.197,2.95,.017,.012,.145,brass,rot=.32)
# workshop inside
box(0,2.85,.41,3.6,.32,.82,dk)
box(0,2.715,.851,3.75,.59,.085,teak,.015)
if not base:
 for i in range(-3,4):
  for j in range(3):
   box(i*.495,2.654,.173+.247*j,.483,.05,.235,spr,.009)
   box(i*.495,2.613,.221+.247*j,.16,.035,.019,brass)
 for j in range(22):box(-1.72+j*.158,2.991,1.8,.149,.048,1.97,teak if j%3 else wal)
 for z in [1.48,2.09]:
  box(0,2.751,z,3.74,.49,.056,dk);box(0,2.537,z-.037,3.63,.028,.024,white)
  for t in range(11):
   x=-1.462+t*.30;h=R(.12,.31);box(x,2.734,z+.029+h/2,.263,.308,h,random.choice([spr,teak,dk,wal,iv]),.015)
   box(x,2.577,z+h*.62,.11,.012,.033,iv)
 for x in [-.92,.92]:
  disk(x,1.8,2.75,.01,1.3,dk);disk(x,1.8,2.14,.09,.2,brass)
  b.ops.mesh.primitive_cone_add(vertices=40,radius1=.241,radius2=.09,depth=.163,location=(x,1.8,2.01));obj(b.context.object,dk,None,'Pendant')
  disk(x,1.8,1.925,.227,.012,white)
 for a in [-1,1]:
  disk(a*1.223,-.55,.185,.186,.37,iv,q=.024);disk(a*1.223,-.55,.367,.179,.017,teak)
  disk(a*1.223,-.55,.321,.189,.022,brass)
  for j in range(43):
   u=R(0,6.28);l=R(.2,.74);w=R(.022,.062);k=R(.1,.345);v=[]
   for m in range(9):
    t=m/8
    for h in (-1,0,1):
     x=.041+k*t*t;y=h*w*(.06+sin(t*pi)**.69)
     v.append((a*1.223+cos(u)*x-sin(u)*y,-.55+sin(u)*x+cos(u)*y,.37+l*(1.85*t-.94*t*t)+abs(y)*.61))
   mesh('Leaves',v,[(i,i+1,i+4,i+3) for i in range(24) if i%3!=2],random.choice(leaf))
 # Tools and bench equipment against the rear wall
 for j in range(6):
  x=-.71+.134*j
  box(x,2.93,1.249,.016,.022,.239,metal)
  box(x,2.927,1.164,.054,.048,.148,orange if j in [0,1,5] else rub,.017)
  disk(x,2.932,1.359,.031,.023,brass,'Y',q=.002,N=6)
 box(-.38,2.948,1.235,.879,.015,.041,dk)
 box(.74,2.642,1.102,.749,.371,.401,iv,.032)
 box(.659,2.456,1.111,.518,.017,.321,dk)
 box(.652,2.442,1.115,.446,.013,.251,black)
 line([(.443+j*.008,2.432,1.112+.067*sin(j*.45)+.01*sin(j*1.62)) for j in range(53)],.004,cool)
 for i in range(3):disk(1.007,2.448,1.205-.101*i,.032,.047,metal,'Y')
 for j in range(4):
  box(-.75+j*.209,2.659,.979,.201,.279,.163,teak if j<2 else spr,.012)
  box(-.75+j*.209,2.511,1.004,.109,.02,.021,iv)
# Surface-mounted telescoping edges, floor rail and operator
box(0,-.042,2.323,3.52,.288,.269,dk,.027)
box(0,-.194,2.332,3.47,.024,.211,spr,.01)
box(0,-.189,2.208,3.47,.022,.014,brass)
box(0,-.089,2.155,3.43,.177,.067,metal)
box(0,-.181,2.166,3.43,.014,.036,dk)
box(0,-.183,2.144,3.43,.012,.005,white)
for a in [-1,1]:
 for i in range(5):box(a*(.708+i*.073),-.211,2.319,.042,.015,.076,dk,.004,rot=.31)
 for x in [.405,1.14]:disk(a*x,-.212,2.332,.017,.014,metal,'Y',N=8)
# Presence sensor and lenses
box(0,-.254,2.251,.564,.143,.168,dk,.039)
box(0,-.331,2.237,.50,.045,.114,black,.02)
for i in range(-3,4):
 disk(i*.061,-.356,2.248,.024,.009,metal,'Y')
 ball(i*.061,-.366,2.248,.021,.013,.021,black)
box(0,-.358,2.207,.119,.007,.01,cool)
signal=group('Detect',(0,-.364,2.21))
box(0,0,0,.165,.009,.019,red,.003,signal)
for a in [-1,1]:
 box(0,-.04+a*.047,.0006,3.46,.009,.0012,metal,0)
doors=[];tips=[]
for a in [-1,1]:
 p=group('Left' if a<0 else 'Right');doors.append(p)
 x=a*.423
 box(x,-.04,1.056,.781,.014,1.98,glass,0,p,'Safety glass')
 for j in [.022,.82]:
  box(a*j,-.04,1.057,.044,.068,2.108,spr,.005,p)
  box(a*(j+.011*a),-.077,1.06,.008,.006,2.07,brass,.001,p)
 box(x,-.04,.064,.84,.071,.121,dk,.006,p);box(x,-.04,.081,.838,.078,.018,brass,.001,p)
 box(x,-.04,2.068,.84,.071,.104,spr,.004,p)
 box(x,-.051,2.119,.27,.058,.012,metal,.002,p)
 box(x,-.051,2.102,.285,.068,.009,dk,.001,p)
 box(x,-.051,1.24,.756,.005,.03,iv,.001,p)
 box(x,-.051,1.197,.756,.005,.006,iv,0,p)
 for j in [-1,1]:line([(x+a*.015,-.054,1.36+j*.05),(x+a*.075,-.054,1.36)],.009,iv,p)
 t=group('Detected edge',(a*.023,-.083,1.054),p);tips.append(t)
 box(0,0,0,.015,.008,2.064,red,.002,t)
# Little autonomous carrier 
bot=group('Courier')
wheels=[]
box(0,0,.194,.537,.497,.167,rub,.071,bot)
for a in [-1,1]:
 for k in [-1,1]:
  w=group('Axle',(a*.269,k*.169,.124),bot);wheels.append(w)
  disk(0,0,0,.124,.084,rub,'X',w,q=.015,N=64)
  disk(.044*a,0,0,.084,.012,metal,'X',w)
  disk(.052*a,0,0,.062,.015,dk,'X',w)
  for i in range(5):
   t=2*pi*i/5
   disk(.061*a,.044*sin(t),.044*cos(t),.009,.004,brass,'X',w,N=8)
box(0,0,.335,.691,.644,.186,orange,.075,bot,segs=9)
box(0,-.323,.326,.426,.019,.081,dk,.009,bot)
for a in [-1,1]:
 box(a*.241,-.315,.331,.076,.018,.031,white,.009,bot)
 for i in range(4):box(a*.347,.09+i*.034,.333,.009,.016,.051,rub,.004,bot)
star(0,-.339,.331,.029,white,bot,.004)
box(0,0,.462,.576,.491,.094,dk,.036,bot)
head=group('Cat pod',(0,-.021,.49),bot)
box(0,0,.224,.73,.569,.47,orange,.142,head,segs=14)
box(0,-.204,.221,.668,.238,.389,dk,.116,head,segs=13)
box(0,-.224,.227,.638,.228,.346,black,.111,head,segs=14)
eyes=[]
for a in [-1,1]:
 eye=group('Blink',(a*.125,-.344,.221),head);eyes.append(eye)
 box(0,0,0,.05,.049,.11,cool,.024,eye,segs=9)
 for j in range(3):box(a*(.159+j*.019),-.34,.168,.009,.01,.022,amber,.003,head,rot=.25)
 disk(.361*a,0,.237,.105,.041,dk,'X',head)
 disk(.386*a,0,.237,.083,.014,iv,'X',head)
 def ear(size,y,d,m):
  v=[(a*(.233+size*t),y+dy,.447+size*z) for dy in [-d,d] for t,z in [(-.119,-.05),(.09,-.05),(.064,.153)]]
  o=mesh('Ear',v,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m,head);bevel(o,.021*size,5)
 ear(1,-.014,.071,orange);ear(.59,-.085,.007,iv)
line([(.039*t,-.344,.176+.012*t*t) for t in [-1,-.6,-.3,0,.3,.6,1]],.006,cool,head)
box(0,0,.465,.174,.146,.032,dk,.015,head)
box(0,0,.488,.136,.11,.032,amber,.014,head)
# Graphic guide to the near-threshold detection area. Illustrative rays, not visible in real life.
field=group('IR illustration')
for i in range(-4,5):
 x=.186*i
 line([(i*.046,-.341,2.189),(x,.293,.012)],.0025,red,field)
 for z in [0]:
  line([(x-.056,.29,.011),(x+.056,.29,.011)],.006,red,field)
for a in [-1,1]:
 mesh('Fan',[(0,-.341,2.189),(a*.18,-.341,2.189),(a*.815,.29,.011),(0,.29,.011)],[(0,1,2,3)],beam,field)
 line([(a*.814,.29,.009),(a*.814,-.344,.009),(a*.602,-.344,.009)],.008,red,field)
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def mix(t,a,c,u,v):return u+(v-u)*smooth((t-a)/(c-a))
def pose(f):
 t=(f-1)/fps
 opening=.812*(smooth((t-.22)/1.63)-.49*smooth((t-2.23)/1.57)+.49*smooth((t-7.25)/1.28)-smooth((t-11.59)/1.97))
 y=1.42-.996*smooth((t-2.37)/1.65)-2.28*smooth((t-8.71)/3.09)
 on=3.51<=t<10.87
 return t,opening,y,on
camdata=b.data.cameras.new('Lens');cam=b.data.objects.new('Dolly',camdata);S.collection.objects.link(cam);S.camera=cam;camdata.lens=58;camdata.clip_end=80
def anim(o,k,f):
 o.keyframe_insert(data_path=k,frame=f)
def motion(f,hero=False):
 t,g,y,on=pose(f)
 for a,p in zip([-1,1],doors):
  p.location.x=g*a;anim(p,'location',f)
 bot.location.y=y;anim(bot,'location',f)
 for w in wheels:w.rotation_euler.x=(1.42-y)/.124;anim(w,'rotation_euler',f)
 for eye in eyes:
  eye.scale.z=1-.89*max([max(0,1-abs(t-k)/.123) for k in [1.98,3.85,8.28,11.43]])
  anim(eye,'scale',f)
 head.rotation_euler.x=.21*smooth((t-3.68)/.62)-.21*smooth((t-7.42)/.82)
 anim(head,'rotation_euler',f)
 for o,enabled in [(field,4.45<=t<8.71),(signal,on)]+[(p,on) for p in tips]:
  for child in o.children:
   child.hide_render=not enabled;anim(child,'hide_render',f)
 if hero or t<4.22:pos=(.71-.061*t,-7.38+.181*t,1.59-.105*t);aim=(0,0,1.48-.055*t)
 elif t<5.95:pos=(.464,-1.81+.116*(t-4.22),1.84);aim=(0,-.31,2.226)
 elif t<8.81:pos=(-1.94+.3*(t-6),-4.82,2.445);aim=(0,0,1.137)
 elif t<11.54:pos=(.61+.3*(t-8.81),-3.34-.461*(t-8.81),.72);aim=(0,y,.62)
 else:pos=(-1.35+.175*(t-11.54),-7.58,2.37);aim=(0,0,1.20)
 cam.location=pos;look(cam,aim)
 anim(cam,'location',f);anim(cam,'rotation_euler',f)
def render(f,w,sp,name):
 S.frame_set(f);S.render.resolution_x=w;S.render.resolution_y=w*16//9;C.samples=sp
 S.render.filepath=str(Path(name+'.png').resolve());start=time.monotonic()
 b.ops.render.render(write_still=True)
 with open('speed.txt','a') as h:print(name,w,sp,round(time.monotonic()-start,3),file=h)
if 'export' in args:
 import numpy as np,struct
 # Store one mesh per rigid part, animated group transforms once per frame.
 for f in range(1,253):motion(f)
 for a in b.data.actions:
  for c in a.fcurves:
   for k in c.keyframe_points:k.interpolation='LINEAR'
 S.frame_set(34);S.render.resolution_x=540;S.render.resolution_y=960;C.samples=24
 S.render.filepath='//frames/';b.context.preferences.filepaths.save_version=0
 if not base:b.ops.wm.save_as_mainfile(filepath=str(Path('Starcat-Door.blend').resolve()),compress=True)
 mats=list(b.data.materials);gp=list(o for o in S.objects if o.type=='EMPTY')
 h=open('raw.bin' if base else 'scene.bin','wb')
 def integer(*a):h.write(struct.pack('<'+'i'*len(a),*a))
 def floats(a):h.write(np.asarray(a,dtype='<f').tobytes())
 integer(len(mats),len(gp)+1,252)
 for m in mats:
  sh=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
  if sh: floats([*m.diffuse_color[:3],sh.inputs['Roughness'].default_value,sh.inputs['Metallic'].default_value,sh.inputs['Emission Strength'].default_value,1 if m==glass else 2 if m==beam else 3 if m.name.startswith('Terrazzo') else 4 if m in [wal,teak] else 0])
  else:floats([1,1,1,1,0,0,0])
 dg=b.context.evaluated_depsgraph_get()
 for o in S.objects:
  if o.type not in ('MESH','CURVE','FONT') or not o.visible_camera:continue
  ev=o.evaluated_get(dg);d=ev.to_mesh();d.calc_loop_triangles()
  if len(d.loop_triangles):
   xf=o.matrix_local if o.parent else o.matrix_world
   mid=mats.index(o.data.materials[0]);ob=gp.index(o.parent)+1 if o.parent else 0
   integer(ob,mid,len(d.loop_triangles))
   pts=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',pts)
   ids=np.empty(len(d.loop_triangles)*3,'i');d.loop_triangles.foreach_get('vertices',ids)
   nx=np.empty(len(d.corner_normals)*3,'f');d.corner_normals.foreach_get('vector',nx)
   loops=np.empty_like(ids);d.loop_triangles.foreach_get('loops',loops)
   floats(pts.reshape(-1,3)[ids]@np.array(xf.to_3x3()).T+np.array(xf.translation))
   floats(nx.reshape(-1,3)[loops]@np.array(xf.to_3x3().inverted()))
  ev.to_mesh_clear()
 integer(-1)
 for f in range(1,253):
  S.frame_set(f);floats(np.array(cam.matrix_world)[:3])
  for o in gp:
   flags=[ch.hide_render for ch in o.children if ch.type!='EMPTY']
   integer(int(bool(flags) and all(flags)));floats(np.array(o.matrix_world)[:3])
 h.close()
elif 'test' in args:
 for f in [33,69,91,126,182,242]:
  motion(f);render(f,324,4,'t'+str(f))
elif 'hero' in args:
 motion(34);render(34,630,30,'A' if base else 'B')
else:
 for f in range(1,253):motion(f)
 for a in b.data.actions:
  for c in a.fcurves:
   for k in c.keyframe_points:k.interpolation='LINEAR'
 S.frame_set(34);S.render.resolution_x=540;S.render.resolution_y=960;C.samples=16
 S.render.filepath='//frames/';b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(Path('Starcat-Door.blend').resolve()),compress=True)

