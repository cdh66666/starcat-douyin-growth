"""Check the saved rig, evaluated mesh envelopes and floor contact in Blender 4.3."""
import bpy as b, numpy as np, json, math
from mathutils import Vector
from pathlib import Path
S=b.context.scene;O=b.data.objects
assert len(b.data.libraries)==0 and S.frame_end==252
S.frame_set(1)
dg=b.context.evaluated_depsgraph_get()
def bounds(o):
 a=o.evaluated_get(dg)
 d=a.to_mesh();p=np.array([a.matrix_world@v.co for v in d.vertices]);a.to_mesh_clear()
 return np.stack([p.min(0),p.max(0)])
def combine(os):
 a=np.array([bounds(o) for o in os if o.type in ('MESH','CURVE','FONT')])
 return np.stack([a[:,0].min(0),a[:,1].max(0)])
left,right,bot,head=[O[k] for k in ['Left','Right','Courier','Cat pod']]
doors=[left,right]; axle=[o for o in bot.children if o.name.startswith('Axle')]
assert len(axle)==4
wheels=[max(o.children,key=lambda a:a.dimensions.z) for o in axle]
static=[o for o in S.objects if o.parent is None and o.type in ('MESH','FONT','CURVE')]
db=np.array([combine(o.children_recursive) for o in doors])
# exclude trim above the door (track carriage goes up inside its housing) from jamb clearance
posts=[o for o in static if .985<abs(o.location.x)<1.75 and 0<o.location.z<2.115 and o.location.y<.5]
pillars=np.array([bounds(o) for o in posts])
fixedbot=combine([o for o in bot.children if o.type=='MESH']+sum([list(w.children) for w in axle],[]))-np.array(bot.location)
headpts=[]
for o in head.children_recursive:
 if o.type not in ('MESH','CURVE','FONT'):continue
 a=o.evaluated_get(dg)
 d=a.to_mesh();headpts.extend([head.matrix_world.inverted()@a.matrix_world@v.co for v in d.vertices]);a.to_mesh_clear()
headpts=np.array(headpts)
def clearance(a,q):
 gap=np.maximum(a[0]-q[...,1,:],q[...,0,:]-a[1])
 return np.maximum(0,gap).astype(float).__pow__(2).sum(-1)**.5
data=[];sample={}
for f in range(1,253):
 S.frame_set(f)
 doorbox=db+np.array([list(o.location) for o in doors])[:,None,:]
 assert abs(left.location.x+right.location.x)<1e-6
 assert doorbox[1,0,0]>=-1e-6,(f,doorbox,[(o.name,bounds(o)[0,0]) for o in right.children_recursive if o.type!="EMPTY"])
 hp=headpts@np.array(head.matrix_world.to_3x3()).T+np.array(head.matrix_world.translation)
 cart=fixedbot+np.array(bot.location)
 cart[0]=np.minimum(cart[0],hp.min(0));cart[1]=np.maximum(cart[1],hp.max(0))
 sep=clearance(cart,doorbox).min()
 side=min(clearance(a,pillars).min() for a in doorbox)
 # Every rim has a 124 mm radius. Rolling check uses the joint rather than polygon sampling.
 err=max(abs(w.matrix_world.translation.z-.124) for w in axle)
 slip=max(abs(w.rotation_euler.x*.124+bot.location.y-1.42) for w in axle)
 assert sep>.001 and side>.001 and max(err,slip)<.00001,(f,sep,side,err,slip)
 light=not O['Detect'].children[0].hide_render
 data.append([sep,side,err,slip])
 if f in [1,34,65,70,88,125,155,183,208,252]:
  sample[f]=dict(gap_mm=round(2000*right.location.x,2),bot_y_mm=round(bot.location.y*1000,2),presence_led=light,clearance_mm=round(float(sep*1000),2),wheel_vertex_clearance_mm=round(min(bounds(w)[0,2] for w in wheels)*1000,4))
d=np.array(data)*1000
r=dict(frames=len(d),blender=b.app.version_string,parts=len(S.objects),min_cart_to_leaf_envelope_mm=d[:,0].min(),min_leaf_to_side_trim_mm=d[:,1].min(),max_radius_floor_error_mm=d[:,2].max(),max_path_rotation_error_mm=d[:,3].max(),samples=sample)
Path('clearance.json').write_text(json.dumps(r,indent=2)+'\n')
print('GEOMETRY',list(r.items())[:-1])

