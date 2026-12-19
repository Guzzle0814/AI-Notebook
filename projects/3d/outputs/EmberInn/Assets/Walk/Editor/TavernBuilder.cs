using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

public static class TavernBuilder {
 const string Dir="Assets/Walk/", Level=Dir+"AfterHours.unity";
 [Serializable] public class Chunk {public string name;public int count;}
 [Serializable] public class Bound {public string name;public float x,y,z,w,d,h,angle;public bool round;}
 [Serializable] public class LightInfo {public float x,y,z,intensity,range,glow,motion;public string color;public bool shadow;}
 [Serializable] public class Data {public Chunk[] parts;public Bound[] bounds;public LightInfo[] lights;}
 static T Asset<T>(T obj,string name) where T:Object{
    AssetDatabase.CreateAsset(obj,Dir+"Art/"+name);
    return obj;
 }
 static Transform Child(Transform parent,string name,Vector3 position=default){
    Transform item=new GameObject(name).transform;
    item.SetParent(parent,false);
    item.localPosition=position;
    return item;
 }
 static float Tile(float x,float y,int n){
    return Mathf.Lerp(Mathf.Lerp(Mathf.PerlinNoise(x*n,y*n),Mathf.PerlinNoise((x-1)*n,y*n),x),
    Mathf.Lerp(Mathf.PerlinNoise(x*n,(y-1)*n),Mathf.PerlinNoise((x-1)*n,(y-1)*n),x),y);
 }
 static Texture2D Texture(Bound[] bounds,bool contact){
    const int N=512;
    var tex=new Texture2D(N,N,TextureFormat.RGBA32,true,true);
    var pixels=new Color32[N*N];
    tex.wrapMode=contact?TextureWrapMode.Clamp:TextureWrapMode.Repeat;
    for(int y=0;y<N;y++)for(int x=0;x<N;x++){
        float u=x/(float)N,v=y/(float)N;
        if(!contact){
            float grain=.7f*Tile(u,v,12)+.22f*Tile(u,v,28)+.08f*Tile(u,v,77);
            pixels[x+N*y]=new Color((grain-.5f)*1.45f+.5f,Tile(u,v,124),0);
        }else{
            float shade=1;
            foreach(var b in bounds){
                if(b.name=="Floor")continue;
                float dx=Mathf.Abs(u*12-6-b.x),dz=Mathf.Abs(v*10-5-b.z);
                bool swap=Mathf.Abs(Mathf.Sin(b.angle*Mathf.Deg2Rad))>.5f;
                float r=b.round?Mathf.Sqrt(dx*dx+dz*dz)-.36f*b.w:Mathf.Max(dx-(swap?b.d:b.w)*.5f,dz-(swap?b.w:b.d)*.5f);
                shade=Mathf.Min(shade,.41f+.59f*Mathf.SmoothStep(0,1,Mathf.Clamp01((r+.22f)/.72f)));
            }
            pixels[x+N*y]=new Color(shade,shade,shade);
        }
    }
    tex.SetPixels32(pixels);
    tex.Apply(true,true);
    return Asset(tex,contact?"Contact.asset":"Oak.asset");
 }
 static Mesh Import(BinaryReader r,Chunk part){
    int n=part.count;
    var vertices=new Vector3[n];var normals=new Vector3[n];var uv=new Vector2[n];var colors=new Color32[n];var triangles=new int[n];
    for(int i=0;i<n;i++){
        vertices[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        normals[i]=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        uv[i]=new Vector2(r.ReadSingle(),r.ReadSingle());
        int hex=(int)r.ReadSingle();
        colors[i]=new Color32((byte)(hex>>16),(byte)(hex>>8),(byte)hex,(byte)(r.ReadSingle()*16));
        triangles[i]=i+2-2*(i%3);
    }
    var mesh=new Mesh{name=part.name,indexFormat=IndexFormat.UInt32};
    mesh.vertices=vertices;mesh.normals=normals;mesh.uv=uv;mesh.colors32=colors;mesh.triangles=triangles;
    mesh.RecalculateBounds();
    return Asset(mesh,part.name+".asset");
 }
 static void MakeRoom(Data data,Transform room,Transform player,Traveller actor){
    var mat=new Material(Shader.Find("Ember/Handcrafted"));
    mat.SetTexture("_Grain",Texture(data.bounds,false));mat.SetTexture("_Shade",Texture(data.bounds,true));
    Asset(mat,"Craft.mat");
    var glow=Asset(new Material(Shader.Find("Ember/Glow")),"Bloom.mat");
    using(var reader=new BinaryReader(File.OpenRead(Dir+"Editor/InnMesh.bytes"))){
        foreach(var part in data.parts){
            var o=Child(part.name.StartsWith("@")?player:room,part.name);
            o.gameObject.AddComponent<MeshFilter>().sharedMesh=Import(reader,part);
            o.gameObject.AddComponent<MeshRenderer>().sharedMaterial=mat;
            switch(part.name){
                case "@Hood":o.GetComponent<MeshRenderer>().shadowCastingMode=ShadowCastingMode.ShadowsOnly;break;
                case "@Left boot":actor.leftLeg=o;o.localPosition=new Vector3(-.115f,.883f,-.075f);break;
                case "@Right boot":actor.rightLeg=o;o.localPosition=new Vector3(.115f,.883f,-.075f);break;
                case "@Left glove":actor.leftArm=o;o.localPosition=new Vector3(-.244f,1.395f,-.021f);break;
                case "@Right glove":actor.rightArm=o;o.localPosition=new Vector3(.244f,1.395f,-.021f);break;
            }
        }
    }
    var obstacles=Child(null,"Collision");
    foreach(var b in data.bounds){
        var obj=Child(obstacles,b.name,new Vector3(b.x,b.y,b.z));
        obj.localRotation=Quaternion.Euler(0,b.angle,0);
        if(!b.round)obj.gameObject.AddComponent<BoxCollider>().size=new Vector3(b.w,b.h,b.d);
        else {
            // Rings of box colliders keep the vertical sides of short, wide furniture.
            for(int k=0;k<6;k++){
                var strip=Child(obj,"Rim");
                strip.localRotation=Quaternion.Euler(0,k*30,0);
                strip.gameObject.AddComponent<BoxCollider>().size=new Vector3(b.w*.967f,b.h,b.d*.2588f);
            }
        }
    }
    var lighting=Child(null,"Flame and moonlight");
    actor.lamps=new Light[data.lights.Length];actor.flicker=new float[data.lights.Length];
    int i=0;
    foreach(var info in data.lights){
        var o=Child(lighting,info.motion>0?"Firelight":"Fill",new Vector3(info.x,info.y,info.z));
        var l=o.gameObject.AddComponent<Light>();l.type=LightType.Point;
        ColorUtility.TryParseHtmlString("#"+info.color,out var col);l.color=col;
        l.range=info.range;l.intensity=info.intensity;
        l.renderMode=LightRenderMode.ForcePixel;
        if(info.shadow){l.shadows=LightShadows.Soft;l.shadowStrength=.78f;l.shadowBias=.022f;l.shadowNormalBias=.21f;l.shadowNearPlane=.065f;l.shadowCustomResolution=1024;}
        if(info.glow>0){
            var halo=GameObject.CreatePrimitive(PrimitiveType.Quad);
            Object.DestroyImmediate(halo.GetComponent<Collider>());halo.name="Aureole";
            halo.transform.SetParent(o,false);halo.transform.localScale=Vector3.one*info.glow;
            var rend=halo.GetComponent<Renderer>();rend.sharedMaterial=glow;rend.shadowCastingMode=ShadowCastingMode.Off;rend.receiveShadows=false;
        }
        actor.lamps[i]=l;actor.flicker[i++]=info.motion;
    }
 }
 public static void Create(){
    Directory.CreateDirectory(Dir+"Art");AssetDatabase.Refresh();
    var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
    var data=JsonUtility.FromJson<Data>(File.ReadAllText(Dir+"Editor/InnLayout.json"));
    var player=Child(null,"Traveller",new Vector3(0,.01f,-3.79f));
    var controller=player.gameObject.AddComponent<CharacterController>();
    controller.height=1.82f;controller.radius=.292f;controller.center=Vector3.up*.91f;
    controller.skinWidth=.024f;controller.stepOffset=.14f;controller.minMoveDistance=0;
    var actor=player.gameObject.AddComponent<Traveller>();
    var view=Child(player,"First person",new Vector3(0,1.655f,.086f));view.localRotation=Quaternion.Euler(6,0,0);
    var camera=view.gameObject.AddComponent<Camera>();camera.tag="MainCamera";camera.nearClipPlane=.038f;camera.farClipPlane=50;
    camera.fieldOfView=70;camera.allowHDR=false;camera.allowMSAA=true;camera.renderingPath=RenderingPath.Forward;
    view.gameObject.AddComponent<AudioListener>();
    actor.eyes=view;
    MakeRoom(data,Child(null,"The Gilded Stag"),player,actor);
    RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.32f,.265f,.335f);
    RenderSettings.fog=true;RenderSettings.fogColor=new Color(.315f,.176f,.186f);
    RenderSettings.fogMode=FogMode.ExponentialSquared;RenderSettings.fogDensity=.031f;
    QualitySettings.pixelLightCount=16;
    EditorSceneManager.SaveScene(scene,Level);
    EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Level,true),new EditorBuildSettingsScene("Assets/EmberInn.unity",true)};
    AssetDatabase.SaveAssets();
    Physics.SyncTransforms();
    Test(actor);
    Preview(camera,"Entry",null,Vector3.zero);
    Preview(camera,"Hearth",new Vector3(-1.56f,1.65f,.04f),new Vector3(-3,1.94f,3.7f));
    Preview(camera,"Bar",new Vector3(-.98f,1.65f,.02f),new Vector3(2,1.45f,2.49f));
    actor.transform.position=new Vector3(4,0,3);
    Preview(camera,"Seats",new Vector3(-.55f,1.65f,1.18f),new Vector3(-3.12f,1.32f,-1.42f));
    actor.transform.position=new Vector3(0,.01f,-3.79f);
    camera.transform.localPosition=new Vector3(0,1.655f,.231f);
    Preview(camera,"Boots",null,Vector3.right*82);
 }
 static void Test(Traveller t){
    var tr=t.transform;var start=tr.position;var body=t.GetComponent<CharacterController>();
    void Reset(Vector3 v){body.enabled=false;tr.SetPositionAndRotation(v,Quaternion.identity);body.enabled=true;Physics.SyncTransforms();}
    void Move(Vector2 axis,int frames){for(int i=0;i<frames;i++)t.Step(axis,Vector2.zero,false,1f/60);}
    Move(Vector2.up,75);
    Debug.Log("Walk towards bar "+tr.position);
    if(tr.position.z < -1.3f)throw new Exception("Blocked on spawn");
    Reset(new Vector3(1.01f,.01f,-.66f));Move(Vector2.up,125);
    Debug.Log("Counter stop "+tr.position);
    if(tr.position.z>1.29f||tr.position.z<-.5f)throw new Exception("Bar collision");
    Reset(start);Move(Vector2.down,80);
    if(tr.position.z< -4.25f)throw new Exception("Door");
    Reset(start);Move(Vector2.up,60);Move(Vector2.left,100);
    Debug.Log("Dining stop "+tr.position);
    if(tr.position.x< -2.14f)throw new Exception("Table");
    Reset(new Vector3(-2.93f,.01f,.3f));Move(Vector2.up,150);
    Debug.Log("Hearth stop "+tr.position);
    if(tr.position.z>3)throw new Exception("Hearth");
    Reset(start);t.Step(Vector2.zero,new Vector2(45,80),false,.016f);
    if(Vector3.Dot(tr.forward,Vector3.right)<.95f)throw new Exception("Look");
    Reset(start);t.eyes.localPosition=new Vector3(0,1.655f,.086f);t.eyes.localRotation=Quaternion.Euler(6,0,0);
    Reset(start);Move(Vector2.up,59);Move(Vector2.left,19);Move(Vector2.up,130);Move(Vector2.right,75);
    Debug.Log("Walk to back aisle "+tr.position);
    if(tr.position.x<1||tr.position.z<3)throw new Exception("Back bar access");
    Reset(start);t.eyes.localPosition=new Vector3(0,1.655f,.086f);t.eyes.localRotation=Quaternion.Euler(6,0,0);
    foreach(var limb in new[]{t.leftLeg,t.rightLeg,t.leftArm,t.rightArm})limb.localRotation=Quaternion.identity;
    Debug.Log("Movement and collision checks passed");
 }
 static void Preview(Camera cam,string id,Vector3? eye,Vector3 target){
    var t=cam.transform;var pos=t.position;var rot=t.rotation;
    if(eye.HasValue){t.position=eye.Value;t.LookAt(target);}else if(target.x!=0)t.localRotation=Quaternion.Euler(target);
    var rt=new RenderTexture(1600,900,24){antiAliasing=4};
    cam.targetTexture=rt;cam.Render();RenderTexture.active=rt;
    var image=new Texture2D(1600,900,TextureFormat.RGB24,false);
    image.ReadPixels(new Rect(0,0,1600,900),0,0);image.Apply();
    File.WriteAllBytes("../"+id+".png",image.EncodeToPNG());
    RenderTexture.active=null;cam.targetTexture=null;rt.Release();Object.DestroyImmediate(image);
    t.SetPositionAndRotation(pos,rot);
 }
 public static void Package(){
    PlayerSettings.fullScreenMode=FullScreenMode.Windowed;PlayerSettings.defaultScreenWidth=1440;PlayerSettings.defaultScreenHeight=810;PlayerSettings.resizableWindow=true;
    var report=BuildPipeline.BuildPlayer(new[]{Level},"../Windows/EmberInn.exe",BuildTarget.StandaloneWindows64,BuildOptions.None);
    if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Build failed");
 }
}