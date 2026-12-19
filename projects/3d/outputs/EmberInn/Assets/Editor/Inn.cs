using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.IO;
using System.Collections.Generic;
using System;
public class Inn {
[Serializable] public class Shape {public string g,c; public float x,y,z,w,d,h,a,t,u,v,l; public int n;}
[Serializable] public class Data {public Shape[] items;}
static Mesh Polygon(int n,float t){
var vs=new List<Vector3>();var ts=new List<int>();
Vector3 P(int i,bool top){float a=2*Mathf.PI*i/n,r=top?t*.5f:.5f;return new Vector3(Mathf.Cos(a)*r,top?.5f:-.5f,Mathf.Sin(a)*r);}
void Tri(Vector3 a,Vector3 b,Vector3 c){int i=vs.Count;vs.AddRange(new[]{a,b,c});ts.AddRange(new[]{i,i+1,i+2});}
for(int i=0;i<n;i++){
var a=P(i,false);var b=P(i+1,false);var c=P(i,true);var d=P(i+1,true);
Tri(a,c,b);Tri(b,c,d);Tri(Vector3.down*.5f,a,b);Tri(Vector3.up*.5f,d,c);}
var m=new Mesh();m.vertices=vs.ToArray();m.triangles=ts.ToArray();m.RecalculateNormals();return m;}
static Color Col(string hex){ColorUtility.TryParseHtmlString("#"+hex,out var c);return c;}
static void Lamp(Vector3 p,string col,float strength,float range){
var l=new GameObject("Glow").AddComponent<Light>();l.type=LightType.Point;l.transform.position=p;l.color=Col(col);l.intensity=strength;l.range=range;l.renderMode=LightRenderMode.ForcePixel;}
[MenuItem("Inn/Rebuild")]
public static void Build(){
var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
Directory.CreateDirectory("Assets/Palette");AssetDatabase.Refresh();
var groups=new Dictionary<string,Transform>();var mats=new Dictionary<string,Material>();var meshes=new Dictionary<string,Mesh>();
foreach(var s in JsonUtility.FromJson<Data>(File.ReadAllText("Assets/Editor/Inn.json")).items){
if(!groups.ContainsKey(s.g))groups[s.g]=new GameObject(s.g).transform;
var o=GameObject.CreatePrimitive(PrimitiveType.Cube);UnityEngine.Object.DestroyImmediate(o.GetComponent<Collider>());
o.name=s.n==0?"Timber":"Turned";var tr=o.transform;tr.parent=groups[s.g];tr.position=new Vector3(s.x,s.z,s.y);tr.localScale=new Vector3(s.w,s.h,s.d);
var dir=new Vector3(s.u,s.l,s.v);tr.rotation=dir.sqrMagnitude>0?Quaternion.FromToRotation(Vector3.up,dir):Quaternion.Euler(0,-s.a*Mathf.Rad2Deg,0);
if(s.n>0){string id=s.n+"_"+Mathf.RoundToInt(s.t*1000);
if(!meshes.ContainsKey(id)){var m=Polygon(s.n,s.t);AssetDatabase.CreateAsset(m,"Assets/Palette/"+id+".asset");meshes[id]=m;}
o.GetComponent<MeshFilter>().sharedMesh=meshes[id];}
if(!mats.ContainsKey(s.c)){
var mat=new Material(Shader.Find("Standard"));mat.color=Col(s.c);mat.SetFloat("_Glossiness",.09f);
if(s.c=="ffcf43"||s.c=="ff6a14"||s.c=="78dfff"){mat.EnableKeyword("_EMISSION");mat.SetColor("_EmissionColor",mat.color*.88f);}
AssetDatabase.CreateAsset(mat,"Assets/Palette/"+s.c+".mat");mats[s.c]=mat;}
o.GetComponent<Renderer>().sharedMaterial=mats[s.c];}
QualitySettings.pixelLightCount=12;QualitySettings.shadows=ShadowQuality.All;QualitySettings.shadowDistance=60;
RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;RenderSettings.ambientLight=Col("52476a");
var sun=new GameObject("Dusk").AddComponent<Light>();sun.type=LightType.Directional;sun.transform.rotation=Quaternion.Euler(49,-32,0);sun.color=Col("ffdeb8");sun.intensity=.83f;sun.shadows=LightShadows.Soft;sun.shadowStrength=.96f;sun.shadowBias=.012f;sun.shadowNormalBias=.14f;
Lamp(new Vector3(-2.45f,1,1.84f),"ff761b",3,4.3f);
foreach(float x in new[]{-.23f,3.71f})Lamp(new Vector3(x,2.53f,1.42f),"ffba56",2.25f,4);
foreach(float y in new[]{-2,2})Lamp(new Vector3(-4,2.5f,y),"74cfff",1.6f,3.8f);
Lamp(new Vector3(-2.26f,1.7f,-1.19f),"ffb144",1.8f,2.7f);Lamp(new Vector3(1.55f,1.7f,-2.08f),"ffb144",1.8f,2.7f);
var cam=new GameObject("Main Camera").AddComponent<Camera>();cam.tag="MainCamera";cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Col("19172b");cam.orthographic=true;cam.orthographicSize=6.28f;
cam.transform.rotation=Quaternion.Euler(30,-30,0);cam.transform.position=new Vector3(0,1.35f,0)-cam.transform.forward*24;
EditorSceneManager.SaveScene(scene,"Assets/EmberInn.unity");EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene("Assets/EmberInn.unity",true)};AssetDatabase.SaveAssets();
var rt=new RenderTexture(1800,1440,24);rt.antiAliasing=4;cam.targetTexture=rt;cam.Render();RenderTexture.active=rt;var tex=new Texture2D(1800,1440,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,1800,1440),0,0);tex.Apply();File.WriteAllBytes("../Unity.png",tex.EncodeToPNG());cam.targetTexture=null;RenderTexture.active=null;rt.Release();
}}

