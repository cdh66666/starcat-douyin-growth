exec(open('model.py').read())
def controller(x,rf):
 d=obj('Radio' if rf else 'Infrared',loc=(x,-3.78,0))
 box(d,(0,0,.211),(1.74,2.55,.412),onyx,.198)
 box(d,(0,0,.412),(1.69,2.49,.088),steel,.043)
 box(d,(0,0,.497),(1.673,2.482,.132),white if not rf else rim,.065)
 for j in [-1,1]:
  for k in range(4):box(d,(j*.616,-.952+k*.088,.567),(.153,.027,.015),onyx,.006)
 cyl(d,(0,.275,.576),.602,.077,onyx,.03)
 cyl(d,(0,.275,.622),.537,.045,steel,.02)
 cyl(d,(0,.275,.677),.472,.14,onyx,.053)
 # Arrow key
 for k in [-1,1]:rod(d,(k*.202,.267,.751),(0,.471,.751),.034,cyan if rf else red)
 box(d,(0,.265,.753),(.058,.39,.017),cyan if rf else red,.006)
 for k in range(3):
  cyl(d,(-.302+.302*k,-.666,.579),.093,.056,onyx,.021)
 if rf:
  cyl(d,(0,1.286,.325),.127,.232,steel,.017,ry)
  cyl(d,(0,1.595,.325),.089,.534,onyx,.036,ry)
  for j in range(3):cyl(d,(0,1.42+j*.078,.325),.097,.036,rim,.008,ry)
 else:
  cyl(d,(0,1.235,.327),.171,.127,onyx,.025,ry)
  cyl(d,(0,1.366,.327),.127,.203,red,.062,ry)
for idx,x in enumerate([-1.88,1.88]):
 controller(x,idx)
 for sign in [-1,1]:
  for j in range(8):
   box(None,(x+sign*1.459,1+j*.5,.005),(.023,.254,.008),mark,.003)
 for k in [-1,1]:box(None,(x+k*1.448,0,.091),(.278,.69,.18),rim,.058)
 # A single shared opaque nonmetallic screen
box(None,(0,0,.729),(7.12,.142,1.448),mat('Painted board',(.193,.085,.036),.0,.62),.038)
box(None,(0,0,1.461),(7.12,.15,.024),bronze,.009)
for k in range(-27,28):box(None,(k*.126,-.076,1.296),(.012,.01,.126 if k%5==0 else .053),bronze,.004)
# Two instances of the exact same receiver chassis
pose(0)
car.location=(-1.88,2.79,0)
def twin(o,p):
 n=o.copy();s.collection.objects.link(n);n.parent=p
 for child in tuple(o.children):twin(child,n)
 return n
other=twin(car,None)
other.location=(1.88,2.79,0)
for v in [-1,1]:
 x=v*1.88
 box(None,(x,1.121,.43),(.305,.048,.126),onyx,.02)
 if v==1:rod(None,(x+.43,1.348,.731),(x+.43,1.298,1.3),.021,onyx)
box(None,(0,-3.47,.003),(.014,6.85,.005),mark,.002)
box(None,(0,3.47,.003),(.014,6.85,.005),mark,.002)
light('Back wash',(-4,-5,4),5,3,385,(.8,.875,1))
light('Overhead',(3,4.3,6.9),5,3,455,(.98,.943,.93))
look((0,0,.4),0,1.083,7.65)
cam.data.type='ORTHO'
cam.data.ortho_scale=7.65
# Horizontal sensor fit uses horizontal scale
B.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as ndc
s.render.resolution_x=900;s.render.resolution_y=1600;s.render.resolution_percentage=100
def pixel(point):
 a=ndc(s,cam,V(point))
 return [round(a.x*900,3),round((1-a.y)*1600,3)]
points=[pixel(q) for q in [(0,0,.4),(1,0,.4),(0,1,.4),(-1.88,-2.32,.327),(1.88,-1.91,.325),(0,-.071,.36),(0,.071,1.47),(-1.88,1.12,.43),(1.88,1.12,.43),(-1.88,-3.505,.75),(1.88,-3.505,.75)]]
print(points,flush=True)
(out/'points.json').write_text(json.dumps(points))
t=render('desk',900,1600,18)
(out/'desk.json').write_text(str(t))

