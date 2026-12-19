# Blender 4.5 - run in a fresh session with --background --python
import bpy, math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
bpy.ops.scene.new(type='NEW')
scene=bpy.context.scene
scene.name='Ember Inn'
bpy.ops.wm.obj_import(filepath=str(root/'EmberInn.obj'),forward_axis='Y',up_axis='Z')
groups={}
for ob in list(scene.objects):
    group=ob.name.split('__')[0]
    if group not in groups:
        groups[group]=bpy.data.collections.new(group)
        scene.collection.children.link(groups[group])
    for col in list(ob.users_collection): col.objects.unlink(ob)
    groups[group].objects.link(ob)
    bevel=ob.modifiers.new('Edge highlights','BEVEL')
    bevel.width=min(.022,min(ob.dimensions)*.15)
    bevel.segments=2
    bevel.harden_normals=True
    mat=ob.active_material
    if mat and mat.name[:7] in ('Mffcf43','Mff6a14','M78dfff'):
        mat.use_nodes=True
        node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        node.inputs['Emission Color'].default_value=node.inputs['Base Color'].default_value
        node.inputs['Emission Strength'].default_value=2.8
scene.world=bpy.data.worlds.new('Night')
scene.world.color=(.045,.036,.093)
def light(pos,color,power,size=.36,kind='POINT'):
    data=bpy.data.lights.new('Glow',kind)
    data.energy=power
    data.color=color
    if kind=='AREA': data.shape='DISK';data.size=size
    else: data.shadow_soft_size=size
    ob=bpy.data.objects.new('Glow',data)
    scene.collection.objects.link(ob)
    ob.location=pos
    if kind=='AREA': ob.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light((3,-5,10),(1,.76,.57),1400,7,'AREA')
light((-2.47,2.05,.94),(1,.22,.035),150)
for x in [-.23,3.71]:light((x,1.43,2.51),(1,.51,.14),85)
for y in [-2,2]:light((-4.1,y,2.6),(.21,.64,1),95)
for x,y in [(-2.26,-1.19),(1.55,-2.08)]:light((x,y,1.64),(1,.47,.1),22,.15)
cam=bpy.data.objects.new('Diorama',bpy.data.cameras.new('Orthographic'))
scene.collection.objects.link(cam)
scene.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=15.7
cam.location=(10,-17.32,12.9)
cam.rotation_euler=(Vector((0,0,1.35))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.render.resolution_x=1800
scene.render.resolution_y=1440
scene.render.resolution_percentage=100
scene.render.filepath=str(root/'Blender.png')
target=root/'EmberInn.blend'
if target.exists(): raise FileExistsError(target)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
bpy.ops.render.render(write_still=True)

