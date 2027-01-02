# A tinted, unlit lens is visible to the naked eye. False color is added only for the diagram.
exec(open('edition/pair.py').read().split("s.render.use_border=")[0])
cam.data.type='PERSP'
look((-1.88,-2.909,.41),3.02,.575,2.77)
for o in s.objects:
 if o.type=='MESH' and o.parent and o.parent.name=='Infrared' and o.location.y>1.30:
  o.data.materials[0]=glass
snap('lens',648,864,14)
