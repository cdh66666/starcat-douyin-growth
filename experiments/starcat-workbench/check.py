"""Project the saved pose cage, bones, and annotated contact crops for review."""
import json,numpy as np,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
a,f,b,tip=json.loads(Path('build/wire.json').read_text())
def paint(size):return Image.new('RGB',size,'#141b22')
def label(p,x,y,t,n=24,c='#f4efdd'):
 ImageDraw.Draw(p).text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2),fill=c,anchor='lt')
def view(size,angle,m,center):
 img=paint(size);d=ImageDraw.Draw(img)
 S,C=np.sin(angle),np.cos(angle)
 mat=np.array([[C,S,0],[0,0,-1],[-S,C,0]]).T
 def project(v):return (np.asarray(v)-np.array(center))@mat*m+[size[0]/2,size[1]/2,0]
 v=project(a)[np.array(f)]
 for q in v[np.argsort(v[:,:,2].mean(1))[::-1]]:
  if q[:,0].max()<0 or q[:,0].min()>size[0] or q[:,1].max()<0 or q[:,1].min()>size[1]:continue
  d.polygon([tuple(k[:2]) for k in q],fill='#193037',outline='#629a9c')
 for u,w in project(b):
  d.line([tuple(u[:2]),tuple(w[:2])],fill='#ffb558',width=6)
  for x,y,z in (u,w):d.ellipse((x-5,y-5,x+5,y+5),fill='#fff0c1')
 return img
j=json.loads(Path('dimensions.json').read_text())
samples=json.loads(Path('contact.json').read_text())['samples']
assert len(samples)==21 and all(not r['intersections'] and r['min_z_gap_mm']>=0 for r in samples)
p=paint((1550,1190))
label(p,36,34,'工作台人物绑定检查     /     姿态 21',39)
label(p,38,102,'上半身控制网格   ·   %d 个四边面     /     骨架共 %d 根骨骼，图示为当前取景范围'%(j['body_quads'],j['bones']),24,'#91cdce')
p.paste(view((797,892),.21,118,(0,-1,-1.9)),(8,172))
p.paste(view((650,441),-.39,304,(0,0,-.28)),(858,151))
p.paste(view((650,410),.61,380,(-.53,-2.63,-4.26)),(859,658))
label(p,870,603,'面部拓扑',23)
label(p,871,1081,'右手与各指关节',23)
label(p,38,1123,'青色为绑定后的网格，金色为骨骼投影。隐藏衣饰、头发和道具以展示布线。',24)
p.save('sc-rig.jpg',quality=95,subsampling=0)
p=paint((1728,716));label(p,24,26,'同一机位   /   指尖带动星形按钮',38)
for k,(idx,n,title) in enumerate([(0,'reach','接近'),(10,'touch','接触'),(20,'press','按到底，灯环亮起')]):
 x=17+k*573
 p.paste(Image.open('sc-'+n+'.jpg'),(x,92))
 row=samples[idx]
 label(p,x,586,'%02d    %s'%(idx+1,title),29)
 label(p,x,642,'间距 %.3f mm      键程 %.2f mm'%(row['min_z_gap_mm'],row['cap_travel_mm']),23,'#91cdce')
p.save('sc-sequence.jpg',quality=95,subsampling=0)
p=paint((1288,919))
for j,n in enumerate(['front','angle']):
 p.paste(Image.open('sc-'+n+'.jpg'),(10+638*j,11))
 label(p,18+638*j,854,['正面机位','45° 机位'][j],30)
p.save('sc-portraits.jpg',quality=95,subsampling=0)
for n in ['sc-rig','sc-sequence']:
 p=Image.open(n+'.jpg');p.thumbnail((770,720));p.save('build/'+n+'.jpg',quality=91)

