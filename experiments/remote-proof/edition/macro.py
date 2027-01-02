# Matched teaching inserts: receiver, battery, remote contact, television.
exec(open('model.py').read())
from bpy_extras.object_utils import world_to_camera_view as ndc
def save(n,w,h,k):
 if not (out/(n+'.png')).exists():
  seconds=render(n,w,h,k)
  with (out/'extra.log').open('a') as f:print(n,seconds,file=f)
def off(root):
 for ob in root.children_recursive:ob.hide_render=True
off(skin)
pose(0)
look((0,1.008,.541),.074,1.29,1.579)
save('decoder',720,864,14)
look((0,-.796,.41),-.41,.97,2.537)
save('motor',720,864,16)
# Schematic power experiment: hidden pair of cells, stationary car.
for ob in car.children_recursive:
 if ob.type=='MESH' and abs(abs(ob.location.x)-.167)<.002 and ob.parent==car:
  ob.hide_render=True
look((0,0,.47),.37,1.16,3.96)
save('empty',720,1280,18)
off(car)
cut=obj('Contact demonstration')
pcb=mat('FR4',(.006,.105,.076),.04,.31)
box(cut,(0,0,.25),(2.81,1.72,.143),pcb,.041)
for j in (-1,1):
 box(cut,(j*.397,0,.349),(.636,.64,.055),bronze,.018)
 for k in (-1,1):
  box(cut,(j*.806,k*.175,.326),(.221,.041,.007),bronze,.002)
  cyl(cut,(j*1.25,k*.677,.335),.065,.031,bronze)
  cyl(cut,(j*1.25,k*.677,.351),.032,.013,onyx)
 box(cut,(j*1.037,0,.387),(.234,.628,.123),onyx,.034)
 for k in range(5):
  box(cut,(j*.9,-.221+k*.11,.368),(.111,.031,.044),steel)
  box(cut,(j*1.213,-.221+k*.11,.368),(.14,.031,.044),steel)
 for k in range(4):
  box(cut,(j*.512,-.41-.087*k,.328),(.704,.017,.008),bronze,.002)
key=obj('Forward',None,cut)
cyl(key,(0,0,.068),.435,.136,tire,.023)
cyl(key,(0,0,.202),.569,.135,rim,.037)
cyl(key,(0,0,.321),.652,.218,onyx,.06)
for j in (-1,1):rod(key,(j*.269,-.009,.43),(0,.257,.43),.041,cyan)
box(key,(0,0,.434),(.076,.516,.019),cyan,.008)
look((0,0,.655),-.24,.373,2.566)
for i in range(10):
 u=i/9
 key.location.z=.3765+.369*(1-u*u*(3-2*u))
 save('pad%d'%i,576,704,12 if i in (0,9) else 5)
off(cut)
tv=obj('TV')
box(tv,(0,1.706,1.796),(5.57,.22,3.163),rim,.084)
box(tv,(0,1.589,1.796),(5.493,.051,3.101),onyx,.025)
box(tv,(0,1.557,1.821),(5.413,.02,3.002),mat('LCD',(.009,.03,.057),.14,.29,0,.35),.009)
box(tv,(0,1.514,.278),(.527,.11,.137),rim,.044)
box(tv,(0,1.446,.281),(.348,.032,.083),glass,.012)
cyl(tv,(0,1.422,.28),.032,.028,red,.007,ry)
for k in (-1,1):
 box(tv,(k*1.961,1.57,.127),(.126,1.173,.252),rim,.049,(0,0,.428*k))
box(tv,(0,-2.477,.199),(1.517,3.161,.391),white,.183)
box(tv,(0,-2.469,.388),(1.501,3.148,.056),onyx,.026)
box(tv,(0,-2.47,.472),(1.481,3.104,.141),white,.069)
cyl(tv,(0,-.868,.324),.132,.242,glass,.036,ry)
for j in [-1,1]:
 cyl(tv,(.35*j,-1.683,.59),.278,.157,onyx,.039)
 box(tv,(.35*j,-1.683,.672),(.284,.048,.016),led,.007)
 if j>0:box(tv,(.35*j,-1.683,.673),(.048,.284,.016),led,.007)
for r,z,ma in [(.559,.574,rim),(.517,.619,onyx),(.261,.654,steel)]:
 cyl(tv,(0,-2.882,z),r,.087,ma,.022)
cam.data.type='ORTHO';cam.data.ortho_scale=6.11
look((0,.24,1.01),0,.733,6.11)
save('tv',810,1080,14)
def proj(v):
 a=ndc(s,cam,V(v));return (round(a.x*810),round((1-a.y)*1080))
(out/'tv.json').write_text(json.dumps([proj(v) for v in [(0,-.742,.324),(0,1.42,.28),(0,1.538,1.821),(.35,-1.683,.672),(-.35,-1.683,.672)]]))

