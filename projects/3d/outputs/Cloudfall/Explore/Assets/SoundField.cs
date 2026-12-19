using UnityEngine;
public sealed class SoundField: MonoBehaviour
{
    public AudioClip[] planks,steel;
    public AudioSource water,wind,calls,chime,feet;
    public Transform listener;
    public AudioSource shortwave;
    public AudioClip latch;
    public bool IsOn=>shortwave&&shortwave.isPlaying;
    public void Click(){if(latch)AudioSource.PlayClipAtPoint(latch,listener.position,.21f);}
    public void Radio(){
        if(!shortwave)return;
        Click();
        if(shortwave.isPlaying)shortwave.Stop();
        else shortwave.Play();
        Shader.SetGlobalFloat("_StationOn",IsOn?1:0);
    }
    public int woodSteps,metalSteps;
    int sequence;
    float fade;
    void Awake(){
        foreach(var a in new[]{water,wind,calls,chime}){a.volume=0;a.loop=true;a.Play();}
    }
    void Update(){
        fade=Mathf.Min(1,fade+Time.deltaTime*.6f);
        var p=listener.position;
        float outside=Mathf.SmoothStep(.28f,1,Mathf.InverseLerp(-4f,2,p.x));
        float river=Mathf.InverseLerp(15,5,Vector3.Distance(water.transform.position,p));
        wind.volume=fade*(.12f+.29f*outside);
        water.volume=fade*(.079f+river*.29f);
        calls.volume=fade*(.059f+.125f*outside);
        chime.volume=fade*.21f;
    }
    public void Footstep(Vector3 p,bool metal,bool fast){
        if(metal)metalSteps++;else woodSteps++;
        var choices=metal?steel:planks;
        var clip=choices[sequence++%choices.Length];
        feet.transform.position=p+Vector3.up*.073f;
        feet.pitch=Random.Range(.925f,1.067f)*(fast?1.06f:1);
        feet.PlayOneShot(clip,fast?.48f:.386f);
    }
}