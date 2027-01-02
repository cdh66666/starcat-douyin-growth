"""Open Starcat-Atelier.blend and check the actual saved assets, both cameras, and 21 actuator poses."""
import bpy as b,json
from pathlib import Path
import numpy as np
s=b.context.scene
O=b.data.objects
head=O['Head accessories']
assert not [i for i in b.data.images if i.filepath] and not b.data.libraries
cam={}
for n in ('02 | Front','03 | Three quarter'):
 o=O[n]
 cam[n]=dict(matrix=[list(row) for row in o.matrix_world],lens=o.data.lens,fstop=o.data.dof.aperture_fstop)
assert len(O['Starcat | body controls'].data.bones)==52
assert len([o for o in O if o.name.startswith('Optical dome')])==2
assert len([o for o in O if o.name.startswith('Brown stroma')])==2
assert not O['Studio fine groom'].hide_render
rays=len(O['Studio fine groom'].data.curves)
assert rays>3500
expected=json.loads(Path('../contact.json' if Path('../contact.json').exists() else 'contact.json').read_text())['samples']
gaps=[]
for r in expected:
 s.frame_set(r['frame'])
 dg=b.context.evaluated_depsgraph_get()
 o=O['Starcat | dressed upper body'].evaluated_get(dg)
 a=np.empty(3*len(o.data.vertices),'f')
 o.data.vertices.foreach_get('co',a)
 matrix=np.array(O['Star switch | 34 mm'].matrix_world.inverted()@o.matrix_world)
 v=a.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3]
 pos=v[(abs(v[:,0])<2.35)&(abs(v[:,1])<3.3)&(v[:,2]<5.)]
 gap=(pos[:,2].min()-O['Key'].location.z-.322)*23.2
 assert abs(gap-r['min_z_gap_mm'])<.0001 and gap>=0,(gap,r)
 gaps.append(round(float(gap),6))
q=dict(version=b.app.version_string,external_images=0,head_fibers=rays,bones=52,contact_gap_mm=gaps,views=cam)
Path('look-readback.json').write_text(json.dumps(q,indent=2)+'\n')
print(rays,min(gaps),max(gaps))

