"""Run with Blender in this directory, after baseline.py."""
import bpy, numpy as np, json, time
from pathlib import Path
from mathutils import Matrix, Vector
from math import cos, sin

cfg=json.loads(Path("preset.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.render.threads_mode='FIXED'
s.render.threads=cfg['threads']
s.render.use_persistent_data=True
s.render.resolution_x=cfg['width']
s.render.resolution_y=cfg['width']*16//9
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.cycles.device='CPU'
s.cycles.samples=cfg['cycles_max']
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=cfg['noise_threshold']
s.cycles.adaptive_min_samples=cfg['cycles_min']
s.cycles.use_denoising=False
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=2
s.cycles.sample_clamp_indirect=3.5
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=cfg['exposure']
s.world=bpy.data.worlds.new('Studio')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.46,.54,.7,1)
bg.inputs[1].default_value=.26

def obj(name,data):
    o=bpy.data.objects.new(name,data)
    s.collection.objects.link(o)
    return o

for name,pos,w,h,power,color in cfg['light_rig']:
    a=bpy.data.lights.new(name,'AREA')
    a.shape='RECTANGLE'
    a.size=w
    a.size_y=h
    a.energy=power
    a.color=color
    o=obj(name,a)
    o.location=pos
    o.rotation_euler=(Vector((0,0,-2.35))-o.location).to_track_quat('-Z','Y').to_euler()

s.camera=c=obj('Macro',bpy.data.cameras.new('Macro'))
c.data.sensor_fit='HORIZONTAL'
c.data.sensor_width=36
c.data.lens=36*2.68
c.data.dof.use_dof=True
c.data.dof.aperture_fstop=1.45
cache={}
def shader(row):
    key=tuple(row)
    if key in cache: return cache[key]
    r,g,b,m,glow_index,emit=map(float,row)
    a=cache[key]=bpy.data.materials.new('Finish_%02d'%len(cache))
    a.use_nodes=True
    tree=a.node_tree
    wire=tree.links.new
    add=tree.nodes.new
    p=tree.nodes.get('Principled BSDF').inputs
    gold=r>.91 and .40<g<.6 and b<.11
    paint=m<.2 and g>.1 and b>.12 and not emit
    color=(r,g,b,1)
    if gold: color=(.91,.554,.184,1) if g>.5 else (.85,.468,.134,1)
    p['Base Color'].default_value=color
    p['Metallic'].default_value=.96 if gold else (0 if paint else m)
    p['Roughness'].default_value=cfg['roughness_brass'] if gold else (cfg['roughness_paint'] if paint else np.clip(2.7/(glow_index**.5),.17,.55))
    if emit:
        p['Emission Color'].default_value=color
        p['Emission Strength'].default_value=emit*.78
        a.cycles.emission_sampling='NONE'
    if gold or paint:
        noise=add('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=142 if gold else 89
        noise.inputs['Detail'].default_value=2
        wire(add('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector'])
        bump=add('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.075 if gold else .155
        bump.inputs['Distance'].default_value=.0015 if gold else .002
        wire(noise.outputs['Fac'],bump.inputs['Height'])
        if gold and cfg['bevel_radius']>0:
            bevel=add('ShaderNodeBevel')
            bevel.samples=3
            bevel.inputs['Radius'].default_value=cfg['bevel_radius']
            wire(bevel.outputs['Normal'],bump.inputs['Normal'])
        wire(bump.outputs['Normal'],p['Normal'])
    return a

meta=json.loads(Path("build/base.json").read_text())
for frame in cfg["frames"]:
    with open('build/%s.bin'%frame,'rb') as f:
        nv,nf=map(int,np.fromfile(f,'I',2))
        x,y,z,az,el,width,blur=map(float,np.fromfile(f,'f',7))
        v=np.fromfile(f,'f',nv*3).reshape(-1,3)
        n=np.fromfile(f,'f',nv*3).reshape(-1,3)
        tri=np.fromfile(f,'i',nf*3).reshape(-1,3)
        rows,ids=np.unique(np.fromfile(f,'f',nf*6).reshape(-1,6),axis=0,return_inverse=True)
        assert f.read()==b''
    right=Vector((cos(az),sin(az),0))
    d=Vector((-sin(az)*cos(el),cos(az)*cos(el),-sin(el)))
    c.matrix_world=Matrix((right,right.cross(d),-d)).transposed().to_4x4()
    c.matrix_world.translation=Vector((x,y,z))-d*(width*2.68)
    c.data.dof.focus_distance=width*2.68
    u,j,k=tri.T
    flip=(np.cross(v[j]-v[u],v[k]-v[u])*n[u]).sum(axis=1)<0
    tri[flip]=tri[flip,::-1]
    mesh=bpy.data.meshes.new('Stage')
    mesh.from_pydata(v.tolist(),[],tri.tolist())
    mesh.update()
    for row in rows: mesh.materials.append(shader(row))
    mesh.polygons.foreach_set('material_index',ids.astype(np.int32).ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(nf,dtype=bool))
    mesh.normals_split_custom_set_from_vertices(n.tolist())
    unit=obj('Original',mesh)
    png=Path('build/b%d.png'%frame)
    s.render.filepath=str(png.resolve())
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    meta[str(frame)].update(triangles=nf,cycles_seconds=round(time.perf_counter()-start,3),cycles_bytes=png.stat().st_size)
    bpy.data.objects.remove(unit,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    Path('build/times.json').write_text(json.dumps(meta,indent=2))

