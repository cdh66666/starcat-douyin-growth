import subprocess as sp,json,hashlib,numpy as np
from PIL import Image
from pathlib import Path
q=json.loads(sp.check_output('ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,duration,nb_frames -of json minute.mp4'.split()))
v,a=q['streams']
assert (v['codec_name'],v['width'],v['height'],int(v['nb_frames']),a['codec_name'])==('h264',1080,1920,1440,'aac')
arr=np.frombuffer(sp.check_output('ffmpeg -loglevel error -i minute.mp4 -an -vf scale=216:384 -f rawvideo -pix_fmt rgb24 -'.split()),np.uint8).reshape(1440,384,216,3)
assert arr.std((1,2,3)).min()>12
frames=[23,99,153,206,315,383,454,493,570,655,695,751,851,903,977,1049,1113,1170,1224,1289,1380,1412,1425,1437]
sheet=Image.new('RGB',(864,2304))
for j,i in enumerate(frames):
    sheet.paste(Image.fromarray(arr[i]),((j%4)*216,(j//4)*384))
sheet.save('frames.jpg',quality=94)
sheet.resize((576,1536)).save('build/small.jpg')
q['frames']=frames
def green(i):
    v=arr[i,58:92,64:180].astype(float)
    return int((v[:,:,1]-v[:,:,0]>55).sum())
q['volume_green_pixels']=[green(i) for i in [449,528,581,669]]
def motion(lo,hi):
    return round(float(np.abs(np.diff(arr[lo:hi,103:282,31:192].astype(float),axis=0)).mean()),3)
q['wheel_scene_delta']=[motion(1155,1180),motion(1224,1249),motion(1291,1316)]
pcm=np.frombuffer(sp.check_output('ffmpeg -v error -i minute.mp4 -vn -f f32le -'.split()),np.float32)
q['audio_peak']=float(abs(pcm).max())
assert 0.1<q['audio_peak']<1
for n in ['full','test','encode']:q[n+'_seconds']=float(Path('build/'+n+'.time').read_text())
for f in ['minute.mp4','frames.jpg','cover.jpg']:
    b=Path(f).read_bytes()
    q[f]=[len(b),hashlib.sha256(b).hexdigest()]
Path('qa.json').write_text(json.dumps(q,indent=2))
print(q)

