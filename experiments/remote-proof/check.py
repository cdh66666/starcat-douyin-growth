from pathlib import Path
import numpy as np,subprocess as sp,json,hashlib
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
b=Path("build")
get=lambda k:json.loads((b/(k+".json")).read_text())
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)
white='#f4f7fc';gold='#ffc073';cyan='#65e0ec';grey='#b9c9da';dark='#0b111b'
def page(w,h):
 global im,d
 im=Image.new('RGB',(w,h),dark);d=ImageDraw.Draw(im)
def label(x,y,s,n=26,c=white):
 d.text((x,y),s,font=font(n),fill=c,anchor='lt')
def image(name,x,y,w):
 v=Image.open(b/(name+'.png')).convert('RGB')
 im.paste(v.resize((w,round(v.height*w/v.width)),Image.Resampling.LANCZOS),(x,y))
def export(name):
 im.save(name+'.jpg',quality=92,subsampling=0)
 im.resize((540,round(im.height*540/im.width))).save(b/(name+'-small.jpg'))
A=get('A');B=get('B');E=get('eevee')
page(1360,2010)
label(40,38,'星猫一分钟     /     同机位装配测试',30,cyan)
label(40,94,'前轮打满，轮胎会蹭到底盘吗？',52)
for i,(desc,y) in enumerate([('01   直行姿态',191),('02   前轮转向 26.36°',930)]):
 label(40,y,desc+'    ·    旧版 Embree',29,grey)
 label(690,y,'新版 Cycles     /     开放式轮拱',29,gold)
 image('a'+str(i),40,y+53,630);image('b'+str(i),690,y+53,630)
label(40,1653,'旧版问题',28,gold)
label(40,1707,'轮胎外轮廓进入底盘。圆柱基向量也有误，转向后网格退化。',30)
label(40,1762,'新版前轮、轮毂与短轴共用转向支点，胎面绕短轴转动。',30)
label(40,1842,'同焦距、视角与目标点。模型和布光也有变化，不能单独归因渲染器。',25,grey)
label(40,1904,'两帧用时   A   %.2f / %.2f 秒      B   %.2f / %.2f 秒     ·     720 × 720'%(A[0],A[1],B['0'],B['1']),26,cyan)
export('compare')
page(1360,996)
label(40,34,'同一辆新车   /   同一镜头与灯光',42)
label(40,119,'EEVEE     8 样本    %.2f 秒'%E,30,grey)
label(690,119,'Cycles     22 样本    %.2f 秒'%B['0'],30,gold)
image('eevee',40,175,630);image('b0',690,175,630)
label(40,845,'本机首帧实测，包含初始化。两组样本数不同，运行时有并发任务。',27,grey)
label(40,905,'本次选择 Cycles，重点看轮胎贴地阴影、轮毂反光与车身边缘。',27)
export('engines')
stats=get('geometry');states=stats['states']
assert len(states)==87 and not any(r['hits'] for r in states)
race=get('race')
for i,row in enumerate(race):
 assert abs(states[25+i]['angle']-row[1])<1e-6
 assert abs(states[25+i]['phase']+row[2]/.415)<1e-5
assert len(race)==62
page(1500,2020)
label(44,42,'星猫  SC 04    /    车轮装配检查',33,cyan)
label(44,111,'87 个姿态，轮组与车身网格交叉 0 次',53)
label(44,202,'01    前轴横剖面   ·   直行位置   ·   由 Blender 求值后的三角面求交',30,grey)
d.line((55,756,1445,756),fill=cyan,width=3)
for pts in get('section'):
 def cv(v):return (round(750+v[0]*550),round(756-v[2]*550))
 d.line([cv(v) for v in pts],fill=gold if abs(pts[0][0])>.805 else grey,width=2)
d.line((55,528,1445,528),fill=cyan,width=1)
label(68,786,'地面  Z = 0',28,cyan)
label(550,786,'轮心高度 20.75 mm    /    胎面半径 20.75 mm',27)
label(44,894,'02    前轮的两个转向极限   ·   俯视轮廓包络',30,grey)
for i,sign in enumerate([-1,1]):
 x=380+740*i
 theta=sign*.46
 d.rounded_rectangle((x-132,984,x+132,1332),radius=22,fill='#354757')
 for j in [-1,1]:
  a=x+162*j
  cx=a+j*67.5*np.cos(theta);cy=1156-j*67.5*np.sin(theta)
  verts=[(cx+u*np.cos(theta)-v*np.sin(theta),cy-u*np.sin(theta)-v*np.cos(theta)) for u,v in [(-40,-93),(40,-93),(40,93),(-40,93)]]
  d.polygon(verts,fill='#33291f',outline=gold,width=4)
  d.line((a,1156,cx,cy),fill=cyan,width=6)
  d.ellipse((a-7,1149,a+7,1163),fill=white)
 label(x-84,1374,'%+.2f°'%(sign*26.36),31,cyan)
label(44,1468,'03    受检动作   ·   去壳行驶段的首、中、尾帧',29,grey)
for j,i in enumerate([0,31,61]):
 im.paste(Image.open(b/('car%02d.png'%i)).crop((0,212,450,524)).convert('RGB'),(44+j*480,1521))
label(44,1870,'62 帧实际姿态 + 25 个转角。轮胎最低点离地最大 0.002754 mm，轴线偏差 < 0.0001 mm。',25,white)
label(44,1930,'检查四个旋转轮组与固定车体，不含轴毂配合面、制造公差和动态受力。俯视图为简化示意。',24,grey)
export('geometry')
probe=json.loads(sp.check_output('ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,nb_frames,duration -of json proof.mp4'.split()))
assert len(probe['streams'])==1 and probe['streams'][0]['codec_name']=='h264'
a=np.frombuffer(sp.check_output('ffmpeg -loglevel error -i proof.mp4 -vf scale=225:400 -f rawvideo -pix_fmt rgb24 -'.split()),np.uint8).reshape(196,400,225,3)
assert a.std((1,2,3)).min()>12
sheet=Image.new('RGB',(900,1200))
for j,k in enumerate([0,32,54,72,83,95,117,133,134,149,170,195]):sheet.paste(Image.fromarray(a[k]),(225*(j%4),400*(j//4)))
sheet.save('build/film.jpg',quality=93)
stats.update(probe=probe,timing=dict(Embree=A,Cycles=B,EEVEE=E,desk=get('desk'),cut=get('cut')[0],motion=round(sum(r[-1] for r in race),3),encode=get('encode')),hashes={})
for f in ['geometry.jpg','engines.jpg','compare.jpg','proof.mp4']:
 raw=Path(f).read_bytes()
 stats['hashes'][f]=[len(raw),hashlib.sha256(raw).hexdigest()]
Path('QA.json').write_text(json.dumps(stats,indent=2))
print(probe,stats['timing'])

