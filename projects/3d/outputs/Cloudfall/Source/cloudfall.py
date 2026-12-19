"""Build Cloudfall with Blender 4.5 LTS. Run with --background --python cloudfall.py -- [draft|full|export]."""
from pathlib import Path
import bpy,sys,os
SRC=Path(__file__).resolve().parent
DST=SRC.parent
AUX=DST.parents[1]/'work'/'cloud'
if not AUX.exists():AUX=DST/'Previews'
AUX.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['full']
MODE=args[0]
def run(file):
    path=SRC/(file+'.py')
    exec(compile(path.read_text(encoding='utf8'),str(path),'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
run('forms')
start=time.time()
sc=bpy.context.scene
sc.name='Cloudfall | 雾汀'
mats={}
def material(name):
    if name in mats:return mats[name]
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mats[name]=mat
    tree=mat.node_tree;tree.nodes.clear()
    def nd(kind,x,y):
        k=tree.nodes.new('ShaderNode'+kind);k.location=x,y;return k
    def link(src,out,dst,inp):tree.links.new(src.outputs[out],dst.inputs[inp])
    def mixnode(f,a,b,x,y,op='MIX'):
        q=nd('MixRGB',x,y);q.blend_type=op
        for i,s in enumerate([f,a,b]):
            if type(s)==tuple and hasattr(s[0],'outputs'):link(*s,q,i)
            else:q.inputs[i].default_value=s
        return q
    color=nd('VertexColor',-1000,350);color.layer_name='Pigment'
    paint=color
    output=nd('OutputMaterial',900,200)
    bsdf=nd('BsdfPrincipled',210,250)
    rough=dict(metal=.38,water=.21,paint=.49,glass=.18,hair=.52,skin=.53,stone=.84,wood=.59,leaf=.74)
    bsdf.inputs['Roughness'].default_value=rough.get(name,.66)
    bsdf.inputs['Metallic'].default_value={'metal':.48,'glass':.33,'water':.22}.get(name,.025)
    bsdf.inputs['Specular IOR Level'].default_value=.26 if name not in ['metal','water','glass'] else .48
    if name in ['stone','wood','fabric','water','leaf','metal','paint','grass','foam','hair','fall','spray','cloud']:
        tex=nd('TexCoord',-1360,-100)
        vec=nd('VectorMath',-1110,-100);vec.operation='MULTIPLY'
        vec.inputs[1].default_value=dict(wood=(5,68,20),fabric=(180,180,180),stone=(1.48,1.48,2),water=(.31,.94,.8),leaf=(1.12,1.25,1.14),grass=(3,3,3),paint=(23,23,23),metal=(38,40,25),hair=(100,100,30),fall=(3,3,.116),spray=(.5,.5,.8)).get(name,(.08,.08,.09))
        link(tex,'Object',vec,0)
        noiseTex=nd('TexNoise',-875,-95);link(vec,0,noiseTex,'Vector')
        noiseTex.inputs['Scale'].default_value=1
        noiseTex.inputs['Detail'].default_value=5 if name in ['stone','leaf'] else 3
        noiseTex.inputs['Roughness'].default_value=.65
        ramp=nd('ValToRGB',-620,-52);link(noiseTex,0,ramp,0)
        contrast={'wood':.33,'fabric':.11,'stone':.52,'water':.25,'fall':.28,'leaf':.35,'grass':.41,'cloud':.33}.get(name,.126)
        for i,element in enumerate(ramp.color_ramp.elements):
            element.position=[.30,.70][i];value=1+(-1 if not i else 1)*contrast
            element.color=(value,value,value,1)
        paint=mixnode(1,(color,0),(ramp,0),-342,304,'MULTIPLY')
        if name in ['stone','wood','fabric','water','metal','paint','leaf']:
            bump=nd('Bump',-55,-100)
            bump.inputs['Strength'].default_value={'stone':.39,'water':.24,'fabric':.12,'wood':.26}.get(name,.12)
            bump.inputs['Distance'].default_value={'stone':.132,'water':.16,'fabric':.001,'wood':.003,'leaf':.07}.get(name,.001)
            link(noiseTex,0,bump,'Height');link(bump,'Normal',bsdf,'Normal')
    link(paint,0,bsdf,'Base Color')
    if name in ['lamp','led','fall','spray','foam','water','cloud','mist','glint','streak','lightbeam']:
        link(paint,0,bsdf,'Emission Color')
        bsdf.inputs['Emission Strength'].default_value={'lamp':4,'led':1.8,'glint':2.65,'water':.32,'fall':.96,'spray':.82,'streak':1.16,'cloud':.5,'foam':.34}.get(name,.54)
    if name=='skin':
        bsdf.inputs['Subsurface Weight'].default_value=.085
        bsdf.inputs['Subsurface Scale'].default_value=.0025
        bsdf.inputs['Roughness'].default_value=.52
    if name=='ink':
        bsdf.inputs['Roughness'].default_value=.84
        bsdf.inputs['Specular IOR Level'].default_value=.065
    if name=='fabric':bsdf.inputs['Sheen Weight'].default_value=.14
    last=bsdf
    if name in ['fall','spray','cloud','streak','mist','lightbeam']:
        trans=nd('BsdfTransparent',180,-160);mx=nd('MixShader',425,-25)
        mx.inputs[0].default_value={'fall':.22,'spray':.064,'cloud':.14,'streak':.42,'mist':.065,'lightbeam':.026}[name]
        if name=='fall':
            depth=nd('Math',-188,-205);depth.operation='MULTIPLY'
            mask=nd('MapRange',-388,-272);link(noiseTex,0,mask,'Value')
            mask.inputs[1].default_value=.27;mask.inputs[2].default_value=.69
            mask.inputs[3].default_value=.013;mask.inputs[4].default_value=.293
            link(mask,0,depth,0);link(color,'Alpha',depth,1);link(depth,0,mx,0)
        if name in ['cloud','spray','mist']:
            # Feather the silhouettes of droplets and wind drift in Cycles.
            facing=nd('LayerWeight',-733,-494)
            remap=nd('MapRange',-429,-475);link(facing,'Facing',remap,'Value')
            remap.inputs[1].default_value=.09;remap.inputs[2].default_value=.83
            remap.inputs[3].default_value={'mist':.068,'cloud':.094,'spray':.057}[name]
            remap.inputs[4].default_value=.0014;link(remap,0,mx,0)
        link(trans,0,mx,1);link(last,0,mx,2);last=mx
    if name not in ['fall','spray','cloud','streak','mist','lightbeam','led','lamp']:
        # Optical depth increases with distance, leaving the interior in clean shadow.
        air=nd('CameraData',-323,-530)
        f=nd('MapRange',-90,-481);link(air,'View Distance',f,'Value')
        f.interpolation_type='LINEAR'
        f.inputs[1].default_value=8.5;f.inputs[2].default_value=137
        f.inputs[3].default_value=0;f.inputs[4].default_value=1
        power=nd('Math',108,-485);power.operation='POWER';link(f,0,power,0);power.inputs[1].default_value=.61
        k=nd('Math',288,-485);k.operation='MULTIPLY';link(power,0,k,0);k.inputs[1].default_value=.46
        fog=nd('Emission',455,-286);fog.inputs[0].default_value=(*lin('aed5fa'),1);fog.inputs[1].default_value=.88
        mx=nd('MixShader',700,255);link(k,0,mx,0);link(bsdf,0,mx,1);link(fog,0,mx,2);last=mx
    link(last,0,output,0)
    return mat

def create_objects():
    cols={}
    obs=[]
    for (name,m),(verts,faces,colors,smooth) in parts.items():
        seq=name.split(' / ')[0]
        if seq not in cols:
            col=bpy.data.collections.new(seq);sc.collection.children.link(col);cols[seq]=col
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        mesh.polygons.foreach_set('use_smooth',np.array(smooth,dtype=bool))
        attr=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        values=np.ones((len(colors),4),dtype=np.float32)
        values[:,:3]=np.asarray(colors,dtype=np.float32)
        if name=='Falls / Sun ribbons':
            values[:,3]=np.resize([0,.48,.82,1,.82,.48,0],len(values))
        attr.data.foreach_set('color_srgb',values.ravel())
        mesh.materials.append(material(m));mesh.update()
        ob=bpy.data.objects.new(name.split(' / ')[-1]+' · '+m,mesh);cols[seq].objects.link(ob)
        if m in ['mist','lightbeam','spray','streak','cloud','glint','fall']:ob.visible_shadow=False
        obs.append((name,m,ob))
    if 'Guide' in cols:
        cols['Guide'].hide_render=True;cols['Guide'].hide_viewport=True
    return obs

def camera(name,frame,active=True):
    p,f,r,u,fov=frame
    cam=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,cam);sc.collection.objects.link(ob)
    ob.location=p;ob.rotation_euler=basis(r,u,-f).to_euler();cam.sensor_fit='HORIZONTAL';cam.angle=radians(fov)
    cam.clip_start=.02;cam.clip_end=1200;cam.passepartout_alpha=1.0
    if active:sc.camera=ob
    return ob
def lamp(name,t,p,dir,c,power,size=1):
    data=bpy.data.lights.new(name,t);data.energy=power;data.color=lin(c)
    ob=bpy.data.objects.new(name,data);sc.collection.objects.link(ob)
    ob.location=p;ob.rotation_euler=V(dir).to_track_quat('-Z','Y').to_euler()
    if t=='AREA':data.shape='DISK';data.size=size
    if t=='POINT':data.shadow_soft_size=size
    if t=='SUN':data.angle=radians(size)
    return ob
def aimed(loc,target,fov,up=Z):
    f=norm(V(target)-V(loc));r=norm(f.cross(up))
    return V(loc),f,r,r.cross(f),fov
portraits={
  'Portrait':aimed((-.427,-1.32,2.035),(-.586,-.022,1.298),34),
  'Face':aimed((-.472,-.69,1.947),(-.682,-.009,1.345),32),
  'Side':aimed((-1.253,-1.028,1.786),(-.615,-.02,1.315),34),
  'Front':aimed((-.108,-.256,2.283),(-.701,-.006,1.359),34,V((-.87,.27,.42))),
  'Knees':aimed((.62,-1.56,1.364),(.389,-.08,1.023),39),
  'Details':aimed((-.735,-.88,1.478),(-.562,-.084,1.283),36),
  'Study':aimed((-.004,-1.66,1.765),(-.358,-.002,1.219),47),
  'Hands':aimed((.39,-1.012,1.659),(-.127,-.16,1.008),29),
  'Daydream':aimed((-.309,-.871,2.054),(-.639,-.025,1.329),39.7,V((-.4,.10,.93))),
  'Springs':aimed((-1.057,-1.697,1.816),(-.464,.064,1.186),44),
  'Glade':aimed((-.91,-1.96,1.685),(-.263,.16,1.19),56),
  'Pose':aimed((-.196,-2.73,2.25),(-.063,-.014,1.091),40),
  'Turn':aimed((.923,-1.226,1.801),(-.345,-.022,1.116),38),
  'Reverse':aimed((-.418,.746,1.82),(-.463,.026,1.235),52),
  'Overhead':aimed((-.046,-.126,3.665),(-.064,.0,1.078),42,Y)
}
# Inspection cameras share the same point on the head so that orbiting
# changes only the view angle. Three of these views also become in-game portrait bookmarks.
def inspectFace():
    pivot=headWorld((.034,0,.002))
    for label,deg,el in [('Straight',0,0),('Oblique',-38,2),('Silhouette',-87,0),('ReverseFace',42,3),('Low',-28,-15)]:
        ray=headR@norm((cos(radians(deg)),sin(radians(deg)),sin(radians(el))))
        portraits[label]=aimed(pivot+ray*.941,pivot,34,headR@Z)
def rig():
    inspectFace()
    global sunvec
    sunvec=norm((.96,.445,.83))
    lamp('Morning through the pass','SUN',sunvec*12,-sunvec,'fff1dd',4.8,3.7)
    lamp('Sky bounce','AREA',(2,1,3),(-1,-.55,-.78),'c9eaff',150,5)
    lamp('Cove fill','AREA',(-2.7,-1.45,3.2),(.28,.12,-1),'adbde6',42,3.3)
    lamp('Desk lamp','POINT',(-3.77,-.05,1.39),Z,'ffaf5c',14,.19)
    lamp('Beacon','POINT',(-1.645,.84,.325),Z,'ffcf81',1.75,.09)
    lamp('Alcove reading lamp','AREA',(-6.89,-2.32,2.14),(.07,0,-1),'ffbb7a',31,1.17)
    lamp('Field charts','AREA',(-5.18,.12,2.51),(0,.19,-1),'ffcf96',22,1.23)
    lamp('Airlock','AREA',(-4.235,-6.12,2.57),(0,-.17,-1),'ffdba2',19,.82)
    world=bpy.data.worlds.new('Alpine air');sc.world=world;world.use_nodes=True
    tr=world.node_tree;bg=tr.nodes.get('Background')
    bg.inputs[0].default_value=(*lin('b1c8f2'),1);bg.inputs[1].default_value=.79
    cam=camera('01 · The ledge | 3 to 1',getcam(CAM))
    for k,(loc,target) in enumerate([((-3,-2.5,1.63),(.18,.25,.85)),((.81,-2.1,1.68),(4,2,.65)),((-2.05,-1.48,1.3),(-.43,.05,1.12))]):
        f=norm(V(target)-V(loc));r=f.cross(Z).normalized()
        camera('Lookout '+str(k+2),(V(loc),f,r,r.cross(f),73),False)
    global fieldViews
    fieldViews=[
        ('Drafting Table',(-1.87,-2.255,1.93),(-1.587,-1.267,1.079),58),
        ('First Light',(9.56,-3.18,.83),(12.414,13.911,-.83),69),
        ('The Gate',(8.41,-2.99,.69),vp(104,23,-28.14),16.7),
        ('Passage',vp(85.3,21.31,-25.3),vp(106,23.4,-28.46),62),
        ('Upper Terrace',(-.72,-3.89,1.55),(3.54,-5.18,1.22),71),
        ('Observatory',(.21,-4.08,1.55),(-4.18,-.67,1.12),76),
        ('Shortwave',(-4.582,-1.738,1.723),(-4.91,.585,1.35),79),
        ('Shelter',(8.81,-5.24,.88),(-1.47,-1.16,1.31),62)]
    for name,p,tgt,fov in fieldViews:
        camera(name,aimed(p,tgt,fov),False)
    for t in ['Portrait','Side','Pose','Study','Daydream','Springs','Glade','Straight','Oblique','Silhouette']:
        subject=camera(t,portraits[t],False)
        subject.data.dof.use_dof=(t!='Pose')
        target=headWorld(onFace(-.036,-.012)) if t!='Pose' else V((-.44,-.02,1.13))
        subject.data.dof.focus_distance=(subject.location-V(target)).length
        subject.data.dof.aperture_fstop={'Daydream':3.8,'Study':3.4,'Portrait':3.2,'Side':3.7}.get(t,5.5 if t in ('Straight','Oblique','Silhouette') else 3.3)
    sc.render.resolution_x=3000;sc.render.resolution_y=1000;sc.render.resolution_percentage=100
    sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True
    sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=14
    sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
    sc.cycles.sample_clamp_indirect=4
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.09
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath='//Cloudfall.png'
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                space=ar.spaces.active;space.clip_end=1000;space.overlay.show_overlays=False
                space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=11
                space.shading.color_type='VERTEX';space.shading.light='STUDIO';space.shading.show_cavity=True
    return cam
# Small-scale ambient visibility in vertex alpha, separate from the pigment.
# None of the key light or sky illumination is baked into the vertex colours.
def contactTree(obs):
    from mathutils.bvhtree import BVHTree
    coords=[];faces=[]
    for name,m,ob in obs:
        if not (name.startswith('Siesta /') or (name.startswith('Berth /') and m=='fabric')):continue
        if m=='ink' or 'earrings' in name or 'Lashes' in name:continue
        mesh=ob.data
        mesh.calc_loop_triangles()
        n=len(coords)
        pts=np.zeros((len(mesh.vertices),3),dtype=np.float32)
        mesh.vertices.foreach_get('co',pts.ravel())
        indices=np.zeros((len(mesh.loop_triangles),3),dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices',indices.ravel())
        coords.extend(pts.tolist());faces.extend((indices+n).tolist())
    return BVHTree.FromPolygons(coords,faces,all_triangles=True)
def visibility(tree,name,m,me,xyz):
    if not name.startswith('Siesta /') or m in ('ink','glass','metal'):return 1
    radius={'hair':.047,'skin':.087}.get(m,.128)
    strength={'hair':.435,'skin':.313}.get(m,.414)
    eps={'hair':.0014,'skin':.0016}.get(m,.00195)
    if 'hands' in name:radius=.033
    if 'Portrait' in name:radius=.058
    samples=38 if m=='skin' else 26
    dirs=[]
    for k in range(samples):
        z=(k+.5)*2/samples-1;r=sqrt(1-z*z);a=2.39996323*k
        dirs.append(V((r*cos(a),r*sin(a),z)))
    vals=[]
    cast=tree.ray_cast
    for v in me.vertices:
        n=v.normal
        p=v.co+n*eps
        total=.00001;hit=0
        for d in dirs:
            w=d.dot(n)
            if w<=.11:continue
            total+=w
            t=cast(p,d,radius)[3]
            if t!=None:hit+=w*(1-t/radius)**1.21
        vals.append(hit/total)
    a=np.asarray(vals,np.float32)
    # Relax over topology only. A hair wisp cannot bleed into a cheek.
    pairs=np.empty((len(me.edges),2),np.int32);me.edges.foreach_get('vertices',pairs.ravel())
    x,y=pairs.T
    total=np.bincount(x,minlength=len(a))+np.bincount(y,minlength=len(a))
    for _ in range(3):
        acc=np.bincount(x,a[y],minlength=len(a))+np.bincount(y,a[x],minlength=len(a))
        a=(a*1.49+acc)/(1.49+total)
    return 1-strength*a
def export(obs):
    aoTree=contactTree(obs)
    edit=DST/'Explore'/'Assets'/'Editor'
    edit.mkdir(exist_ok=True,parents=True)
    # Efficient triangle stream. Positions stay in Blender coordinates until import.
    with (edit/'Cloud.meshdata').open('wb') as b:
        b.write(struct.pack('<i',len(obs)))
        for name,m,ob in obs:
            me=ob.data;me.calc_loop_triangles()
            for key in [name,m]:
                x=key.encode('utf-8');b.write(struct.pack('<i',len(x)));b.write(x)
            n=len(me.vertices);nn=len(me.loops);nf=len(me.loop_triangles)
            co=np.empty((n,3),np.float32);me.vertices.foreach_get('co',co.ravel())
            normals=np.empty((nn,3),np.float32);me.corner_normals.foreach_get('vector',normals.ravel())
            colors=np.empty((n,4),np.float32);me.color_attributes['Pigment'].data.foreach_get('color_srgb',colors.ravel())
            if name!='Falls / Sun ribbons':colors[:,3]=visibility(aoTree,name,m,me,co)
            inds=np.empty(nn,np.int32);me.loops.foreach_get('vertex_index',inds)
            tris=np.empty((nf,3),np.int32);me.loop_triangles.foreach_get('loops',tris.ravel())
            data=np.empty((nn,7),np.float32)
            data[:,:3]=co[inds];data[:,3:6]=normals
            data[:,6:7].view(np.uint8)[:]=np.rint(colors[inds]*255).astype(np.uint8)
            b.write(struct.pack('<ii',nn,nf));data.tofile(b);tris.tofile(b)
    cp,cf,cr,cu,fov=getcam(CAM)
    details=[]
    for name in ['Portrait','Side','Study','Pose','Daydream','Straight','Oblique','Silhouette']:
        a,b,r,u,f=portraits[name]
        details.append(dict(camera=list(a),forward=list(b),up=list(u),fov=f,depth=(headWorld(onFace(-.036,-.012))-a).dot(b)))
    scenery=[]
    for name,p,tgt,fovDeg in fieldViews:
        a,b,r,u,f=aimed(p,tgt,fovDeg)
        scenery.append(dict(camera=list(a),forward=list(b),up=list(u),fov=f,depth=0.0))
    meta=dict(scenery=scenery,camera=list(cp),forward=list(cf),up=list(cu),fov=fov,sun=list(sunvec),colliders=bounds,details=details)
    (edit/'CloudLayout.json').write_text(json.dumps(meta),encoding='utf-8')
    print('Exported',len(obs),'objects,',sum(len(o[2].data.loop_triangles) for o in obs),'triangles',flush=True)
def render():
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='OPTIX'
        if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
    except Exception as ex: print(ex)
    width=int(args[1]) if len(args)>1 else 1440
    sc.render.resolution_x=width;sc.render.resolution_y=width//3
    sc.cycles.samples=int(args[2]) if len(args)>2 else 8
    sc.render.filepath=str(AUX/((args[3] if len(args)>3 else 'image')+'.png'))
    if MODE in ['study','portraits','gallery']:
        sc.render.resolution_y=round(width*9/16)
        tag=args[3] if len(args)>3 else 'Study'
        sc.render.use_persistent_data=True
        for name in args[4:] or ['Portrait','Pose']:
            ob=sc.objects.get(name)
            if ob is None:ob=camera(name,portraits[name],False)
            sc.camera=ob
            if MODE=='study':ob.data.dof.use_dof=False
            sc.render.filepath=str(AUX/(tag+name+'.png'))
            bpy.ops.render.render(write_still=True)
    else:bpy.ops.render.render(write_still=True)
for i,filename in enumerate(['land','cabin','seat','traveller','props','details','scout','finish','watershed','observatory']):
    if (SRC/(filename+'.py')).exists():
        print('Constructing',filename,round(time.time()-start,2),flush=True)
        random.seed(920+i);noise.seed_set(120+i)
        run(filename)
objects=create_objects()
parts.clear()
rig()
bpy.context.view_layer.update()
if MODE in ['full','export']:
    export(objects)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(DST/'Cloudfall.blend'),compress=True)
if MODE in ['draft','full','study','portraits','gallery']:render()
print('DONE',round(time.time()-start,2),flush=True)
