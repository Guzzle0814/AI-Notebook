using UnityEngine;

// Movement is in metres. Camera bob uses actual speed to stop when walking into a wall.
[RequireComponent(typeof(CharacterController))]
public class Traveller : MonoBehaviour {
    public Transform eyes,leftLeg,rightLeg,leftArm,rightArm;
    public Light[] lamps;
    public float[] flicker;
    public float sensitivity=2.1f;
    CharacterController body;
    float[] power;
    float pitch=6, phase, weight, sway;
    bool captured;
    Vector3 start;
    Quaternion heading;

    void Awake(){
        body=GetComponent<CharacterController>();
        start=transform.position;
        heading=transform.rotation;
        power=new float[lamps.Length];
        for(int i=0;i<lamps.Length;i++)power[i]=lamps[i].intensity;
    }
    void Start(){
        QualitySettings.pixelLightCount=16;
        QualitySettings.antiAliasing=4;
        QualitySettings.shadowDistance=26;
        Application.targetFrameRate=120;
        Capture(false);
    }
    void Capture(bool on){
        captured=on;
        Cursor.lockState=on?CursorLockMode.Locked:CursorLockMode.None;
        Cursor.visible=!on;
    }
    void OnApplicationFocus(bool focus){if(!focus)Capture(false);}
    void OnDisable(){Capture(false);}

    public void Step(Vector2 axis,Vector2 look,bool run,float dt){
        transform.Rotate(0,look.x*sensitivity,0);
        pitch=Mathf.Clamp(pitch-look.y*sensitivity,-82,84);
        var delta=transform.TransformDirection(new Vector3(axis.x,0,axis.y));
        var from=transform.position;
        if(!body)body=GetComponent<CharacterController>();
        body.Move((Vector3.ClampMagnitude(delta,1)*(run?4.15f:2.35f)+Vector3.down*2)*dt);
        var moved=transform.position-from;
        moved.y=0;
        phase+=moved.magnitude*4.4f;
        weight=Mathf.MoveTowards(weight,Mathf.Clamp01(moved.magnitude/(dt*1.95f+.00001f)),dt*6);
        float stride=Mathf.Sin(phase)*weight;
        sway=Mathf.Lerp(sway,Mathf.Clamp(look.x,-3,3),dt*9);
        eyes.localPosition=new Vector3(stride*.016f,1.655f+.016f*weight*Mathf.Cos(phase*2),.086f+.145f*Mathf.SmoothStep(0,1,Mathf.InverseLerp(30,76,pitch)));
        eyes.localRotation=Quaternion.Euler(pitch,0,-.35f*sway);
        leftLeg.localRotation=Quaternion.Euler(24*stride,0,0);
        rightLeg.localRotation=Quaternion.Euler(-24*stride,0,0);
        float idle=1.45f*Mathf.Sin(Time.time*2.19f);
        leftArm.localRotation=Quaternion.Euler(-16*stride+idle,0,-3);
        rightArm.localRotation=Quaternion.Euler(16*stride+idle,0,3);
    }
    void Update(){
        for(int i=0;i<lamps.Length;i++){
            float t=Time.time;
            lamps[i].intensity=power[i]*(1+flicker[i]*(Mathf.PerlinNoise(i+.7f,t*5)*2-1+.32f*Mathf.Sin(t*8+i)));
        }
        if(Input.GetKeyDown(KeyCode.Escape))Capture(false);
        if(!Application.isEditor && Input.GetKeyDown(KeyCode.Q) && !captured)Application.Quit();
        if(!captured){
            if(Input.GetMouseButtonDown(0) || Input.GetKeyDown(KeyCode.Return)) Capture(true);
            return;
        }
        if(Cursor.lockState!=CursorLockMode.Locked){Capture(false);return;}
        if(Input.GetKeyDown(KeyCode.R)){
            body.enabled=false;
            transform.SetPositionAndRotation(start,heading);
            body.enabled=true;
            pitch=6;phase=weight=sway=0;
        }
        Vector2 input=new Vector2((Input.GetKey(KeyCode.D)?1:0)-(Input.GetKey(KeyCode.A)?1:0),(Input.GetKey(KeyCode.W)?1:0)-(Input.GetKey(KeyCode.S)?1:0));
        Step(input,new Vector2(Input.GetAxisRaw("Mouse X"),Input.GetAxisRaw("Mouse Y")),Input.GetKey(KeyCode.LeftShift),Mathf.Min(Time.deltaTime,.05f));
    }
    void OnGUI(){
        if(captured)return;
        var style=new GUIStyle(GUI.skin.label){alignment=TextAnchor.MiddleCenter,fontSize=Mathf.Clamp(Screen.height/50,12,23),fontStyle=FontStyle.Bold};
        string label=Application.isEditor?"CLICK TO WALK    /    WASD     •     SHIFT     •     ESC":"CLICK TO WALK    /    WASD     •     SHIFT     •     ESC     •     Q  QUIT";
        var rect=new Rect(0,Screen.height-54,Screen.width,54);
        GUI.color=new Color(.065f,.035f,.058f,.78f);
        GUI.DrawTexture(rect,Texture2D.whiteTexture);
        GUI.color=new Color(1,.88f,.63f,1);
        GUI.Label(rect,label,style);
    }
}


