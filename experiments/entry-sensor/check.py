"""Entry sample equivalent of tools/check.py. Full decode, calibrated to 18 fps and 14 seconds."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from post import font
import hashlib,subprocess as sp,json
video='Starcat-Entry.mp4'
def run(*cmd):return sp.check_output(cmd)
meta=json.loads(run('ffprobe','-loglevel','error','-of','json','-show_format','-show_streams',video))
v,a=meta['streams']
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'])==(720,1280,'h264','yuv420p','18/1')
assert (a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'48000')
assert abs(float(a['duration'])-float(v['duration']))<1/18 and float(meta['format']['duration'])==14
raw=run('ffmpeg','-loglevel','error','-xerror','-i',video,'-vf','scale=288:512','-pix_fmt','rgb24','-f','rawvideo','-')
frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,512,288,3)
assert len(frames)==252
lum=frames.mean(axis=(1,2,3))
assert lum.min()>22
delta=np.abs(np.diff(frames.astype('i2'),axis=0)).mean(axis=(1,2,3))
assert delta.min()>.01
pcm=np.frombuffer(run('ffmpeg','-loglevel','error','-xerror','-i',video,'-af','pan=mono|c0=0.5*c0+0.5*c1','-ar','48000','-f','f32le','-'),dtype='f')
assert .08<abs(pcm).max()<1
cues=[.22,1.85,3.53,3.8,7.25,8.53,10.08,11.59,13.56]
cuepeaks=[float(abs(pcm[int(48000*t):int(48000*(t+.06))]).max()) for t in cues]
assert min(cuepeaks)>.025
ids=[1,34,58,71,91,125,146,158,184,205,231,252]
im=Image.new('RGB',(1220,1774),'#0B1F26');d=ImageDraw.Draw(im)
d.text((20,19),'星猫工坊    /    自动门动作检查',font=font(34),fill='#ffdfb6')
d.text((1190,32),'MP4 解码帧    ·    18 fps',font=font(20),fill='white',anchor='rt')
for j,k in enumerate(ids):
 x=16+(j%4)*300;y=88+(j//4)*561
 im.paste(Image.fromarray(frames[k-1]),(x,y))
 d.text((x,y+515),f'{k:03}    /    {(k-1)/18:05.2f} s',font=font(19),fill='#ffdc9b')
im.save('Starcat-Entry-QA.jpg',quality=94,subsampling=0)
data=np.loadtxt('render.log');assert np.array_equal(data[:,0],np.arange(1,253))
q=dict(frames=len(frames),seconds=14,video='H264 yuv420p 720x1280 18 fps, 432x768 source',audio='AAC stereo 48 kHz',file_bytes=Path(video).stat().st_size,render_seconds=round(data[:,1].sum(),3),median_render_seconds=round(float(np.median(data[:,1])),4),mean_RGB_range=[min(lum),max(lum)],lowest_frame_MAD=delta.min(),largest_transitions_after_frame=(np.argsort(-delta)[:6]+1).tolist(),cue_peaks=dict(zip(cues,cuepeaks)),geometry=json.loads(Path('clearance.json').read_text()),sha256={f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in [video,'Starcat-Door.blend','Starcat-Entry-AB.jpg','Starcat-Entry-QA.jpg','Starcat-Entrance.jpg']})
Path('qa.json').write_text(json.dumps(q,indent=2)+'\n')
print(q['file_bytes'],q['render_seconds'],q['largest_transitions_after_frame'])

