"""Decode the entire render, enforce format and flag dark/frozen footage."""
import hashlib,json,subprocess as sp,re
from pathlib import Path
import numpy as np
from PIL import Image
import sys
key=sys.argv[1] if len(sys.argv)>1 else None
grip=key in ('grip','grip-light')
if grip:
    files={key:'EXP02_四吸盘送餐车'}
elif key=='reach':
    files={'reach':'EXP01_百米机械臂'}
elif key=='comic':
    files={'comic':'S01E01_最后一颗鱼丸'}
    cuebook={'comic':[.07,1.75,5.75,7.53,8.07,8.42,9.19,11.84,13.02,14.42,17.92,19.17,21.06,23.49,24.79,26.12,26.45,26.96]}
elif key:
    from shorts.batch import files,events as cuebook
root=Path('review')/(files[key] if key else '20261230_01_第四颗')
duration=59 if grip else 54 if key=='reach' else 29 if key=='comic' else (16 if key else 17)
video=root/('light.mp4' if key=='grip-light' else 'final.mp4')
if grip:
    if key=='grip-light':
        assert video.stat().st_size<20_000_000
    assert Image.open(root/'cover-3x4.jpg').size==(1080,1440)
    assert Image.open(root/'cover-4x3.jpg').size==(1080,810)
Path("build").mkdir(exist_ok=True)
def capture(*args):
    return sp.check_output(args)
meta=json.loads(capture('ffprobe','-v','error','-show_streams','-show_format','-of','json',video))
v,a=meta['streams']
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['avg_frame_rate'])==(1080,1920,'h264','yuv420p','24/1')
assert (a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'48000')
assert abs(float(a['duration'])-float(v['duration']))<1/24
assert float(meta['format']['duration'])==duration
assert Image.open(root/'cover.jpg').size==(1080,1920)
data=capture('ffmpeg','-xerror','-v','error','-i',video,'-vf','scale=144:256','-f','rawvideo','-pix_fmt','rgb24','-')
frames=np.frombuffer(data,dtype=np.uint8).reshape(-1,256,144,3)
assert len(frames)==duration*24
levels=frames.mean(axis=(1,2,3))
assert levels.min()>18
change=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2,3))
indices=[0,14,31,43,54,62,74,88,104,114,130,149,166,181,198,217,227,239,253,275,291,314,332,352,361,379,391,407]
if key:indices=np.linspace(0,duration*24-1,28).round().astype(int)
board=Image.new('RGB',(144*7,256*4))
for i,idx in enumerate(indices):
    board.paste(Image.fromarray(frames[idx]),(144*(i%7),256*(i//7)))
board.save(f'build/{key or "contact"}.png')
report=sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',video,'-vf','blackdetect=d=0.04:pix_th=0.10','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
assert 'black_start:' not in report
print(report.split('Summary:')[-1][-890:])
print('Decoded frames, minimum mean RGB, minimum frame delta, streams starting times',len(frames),levels.min(),change.min(),v['start_time'],a['start_time'])
print('sha256',hashlib.sha256(video.read_bytes()).hexdigest())
pcm=np.frombuffer(capture('ffmpeg','-v','error','-i',video,'-ac','1','-ar','48000','-f','f32le','-'),np.float32)
if key=='reach' or grip:
    assert change.min()>0 and v['color_space']=='bt709'
    assert all(abs(float(s['duration'])-duration)<.001 and float(s['start_time'])==0 for s in (v,a))
    packet=video.read_bytes()
    assert packet.index(b'moov')<packet.index(b'mdat')
    source=Path('build/grip/mix.wav' if grip else 'build/reach/mix.wav')
    if source.exists():
        from scipy.io.wavfile import read
        from scipy.signal import correlate
        sr,wav=read(source)
        mono=wav.mean(axis=1)/32768.
        for t in [0.15,2.15,4.19,6.71,8.88,10.19,16.31,18.3,21.2,24.54,27.15,30.39,31.25,37.08,38.52,41.5,45.61,48.56,52.78,56.21,58.34] if grip else [3.66,6.11,7.94,8.71,10.62,14.24,14.89,16.16,18.8,22.22,23.69,29.94,36.72,38.99,47.7,49.49,50.26,52.21]:
            k=round(t*sr)
            ref=mono[k-2400:k+2400]
            audio=pcm[k-4800:k+4800]
            peak=correlate(audio,ref,mode='valid',method='fft')
            # Normalise BEFORE choosing a lag so a louder adjacent tone
            # cannot outrank a matching transient at the intended cue.
            energy=np.r_[0.,np.cumsum(np.square(audio.astype(float)))]
            rms=np.sqrt(np.maximum(1e-18,energy[len(ref):]-energy[:-len(ref)]))
            i=int((peak/rms).argmax())
            agree=peak[i]/(np.linalg.norm(audio[i:i+len(ref)])*np.linalg.norm(ref))
            print('Mux match',t,'offset samples',i-2400,'correlation',round(agree,4))
            assert abs(i-2400)<48 and agree>.92
    sys.exit(0)
events=[1.22,1.9,2.19,4.69,7.41,8.52,9.84,11.49,13.74,14.55]
if key:events=cuebook[key]
for t in events:
    k=round(t*48000)
    block=pcm[k-2400:k+2400].reshape(-1,48)
    ms=int(np.mean(block**2,axis=1).argmax())-50
    print('Foley cue',t,'peak offset (ms)',ms)
    assert abs(ms)<1000/24
