# Additional crop only. Follow a subset of the validated straight run.
exec(open("desk.py").read().split("t=render('desk'")[0])
paths=json.loads((out/'race.json').read_text())
times={}
def snap(n,w,h,k):
 if not (out/(n+'.png')).exists():
  times[n]=render(n,w,h,k)
  with (out/'extra.log').open('a') as f:print(n,times[n],file=f)
s.render.use_border=s.render.use_crop_to_border=True
s.render.border_min_x=.5
s.render.border_max_x=1
s.render.border_min_y=.55
s.render.border_max_y=.96
# Secondary receiver, antenna and car all move together
attach=[o for o in s.objects if o.type=='MESH' and o.parent is None and abs(o.location.x-1.88)<.48 and 1<o.location.y<1.4 and o.location.z>.30]
parents=[o for o in other.children_recursive if o.name.startswith("Rotating group")]
assert len(attach)==2 and len(parents)==4,(len(attach),len(parents))
for i in range(16,39):
 _,a,y,_=paths[i]
 assert a==0
 other.location.y=2.79+y
 for o in attach:o.location.y+=y
 for o in parents:o.rotation_euler.x=-y/.415
 snap('right%02d'%i,900,1600,6)
 for o in attach:o.location.y-=y
other.location.y=2.79
s.render.use_border=False
cam.data.type='PERSP'
# Infrared transmitter macro from the receiving side
look((-1.88,-2.909,.41),3.02,.575,2.77)
snap('emitter',648,864,14)
look((1.88,-2.79,.402),-2.82,.768,2.907)
snap('aerial',648,864,14)

