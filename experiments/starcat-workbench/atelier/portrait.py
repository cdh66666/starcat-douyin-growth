"""Starcat look development, deterministic in-place detail on the saved Blender scene."""
from pathlib import Path
import sys,time,math,bpy as B,numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi
rng=np.random.default_rng(415)
s=B.context.scene
s.frame_set(21)
O=B.data.objects;M=B.data.materials
H=O['Head accessories'];body=O['Starcat | dressed upper body']
def obj(n,data):
 o=O.new(n,data);s.collection.objects.link(o);o.parent=H
 return o
def prop(m):return m.node_tree.nodes['Principled BSDF'].inputs
def mat(n,c,r=.4):
 m=M.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=prop(m);p['Base Color'].default_value=(*c,1);p['Roughness'].default_value=r
 return m
def mesh(n,v,f,m,cols=None):
 d=B.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
 d.materials.append(m);d.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 if cols is not None:
  a=d.color_attributes.new('Fiber','FLOAT_COLOR','POINT')
  a.data.foreach_set('color',np.c_[cols,np.ones(len(cols))].astype('f').ravel())
 return obj(n,d)
def strands(n,pts,radii,m):
 g=B.data.hair_curves.new(n);g.add_curves([len(p) for p in pts])
 v=np.concatenate(pts).astype('f')
 g.attributes['position'].data.foreach_set('vector',v.ravel())
 r=g.attributes.get('radius') or g.attributes.new('radius','FLOAT','POINT')
 r.data.foreach_set('value',np.concatenate(radii).astype('f'))
 g.materials.append(m);g.update_tag()
 return obj(n,g)
def hide(o):o.hide_render=True;o.hide_set(True)
def xyz(q):
 p=np.empty(3*len(q),'f');q.foreach_get('co',p);return p.reshape(-1,3)
def sat(x):return np.clip(x,0,1)
# Adjust only local facial coordinates. Preserve shape-key deltas and all rig weights.
base=xyz(body.data.vertices)
x,y,z=base.T;u=abs(x)
face=sat((.19-y)*3.3)*sat((z+1.13)*10)
def spot(a,b,w,h):return np.exp(-((u-a)/w)**2-((z-b)/h)**2)*face
shift=np.zeros_like(base)
shift[:,0]=-x*.066*spot(.424,-.784,.26,.265)+np.sign(x)*.012*spot(.196,-.556,.119,.096)
shift[:,1]=.012*spot(.11,-.398,.068,.055)-.025*spot(.345,-.24,.242,.196)
shift[:,2]=.024*spot(.217,-.56,.107,.129)+.012*spot(.387,-.145,.22,.19)
shift[:,2]+=.009*spot(.29,-.056,.12,.034)
shift[:,2]+=.013*spot(.085,-.685,.161,.065)
shift[:,2]+=.041*spot(.118,-1.013,.36,.18)-.009*spot(.018,-.543,.181,.067)
shift[:,1]-=.012*spot(.06,-.68,.175,.027)
for key in body.data.shape_keys.key_blocks:
 key.data.foreach_set('co',(xyz(key.data)+shift).astype('f').flatten())
body.data.vertices.foreach_set('co',(base+shift).astype('f').flatten())
body.data.update()
# Painted vertex pigmentation plus separate procedural pore and roughness scales
a=body.data.color_attributes['Pigment'];cc=np.ones((len(base),4),'f');a.data.foreach_get('color',cc.reshape(-1))
def tint(c,w):
 k=sat(w)[:,None];cc[:,:3]=cc[:,:3]*(1-k)+np.array(c)*k
tint((.66,.24,.195),.44*spot(.365,-.187,.17,.118))
tint((.51,.212,.148),.39*spot(.257,-.065,.195,.063))
tint((.26,.092,.051),.52*spot(.31,.067,.139,.048))
tint((.607,.120,.121),.85*spot(.067,-.674,.152,.035))
tint((.59,.395,.315),.48*spot(.101,-.774,.19,.083))
tint((.54,.248,.176),.57*spot(.078,-.41,.071,.048))
a.data.foreach_set('color',cc.ravel())
skin=M['Skin | warm studio'];n=skin.node_tree;p=prop(skin)
p['Subsurface Weight'].default_value=.31;p['Subsurface Scale'].default_value=.017
p['Specular IOR Level'].default_value=.347;p['Coat Weight'].default_value=.012
def connect(out,ip):n.links.new(out,ip)
def noise(scale):
 t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=3.7
 t.inputs['Roughness'].default_value=.64;connect(coord,t.inputs[0]);return t.outputs[0]
