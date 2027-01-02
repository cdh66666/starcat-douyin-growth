"""Render review master. 20 distinct poses/s on both sides of a single cut."""
from pathlib import Path
import numpy as np, subprocess as sp, time
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
T=106
FPS=20
rate=48000
rng=np.random.default_rng(216)
track=np.zeros(T*rate//FPS)
def click(frame,freq,amp,sign):
    i=frame*rate//FPS
    t=np.arange(int(.31*rate))/rate
    x=rng.normal(size=t.size)
    y=sosfilt(butter(2,[600,8800],fs=rate,btype='bandpass',output='sos'),x)
    y=y*np.exp(-t*295)*.73
    y+=np.sin(2*np.pi*(freq*t+sign*80*t**2))*np.exp(-t*67)*.56
    y+=np.sin(2*np.pi*(2.31*freq*t))*np.exp(-t*115)*.32
    y+=np.sin(2*np.pi*(6.7*freq*t))*np.exp(-t*26)*.058
    track[i:i+len(t)]+=amp*y
for i in [54,82]:
    t=np.arange(7*rate//FPS)/rate
    a=i*rate//FPS
    track[a:a+t.size]+=.023*np.sin(t*np.pi/t[-1])**2*sosfilt(butter(2,[380,4200],fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(t)))
click(61,368,.58,-1)
click(82,716,.22,1)
click(91,521,.39,1)
assert max(abs(track))<.97
write('build/key.wav',rate,(track*32767).astype('int16'))
def shell(i):
    a=np.array(Image.open('clean/%02d.png'%i),dtype='f')
    a+=.25*(a-gaussian_filter(a,(.95,.95,0)))
    return Image.fromarray(np.uint8(np.clip(a+.5,0,255))).resize((540,960),Image.Resampling.LANCZOS)
def sequence(i):
    return Image.open('detail/face%02d.png'%i) if i<34 else shell(i-34)
if __name__=='__main__':
    t=time.monotonic()
    p=sp.Popen('ffmpeg -v error -y -f rawvideo -s 540x960 -r 20 -pix_fmt rgb24 -i - -i build/key.wav -c:v libx264 -crf 15 -threads 5 -preset fast -pix_fmt yuv420p -c:a aac -b:a 112k -movflags +faststart starcat-host-test.mp4'.split(),stdin=sp.PIPE)
    for i in range(T):
        p.stdin.write(sequence(i).tobytes())
    p.stdin.close()
    assert p.wait()==0
    Path('build/composite.txt').write_text(str(round(time.monotonic()-t,2)))

