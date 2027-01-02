from pathlib import Path
import subprocess as sp,os,time,json
from PIL import Image,ImageFont,ImageDraw
import numpy as np
src=Path(os.getenv('STAGE','../../../episodes/hex-pocket/stage.cpp')).read_text()
src=src.replace('auto cam = stage(t);','''float f=t*24;
 float clock=f<29?2.65f+f/24:f<63?4.45f+(f-29)*4.72f/34:f<92?10.25f+(f-63)*.98f/29:11.26f+3.56f*ease(f,91,115);
 auto cam=stage(clock);
 if(f<29||(f>=63&&f<92))cam={{0,0,-2.04f},-.05f,-1.29f,2.07f,3};
 else if(f<63)cam={{0,0,-2.35f},-.15f,-.76f,3.15f,3};
 else cam={{0,0,-1.05f},0,-.033f,2.68f,3};''')
Path('build/short.cpp').write_text(src)
sp.run('g++ -O3 -fopenmp -march=native -ffast-math -I../build/include build/short.cpp -l:libembree4.so.4 -o build/short'.split(),check=True)
start=time.perf_counter()
p=sp.Popen('build/short 360 2 0 120'.split(),stdout=sp.PIPE,env=dict(os.environ,OMP_NUM_THREADS='8'))
enc=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 360x640 -r 24 -i - -an -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart preview.mp4'.split(),stdin=sp.PIPE)
font=lambda n:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)
big,small=font(26),font(13)
for i in range(120):
    im=Image.frombytes('RGB',(360,640),p.stdout.read(360*640*3))
    d=ImageDraw.Draw(im)
    title='螺母跟着转' if i<29 else '圆槽换成六角槽' if i<63 else '螺母卡住了' if i<92 else '两块板拧紧了' if i>=110 else '螺丝继续拧'
    d.text((180,102),title,font=big,anchor='mm',fill='white',stroke_width=2,stroke_fill='#10212b')
    d.text((180,562),'星猫造物局    /    AI 动画示意',font=small,anchor='mm',fill='#dde7ec',stroke_width=1,stroke_fill='#13212a')
    enc.stdin.write(im.tobytes())
enc.stdin.close()
assert enc.wait()==0 and p.wait()==0
Path('build/motion.txt').write_text(str(round(time.perf_counter()-start,3)))
