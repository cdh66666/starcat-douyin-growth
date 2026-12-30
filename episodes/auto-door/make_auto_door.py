from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os, subprocess
W,H,FPS,SEC=1080,1920,30,26
out='auto_door_frames'; os.makedirs(out,exist_ok=True)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font_reg='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def ft(sz,b=True): return ImageFont.truetype(font if b else font_reg,sz)
WHITE=(238,245,250); MUTED=(147,166,180); CYAN=(53,220,225); BLUE=(90,150,255); ORANGE=(255,171,74); RED=(255,86,93); GREEN=(93,228,155); BG=(6,12,20); PANEL=(11,23,34); GRID=(25,45,62)
def txt(d,xy,s,size,col=WHITE,anchor=None,b=True): d.text(xy,s,font=ft(size,b),fill=col,anchor=anchor)
def rr(d,box,r,fill,outline=None,w=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def line(d,p,fill,w=3): d.line(p,fill=fill,width=w,joint='curve')
def poly(d,p,fill,outline=None,w=1): d.polygon(p,fill=fill); outline and d.line(p+[p[0]],fill=outline,width=w,joint='curve')
def glow(im,center,color,radius=180,alpha=100):
    lay=Image.new('RGBA',im.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
    cx,cy=center; ld.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=(*color,alpha))
    return Image.alpha_composite(im.convert('RGBA'),lay.filter(ImageFilter.GaussianBlur(radius//2))).convert('RGB')
def backdrop(t):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    for y in range(H):
        c=(6+int(7*y/H),12+int(10*y/H),20+int(14*y/H)); d.line((0,y,W,y),fill=c)
    for x in range(0,W,70): line(d,[(x,0),(x,H)],GRID,1)
    for y in range(0,H,70): line(d,[(0,y),(W,y)],GRID,1)
    im=glow(im,(800,420),(15,170,210),240,40); im=glow(im,(220,1300),(60,90,220),220,25)
    d=ImageDraw.Draw(im)
    rr(d,(44,42,400,92),25,(11,28,42),CYAN,2);txt(d,(68,59),'星猫一分钟 / 生活里的工程',22,CYAN)
    return im,d
def door_scene(d,open_amt,catx,beam=False,alert=False,cutaway=False):
    poly(d,[(80,1530),(1000,1530),(920,1890),(160,1890)],(17,34,43)); line(d,[(80,1530),(1000,1530)],(80,119,130),3)
    rr(d,(140,340,940,1540),32,(34,48,57),(91,127,140),6); rr(d,(192,410,888,1510),15,(7,18,26),(95,157,169),3)
    center=540; w=340; maxslide=260; leftx=int(center-w-open_amt*maxslide); rightx=int(center+open_amt*maxslide)
    for x0 in [leftx,rightx]:
        rr(d,(x0,440,x0+w,1490),10,(42,96,116,155),(138,217,225),3)
        line(d,[(x0+22,470),(x0+w-22,470)],(105,180,190),2); line(d,[(x0+w//2,500),(x0+w//2,1430)],(92,154,169),2); rr(d,(x0+18,1300,x0+w-18,1445),8,(20,55,68),None)
    rr(d,(340,280,740,360),18,(23,35,43),(97,153,163),3); rr(d,(390,300,450,340),10,(38,66,73),CYAN,2); rr(d,(630,300,690,340),10,(38,66,73),CYAN,2)
    if beam: line(d,[(420,335),(660,335)],RED if alert else CYAN,7); d.ellipse((410,325,430,345),fill=RED if alert else CYAN); d.ellipse((650,325,670,345),fill=RED if alert else CYAN)
    d.ellipse((860,296,900,336),fill=RED if alert else GREEN,outline=WHITE,width=2); draw_cat(d,catx,1380,1.0,alert)
def draw_cat(d,x,y,s=1,alert=False):
    d.ellipse((x-92*s,y+42*s,x+92*s,y+74*s),fill=(3,7,12)); rr(d,(x-64*s,y-120*s,x+64*s,y+48*s),35,(72,88,102),(181,221,230),3); d.ellipse((x-72*s,y-200*s,x+72*s,y-70*s),fill=(85,103,118),outline=(181,221,230),width=3)
    poly(d,[(x-55*s,y-180*s),(x-28*s,y-260*s),(x-4*s,y-190*s)],(85,103,118),(181,221,230),3); poly(d,[(x+4*s,y-190*s),(x+32*s,y-260*s),(x+58*s,y-180*s)],(85,103,118),(181,221,230),3)
    d.ellipse((x-40*s,y-165*s,x-15*s,y-140*s),fill=CYAN if not alert else RED); d.ellipse((x+15*s,y-165*s,x+40*s,y-140*s),fill=CYAN if not alert else RED); d.ellipse((x-8*s,y-135*s,x+8*s,y-121*s),fill=(20,25,30))
    rr(d,(x-95*s,y-10*s,x-52*s,y+74*s),18,(66,82,96),None); rr(d,(x+52*s,y-10*s,x+95*s,y+74*s),18,(66,82,96),None)
    if alert: d.ellipse((x+92*s,y-168*s,x+116*s,y-120*s),fill=BLUE)
def frame(i):
    t=i/FPS; im,d=backdrop(t)
    if t<5.2:
        p=t/5.2; catx=int(220+260*min(1,p/.6)); open_amt=max(0,0.55-0.55*min(1,p/.72)); door_scene(d,open_amt,catx,beam=True,alert=p>.32)
        txt(d,(58,205),'自动门会不会夹到人？',62,WHITE); txt(d,(58,285),'别急，看它先“看见”谁。',34,ORANGE)
        if p>.44: rr(d,(58,1620,640,1720),18,(34,15,18),RED,2);txt(d,(88,1650),'检测到人，门停下了',32,RED)
    elif t<10.8:
        p=(t-5.2)/5.6; door_scene(d,max(0.18,0.18+0.12*math.sin(p*math.pi)),int(480+80*p),beam=True,alert=True)
        txt(d,(58,205),'答案：不是门“有感觉”',60,WHITE); txt(d,(58,285),'是红外光束被挡住了。',38,CYAN)
        rr(d,(58,1640,950,1775),24,(8,23,31),CYAN,2);txt(d,(92,1678),'光束断开 → 控制器判断“有人” → 电机停 / 反转',28,WHITE)
    elif t<16.7:
        p=(t-10.8)/5.9; door_scene(d,0.18+0.62*p,int(540+180*p),beam=True,alert=False)
        txt(d,(58,205),'门里其实有一条“看不见的线”',56,WHITE); txt(d,(58,285),'任何东西打断它，门就不能继续关。',34,MUTED); line(d,[(420,335),(660,335)],GREEN if p>.25 else CYAN,10)
        rr(d,(58,1640,950,1775),24,(10,31,26),GREEN,2);txt(d,(92,1678),'传感器不是装饰，它决定门要不要动',31,WHITE)
    elif t<21.8:
        p=(t-16.7)/5.1; door_scene(d,0.2+0.1*math.sin(p*math.pi),int(620+80*math.sin(p*math.pi)),beam=True,alert=False)
        txt(d,(58,205),'所以自动门的逻辑很简单',56,WHITE); txt(d,(58,285),'看见人，就把“关门”改成“停下”。',36,GREEN)
        rr(d,(58,1635,950,1775),24,(10,31,26),GREEN,2);txt(d,(92,1674),'传感器 → 控制器 → 电机',34,WHITE)
    else:
        p=(t-21.8)/(SEC-21.8); door_scene(d,0.35+0.45*p,int(430+100*p),beam=True,alert=False)
        txt(d,(58,205),'下一次你路过自动门',58,WHITE); txt(d,(58,285),'它不是“聪明”，只是判断得够快。',36,CYAN)
        rr(d,(58,1640,950,1775),24,(9,24,34),CYAN,2);txt(d,(92,1675),'星猫一分钟｜生活里的工程',34,WHITE)
    prog=min(1,t/SEC); line(d,[(58,H-86),(W-58,H-86)],GRID,6); line(d,[(58,H-86),(58+int((W-116)*prog),H-86)],CYAN,6)
    return im
for i in range(SEC*FPS): frame(i).save(f'{out}/f{i:04d}.jpg',quality=92)
subprocess.run(['ffmpeg','-y','-framerate',str(FPS),'-i',f'{out}/f%04d.jpg','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(SEC),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart','auto_door_pilot.mp4'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
print('done',os.path.getsize('auto_door_pilot.mp4'))