coord=n.nodes.new('ShaderNodeTexCoord').outputs['Object']
micro=noise(178);meso=noise(42);broad=noise(12)
def ramp(q,a,b,minpos=.21,maxpos=.79):
 t=n.nodes.new('ShaderNodeValToRGB');connect(q,t.inputs[0])
 for e,c,x in zip(t.color_ramp.elements,[a,b],[minpos,maxpos]):e.color=(*c,1);e.position=x
 return t.outputs[0]
def mult(q,v):
 t=n.nodes.new('ShaderNodeMixRGB');t.blend_type='MULTIPLY';t.inputs[0].default_value=1
 connect(q,t.inputs[1]);connect(v,t.inputs[2]);return t.outputs[0]
cc0=p['Base Color'].links[0].from_socket
q=mult(cc0,ramp(broad,(.917,.851,.808),(1.03,1.07,1.081)))
q=mult(q,ramp(meso,(.87,.797,.773),(1.087,1.075,1.03)))
connect(q,p['Base Color']);connect(ramp(meso,(.365,)*3,(.55,)*3),p['Roughness'])
bump=n.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.0026
connect(micro,bump.inputs['Height']);connect(bump.outputs[0],p['Normal'])
# Evaluate the current face in the local head space to fit brows and both lid margins.
B.context.view_layer.update();e=body.evaluated_get(B.context.evaluated_depsgraph_get())
m=np.array(H.matrix_world.inverted()@e.matrix_world)
v=xyz(e.data.vertices)@m[:3,:3].T+m[:3,3];f=np.empty(len(e.data.loops),'i')
e.data.loops.foreach_get('vertex_index',f)
f=f.reshape(-1,4);f=f[(v[f[:,0],2]>-1.12)&(v[f[:,0],1]<.42)]
tree=BVHTree.FromPolygons(v,f.tolist())
def surface(x,z):
 h=tree.ray_cast((x,-.8,z),(0,1,0))[0]
 return h.y if h else .5

# Eye: two independent curved layers. Stroma follows pupil, limbus and sclera with recessed central pupil.
for o in list(O):
 if o.name.startswith('Iris and cornea') or o.name in ('Lid line and lashes','Hand groomed brows'):hide(o)
iris=mat('Pigmented iris and limbus',(.08,.03,.01),.54)
n=iris.node_tree;vc=n.nodes.new('ShaderNodeVertexColor');vc.layer_name='Fiber'
connect(vc.outputs[0],prop(iris)['Base Color']);prop(iris)['Specular IOR Level'].default_value=.09
cornea=mat('Tear film | Fresnel 1.376',(.6,.6,.6))
n=cornea.node_tree
T=n.nodes.new('ShaderNodeBsdfTransparent');T.inputs[0].default_value=(1,1,1,1)
gl=n.nodes.new('ShaderNodeBsdfAnisotropic');gl.inputs['Roughness'].default_value=.071
mx=n.nodes.new('ShaderNodeMixShader');fr=n.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.376
connect(fr.outputs[0],mx.inputs[0]);connect(T.outputs[0],mx.inputs[1]);connect(gl.outputs[0],mx.inputs[2]);connect(mx.outputs[0],n.nodes['Material Output'].inputs[0])
lash=mat('Coffee | lash',(.012,.005,.004),.51)
brow=mat('Fine brow',(.065,.033,.024),.66)
wet=mat('Tear line',(.49,.271,.187),.125)
lid=mat('Umber',(.055,.015,.009),.46)
def stroke(n,points,r,ma):
 d=B.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=1;d.bevel_resolution=1;d.resolution_u=3
 d.materials.append(ma);p=d.splines.new('NURBS');p.points.add(len(points)-1);p.order_u=4;p.use_endpoint_u=True
 for a,w,b in zip(points,r,p.points):b.co=(*a,1);b.radius=w
 obj(n,d)
