"""Load saved rig. Solve actuator against evaluated weighted fingertip at all integer poses."""
import bpy as B,numpy as np,json,math,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=B.context.scene
def o(n):return B.data.objects[n]
body=o('Starcat | dressed upper body');board=o('Star switch | 34 mm');key=o('Key');spring=o('Return spring')
assert not [i for i in B.data.images if i.source=='FILE' and i.filepath]
assert len(o('Starcat | body controls').data.bones)==52
def arr(ob):
 m=ob.data
 v=np.empty(len(m.vertices)*3,'f')
 m.vertices.foreach_get('co',v)
 mat=np.array(ob.matrix_world)
 return v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
def geometry(ob):
 a=arr(ob)
 return BVHTree.FromPolygons(a,[tuple(f.vertices) for f in ob.data.polygons])
start=time.monotonic()
measure=[]
def scan(i,solve=False):
 s.frame_set(i);B.context.view_layer.update()
 dg=B.context.evaluated_depsgraph_get()
 skin=body.evaluated_get(dg)
 v=arr(skin)
 local=(v-np.array(board.location))/board.scale.z
 inrange=(abs(local[:,0])<2.35)&(abs(local[:,1])<3.3)&(local[:,2]<5.)
 pts=local[inrange]
 pt=pts[pts[:,2].argmin()]
 if solve:
  h=max(.693,min(1.094,float(pt[2])-.322-.000012))
  key.location.z=h
  key.keyframe_insert('location',frame=i)
  for j,p in enumerate(spring.data.splines[0].points):
   p.co.z=.347+(h-.378)*j/279
   p.keyframe_insert('co',frame=i)
  for n,mul in [('Amber enamel',4.9),('Light guide',6)]:
   power=B.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
   power.default_value=mul if i==21 else .035
   power.keyframe_insert('default_value',frame=i)
  return
 mesh=skin.data
 f=np.empty(len(mesh.loops),'i')
 mesh.loops.foreach_get('vertex_index',f)
 f=f.reshape(-1,4);f=f[np.any(inrange[f],axis=1)]
 idx,remap=np.unique(f,return_inverse=True)
 hand=BVHTree.FromPolygons(v[idx],remap.reshape(-1,4).tolist())
 targets=[ob for ob in board.children_recursive if ob.type=='MESH']
 hits={}
 for ob in targets:
  k=len(hand.overlap(geometry(ob.evaluated_get(dg))))
  if k:hits[ob.name]=k
 gap=(pt[2]-key.location.z-.322)*board.scale.z*100
 measure.append(dict(frame=i,min_z_gap_mm=round(float(gap),6),cap_travel_mm=round((1.094-key.location.z)*board.scale.z*100,4),intersections=hits,mesh_targets=len(targets),xy_offset_mm=round(float(np.linalg.norm(pt[:2])*23.2),3)))
 print(measure[-1],flush=True)
for i in range(1,22):scan(i,True)
for i in range(1,22):scan(i)
record=dict(samples=measure,wall_s=round(time.monotonic()-start,2),scope='Evaluated hand surface in switch volume vs board mesh components (excludes helix curve). Integer poses, no continuous-time guarantee.')
Path('contact.json').write_text(json.dumps(record,indent=2))
B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(Path('Starcat-Contact.blend').resolve()),compress=True)

