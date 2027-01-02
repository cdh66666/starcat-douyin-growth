# Run from experiments/remote-proof, after drive.py -- cut race
exec(open("drive.py").read().split("if 'race'")[0])
for o in skin.children_recursive:o.hide_render=True
exec("if True:\n"+open("drive.py").read().split("if 'race' in sys.argv:")[1].split(" times=[]")[0])
lights=[(o,o.location.copy()) for o in s.objects if o.type=='LIGHT']
floor.scale.y=2.8
# Camera and mechanics are unchanged. Track the actual axle travel with the studio.
for i in ([61,49,38] if "test" in sys.argv else range(30,62)):
 if (out/('lit%02d.png'%i)).exists():continue
 _,angle,travel=move(i)
 for lamp,l in lights:
  lamp.location=l+V((0,travel*ease((i-29)/13),0))
 t=render('lit%02d'%i,450,800,7)
 with (out/'lit.txt').open('a') as h:print(i,t,file=h)

