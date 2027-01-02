import subprocess as sp,numpy as np,json,hashlib
from pathlib import Path
raw=sp.check_output('ffmpeg -loglevel error -i preview.mp4 -pix_fmt gray -f rawvideo -'.split())
a=np.frombuffer(raw,np.uint8).reshape(-1,640,360)
assert len(a)==120
m={'frames':len(a),'motion_seconds':float(Path('build/motion.txt').read_text()),'light':json.loads(Path('build/grade.json').read_text()),'times':json.loads(Path('build/times.json').read_text())}
for start,end in [(0,29),(29,63),(63,92),(92,120)]:
    y=a[start:end,145:490,:]
    h=(y>=230).mean((1,2))*100
    spike=h[1:-1]-np.maximum(h[2:],h[:-2])
    m[str(start)]=[int(start+1+np.argmax(spike)),round(float(spike.max()),3)]
for f in ['lighting.jpg','preview.mp4']:
    b=Path(f).read_bytes()
    m[f]=[len(b),hashlib.sha256(b).hexdigest()]
Path('qa.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
print(m)
