exec(open('model.py').read())
from bpy_extras.object_utils import world_to_camera_view as ndc
def ease(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)
def move(i):
 t=i/20
 d=max(0,t-.78)
 travel=1.38*d*d
 angle=.46*(1-ease(t/.76))
 pose(angle,travel)
 look((0,travel+.23,.55),2.12+.52*ease(t/3.1),.535-.185*ease(t/3.1),4.47+.44*ease(t/3.1))
 return [i,angle,travel]
if 'cut' in sys.argv:
 for o in skin.children_recursive:o.hide_render=True
 pose(0)
 look((0,0,.47),.37,1.16,3.96)
 t=render('cut',720,1280,18)
 def px(pt):
  a=ndc(s,cam,V(pt))
  return [round(a.x*900),round((1-a.y)*1600)]
 (out/'cut.json').write_text(json.dumps([t,px((0,1.04,.61)),px((-.16,0,.55)),px((0,-1.075,.575))]))
if 'race' in sys.argv:
 for side in [-1,1]:
  box(None,(2.03*side,3,.003),(.036,32,.004),mark,.001)
  for i in range(-6,20):
   box(None,(2.22*side,.845*i,.004),(.258,.494,.007),paint if i%2 else white,.003)
 for k in range(-6,20):box(None,(0,1.1*k,.002),(.051,.57,.003),mark,.001)
 times=[]
 for i in range(62):
  state=move(i)
  times.append(state+[render('car%02d'%i,450,800,7)])
  (out/'race.json').write_text(json.dumps(times))

