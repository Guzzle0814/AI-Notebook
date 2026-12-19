"""Make a self-contained editable study of the resting traveller in Blender."""
import bpy
from mathutils import Vector,Matrix
from pathlib import Path
out=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(out/'Cloudfall.blend'),use_scripts=False)
scene=bpy.context.scene
scene.name='Cloudfall | Sleeping traveller'
main=bpy.data.collections['Siesta']
parts=list(main.objects)
# Keep the studio lights. Remove the station only from this in-memory copy.
cams={'Pose','Daydream','Side','Portrait','Study','Springs','Straight','Oblique','Silhouette'}
lamps={'Morning through the pass','Sky bounce','Cove fill'}
for ob in list(bpy.data.objects):
    if ob in parts or (ob.type=='CAMERA' and ob.name in cams) or (ob.type=='LIGHT' and ob.name in lamps):continue
    bpy.data.objects.remove(ob,do_unlink=True)
for col in list(bpy.data.collections):
    if col!=main and len(col.objects)==0:bpy.data.collections.remove(col)
def anchor(name,p,parent=None):
    a=bpy.data.objects.new(name,None)
    main.objects.link(a)
    a.empty_display_size=.065
    a.empty_display_type='PLAIN_AXES'
    a.parent=parent
    a.location=Vector(p)-(parent.matrix_world.translation if parent else Vector((0,0,0)))
    bpy.context.view_layer.update()
    return a
root=anchor('00 · Traveller | 整体',(-.181,.005,.846))
head=anchor('01 · Head | 头发与五官',(-.707,-.012,1.331),root)
body=anchor('02 · Body | 身体与衣装',(-.349,0,1.012),root)
for ob in parts:
    # The original mesh origins are at the Blender/Unity scene origin.
    # Centre the editable objects locally without changing the actual pose.
    parent=head if int(ob.name[:2])<=8 else body
    centre=sum((Vector(p) for p in ob.bound_box),Vector())/8
    ob.data.transform(Matrix.Translation(-centre))
    ob.parent=parent
    ob.location=centre-parent.matrix_world.translation
    ob.data.update()
bpy.context.view_layer.update()
scene.camera=scene.objects['Pose']
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_x=2560;scene.render.resolution_y=1440
scene.render.filepath='//Traveller.png'
scene.cycles.samples=36
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        sp=area.spaces.active
        sp.shading.type='SOLID'
        sp.shading.color_type='VERTEX'
        sp.shading.show_cavity=True
        sp.overlay.show_overlays=False
        sp.region_3d.view_location=Vector((-.06,0,1.075))
        sp.region_3d.view_distance=2.15
        sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=9
        sp.clip_start=.005
for ob in scene.objects:
    ob.select_set(ob==root)
bpy.context.view_layer.objects.active=root
note=bpy.data.texts.new('Read me | 人物说明')
note.write('雾汀 · 午休旅人\n这是场景中已经摆好姿势的静态人物。模型按五官、发丝、衣物等部位和材质拆分。\n00 用于整体移动，01 和 02 用于选择头部和身体组件。分组不等于骨骼绑定。\nStraight 为正面，Oblique 为斜面，Silhouette 为侧面。选择相机后 Ctrl + 数字键盘 0 切换机位。数字键盘 0 退出相机，鼠标中键旋转。\nPigment 顶点色保留在网格中。F12 可渲染带透明背景的 PNG。\n')
bpy.data.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Traveller.blend'),compress=True)
print('PORTRAIT FILE',len(parts),'meshes',len([o for o in scene.objects if o.type=='CAMERA']),'cameras',len([o for o in scene.objects if o.type=='LIGHT']),'lights')
