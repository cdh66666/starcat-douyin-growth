import bpy as B
from pathlib import Path
import hashlib,json
s=B.context.scene
assert s.frame_end==21 and s.camera.name.startswith("01")
assert len(B.data.objects['Starcat | body controls'].data.bones)==52
assert len([ob for ob in s.objects if ob.type=='CAMERA'])>=4
assert not [im for im in B.data.images if im.filepath]
assert not [o for o in s.objects if o.library]
positions=[]
for i in range(1,22):
 s.frame_set(i)
 positions.append(round(B.data.objects['Key'].location.z,6))
assert all(u>=v for u,v in zip(positions,positions[1:]))
assert abs(positions[0]-1.094)<1e-5 and abs(positions[-1]-.693)<1e-5
files=['Starcat-Workbench.blend','sc-workshop.jpg','sc-portraits.jpg','sc-sequence.jpg','sc-rig.jpg']
q=dict(key_z_local=positions,frames_checked=21,blender=B.app.version_string,external_images=0,sha256={n:hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in files})
Path('readback.json').write_text(json.dumps(q,indent=2))
print(q)

