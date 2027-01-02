exec(open("model.py").read().split("if 'compare'")[0])
pose(0)
deps=B.context.evaluated_depsgraph_get()
def mesh(seq,space=None):
 vs=[];fs=[]
 for o in seq:
  if o.type!='MESH':continue
  m=o.evaluated_get(deps)
  mat=(space.matrix_world.inverted()@m.matrix_world if space else m.matrix_world)
  xyz=np.zeros(3*len(m.data.vertices),'f')
  m.data.vertices.foreach_get('co',xyz)
  xyz=xyz.reshape(-1,3)@np.array(mat)[:3,:3].T+np.array(mat)[:3,3]
  m.data.calc_loop_triangles()
  idx=np.zeros(len(m.data.loop_triangles)*3,'i')
  m.data.loop_triangles.foreach_get("vertices",idx)
  fs.extend((idx.reshape(-1,3)+len(vs)).tolist())
  vs.extend(xyz.tolist())
 return np.array(vs),fs
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
rot=set(o for p,_,_,_ in pods for o in p.children_recursive)
fixed=[o for o in car.children_recursive if o not in rot]
v,f=mesh(fixed)
hull=tree(v,f)
# Test the *entire* wheel stack as one rotor against the rest of the vehicle.
# Spindle is the mating shaft and has separate alignment tests.
templates=[mesh(r.children_recursive,r) for _,_,r,_ in pods]
for x,(v0,f0) in enumerate(templates):
 assert abs(np.linalg.norm(v0[:,1:],axis=1).max()-.415)<1e-5
 assert abs(v0[:,0]).max()<.200
def slices(v,f,ax,val):
 tr=v[np.array(f)]
 low=tr[:,:,ax].min(axis=1)
 high=tr[:,:,ax].max(axis=1)
 tr=tr[(low<=val)&(high>val)]
 pts=[]
 for face in tr:
  hits=[]
  for a,b in zip(face,face[[1,2,0]]):
   if (a[ax]>val)!=(b[ax]>val):hits.append((a+(b-a)*(val-a[ax])/(b[ax]-a[ax])).tolist())
  if len(hits)==2:pts.append(hits)
 return pts
# Actual cross section, centerline through front axle
sv,sf=mesh(car.children_recursive)
(out/'section.json').write_text(json.dumps(slices(sv,sf,1,1.075001)))
stats=[]
exec('def ease'+open('drive.py').read().split('def ease')[1].split("if 'cut'")[0])

for degree in [*np.linspace(-.46,.46,25),*([None]*62)]:
 if degree is None:_,angle,travel=move(len(stats)-25)
 else:angle,travel=float(degree),0
 pose(angle,travel)
 base=car.matrix_world.inverted()
 overlaps=0;minz=100;maxz=-1;alignment=1;error=0
 for num,(pivot,shaft,r,ty) in enumerate(pods):
  v0,f0=templates[num]
  M=np.array(base@r.matrix_world)
  rv=v0@M[:3,:3].T+M[:3,3]
  clashes=hull.overlap(tree(rv,f0))
  overlaps+=len(clashes)
  minz=min(minz,rv[:,2].min());maxz=max(maxz,rv[:,2].min())
  S=np.array(base@shaft.matrix_world)
  u=S[:3,2]
  alignment=min(alignment,abs(u@M[:3,0]))
  error=max(error,np.linalg.norm(np.cross(u,M[:3,3]-S[:3,3])))
 stats.append(dict(index=len(stats),angle=round(angle,7),phase=round(-travel/.415,7),hits=overlaps,min_z_mm=round(float(minz)*50,6),max_contact_gap_mm=round(float(maxz)*50,6),axis_dot=float(alignment),axis_offset_mm=round(float(error)*50,6)))
# A concrete point in both the old rounded tread and the old chassis
x=.98-.14*cos(.40)-.36*sin(.40)
y= .985-.14*sin(.40)+.36*cos(.40)
assert x<.74 and y<1.48 and .36<.415-(.14-(.175-.064))
(out/'geometry.json').write_text(json.dumps(dict(old_witness_at_0_40_rad=[x,y,.429],mesh_faces=len(f),states=stats),indent=2))
print('max hits',max(r['hits'] for r in stats),'min_z',min(r['min_z_mm'] for r in stats),'max gap',max(r['max_contact_gap_mm'] for r in stats))
assert all(not r['hits'] and r['min_z_mm']>-.0001 and r['max_contact_gap_mm']<.004 and r['axis_dot']>.999999 and r['axis_offset_mm']<.0001 for r in stats)
