using UnityEngine;
[ExecuteAlways,RequireComponent(typeof(Camera))]
public sealed class Prism:MonoBehaviour{
    public Material filter;
    [System.NonSerialized] public float plane;
    void OnEnable(){GetComponent<Camera>().depthTextureMode=DepthTextureMode.Depth;}
    void OnRenderImage(RenderTexture src,RenderTexture dst){
        if(!filter){Graphics.Blit(src,dst);return;}
        filter.SetFloat("_Focus",GetComponent<Camera>().fieldOfView<26?.72f:1f);
        filter.SetFloat("_PortraitDepth",plane);
        Graphics.Blit(src,dst,filter);
    }
}
