from pathlib import Path
import fitz
from fontTools.ttLib import TTFont
from fontTools import subset
base=Path('/usr/share/fonts/opentype/noto')
def col(k):return tuple(v/255 for v in bytes.fromhex(k))
sand='f6f1e9';cream='fffaf2';ink='1a2424';muted='455655';orange='91491e';gold='edb978'
D=fitz.open()
def page(bg):
 global p
 p=D.new_page(width=648,height=828)
 p.draw_rect(p.rect,fill=col(bg),color=None)
def text(x,y,msg,size=13,c=ink,bold=False):
 p.insert_text((x,y),msg,fontname=('SCB' if bold else 'SCR'),fontfile='build/'+('Bold' if bold else 'Regular')+'.otf',fontsize=size,color=col(c))
def pic(x,y,w,name):
 p.insert_image(fitz.Rect(x,y,x+w,y+w*16/9),stream=fitz.Pixmap(name).tobytes("jpeg",jpg_quality=93))
def line(x,y,w,c):p.draw_line((x,y),(x+w,y),color=col(c),width=.7)
def lines(x,y,ls,c=muted):
 for i,m in enumerate(ls): text(x,y+20*i,m,12,c)
for style in ('Bold','Regular'):
 f=TTFont(str(base/('NotoSansCJK-'+style+'.ttc')),fontNumber=2)
 opts=subset.Options();opts.retain_gids=True; sub=subset.Subsetter(options=opts);sub.populate(text=Path(__file__).read_text()+'0123456789')
 sub.subset(f);f.save('build/'+style+'.otf')
page(sand)
text(32,35,'STARCAT    /    CHARACTER STUDY                                      01     •     女主造型',11,orange,True)
line(32,50,584,'d5c4ae')
text(32,105,'星猫工作室的虚拟主持人',33,ink,True)
pic(32,136,291,'identity.png')
for i,(t,ls) in enumerate([
 ('脸与表情',['成年女性。暖棕眼、自然眉、轻眼线。','保留眼下小痣、唇纹和脸颊的细小雀斑。','闭唇浅笑，不露齿，目光先看观众。']),
 ('发型与识别点',['深棕长发半束，发尾垂到画面左侧。','同侧空心银星发夹、垂坠星形耳饰。','固定左右关系，禁止水平镜像。']),
 ('工装与场景',['米白圆领短袖，灰绿围裙，金属扣。','胸前保留星轨刺绣，口袋放笔。','木质工位、工具墙，背景适度虚化。']),
 ('摄影与光线',['竖屏平视近景，眼睛处在画面上半部。','后侧暖光勾出发丝，正面柔光保留肤质。','星形饰物与机械特写共享琥珀色高光。'])]):
 x=346;y=160+132*i
 text(x,y,t,18,ink,True)
 lines(x,y+29,ls)
 line(x,y+92,266,'d5c4ae')
text(32,697,'造型色样',14,ink,True)
for i,(v,m) in enumerate([('32241e','发色'),('efe1cd','上衣'),('87918b','围裙'),('b6b6ae','银饰'),('df9450','暖光')]):
 x=32+i*118
 p.draw_rect((x,715,x+106,737),color=None,fill=col(v))
 text(x,758,m+'   #'+v.upper(),9,muted)
text(32,799,'原创 AI 角色    /    本页肖像为唯一身份基准，色样为美术参考。',10,orange)
page(ink)
text(32,35,'STARCAT    /    PERFORMANCE                                             02     •     镜头衔接',11,gold,True)
line(32,50,584,'596564')
text(32,105,'先让她看，再让观众看见。',31,cream,True)
for j,(src,name) in enumerate([('detail/face12.png','01   对视浅笑'),('detail/face16.png','02   自然眨眼'),('detail/face33.png','03   目光下移'),('clean/35.png','04   星形键亮起')]):
 x=32+148*j
 pic(x,133,140,src)
 text(x,405,name,12,cream,True)
text(32,449,'这次的剪辑点',18,gold,True)
lines(32,478,['脸部动作持续 1.70 秒。视线向下时切到工作台，银星发夹与星形按键呼应。','镜头下降，看见回位弹簧压缩和灯环点亮。按键回弹时，镜头回到俯视角。'],sand)
line(32,522,584,'596564')
text(32,558,'星猫一分钟    /    55–65 秒',17,cream,True)
lines(32,585,['从日常困惑开始。女主用眼神指向异常，随即让出画面，让机构、剖面和结果说话。','结尾安排生活里可以验证的动作，必要时切回她的反应。每集独立。'],sand)
text(32,649,'星猫造物局 · 实用 DIY    /    15–25 秒',17,cream,True)
lines(32,676,['先展示失败，再由操作者改一个关键部件。同机位复现，观众看清前后差异。','手部操作需另做握持与接触检查。这次只验证表情和机械镜头衔接。'],sand)
line(32,725,584,'596564')
text(32,757,'逐帧验收',13,gold,True)
lines(32,782,['检查眼睑闭合、发夹边缘、耳坠漂移与唇线。人物不挡住机构，不借用真人素材或音乐。'],sand)
D.save('starcat-host-guide.pdf',garbage=4,deflate=True)
for j,p in enumerate(D):
 p.get_pixmap(matrix=fitz.Matrix(.72,.72)).save('build/guide%d.png'%j)

