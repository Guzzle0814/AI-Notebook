using UnityEngine;
// Plane of the lake is in world metres, matching land.py. The reflection camera
// is transient. Its culling mask excludes the water and translucent waterfall.
[ExecuteAlways,RequireComponent(typeof(Camera))]
public sealed class LakeMirror:MonoBehaviour
{
    public float surface=-31f;
    Camera src,reflected;
    RenderTexture buffer;
    bool drawing;
    int tick;

    Quaternion previous=Quaternion.identity;
    Vector3 previousPosition;
    void OnEnable(){src=GetComponent<Camera>();}
    void OnDisable(){
        Shader.SetGlobalFloat("_LakeEnabled",0);
        if(reflected){reflected.targetTexture=null;Remove(reflected.gameObject);}
        if(buffer){buffer.Release();Remove(buffer);}
    }
    void Remove(Object o){if(Application.isPlaying)Destroy(o);else DestroyImmediate(o);}
    void OnPreCull(){
        if(drawing||!src||src.pixelWidth<1)return;
        var tr=src.transform;
        if(tr.forward.y>.57f || tr.position.x < -3.66f && tr.forward.x<.26f){Shader.SetGlobalFloat("_LakeEnabled",0);return;}
        if(!reflected){
            var go=new GameObject("Mirror Lake / Reflection pass"){hideFlags=HideFlags.HideAndDontSave};
            reflected=go.AddComponent<Camera>();reflected.enabled=false;
        }
        int w=Mathf.Clamp(src.pixelWidth/3,384,900),h=Mathf.Clamp(Mathf.RoundToInt(w/src.aspect),96,1140);
        if(!buffer||buffer.width!=w||buffer.height!=h){
            if(buffer){reflected.targetTexture=null;buffer.Release();Remove(buffer);}
            buffer=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32){name="Mirror Lake",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,hideFlags=HideFlags.HideAndDontSave};buffer.Create();tick=0;
        }
        Shader.SetGlobalTexture("_LakeMirror",buffer);
        Shader.SetGlobalFloat("_LakeEnabled",1);
        if(Application.isPlaying&&tick++%5!=0&&(tr.position-previousPosition).sqrMagnitude<.00025f&&Quaternion.Angle(previous,tr.rotation)<.02f)return;
        previous=tr.rotation;previousPosition=tr.position;
        reflected.CopyFrom(src);reflected.enabled=false;reflected.targetTexture=buffer;
        reflected.rect=new Rect(0,0,1,1);
        reflected.depthTextureMode=DepthTextureMode.None;
        reflected.useOcclusionCulling=false;reflected.allowHDR=false;reflected.allowMSAA=false;
        reflected.cullingMask=(1<<8);reflected.renderingPath=RenderingPath.Forward;
        reflected.aspect=src.aspect;
        var mirror=Matrix4x4.identity;mirror.m11=-1;mirror.m13=2*surface;
        var pos=mirror.MultiplyPoint3x4(tr.position);
        reflected.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(mirror.MultiplyVector(tr.forward),-mirror.MultiplyVector(tr.up)));
        reflected.worldToCameraMatrix=src.worldToCameraMatrix*mirror;
        Vector4 plane=reflected.worldToCameraMatrix.inverse.transpose*new Vector4(0,1,0,-surface+.022f);
        reflected.projectionMatrix=src.CalculateObliqueMatrix(plane);
        bool old=GL.invertCulling;
        drawing=true;
        try{GL.invertCulling=!old;reflected.Render();}
        finally{drawing=false;GL.invertCulling=old;}
    }
}