for side in [-1,1]:
 center=V((.277*side,0,-.003))
 rot=V((0,-1,0)).rotation_difference(V((.030-.023*side,-1,.025))).to_matrix()
 for coat in (0,1):
  v=[];cs=[];f=[];N=180
  angles=[.001,.09,.151,.169,.18,.183,.198,.22,.245,.276,.30,.335,.357,.38,.39,.40,.414,.425,.43,.445,.467,.50,.55,.615,.687,.796,.94,1.14,1.37,1.7,2.1,2.6,3.14]
  for j,t in enumerate(angles):
   for i in range(N):
    a=i*pi*2/N
    r=.141*sin(t)
    b=.135*cos(t)
    if coat:b+=.0018+.007*max(0,1-(t/.50)**2)**2
    else:b-=.004*(1-sat((t-.17)*58))
    v.append(center+rot@V((r*cos(a),-b,r*sin(a))))
    if j:
     l=(j-1)*N+i;u=(j-1)*N+(i+1)%N;f.append((l,l+N,u+N,u))
    col=np.array([.65,.568,.515])*(1-.43*sat(sin(a)*1.51))
    if t<.184:col=np.array([.003,.001,.0007])
    elif t<.412:
     val=(.69+.16*cos(36*a)+.17*sin(83*a)+.15*sin(13*a+t*19)+rng.random()*.33)*(1-.5*sin(a))
     col=np.array([.081,.036,.015])*val
    elif t<.438:col=(.029,.012,.008)
    elif t<.466:col=(.083,.044,.024)
    cs.append(col)
  o=mesh('Optical dome' if coat else 'Brown stroma',v,f,cornea if coat else iris,None if coat else cs)
  if coat:o.visible_shadow=False
 # fitted waterlines
 X=np.linspace(.169,.389,55);lidpts=[[],[]]
 for x0 in X:
  x=side*x0
  vals=np.linspace(-.073,.077,106)
  bulge=.136**2-((x0-.277)*.96)**2-(vals+.003)**2
  gap=[k for k,z in enumerate(vals) if bulge[k]>0 and surface(x,z)>-math.sqrt(bulge[k])+.002]
  if not gap:continue
  for j,k in enumerate((max(gap),min(gap))):
   z=vals[max(0,min(105,k+(2 if not j else -2)))];y=min(-math.sqrt(max(0,bulge[k])),surface(x,z))
   lidpts[j].append((x,y-.002,z))
 for j,pts in enumerate(lidpts):
  print('lid',side,j,len(pts),pts[::18],flush=True)
  if len(pts)<6:continue
  U=np.linspace(0,1,len(pts));stroke('Upper margin' if not j else 'Waterline',pts, (.001+.0053*U if not j else .0021*np.sin(pi*U)**.38),lid if not j else wet)
  paths=[];rads=[]
  for i in range(76 if not j else 38):
   t=rng.uniform(.02,.99);pt=np.array([np.interp(t,U,q) for q in np.array(pts).T])
   l=(.057+.040*t)*rng.uniform(.78,1.13)*(.56 if j else 1)
   a=side*(t-.28+rng.normal(0,.085));sg=-1 if j else 1
   paths.append([pt,pt+l*np.array([a*.21,-.35,.04*sg]),pt+l*np.array([a*.53,-.68,.21*sg]),pt+l*np.array([a,-.776,.65*sg])])
   rads.append(np.array([.00132,.00113,.00068,.000035])*(.56 if j else 1))
  strands('Curled lashes',paths,rads,lash)
 paths=[];rads=[]
 for i in range(193):
  t=rng.uniform(0,.95);q=[];dz=rng.normal(0,.0124)*(1-.51*t)
  for k in range(4):
   u=t+.035*k;x=side*(.122+.367*u);z=.123+.029*sin(2.95*u)-.041*u**4+dz+(.009*(k-1.4))*(1-t)
   q.append((x,surface(x,z)-.0045,z))
  paths.append(q);rads.append(np.array([.00115,.00114,.00086,.00007])*min(1,.36+t*5))
 strands('Feathered eyebrows',paths,rads,brow)

# Replace coarse swept locks with deterministic children of existing guides.
o=O['Side part | locks'];hide(o)
hair=mat('Espresso fine fibers',(.028,.011,.006),.41)
n=hair.node_tree
info=n.nodes.new('ShaderNodeHairInfo')
connect(ramp(info.outputs['Random'],(.008,.003,.0015),(.084,.039,.022),0.,1.),prop(hair)['Base Color'])
prop(hair)['Anisotropic'].default_value=.35
prop(hair)['Specular IOR Level'].default_value=.29
groom=[];width=[]
for p in o.data.splines:
 a=np.array([q.co[:3] for q in p.points])
 if a[-1,2]>-.49:continue
 length=np.linalg.norm(np.diff(a,axis=0),axis=1).sum()
 for i in range(4 if a[-1,2]<-2 else 3):
  q=a.copy()
  w=.00158 if i==0 else rng.uniform(.00036,.00086)
  q+=rng.normal(size=a.shape)*(.011 if i else .004)
  if q[-1,2]<-3.6:q[-1,2]+=rng.uniform(-.24,.31)
  q[1:-1,0]+=rng.uniform(-.014,.014)
  groom.append(q);width.append(np.interp(np.linspace(0,1,len(q)),[0,.11,.70,.89,1],[.65,1,1,.55,.02])*w)
