# Run in Blender from experiments/hex-lighting/bounce after baseline and original studio.
from pathlib import Path
import json,os
for name in ['base.json','172.bin','261.bin']:
    dst=Path('build')/name
    if not dst.exists(): dst.symlink_to('../../build/'+name)
cfg=json.loads(Path('../preset.json').read_text())
cfg['roughness_paint']=.68
cfg['light_rig'].append(['Bounce',[.6,3.25,-4.75],4.4,2.3,330,[1,.93,.82]])
Path('preset.json').write_text(json.dumps(cfg))
code=Path('../studio.py').read_text()
code=code.replace("    if gold: color=", """    if paint:
        color=(r*.28,g*.28,b*.28,1)
        p['Specular IOR Level'].default_value=.12
    if gold: color=""")
code=code.replace("    bpy.data.objects.remove", """    if frame==172:
        for name,view in [('agx','AgX'),('neutral','Khronos PBR Neutral')]:
            try:
                s.view_settings.look='None'
                s.view_settings.view_transform=view
                start=time.perf_counter()
                bpy.data.images['Render Result'].save_render(str(Path('build/'+name+'.png').resolve()),scene=s)
                meta[str(frame)][name]=round(time.perf_counter()-start,3)
            except Exception as e: print('View unavailable',e)
        s.view_settings.view_transform='AgX'
        s.view_settings.look='AgX - Medium High Contrast'
    bpy.data.objects.remove""")
exec(code)
