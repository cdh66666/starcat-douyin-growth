from pathlib import Path
from PIL import Image
import numpy as np,subprocess as sp,json,hashlib
video='hex-lock.mp4'
probe=json.loads(sp.check_output(('ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,pix_fmt -of json '+video).split()))
v,a=probe['streams']
assert (v['codec_name'],v['width'],v['height'],int(v['nb_frames']),a['codec_name'])==('h264',1080,1920,384,'aac')
p=sp.Popen(('ffmpeg -v error -i '+video+' -an -vf scale=180:320 -f rawvideo -pix_fmt rgb24 -').split(),stdout=sp.PIPE)
arr=np.frombuffer(p.stdout.read(),np.uint8).reshape(384,320,180,3)
assert p.wait()==0
sheet=Image.new('RGB',(900,960))
for j,i in enumerate([0,6,13,53,74,101,141,173,201,216,256,274,290,342,383]):
    sheet.paste(Image.fromarray(arr[i]),(180*(j%5),320*(j//5)))
sheet.save('frames.jpg',quality=93)
gray=arr[:,76:247].mean(axis=3)
assert gray.std(axis=(1,2)).min()>9
probe['shots']=[]
for lo,hi in [(0,54),(54,96),(96,216),(216,276),(276,384)]:
    y=gray[lo:hi]
    h=(y>229).mean((1,2))*100
    delta=np.abs(np.diff(y,axis=0)).mean((1,2))
    probe['shots'].append(dict(start=lo,max_bright_spike_pp=round(float(np.max(h[1:-1]-np.maximum(h[:-2],h[2:]))),3),max_delta_frame=int(lo+1+delta.argmax()),max_luma_delta=round(float(delta.max()),3)))
pcm=np.frombuffer(sp.check_output(('ffmpeg -v error -i '+video+' -vn -f f32le -').split()),np.float32)
probe['peak']=float(max(abs(pcm)))
assert 0.1<probe['peak']<1
probe['render_seconds']=float(Path('build/time').read_text())
probe['finish_seconds']=float(Path('build/encode').read_text())
for f in [video,'cover.jpg','frames.jpg']:
    b=Path(f).read_bytes()
    probe[f]=[len(b),hashlib.sha256(b).hexdigest()]
Path('qa.json').write_text(json.dumps(probe,indent=2))
print(probe)
