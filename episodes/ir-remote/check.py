import subprocess as sp,json,hashlib,numpy as np
from PIL import Image
from pathlib import Path
q=json.loads(sp.check_output('ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,duration,nb_frames -of json remote.mp4'.split()))
v,a=q['streams']
assert (v['codec_name'],v['width'],v['height'],int(v['nb_frames']),a['codec_name'])==('h264',1080,1920,432,'aac')
arr=np.frombuffer(sp.check_output('ffmpeg -loglevel error -i remote.mp4 -an -vf scale=216:384 -f rawvideo -pix_fmt rgb24 -'.split()),np.uint8).reshape(432,384,216,3)
assert arr.std((1,2,3)).min()>12
frames=[10,26,89,136,177,210,236,288,318,352,379,422]
sheet=Image.new('RGB',(864,1152))
for j,i in enumerate(frames):
    sheet.paste(Image.fromarray(arr[i]),((j%4)*216,(j//4)*384))
sheet.save('frames.jpg',quality=94)
vol=arr[:,58:92,64:180].astype(float)
q['green_pixels']=[int(((vol[i,:,:,1]-vol[i,:,:,0])>55).sum()) for i in (10,145,236,288,352,422)]
pcm=np.frombuffer(sp.check_output('ffmpeg -v error -i remote.mp4 -vn -f f32le -'.split()),np.float32)
q['audio_peak']=float(abs(pcm).max())
assert 0.1<q['audio_peak']<1
for n in ['remote','preview','encode']:q[n+'_seconds']=float(Path('build/'+n+'.time').read_text())
for f in ['remote.mp4','frames.jpg','cover.jpg']:
    b=Path(f).read_bytes()
    q[f]=[len(b),hashlib.sha256(b).hexdigest()]
Path('qa.json').write_text(json.dumps(q,indent=2))
print(q)