# irregular backlit wisps soften outline
for side in [-1,1]:
 for i in range(57):
  j=rng.uniform(-.03,.16);a=rng.uniform(-.1,.17)
  q=np.array([[.06,.38,.994],[.159*side,.15,1.123+j],[.449*side,.1+a,.942+j],[.739*side,.129+a,.633+j],[.78*side,.179+a,.356],[.75*side,.313+a,.125],[.717*side,.525,-.156]])
  q+=rng.normal(0,.046,q.shape)
  groom.append(q);width.append(np.linspace(.00068,.000035,len(q)))
strands('Studio fine groom',groom,width,hair)
for o in [O['Window'],O['Bounce'],O['Setting sun'],O['Hairlight']]:
 if o.name=='Window':o.data.energy=311;o.location.z=2.43
 if o.name=='Bounce':o.data.energy=94
 if o.name=='Setting sun':o.data.energy=1290;o.location=(-2.6,2.65,2.13)
 if o.name=='Hairlight':o.data.energy=519
s.world.node_tree.nodes['Background'].inputs[1].default_value=.178
a=B.data.lights.new('Catchlight','AREA');a.size=.525;a.energy=33;a.color=(1,.946,.843)
o=O.new('Eye softbox',a);s.collection.objects.link(o);o.location=(-.78,-3.30,.648);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=5
s.cycles.sample_clamp_direct=10
s.cycles.sample_clamp_indirect=2
s.cycles.curve_shape='RIBBONS'

# Lower-contrast reflected panes in the two optical domes, hidden from direct rays.
pane=mat('Softbox reflection',(.96,.94,.83))
prop(pane)['Emission Color'].default_value=(1,.96,.9,1)
prop(pane)['Emission Strength'].default_value=32
for xx,zz,w,h in [(-.77,.452,.19,.201),(-.578,.453,.057,.201),(.794,.262,.113,.113)]:
 o=mesh('Studio card',[(xx+u*w,-2,zz+v*h) for u,v in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]],[(0,1,2,3)],pane)
 o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=o.visible_volume_scatter=False
pane.cycles.emission_sampling='NONE'
# Low contrast pigment flecks on the cheekbones, fitted by local ray cast
fleck=mat('Sun speckle',(.416,.186,.111),.61)
v=[];f=[]
for side in (-1,1):
 for j in range(55):
  x=rng.uniform(.07,.48)*side;z=rng.normal(-.199,.056)
  y=surface(x,z)
  if y>0 or z>-.107:continue
  rad=rng.uniform(.00092,.00368)
  n=len(v);f.append(tuple(range(n,n+8)))
  for k in range(8):
   u=x+rad*cos(k*pi/4);r=z+rad*.76*sin(k*pi/4)
   v.append((u,surface(u,r)-.00019,r))
mesh('Freckles',v,f,fleck)
# Additional flyaways near the part. Keep the silver clip readable.
for ob in H.children:
 if ob.type=='MESH' and ob.location.x<-.46 and .38<ob.location.z<.611 and ob.data.materials and ob.data.materials[0].name.startswith('Silver trim'):
  ob.location.y-=.058

def shot(tag,cam,w,h,count):
 s.camera=O[cam];s.camera.data.dof.aperture_fstop=1.34
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.cycles.samples=count
 s.render.filepath=str(Path('build/'+tag+'.png').resolve())
 start=time.monotonic()
 B.ops.render.render(write_still=True)
 with open('look-seconds.txt','a') as f:print(tag,round(time.monotonic()-start,3),file=f)
A='02 | Front';C='03 | Three quarter'
O[A].data.dof.aperture_fstop=O[C].data.dof.aperture_fstop=1.34
if 'quick' in sys.argv:
 shot('tryA',A,405,525,9)
 shot('tryC',C,405,525,8)
else:
 s.camera=O[A];s.render.resolution_x=630;s.render.resolution_y=816;s.render.resolution_percentage=100
 s.cycles.samples=34;s.render.filepath='//review/'
 B.context.preferences.filepaths.save_version=0
 B.ops.wm.save_as_mainfile(filepath=str(Path('Starcat-Atelier.blend').resolve()),compress=True)
 shot('iris',A,630,816,43)
 shot('temple',C,630,816,38)

