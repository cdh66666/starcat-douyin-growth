"""Synthesize separate, original non-musical effects tracks at picture cues."""
import sys
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import foley as fx
from foley import times,add,noise,travel,knock,swish,pop,thunk,sr
key=sys.argv[1]
fx.out=np.zeros((16*sr,2))
t=times(16)
for p in [-.8,.8]:
    add(0,noise(t,70,298)+noise(t,700,4200)*.34,.009,p)
def bell(a,v):
    # Alternating mechanical alarm striker, single inharmonic bell.
    t=times(.31)
    y=noise(t,2600,6400)*np.exp(-180*t)*.24
    for f,b in [(1511,.33),(2751,.15),(3718,.089)]:
        y+=b*np.sin(2*np.pi*f*t)*np.exp(-t*18)
    add(a,y,v)
def wet(a,v,pan):
    t=times(.103)
    f=fx.rng.uniform(290,933)
    add(a,np.sin(2*np.pi*f*(t+8*t**2))*np.exp(-53*t)+.23*noise(t,644,4900)*np.exp(-66*t),v,pan)
if key=='clock':
    for a,count in [(0,8),(2.85,6),(5.76,5),(7.21,5),(9.18,4),(11.84,3),(13.37,6)]:
        for j in range(count):bell(a+.129*j,.44 if j%2 else .52)
    swish(.13,.72,.17);knock(1.01,.77,.91);pop(1.12)
    swish(1.56,.46,.21)
    for i in range(5):knock(2.075+.18*i,.27,1.78)
    knock(2.85,.43,1.44);travel(3.61,.54,.53,2);knock(4.15,.82,.92)
    for a,dur in [(4.14,1.73),(5.87,4.06)]:
        travel(a,dur,.52,0,.15)
        u=times(dur)
        add(a,noise(u,115,846)*(.34+.08*np.sin(u*183))*np.sin(np.pi*u/dur),.123,.21)
        knock(a+dur,.47,1.26)
    swish(4.73,.52,.37);pop(5.23,True);knock(5.23,.68,.95)
    for a,p in [(11.25,-.23),(12.14,.23)]:
        swish(a-.54,.56,.21);knock(a,.47,.48,p);thunk(a,.35)
    swish(13.48,.5,.24);knock(14.23,.72,.83);pop(14.38);knock(14.85,.52,1.2)
elif key=='cup':
    for offset in (0,7,12):
        travel(offset,.86,.51,3)
        knock(offset+.86,.66,.73)
        if offset==7:continue
        for j in range(29):wet(offset+.37+j*.028,.125,.26)
        u=times(1.24)
        add(offset+.39,noise(u,334,2930)*np.sin(np.pi*u/1.24),.063,.31)
        knock(offset+1.22,.57,.73);thunk(offset+1.22,.4)
        for j in range(7):wet(offset+1.28+j*.108,.182,.38)
    travel(2.44,.78,.33,3)
    swish(2.99,.52,.33);knock(3.25,.78,1.43)
    for a,dur in [(4.04,1.08),(5.28,1.32),(9.55,1.68),(14.17,1.60)]:
        travel(a,dur,.44,3);knock(a+dur,.61,.98)
    pop(8.36);swish(10.41,.42,.24)
else:
    swish(.02,1.3,.29)
    knock(.46,.34,1.84,-.27);knock(1.32,.73,.76);thunk(1.33,.32)
    knock(1.56,.29,1.34);swish(1.69,.64,.25);pop(2.338,True)  # Peak aligns with the fingertip gap marker.
    travel(3.88,3.05,.42,0)
    knock(3.86,.52,1.47);swish(4.83,.51,.28)
    knock(6.93,.54,.86);travel(7.08,1,.39,2);knock(8.08,.63,1.45)
    pop(8.39);travel(8.36,2.95,.49)
    swish(10.24,.34,.33);knock(11.31,.55,.87)
    travel(11.31,1.6,.48,3);swish(11.74,.79,.26);knock(12.91,.48,.95)
    travel(13,1.08,.43);knock(14.08,.72,1.43);pop(14.18)
    knock(14.54,.46,1.28);travel(14.55,.92,.37)
    pop(15.48,True)
for delay,vol in [(643,.09),(1640,.064),(2540,.041)]:
    fx.out[delay:]+=fx.out[:-delay,::-1]*vol
fx.out[-3400:]*=np.linspace(1,0,3400)[:,None]
fx.out[:160]*=np.linspace(0,1,160)[:,None]
write('build/shorts/'+key+'.wav',sr,(26670*np.tanh(1.83*fx.out)).astype(np.int16))
