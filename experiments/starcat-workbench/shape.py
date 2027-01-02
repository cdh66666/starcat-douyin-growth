from pathlib import Path
import json,numpy as np,gzip
D=Path('mpfb2-master/src/mpfb/data')
P=[];F=[];groups={}
for line in (D/'3dobjs/base.obj').read_text().splitlines():
 if line.startswith('v '):P.append([float(x) for x in line.split()[1:]])
 if line.startswith('g '):g=line.split()[1]
 if line.startswith('f '):
  f=[int(x.split('/')[0])-1 for x in line.split()[1:]]
  groups.setdefault(g,set()).update(f)
  if g=='body':F.append(f)
P=np.array(P)
def delta(t):
 q=np.zeros_like(P)
 a=np.loadtxt(gzip.open(D/('targets/'+t+'.target.gz')))
 q[a[:,0].astype(int)]=a[:,1:]
 return q
for k,w in [('macrodetails/asian-female-young',.84),('macrodetails/caucasian-female-young',.16),('chin/chin-width-decr',.32),('chin/chin-triangle',.27),('head/head-oval',.16),('nose/nose-width3-decr',.23),('nose/nose-scale-horiz-decr',.19),('mouth/mouth-angles-up',.23),('mouth/mouth-scale-horiz-incr',.06),('expression/units/asian/mouth-corner-puller',.19)]:
 P+=w*delta(k)
for side in 'lr':
 for k,w in [('eye-scale-incr',.28),('eye-height2-incr',.23),('eye-height1-incr',.14),('eye-height3-incr',.19)]:
  P+=w*delta('eyes/'+side+'-'+k)
def xyz(a):return a[:,[0,2,1]]*[1,-1,1]
P=xyz(P)
def mid(n):return P[list(groups[n])].mean(0)
off=mid('joint-l-eye')*[0,1,1]
P-=off
bones=json.load(open(D/'rigs/standard/rig.mixamo.json'))['bones']
weights=json.load(open(D/'rigs/standard/weights.mixamo.json'))['weights']
def joint(b):
 if b['strategy']=='CUBE':return mid(b['cube_name'])
 if 'vertex_indices' in b:return P[b['vertex_indices']].mean(0)
 raise ValueError(b)
def bn(n,k='head'):return joint(bones['mixamorig:'+n][k])
if __name__=='__main__' and 'B' not in globals():
 print(len(F),len(P),min(groups['body']),max(groups['body']),off)
 np.set_printoptions(precision=3,suppress=True)
 for n in ['joint-l-eye','helper-l-eye','helper-l-eyelashes-1','helper-l-eyelashes-2','helper-upper-teeth','joint-head','joint-r-hand','joint-r-shoulder','joint-r-elbow','joint-r-finger-2-4','joint-r-finger-1-4']:
  if n in groups:
   a=P[sorted(groups[n])]
   print(n,len(a),a.min(0),a.mean(0),a.max(0))
 for n in ['Head','Neck','RightHand','RightHandIndex3','RightHandThumb3']:print(n,bn(n),bn(n,'tail'))
 for i in [5399,11998,962,5320,791,881,0,1,13868,14308]:print(i,P[i])
 for b in bones.values():joint(b['head']);joint(b['tail'])

