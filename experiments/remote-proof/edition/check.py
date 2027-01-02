"""Read back the encoded movie, cover the whole duration, and check the reused motion."""
from PIL import Image
import numpy as np, subprocess as sp, json, hashlib
from pathlib import Path
b=Path('build')
def read(n):return json.loads((b/n).read_text())
def cmd(s):return sp.check_output(s.split())
streams=json.loads(cmd('ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,avg_frame_rate,nb_frames,duration -of json signal.mp4'))['streams']
v,a=streams
assert [v[k] for k in ['codec_name','width','height','pix_fmt','nb_frames']]==['h264',720,1280,'yuv420p','1200']
assert a['codec_name']=='aac' and all(abs(float(s['duration'])-60)<.02 for s in streams)
x=np.frombuffer(cmd('ffmpeg -v error -xerror -i signal.mp4 -an -vf scale=216:384 -f rawvideo -pix_fmt rgb24 -'),np.uint8).reshape(1200,384,216,3)
sd=x[:,::8,::8].std(axis=(1,2,3))
assert sd.min()>10
def change(i,j,y,z,l,r):
 return round(float(np.abs(x[i,y:z,l:r].astype(float)-x[j,y:z,l:r]).mean()),2)
launch=[change(23,83,84,133,l,l+49) for l in (31,137)]
vol=[int((np.diff(x[i,140:149,50:163,:2].astype(float),axis=2)>55).sum()) for i in (360,393,456)]
phone=change(1103,1108,211,219,109,117)
battery=change(884,928,166,219,92,112)
print('launch, volume, flash, battery',launch,vol,phone,battery)
assert launch[1]>launch[0]+8 and vol[1]>1.5*max(vol[0],vol[2]) and phone>30 and battery>15
peak=float(np.max(abs(np.frombuffer(cmd('ffmpeg -v error -xerror -i signal.mp4 -vn -f f32le -'),np.float32))))
assert .01<peak<1
ids=[11,35,75,119,142,238,286,390,451,485,572,689,719,755,796,879,928,970,1019,1040,1081,1101,1108,1199]
im=Image.new('RGB',(864,2304))
for i,k in enumerate(ids):im.paste(Image.fromarray(x[k]),(i%4*216,i//4*384))
im.save('frames.jpg',quality=95,subsampling=0)
im.resize((616,1643)).save(b/'final-preview.jpg',quality=95)
states=read('geometry.json')['states']
assert len(states)==87
for k,ang,y,_ in read('race.json'):
 r=states[25+k]
 assert abs(ang-r['angle'])<1e-6 and abs(-y/.415-r['phase'])<1e-6
assert all(not r['hits'] and r['min_z_mm']>-.0001 and r['max_contact_gap_mm']<.004 and r['axis_dot']>.999999 and r['axis_offset_mm']<.0001 for r in states)
def cost(n):
 t=[float(l.split()[-1]) for l in (b/n).read_text().splitlines()]
 return dict(frames=len(t),seconds=round(sum(t),3))
qa=dict(streams=streams,readback=dict(keyframes_zero_based=ids,minimum_frame_std=round(float(sd.min()),2),audio_peak=round(peak,4),
 car_crop_mean_change_before_after_launch=launch,tv_cyan_pixel_counts=vol,phone_flash_delta=phone,battery_removal_delta=battery),
 wheel_mesh=dict(poses=len(states),wheel_vs_fixed_hits=sum(r['hits'] for r in states),max_floor_gap_mm=max(r['max_contact_gap_mm'] for r in states),
 max_axis_error_mm=max(r['axis_offset_mm'] for r in states),scope='25 steering poses and 62 driven poses; excludes intended spindle joints. Launch uses motion subset 16:39.'),
 cost=dict(tracked=cost('lit.txt'),new_inserts=cost('extra.log'),composite_encode_seconds=read('minute.seconds'),scope='Per render timings, cached assets excluded. Processes overlap.'),
 exposure_and_detail=dict(rows=[38,49,61],columns=['original','tracking','tracking and spatial denoise'],units='mean gray and road high frequency residual SD (not pure noise)',observations=read('noise.json')),
 files={p.name:[p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()] for p in map(Path,['signal.mp4','cover.jpg','frames.jpg','light.jpg'])})
Path('report.json').write_text(json.dumps(qa,indent=2)+'\n')
print(qa['cost'],qa['wheel_mesh'],qa['files'])

