from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
import sherpa_onnx as so
p=Path('build/kokoro-int8-multi-lang-v1_1')
k=so.OfflineTtsKokoroModelConfig(**dict(zip(['model','voices','tokens','lexicon'],[str(p/name) for name in ['model.int8.onnx','voices.bin','tokens.txt','lexicon-zh.txt']])))
tts=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=k,num_threads=3)))
for i,line in enumerate(Path('lines.txt').read_text().splitlines()):
    w=tts.generate(line.split(' ',1)[1].replace('|','，'),sid=70,speed=1.09)
    a=np.asarray(w.samples,np.float32)
    z=np.where(abs(a)>.005)[0]
    a=a[max(0,z[0]-800):z[-1]+2600]
    print(i,round(len(a)/w.sample_rate,2),line,flush=True)
    write(f'build/{i}.wav',w.sample_rate,a)

