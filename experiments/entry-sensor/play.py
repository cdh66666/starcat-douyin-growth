"""Play through with the native FFplay media player using offscreen SDL on a headless host."""
import os,re,time,subprocess,json
from pathlib import Path
env=dict(os.environ,SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software')
t=time.monotonic()
p=subprocess.run(['ffplay','-hide_banner','-nostats','-autoexit','-noframedrop','-vf','showinfo','-af','ashowinfo','Starcat-Entry.mp4'],env=env,capture_output=True,timeout=40)
elapsed=time.monotonic()-t
s=p.stderr.decode(errors='replace')
video=re.findall(r'Parsed_showinfo.*? n:\s*([0-9]+)\s+pts:',s)
audio=re.findall(r'Parsed_ashowinfo.*? n:\s*([0-9]+)\s+pts:',s)
print(p.returncode,len(video),len(audio),elapsed,s[-350:])
assert not p.returncode and 13<elapsed<22 and len(video)==252 and len(audio)>630
Path('playback.json').write_text(json.dumps(dict(player='ffplay, SDL dummy A/V',elapsed_seconds=round(elapsed,3),video_frames=len(video),audio_blocks=len(audio)),indent=2)+'\n')

