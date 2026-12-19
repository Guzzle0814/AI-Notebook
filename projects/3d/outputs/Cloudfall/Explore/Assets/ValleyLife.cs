using UnityEngine;

/// <summary>Wind, wingbeats and the breathing of the resting hiker.</summary>
public sealed class ValleyLife:MonoBehaviour{
    public Transform[] swifts;
    public Renderer[] resting;
    Vector3[] centers;
    static readonly Vector3 across=new Vector3(.755f,0,-.656f);
    static readonly Vector3 along=new Vector3(.656f,0,.755f);
    void Awake(){
        var block=new MaterialPropertyBlock();
        block.SetFloat("_Life",1);
        if(resting!=null)foreach(var item in resting)if(item)item.SetPropertyBlock(block);
        centers=new Vector3[swifts.Length];
        for(int i=0;i<swifts.Length;i++){
            var t=swifts[i];centers[i]=t.localPosition;
            block.SetFloat("_Life",2+i*.137f);
            t.GetComponent<Renderer>().SetPropertyBlock(block);
        }
    }
    Vector3 Point(int i,float now){
        float a=now*(i<5?.416f:.364f)+i*.14f;
        return centers[i]+along*(12.6f*Mathf.Sin(a))+
          across*(5.6f*(Mathf.Cos(a)-.52f)) +Vector3.up*(1.75f*Mathf.Sin(1.8f*a+i*.37f)+1.74f);
    }
    void Update(){
        for(int i=0;i<swifts.Length;i++){
            float now=Time.time+1.37f;
            Vector3 q=Point(i,now),forward=Point(i,now+.053f)-q;
            swifts[i].SetPositionAndRotation(q,Quaternion.LookRotation(forward)*Quaternion.Euler(0,0,17*Mathf.Cos(.45f*now+i*.2f))*Quaternion.Euler(0,-64,0));
        }
    }
}