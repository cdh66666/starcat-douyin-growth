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
    for a,count in [(0,11),(3.76,5),(13.08,6),(14.5,4)]:
        for j in range(count):bell(a+.129*j,.44 if j%2 else .52)
    travel(.48,.936,.40,3);knock(1.61,.76,.8);pop(1.74)
    travel(2.02,.74,.29);swish(2.43,.32,.18)
    knock(3.76,.43,1.44);travel(4.45,.97,.48,2)
    knock(5.42,.76,1.12);knock(5.5,.38,1.72)
    for a,dur in [(5.58,1.85),(7.43,3.21),(11.1,1.5)]:
        travel(a,dur,.52,0,.15)
        u=times(dur)
        add(a,noise(u,115,846)*(.34+.08*np.sin(u*183))*np.sin(np.pi*u/dur),.123,.21)
        knock(a+dur,.47,1.26)
    swish(6.54,.47,.45);knock(6.98,.86,.55,-.49);thunk(6.98,.42)
    swish(7.62,.32,.22);knock(12.66,.52,.82);pop(15.37,True)
elif key=='cup':
    travel(.05,1.44,.39,3)
    for j in range(35):wet(.82+j*.028,.113,.26)
    u=times(1.56)
    add(.78,noise(u,334,2930)*np.sin(np.pi*u/1.56),.048,.31)
    knock(1.54,.57,.73);thunk(1.64,.4)
    for j in range(9): wet(1.63+j*.127,.181,.38)
    travel(3.03,.93,.34,3)
    swish(3.67,.55,.38);knock(4.05,.76,1.48);knock(4.16,.42,1.15)
    travel(4.41,1.42,.26,0)
    knock(6.27,.52,1.19)
    for a,dur in [(6.28,1.81),(8.70,2.03),(11.36,1.84),(13.41,2.06)]:
        travel(a,dur,.437,3)
        u=times(dur)
        add(a,noise(u,160,910)*np.sin(np.pi*u/dur),.029)
        knock(a+dur,.53,.98)
    swish(11.01,.46,.31);pop(13.28)
else:
    swish(.18,1.61,.29)
    knock(.56,.34,1.84,-.27);knock(1.77,.73,.76);thunk(1.78,.32)
    knock(2.01,.29,1.34);pop(2.42,True)
    travel(3.22,3.73,.42,0)
    knock(3.86,.52,1.47);swish(5.16,.52,.28)
    knock(6.95,.54,.86);travel(7.23,.88,.39,2);knock(8.11,.63,1.45)
    pop(8.39);travel(8.51,2.71,.49)
    swish(9.62,.34,.33);knock(11.22,.55,.87)
    travel(11.27,1.7,.48,3);swish(11.74,.79,.26);knock(12.97,.48,.95)
    travel(13,.99,.43);knock(14.08,.72,1.43);pop(14.18)
    knock(14.54,.46,1.28);travel(14.55,.92,.37)
    pop(15.48,True)
for delay,vol in [(643,.09),(1640,.064),(2540,.041)]:
    fx.out[delay:]+=fx.out[:-delay,::-1]*vol
fx.out[-3400:]*=np.linspace(1,0,3400)[:,None]
fx.out[:160]*=np.linspace(0,1,160)[:,None]
write('build/shorts/'+key+'.wav',sr,(26670*np.tanh(1.83*fx.out)).astype(np.int16))
