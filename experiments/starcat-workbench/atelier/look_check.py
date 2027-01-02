"""Put old and current render outputs side-by-side without changing their pixels."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
p=Path('..') if Path('../sc-front.jpg').exists() else Path('.')
im=Image.new('RGB',(1316,1820),'#11191d')
d=ImageDraw.Draw(im)
def text(x,y,m,s,col):
 d.text((x,y),m,fill=col,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',s,index=2),anchor='lt')
text(20,22,'星猫   /   女主三维材质与造型测试',36,'#f4e7d2')
text(20,85,'原版',26,'#b8c4c6');text(665,85,'精修版',26,'#edbd74')
for y,a,b in [(128,'sc-front.jpg','sc-iris.jpg'),(966,'sc-angle.jpg','sc-temple.jpg')]:
 for x,f in [(20,p/a),(666,Path(b))]:
  u=Image.open(f);assert u.size==(630,816)
  im.paste(u,(x,y))
im.save('Starcat-Look-AB.jpg',quality=97,subsampling=0)
q=json.loads(Path('look-readback.json').read_text())
assert len(q['contact_gap_mm'])==21 and q['external_images']==0 and q['bones']==52
q['seconds']={j:float(t) for j,t in [v.split() for v in Path('look-seconds.txt').read_text().splitlines()]}
q['samples_max']={'iris':43,'temple':38,'old_front':22,'old_angle':21}
q['sha256']={n:hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in ['sc-iris.jpg','sc-temple.jpg','Starcat-Atelier.blend','Starcat-Look-AB.jpg']}
Path('look-qa.json').write_text(json.dumps(q,indent=2)+'\n')
print(q['seconds'])

