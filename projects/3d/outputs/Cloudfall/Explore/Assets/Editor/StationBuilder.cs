// Rebuild the Unity scene from Blender loop data. Use on the Cloudfall project only.
using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor.Build.Reporting;
using Object=UnityEngine.Object;

public static class StationBuilder
{
    const string scenePath="Assets/Cloudfall.unity", art="Assets/Station/";
    [Serializable] public class Box {public float[] center,size;public string kind;public float yaw;}
    [Serializable] public class Detail {public float[] camera,forward,up;public float fov,depth;}
    [Serializable] public class Info {public Detail[] details,scenery;public float[] camera,forward,up,sun;public float fov;public Box[] colliders;}
    static Vector3 ToWorld(float[] a)=>new Vector3(a[0],a[2],a[1]);
    static string Str(BinaryReader b)=>Encoding.UTF8.GetString(b.ReadBytes(b.ReadInt32()));
    static Dictionary<string,Material> materials;
    static Dictionary<string,Transform> groups;
    static Texture2D texture;
    static T Persist<T>(T obj,string path) where T:Object {
        AssetDatabase.CreateAsset(obj,art+path);
        return obj;
    }
    static Transform Add(Transform parent,string name,Vector3 pos=default) {
        var t=new GameObject(name).transform;t.SetParent(parent,false);t.localPosition=pos;return t;
    }
    static float Wrap(float x,float y,float n){
        float a=x*n,b=y*n;
        return Mathf.Lerp(Mathf.Lerp(Mathf.PerlinNoise(a,b),Mathf.PerlinNoise(a-n,b),x),Mathf.Lerp(Mathf.PerlinNoise(a,b-n),Mathf.PerlinNoise(a-n,b-n),x),y);
    }
    static Texture2D Noise(){
        int n=512;
        var tex=new Texture2D(n,n,TextureFormat.RGBA32,true,true);
        var pixels=new Color32[n*n];
        tex.wrapMode=TextureWrapMode.Repeat;tex.anisoLevel=3;
        var rng=new System.Random(471);
        for(int j=0;j<n;j++)for(int i=0;i<n;i++){
            float x=i/(float)n,y=j/(float)n;
            float a=Wrap(x,y,6),b=Wrap(x,y,16),c=Wrap(x,y,37),d=Wrap(x,y,129);
            pixels[i+j*n]=new Color((a*.61f+b*.26f+c*.13f-.5f)*1.21f+.5f,b*.58f+c*.27f+d*.15f,(float)rng.NextDouble());
        }
        tex.SetPixels32(pixels);tex.Apply(true,true);
        return Persist(tex,"Weather.asset");
    }
    static int Kind(string name){
        switch(name){
        case "stone":return 1;
        case "wood":return 2;
        case "metal":return 3;
        case "water":return 4;
        case "leaf":return 5;
        case "grass":return 6;
        case "lamp":case "led":return 7;
        case "glint":return 13;
        case "fabric":return 8;
        case "skin":return 9;
        case "hair":return 10;
        case "glass":return 11;
        case "foam":return 12;
        case "fall":return -1;
        case "streak":return -2;
        case "cloud":return -3;
        case "mist":case "spray":return -4;
        case "lightbeam":return -5;
        default:return 0;
        }
    }
    static Material Surface(string id){
        if(materials.TryGetValue(id,out var m))return m;
        int kind=Kind(id);
        var shader=Shader.Find(id=="sky"?"Cloudfall/AlpineSky":kind<0?"Cloudfall/Veil":"Cloudfall/Pigment");
        if(!shader||!shader.isSupported)throw new Exception("Shader not loaded "+id);
        m=new Material(shader);
        if(id!="sky")m.SetFloat("_Kind",Mathf.Abs(kind));
        m.SetTexture("_Grain",texture);
        materials[id]=Persist(m,id+".mat");return m;
    }
    static void LoadScene(PassWalker walker){
        groups=new Dictionary<string,Transform>();
        var guide=walker.puppet=Add(walker.transform,"Hiker");
        walker.chest=Add(guide,"Jacket",Vector3.up*.86f);
        walker.armL=Add(guide,"Left shoulder",new Vector3(-.18f,1.32f,0));
        walker.armR=Add(guide,"Right shoulder",new Vector3(.18f,1.32f,0));
        walker.legL=Add(guide,"Left hip",new Vector3(-.102f,.845f,0));
        walker.legR=Add(guide,"Right hip",new Vector3(.102f,.845f,0));
        walker.shinL=Add(walker.legL,"Left knee",-.41f*Vector3.up);
        walker.shinR=Add(walker.legR,"Right knee",-.41f*Vector3.up);
        var anchors=new Dictionary<string,Transform>{
          {"Body",walker.chest},{"Left arm",walker.armL},{"Right arm",walker.armR},
          {"Left thigh",walker.legL},{"Right thigh",walker.legR},{"Left calf",walker.shinL},{"Right calf",walker.shinR}
        };
        long triCount=0;
        using(var b=new BinaryReader(File.OpenRead("Assets/Editor/Cloud.meshdata"))){
            int n=b.ReadInt32();
            for(int g=0;g<n;g++){
                string name=Str(b),id=Str(b);
                string[] split=name.Split(new[]{" / "},StringSplitOptions.None);
                int nv=b.ReadInt32(),nf=b.ReadInt32();triCount+=nf;
                var pts=new Vector3[nv];var ns=new Vector3[nv];var col=new Color32[nv];var tris=new int[nf*3];
                Vector3 offset=Vector3.zero;
                Transform parent;
                if(split[0]=="Guide"){
                    parent=anchors[split[1]];
                    offset=guide.InverseTransformPoint(parent.position);
                }else if(!groups.TryGetValue(split[0],out parent))groups[split[0]]=parent=Add(null,split[0]);
                for(int j=0;j<nv;j++){
                    float x=b.ReadSingle(),y=b.ReadSingle(),z=b.ReadSingle();
                    pts[j]=new Vector3(x,z,y)-offset;
                    x=b.ReadSingle();y=b.ReadSingle();z=b.ReadSingle();
                    ns[j]=new Vector3(x,z,y);
                    col[j]=new Color32(b.ReadByte(),b.ReadByte(),b.ReadByte(),b.ReadByte());
                }
                for(int j=0;j<tris.Length;j+=3){
                    tris[j]=b.ReadInt32();tris[j+2]=b.ReadInt32();tris[j+1]=b.ReadInt32();
                }
                var mesh=new Mesh{indexFormat=nv>65534?IndexFormat.UInt32:IndexFormat.UInt16,name=split[1]};
                if(split[0]=="Swifts"){
                    var frame=new Bounds(pts[0],Vector3.zero);
                    foreach(var point in pts)frame.Encapsulate(point);
                    offset=frame.center;
                    for(int j=0;j<pts.Length;j++)pts[j]-=offset;
                }
                mesh.vertices=pts;mesh.normals=ns;mesh.colors32=col;mesh.triangles=tris;mesh.RecalculateBounds();
                if(Kind(id)<0)mesh.bounds=new Bounds(mesh.bounds.center,mesh.bounds.size+Vector3.one*4);
                var o=Add(parent,split[1]+" · "+id).gameObject;
                if(split[0]=="Swifts"){o.transform.localPosition=offset;mesh.bounds=new Bounds(Vector3.zero,Vector3.one*1.6f);}
                if(id=="water"||id=="foam"||Kind(id)<0)o.layer=4;
                else if(split[0]=="Valley"||split[0]=="Islands"||split[0]=="Grotto")o.layer=8;
                o.AddComponent<MeshFilter>().sharedMesh=Persist(mesh,"Form"+g.ToString("D3")+".asset");
                var rend=o.AddComponent<MeshRenderer>();
                rend.sharedMaterial=Surface(id);
                rend.lightProbeUsage=LightProbeUsage.Off;rend.reflectionProbeUsage=ReflectionProbeUsage.Off;
                if(Kind(id)<0||id=="water"||id=="foam"||id=="glint"){rend.shadowCastingMode=ShadowCastingMode.Off;rend.receiveShadows=false;}
                else rend.shadowCastingMode=ShadowCastingMode.TwoSided;
            }
            if(b.BaseStream.Position!=b.BaseStream.Length)throw new Exception("Geometry stream malformed");
            Debug.Log("STATION: "+n+" mesh groups, "+triCount+" triangles");
        }
        var life=groups["Swifts"].gameObject.AddComponent<ValleyLife>();
        life.swifts=new Transform[groups["Swifts"].childCount];
        for(int i=0;i<life.swifts.Length;i++)life.swifts[i]=groups["Swifts"].GetChild(i);
        life.resting=groups["Siesta"].GetComponentsInChildren<Renderer>();
        guide.gameObject.SetActive(false);
    }
    static AudioClip Clip(string name){
        var c=AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Sound/"+name+".wav");
        if(!c)throw new Exception("Missing clip: "+name);return c;
    }
    static void MakeAudio(PassWalker w){
        var env=Add(null,"Sound field");
        var sf=w.soundscape=env.gameObject.AddComponent<SoundField>();sf.listener=w.eyes.transform;
        AudioSource Source(string name,Vector3 pos,float spatial,float near){
            var src=Add(env,name,pos).gameObject.AddComponent<AudioSource>();src.playOnAwake=false;
            src.spatialBlend=spatial;src.dopplerLevel=0;src.minDistance=near;
            src.maxDistance=33;src.rolloffMode=AudioRolloffMode.Logarithmic;
            if(name!="Steps")src.clip=Clip(name);
            return src;
        }
        sf.wind=Source("Valley",Vector3.zero,0,1);
        sf.water=Source("Cascade",new Vector3(4.1f,1.45f,4.26f),.83f,6.8f);
        sf.calls=Source("Swifts",new Vector3(8.68f,3.8f,-4),.61f,8);
        sf.chime=Source("Porcelain",new Vector3(3.006f,2.199f,-5.052f),.91f,2.94f);
        sf.shortwave=Source("Shortwave",new Vector3(-5.51f,1.21f,.506f),.95f,1.52f);
        sf.shortwave.volume=.36f;sf.shortwave.loop=true;sf.latch=Clip("Latch");
        sf.feet=Source("Steps",Vector3.zero,.33f,2);
        sf.planks=new AudioClip[4];sf.steel=new AudioClip[4];
        for(int i=0;i<4;i++){sf.planks[i]=Clip("Cedar"+i);sf.steel[i]=Clip("Grate"+i);}
    }
    public static void Construct(){
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        Directory.CreateDirectory(art);AssetDatabase.Refresh();
        var info=JsonUtility.FromJson<Info>(File.ReadAllText("Assets/Editor/CloudLayout.json"));
        var player=Add(null,"Explorer");
        player.gameObject.layer=2;
        var motor=player.gameObject.AddComponent<CharacterController>();
        motor.height=1.771f;motor.center=Vector3.up*.887f;
        motor.radius=.245f;motor.skinWidth=.023f;motor.stepOffset=.212f;motor.minMoveDistance=0;
        var w=player.gameObject.AddComponent<PassWalker>();
        materials=new Dictionary<string,Material>();
        AssetDatabase.StartAssetEditing();
        try{texture=Noise();LoadScene(w);}
        finally{AssetDatabase.StopAssetEditing();}
        var solids=Add(null,"Solid surfaces");
        foreach(var box in info.colliders){
            var tr=Add(solids,box.kind,ToWorld(box.center));
            tr.rotation=Quaternion.Euler(0,-box.yaw,0);
            tr.gameObject.AddComponent<BoxCollider>().size=ToWorld(box.size);
        }
        var lamp=Add(null,"Daylight").gameObject.AddComponent<Light>();
        lamp.type=LightType.Directional;lamp.shadows=LightShadows.Soft;
        lamp.shadowBias=.019f;lamp.shadowNormalBias=.23f;lamp.shadowNearPlane=.09f;
        lamp.shadowStrength=.96f;lamp.shadowCustomResolution=4096;
        var sky=w.sky=lamp.gameObject.AddComponent<DaySky>();
        sky.startDir=ToWorld(info.sun);sky.sun=lamp;sky.Set(0);
        RenderSettings.sun=lamp;RenderSettings.skybox=Surface("sky");
        RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.58f,.62f,.73f);
        var matte=Add(null,"Letterbox").gameObject.AddComponent<Camera>();matte.depth=-5;
        matte.backgroundColor=new Color(.045f,.071f,.1f);matte.cullingMask=0;matte.clearFlags=CameraClearFlags.SolidColor;
        var cam=w.eyes=Add(null,"Main Camera").gameObject.AddComponent<Camera>();
        cam.tag="MainCamera";cam.depth=0;cam.clearFlags=CameraClearFlags.Skybox;
        cam.renderingPath=RenderingPath.Forward;cam.nearClipPlane=.033f;cam.farClipPlane=570;cam.allowHDR=false;
        cam.allowMSAA=true;
        w.shots=Array.ConvertAll(info.details,d=>new PassWalker.Shot {position=ToWorld(d.camera),forward=ToWorld(d.forward),up=ToWorld(d.up),horizontal=d.fov,depth=d.depth});
        w.views=Array.ConvertAll(info.scenery,d=>new PassWalker.Shot {position=ToWorld(d.camera),forward=ToWorld(d.forward),up=ToWorld(d.up),horizontal=d.fov,depth=d.depth});
        w.lookout=ToWorld(info.camera);w.aim=ToWorld(info.forward);w.cameraUp=ToWorld(info.up);w.horizontalFov=info.fov;
        cam.gameObject.AddComponent<AudioListener>();
        cam.gameObject.AddComponent<LakeMirror>();
        var post=cam.gameObject.AddComponent<Prism>();
        post.filter=Persist(new Material(Shader.Find("Hidden/PassPrism")),"Finish.mat");
        player.SetPositionAndRotation(new Vector3(-2.21f,.035f,-3.06f),Quaternion.Euler(0,36,0));
        w.Initialize();cam.transform.SetPositionAndRotation(w.lookout,Quaternion.LookRotation(w.aim,w.cameraUp));cam.fieldOfView=Camera.HorizontalToVerticalFieldOfView(info.fov,1.777778f);
        MakeAudio(w);
        QualitySettings.antiAliasing=4;QualitySettings.shadowDistance=86;
        PlayerSettings.companyName="Ridge Survey";PlayerSettings.productName="Cloudfall";
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;PlayerSettings.defaultScreenWidth=1600;PlayerSettings.defaultScreenHeight=900;
        PlayerSettings.resizableWindow=true;PlayerSettings.runInBackground=false;
        EditorSceneManager.SaveScene(scene,scenePath);EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(scenePath,true)};
        AssetDatabase.SaveAssets();
        Sample();
    }
    static string Dir=>Path.GetFullPath(Path.Combine(Application.dataPath,"../../../../work/cloud"));
    public static void Sample(){
        EditorSceneManager.OpenScene(scenePath);
        var w=Object.FindFirstObjectByType<PassWalker>();
        w.Initialize();w.sky.Set(0);Physics.SyncTransforms();
        var cam=w.eyes;
        Capture(cam,"Vista",1800,600,true);
        for(int i=0;i<w.ShotCount;i++){
            w.Portrait(i);Capture(cam,"Lens"+i,1600,900);
        }
        w.LeavePortrait();Debug.Log("STATION: portraits "+w.ShotCount);
        if(w.views.Length!=8)throw new Exception("Data missing for station cameras");
        for(int s=0;s<w.views.Length;s++){
            w.Survey(s);Capture(cam,"Field"+s,1536,864);
            if(!w.InSurvey || w.SelectedShot!=s)throw new Exception("Field lens failed");
        }
        w.sky.Set(3);w.Survey(4);Capture(cam,"Night",1536,864);
        w.sky.Set(2);w.Survey(1);Capture(cam,"FallSunset",1536,864);
        w.sky.Set(0);w.LeavePortrait();
        Debug.Log("STATION: scenery "+w.views.Length);
        w.Scenic(false,false);
        Capture(cam,"Start",1280,720);
        w.Place(new Vector3(-1.93f,.04f,-.603f),80,17);
        Capture(cam,"Seat",1280,720);
        w.Place(new Vector3(9.2f,-.906f,-3.962f),11,9);
        Capture(cam,"Lake",1280,720);
        w.Place(new Vector3(.6f,.03f,-4.35f),-54,6);
        Capture(cam,"Interior",1280,720);
        w.Place(new Vector3(-3.85f,.03f,-3.362f),-13,8); Capture(cam,"Radio",1280,720);
        w.Place(new Vector3(-3.77f,.03f,-2.252f),-90,9);Capture(cam,"Bunk",1280,720);
        w.Place(new Vector3(-3.024f,.03f,-2.167f),194,7); Capture(cam,"Gate",1280,720);
        w.Place(new Vector3(7.521f,-.9f,-4.051f),-68,-26); Capture(cam,"Spring",1280,720);
        cam.transform.SetPositionAndRotation(w.lookout,Quaternion.LookRotation(w.aim,w.cameraUp));w.sky.Set(2);Capture(cam,"Gold",1800,600,true);
        w.sky.Set(3);Capture(cam,"Blue",1800,600,true);
        w.sky.Set(0);
        w.Place(new Vector3(-.16f,.03f,-3.82f),128,12);Capture(cam,"Shade",1280,720);
        w.Place(new Vector3(6.98f,-.91f,-5.12f),23,8); Capture(cam,"Scope",1280,720);
        w.Place(new Vector3(8.85f,-.91f,-5.04f),-84,5); Capture(cam,"Return",1280,720);
        w.Place(new Vector3(-.35f,.03f,-4.89f),90,9);w.Third(true);Capture(cam,"Trail",1280,720);
        w.Third(false);w.Place(new Vector3(-.35f,.03f,-4.89f),90,9);
        void Advance(float direction,int steps){for(int i=0;i<steps;i++)w.Step(new Vector2(0,direction),Vector2.zero,false,1f/60);}
        Advance(1,359);var v=w.transform.position;
        Debug.Log("STATION: overlook "+v.ToString("F3"));
        Advance(-1,357);var v2=w.transform.position;
        Debug.Log("STATION: returning "+v2.ToString("F3"));
        if(v.x<9||v.x>10.13f||v.y< -1.1f||v2.x>1||v2.y<-.07f)throw new Exception("Walkway test failed");
        Debug.Log("STATION: ascent, descent and edge pass");
    }
    static void Capture(Camera camera,string name,int x,int y,bool cinematic=false){
        Directory.CreateDirectory(Dir);float fov=camera.fieldOfView;
        camera.rect=new Rect(0,0,1,1);if(cinematic)camera.fieldOfView=Camera.HorizontalToVerticalFieldOfView(44,3f);
        var rt=RenderTexture.GetTemporary(x,y,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
        var old=RenderTexture.active;camera.targetTexture=rt;camera.Render();RenderTexture.active=rt;
        var pic=new Texture2D(x,y,TextureFormat.RGB24,false);pic.ReadPixels(new Rect(0,0,x,y),0,0);pic.Apply();
        File.WriteAllBytes(Path.Combine(Dir,name+".png"),pic.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=old;RenderTexture.ReleaseTemporary(rt);Object.DestroyImmediate(pic);
        camera.fieldOfView=fov;
    }
    public static void Player(){
        var target=Environment.GetEnvironmentVariable("CLOUDFALL_OUTPUT")??"../Windows/Cloudfall.exe";
        var report=BuildPipeline.BuildPlayer(new[]{scenePath},target,BuildTarget.StandaloneWindows64,BuildOptions.None);
        if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Build failed: "+report.summary.result);
        Debug.Log("STATION: packaged "+report.summary.totalSize);
    }
}
