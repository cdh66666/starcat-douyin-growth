from pathlib import Path
import hashlib,subprocess as sp,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def read(cmd):return sp.check_output(cmd.split())
movie='starcat-host-test.mp4'
streams=json.loads(read('ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,avg_frame_rate,nb_frames,duration -of json '+movie))['streams']
v,a=streams
assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['width']==540 and v['height']==960 and int(v['nb_frames'])==106
assert a['codec_name']=='aac' and abs(float(v['duration'])-5.3)<.001
z=np.frombuffer(read('ffmpeg -v error -xerror -i '+movie+' -an -pix_fmt rgb24 -f rawvideo -'),dtype='uint8').reshape(106,960,540,3)
def delta(a,b):
    return round(float(np.abs(a.astype('f')-b).mean()),3)
idx=[0,9,16,21,29,33,34,56,61,70,83,105]
deltas=[delta(z[i-1,::3,::3],z[i,::3,::3]) for i in range(1,106)]
peak=np.frombuffer(read('ffmpeg -v error -xerror -i '+movie+' -vn -f f32le -'),np.float32)
def bounds(a):return [min(a),max(a)]
im=Image.new('RGB',(4*270,3*516),'#121417')
d=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',17)
for k,i in enumerate(idx):
    x=k%4*270;y=k//4*516
    im.paste(Image.fromarray(z[i]).resize((270,480),Image.Resampling.LANCZOS),(x,y))
    d.text((x+14,y+487),'%05.2f s    /    %03d'%(i/20,i),fill='#f6d4a1',font=font)
im.save('starcat-host-frames.jpg',quality=95,subsampling=0)
im.resize((720,1032)).save('build/overview.jpg',quality=95)
fac=Image.new('RGB',(6*180,6*225),'#121417')
for i in range(34):
    fac.paste(Image.fromarray(z[i,213:753,54:486]).resize((180,225),Image.Resampling.LANCZOS),(i%6*180,i//6*225))
fac.save('build/faces.jpg',quality=95)
light=[round(float(z[i,295:694,82:457,0].mean()),2) for i in (60,61,81,82)]
def costs(p):
    return [float(q.split()[1]) for q in Path(p).read_text().splitlines() if q and q.split()[0].isdigit()]
def stat(p):
    a=costs(p)
    return dict(n=len(a),total_s=round(sum(a),2),median_s=round(float(np.median(a)),3))
files=[movie,'starcat-host-frames.jpg','identity.png']
qa=dict(streams=streams,frame_numbers=idx,decode_count=len(z),distinct_pose_files=len(list(Path('takes').glob('*.npz'))),
    mean_pixel_delta_face=bounds(deltas[:33]),mean_pixel_delta_switch=bounds(deltas[34:]),audio_peak=round(float(np.max(np.abs(peak))),5),
    blink_delta=delta(z[12,366:470,123:420],z[16,366:470,123:420]),key_light_red_average_60_61_81_82=light,
    press_minimum_contact_gap=.693-.390-.303,spring_free_turn_clearance=(.693-.031-.347)/3.5-.062,
    scope='Analytical axial dimensions, no full mesh collision claim. Neural face at 288x512 active raster, scaled to 540x960. Switch render 432x768. Facial detail and hair can soften.',
    timing=dict(face=stat('drive.log'),switch=stat('keytime.txt'),denoise=stat('clean.log'),encode_seconds=float(Path('build/composite.txt').read_text()),scope='Concurrent sessions; setup, model load, surface pass and review excluded.'),
    files={p:dict(bytes=Path(p).stat().st_size,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in files})
print(json.dumps(qa,indent=2))
assert len(z)==106 and max(abs(peak))<1 and qa['distinct_pose_files']==34 and qa['blink_delta']>8
assert len(costs('keytime.txt'))==72 and len(costs('clean.log'))==72
assert light[1]>light[0] and light[2]>light[3] and min(deltas)>0
Path('starcat-host-qa.json').write_text(json.dumps(qa,indent=2)+'\n')

