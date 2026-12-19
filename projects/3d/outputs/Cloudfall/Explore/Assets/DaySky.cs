using UnityEngine;
[ExecuteAlways]
public class DaySky:MonoBehaviour{
    public Light sun;
    public Vector3 startDir;
    int index=0;
    public string Label=>new[]{"晨光","正午","落日","蓝调时刻"}[index];
    float blend;
    Vector3 a;
    Color b,c,d;
    float power;
    void OnEnable(){if(sun)Set(0);}
    public void Set(int i){
        index=i;blend=1;
        a=startDir;b=c=d=Color.white;power=1;
        Apply();
    }
    public void Shift(){
        a=-sun.transform.forward;b=sun.color;power=sun.intensity;
        c=Shader.GetGlobalColor("_SkyColor");d=Shader.GetGlobalColor("_MistColor");
        index=(index+1)%4;blend=0;
    }
    void Update(){
        if(sun && blend<1){blend=Mathf.Min(1,blend+Time.deltaTime/2.35f);Apply();}
    }
    void Apply(){
        Vector3 aim=startDir;
        Color hue=new Color(1,.943f,.822f),ambient=new Color(.922f,.919f,.991f),mist=new Color(.744f,.852f,.966f);
        float brightness=1.13f;
        if(index==1){aim=new Vector3(.49f,.905f,-.145f);hue=new Color(1,.99f,.965f);ambient=new Color(.99f,.98f,1);mist=new Color(.75f,.89f,.99f);brightness=1.05f;}
        if(index==2){aim=new Vector3(.857f,.28f,-.363f);hue=new Color(1,.656f,.335f);ambient=new Color(.863f,.69f,.775f);mist=new Color(.99f,.72f,.565f);brightness=1.29f;}
        if(index==3){aim=new Vector3(.521f,.31f,.791f);hue=new Color(.486f,.668f,1);ambient=new Color(.46f,.542f,.761f);mist=new Color(.305f,.44f,.67f);brightness=.64f;}
        float t=Mathf.SmoothStep(0,1,blend);
        var dir=Vector3.Slerp(a,aim.normalized,t);
        sun.transform.rotation=Quaternion.LookRotation(-dir);
        sun.color=Color.Lerp(b,hue,t);
        sun.intensity=Mathf.Lerp(power,brightness,t);
        Shader.SetGlobalVector("_SunDir",dir);Shader.SetGlobalFloat("_Solar",sun.intensity);
        Shader.SetGlobalColor("_SkyColor",Color.Lerp(c,ambient,t));
        Shader.SetGlobalColor("_MistColor",Color.Lerp(d,mist,t));
    }
}