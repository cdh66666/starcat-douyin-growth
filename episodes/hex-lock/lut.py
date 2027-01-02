import bpy,numpy as np
from pathlib import Path
s=bpy.context.scene
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.65
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
n=65
im=bpy.data.images.new('linear',width=n*n,height=n,float_buffer=True)
x=np.arange(n**3)
a=np.stack([x%n,x//n%n,x//(n*n)],axis=-1)
rgba=np.column_stack([np.exp2(a/4.-12),np.ones(len(x))]).astype('f')
im.pixels.foreach_set(rgba.ravel())
im.save_render(str(Path('build/lut.png').resolve()),scene=s)
