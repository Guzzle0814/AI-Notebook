using UnityEngine;
using System;
using System.IO;
using System.Linq;

// Player coordinates are metres in Unity's Y-up world. The postcard and the walking camera
// use the same scene, sun and listener. No still is used for the panorama.
[RequireComponent(typeof(CharacterController))]
public sealed class PassWalker : MonoBehaviour
{
    [Serializable] public struct Shot {
        public Vector3 position,forward,up;
        public float horizontal,depth;
    }
    public Shot[] shots=Array.Empty<Shot>();
    readonly string[] captions={"午后的风","侧影","山间小憩","云上露台","好梦","正面","斜面","轮廓"};
    public Shot[] views=Array.Empty<Shot>();
    readonly string[] stations={"观测桌","飞瀑","石门远眺","穿过湖心","风铃木廊","值班室","短波电台","回望观测站"};
    bool survey;
    public bool InSurvey=>survey&&InPortrait;
    public bool InPortrait=>shotIndex>=0;
    public int SelectedShot=>shotIndex;
    public int ShotCount=>survey?(views==null?0:views.Length):(shots==null?0:shots.Length);
    int shotIndex=-1;
    float swing,tilt,zoom=1;
    bool wasOverview,wasCaptured;
    bool drift;
    float driftPhase;
    public void ToggleDrift(){
        if(!InPortrait)return;
        drift=!drift;
        if(drift)driftPhase=Mathf.Asin(Mathf.Clamp(swing/21,-1,1));
    }
    public void AdvanceDrift(float dt){
        if(!drift||!InPortrait)return;
        driftPhase+=dt*.385f;
        swing=21*Mathf.Sin(driftPhase);View();
    }
    Prism photoFilter;
    float priorRange;
    public void Survey(int index){
        if(views==null||views.Length==0)return;
        SelectView(index,true);
    }
    public void Portrait(int index)=>SelectView(index,false);
    void SelectView(int index,bool field) {
        survey=field;
        if(ShotCount==0)return;
        if(!InPortrait){
            wasOverview=overview;wasCaptured=inControl;
            Capture(false);
            if(puppet)puppet.gameObject.SetActive(false);
            if(!photoFilter)photoFilter=eyes.GetComponent<Prism>();
            priorRange=QualitySettings.shadowDistance;

            cueUntil=0;
        }
        QualitySettings.shadowDistance=survey?priorRange:22;
        shotIndex=(index%ShotCount+ShotCount)%ShotCount;
        swing=tilt=0;zoom=1;drift=false;
        showHelp=false;
        View();
    }
    public void PhotoLens(float turnBy,float tiltBy,float wheel){
        if(!InPortrait)return;
        swing=Mathf.Clamp(swing+turnBy,-23,23);
        tilt=Mathf.Clamp(tilt+tiltBy,-10,11);
        zoom=Mathf.Clamp(zoom-wheel*.047f,.749f,1.19f);
        View();
    }
    void DrawPortrait(){
        var shot=(survey?views:shots)[shotIndex];
        float a=Mathf.Max(.1f,Screen.width/(float)Mathf.Max(1,Screen.height));
        const float ratio=16f/9;
        float h=Mathf.Min(1,a/ratio),w=Mathf.Min(1,ratio/a);
        eyes.rect=new Rect((1-w)/2,(1-h)/2,w,h);
        float range=survey?Mathf.Clamp(shot.horizontal/110,.107f,.72f):1;
        var rot=Quaternion.LookRotation(shot.forward,shot.up)*Quaternion.Euler(tilt*range,swing*range,0);
        var pivot=shot.position+shot.forward*shot.depth;
        eyes.transform.SetPositionAndRotation(pivot-rot*Vector3.forward*shot.depth,rot);
        eyes.fieldOfView=Camera.HorizontalToVerticalFieldOfView(shot.horizontal*zoom,ratio);
        if(photoFilter)photoFilter.plane=survey||shotIndex==3?0:shot.depth;
    }
    public void LeavePortrait(){
        if(!InPortrait)return;
        shotIndex=-1;drift=false;survey=false;
        if(photoFilter)photoFilter.plane=0;
        QualitySettings.shadowDistance=priorRange;
        overview=wasOverview;
        Capture(wasCaptured&&Application.isFocused);
        if(puppet)puppet.gameObject.SetActive(thirdPerson&&!overview&&!observing);
        showHelp=false;View();timeSinceInput=0;
    }
    void NavigatePhoto(){
        if(Input.GetKeyDown(KeyCode.Escape)||(survey&&Input.GetKeyDown(KeyCode.E))){
            if(showHelp)showHelp=false;else LeavePortrait();
            return;
        }
        if(Input.GetKeyDown(KeyCode.RightArrow)||Input.GetKeyDown(KeyCode.D))SelectView(shotIndex+1,survey);
        if(Input.GetKeyDown(KeyCode.LeftArrow)||Input.GetKeyDown(KeyCode.A))SelectView(shotIndex-1,survey);
        for(int i=0;i<Mathf.Min(ShotCount,8);i++)
            if(Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha1+i)))SelectView(i,survey);
        if(Input.GetMouseButtonDown(1))SelectView(shotIndex,survey);
        float x=0,y=0;
        if(Input.GetMouseButton(0)){
            x=Input.GetAxisRaw("Mouse X")*-1.8f;y=Input.GetAxisRaw("Mouse Y")*1.55f;
        }
        float z=Input.mouseScrollDelta.y;
        z+=Time.unscaledDeltaTime*5.1f*((Input.GetKey(KeyCode.UpArrow)?1:0)-(Input.GetKey(KeyCode.DownArrow)?1:0));
        if(Input.GetKeyDown(KeyCode.Space))ToggleDrift();
        if(Mathf.Abs(x)+Mathf.Abs(y)>.0001f)drift=false;
        AdvanceDrift(Time.unscaledDeltaTime);
        PhotoLens(x,y,z);
    }
    public Camera eyes;
    public Vector3 lookout, aim, cameraUp;
    public float horizontalFov=44;
    public Transform puppet, armL,armR, legL,legR, shinL,shinR, chest;
    public DaySky sky;
    public SoundField soundscape;
    public Material finish;
    CharacterController motor;
    Vector3 spawn;
    float initialYaw, yaw, pitch, phase, stride, vertical, turn;
    float timeSinceInput;
    bool inControl,overview=true,thirdPerson=false,quiet,manual,hideHud;
    bool showHelp,observing;
    float scopeYaw,scopePitch,lens,focus;
    public bool IsObserving=>observing;
    bool InReach(float x,float z,float r){
        Vector3 p=transform.position;return (p.x-x)*(p.x-x)+(p.z-z)*(p.z-z)<r*r;
    }
    bool ScopeNear=>!overview&&InReach(7.696f,-3.432f,1.73f);
    bool ChartNear=>!overview&&InReach(-1.735f,-1.234f,1.67f);
    bool RadioNear=>!overview&&InReach(-5.513f,.464f,1.98f);
    public bool Use(){
        if(InSurvey){LeavePortrait();return true;}
        if(observing){ExitScope();View();return true;}
        if(ScopeNear){
            observing=true;scopeYaw=49.8f;scopePitch=16.96f;lens=14.5f;focus=0;
            if(puppet)puppet.gameObject.SetActive(false);
            if(soundscape)soundscape.Click();
            View();return true;
        }
        if(ChartNear&&views!=null&&views.Length>0){if(soundscape)soundscape.Click();Survey(0);return true;}
        if(RadioNear&&soundscape){
            soundscape.Radio();Notify(soundscape.IsOn?"收到远方的电台":"电台已关闭");return true;
        }
        return false;
    }
    public void Lens(Vector2 motion,float wheel){
        lens=Mathf.Clamp(lens-wheel*2.49f,7,34);
        scopeYaw=Mathf.Clamp(scopeYaw+motion.x*lens*.024f,-63,134);
        scopePitch=Mathf.Clamp(scopePitch-motion.y*lens*.024f,-35,61);
        View();
    }
    void ExitScope(){
        if(!observing)return;
        observing=false;
        if(soundscape)soundscape.Click();
        if(puppet)puppet.gameObject.SetActive(thirdPerson&&!overview);
    }
    float cueUntil;
    string cue;
    Font uiFont;
    public bool IsOverview=>overview;
    public bool IsWalking=>inControl;
    public float ViewPitch=>pitch;
    public void Initialize(){
        motor=GetComponent<CharacterController>();
        spawn=transform.position;
        initialYaw=yaw=transform.eulerAngles.y;
        pitch=8;
    }
    void Awake(){
        Initialize();
        QualitySettings.antiAliasing=4;
        QualitySettings.shadowResolution=ShadowResolution.VeryHigh;
        QualitySettings.shadows=ShadowQuality.All;
        QualitySettings.shadowCascades=4;
        QualitySettings.shadowDistance=86;
        QualitySettings.vSyncCount=1;
        Application.targetFrameRate=120;
        eyes.depthTextureMode=DepthTextureMode.Depth;
        uiFont=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei UI","Microsoft YaHei","SimHei","Arial"},22);
        if(puppet)puppet.gameObject.SetActive(false);
        Capture(false);
        View();
        if(Environment.GetCommandLineArgs().Contains("-cloudTest")) gameObject.AddComponent<PassTest>();
    }
    void Capture(bool on){
        inControl=on;
        Cursor.lockState=on?CursorLockMode.Locked:CursorLockMode.None;
        Cursor.visible=!on;
    }
    void OnApplicationFocus(bool has){if(!has){wasCaptured=false;Capture(false);}}
    void OnDisable(){if(InPortrait){wasCaptured=false;LeavePortrait();}Capture(false);}
    public void Recenter(){
        ExitScope();focus=0;
        motor.enabled=false;
        transform.SetPositionAndRotation(spawn,Quaternion.Euler(0,initialYaw,0));
        motor.enabled=true;
        yaw=initialYaw;pitch=8;phase=stride=vertical=turn=0;View();
        Physics.SyncTransforms();
    }
    public void Scenic(bool on,bool lockMouse){
        ExitScope();focus=0;overview=on;
        Capture(!on&&lockMouse);
        if(puppet)puppet.gameObject.SetActive(thirdPerson&&!on);
        cueUntil=0;
        View();
    }
    public void Third(bool on){
        ExitScope();thirdPerson=on;
        if(puppet)puppet.gameObject.SetActive(on&&!overview);
        View();
    }
    public void Place(Vector3 where,float orientation,float elevation){
        motor.enabled=false;
        yaw=orientation;pitch=elevation;stride=phase=0;
        transform.SetPositionAndRotation(where,Quaternion.Euler(0,yaw,0));
        motor.enabled=true;
        Physics.SyncTransforms();View();
    }
    public void Step(Vector2 motion,Vector2 look,bool fast,float dt){
        if(!motor)Initialize();
        if(observing){Lens(look,0);return;}
        yaw+=look.x*1.75f;pitch=Mathf.Clamp(pitch-1.75f*look.y,-83,thirdPerson?65:84);
        transform.rotation=Quaternion.Euler(0,yaw,0);
        Vector3 before=transform.position;
        Vector3 travel=transform.forward*motion.y+transform.right*motion.x;
        float speed=fast?4.25f:2.13f;
        var previous=phase;
        vertical=motor.isGrounded?-2.9f:Mathf.Max(-12,vertical-20*dt);
        var flags=motor.Move((Vector3.ClampMagnitude(travel,1)*speed+Vector3.up*vertical)*dt);
        if((flags&CollisionFlags.Below)!=0)vertical=-2.9f;
        Vector3 d=transform.position-before;d.y=0;
        phase+=d.magnitude*(fast?3.48f:4.61f);
        stride=Mathf.MoveTowards(stride,Mathf.Min(d.magnitude/Mathf.Max(dt*1.96f,.0001f),1),dt*8);
        if((int)(previous/Mathf.PI)!=(int)(phase/Mathf.PI) && soundscape && Application.isPlaying){
            var at=transform.position;
            if(Physics.Raycast(at+Vector3.up*.3f,Vector3.down,out var hit,.68f,1)){
                soundscape.Footstep(at,hit.collider.name.Contains("metal"),fast);
            }
        }
        turn=Mathf.Lerp(turn,Mathf.Clamp(look.x,-3,3),dt*9);
        if(transform.position.y< -2.45f || transform.position.y>4)Recenter();
        if(thirdPerson&&puppet){
            float t=Mathf.Sin(phase)*stride*(fast?1.25f:1);
            armL.localRotation=Quaternion.Euler(-t*24,0,-4);
            armR.localRotation=Quaternion.Euler(t*24,0,4);
            legL.localRotation=Quaternion.Euler(t*26,0,0);
            legR.localRotation=Quaternion.Euler(-t*26,0,0);
            shinL.localRotation=Quaternion.Euler(29*Mathf.Max(0,Mathf.Cos(phase))*stride,0,0);
            shinR.localRotation=Quaternion.Euler(29*Mathf.Max(0,-Mathf.Cos(phase))*stride,0,0);
            chest.localRotation=Quaternion.Euler(3*stride,5*t,0);
            chest.localPosition=new Vector3(0,.86f+.016f*stride*Mathf.Cos(phase*2)+.004f*Mathf.Sin(Time.time*1.79f),0);
        }
        View();
    }
    void View(){
        if(InPortrait){DrawPortrait();return;}
        if(overview){
            var aspect=Mathf.Max(.1f,Screen.width/(float)Mathf.Max(1,Screen.height));
            float h=Mathf.Min(1,aspect/3f),w=Mathf.Min(1,3f/aspect);
            eyes.rect=new Rect((1-w)/2,(1-h)/2,w,h);
            eyes.fieldOfView=Camera.HorizontalToVerticalFieldOfView(horizontalFov,3f);
            eyes.transform.SetPositionAndRotation(lookout,Quaternion.LookRotation(aim,cameraUp));
            return;
        }
        eyes.rect=new Rect(0,0,1,1);
        if(observing){
            eyes.transform.SetPositionAndRotation(new Vector3(7.927f,.499f,-3.02f),Quaternion.Euler(scopePitch,scopeYaw,0));
            eyes.fieldOfView=lens;return;
        }
        eyes.fieldOfView=Mathf.Lerp(thirdPerson?57:68,29,focus);
        var target=transform.position+Vector3.up*1.616f;
        var orientation=Quaternion.Euler(pitch,yaw,0);
        if(thirdPerson){
            target.y-=.37f;
            var offset=orientation*new Vector3(.39f,.24f,-2.72f);
            float len=offset.magnitude;
            if(Physics.SphereCast(target,.156f,offset.normalized,out var hit,len,1,QueryTriggerInteraction.Ignore))len=Mathf.Max(.12f,hit.distance-.084f);
            var camPos=target+offset.normalized*len;
            eyes.transform.SetPositionAndRotation(camPos,orientation);
            if(puppet)puppet.gameObject.SetActive(len>.66f);
        }else{
            target+=transform.right*(.012f*stride*Mathf.Sin(phase))+Vector3.up*(.011f*stride*Mathf.Cos(phase*2));
            eyes.transform.SetPositionAndRotation(target,orientation*Quaternion.Euler(0,0,-.18f*turn));
        }
    }
    void Notify(string label){cue=label;cueUntil=Time.unscaledTime+2.3f;}
    void Update(){
        if(GetComponent<PassTest>())return;
        if(overview)View();
        if(Input.GetKeyDown(KeyCode.F1))hideHud=!hideHud;
        if(Input.GetKeyDown(KeyCode.F2)&&eyes.TryGetComponent<LakeMirror>(out var lake)){
            lake.enabled=!lake.enabled;Notify(lake.enabled?"湖面倒影已开启":"湖面倒影已关闭");
        }
        if(Input.GetKeyDown(KeyCode.H))showHelp=!showHelp;
        if(Input.GetKeyDown(KeyCode.M)){quiet=!quiet;AudioListener.volume=quiet?0:1;Notify(quiet?"已静音":"环境声已开启");}
        if(Input.GetKeyDown(KeyCode.T)){sky.Shift();Notify(sky.Label);}
        if(Input.GetKeyDown(KeyCode.G)){if(InSurvey)LeavePortrait();else Survey(0);return;}
        if(Input.GetKeyDown(KeyCode.P)){if(InPortrait&&!InSurvey)LeavePortrait();else Portrait(0);return;}
        if(InPortrait){NavigatePhoto();return;}
        if(Input.GetKeyDown(KeyCode.R)){Recenter();Notify("已返回舱室");}
        if(Input.GetKeyDown(KeyCode.Tab)){Scenic(!overview,true);return;}
        if(Input.GetKeyDown(KeyCode.Escape)){
            if(showHelp)showHelp=false;
            else if(observing){ExitScope();View();}
            else Capture(false);
            return;
        }
        if(!inControl&&Input.GetKeyDown(KeyCode.Q)&&!Application.isEditor){Application.Quit();return;}
        if(Input.GetKeyDown(KeyCode.V)){
            if(overview)Scenic(false,true);
            Third(!thirdPerson);Notify(thirdPerson?"第三人称":"第一人称");return;
        }
        if(!inControl){
            if(Input.GetMouseButtonDown(0)||Input.GetKeyDown(KeyCode.Return)||Input.GetKeyDown(KeyCode.W)){
                Scenic(false,true);timeSinceInput=0;
            }
            return;
        }
        if(Cursor.lockState!=CursorLockMode.Locked){Capture(false);return;}
        if(Input.GetKeyDown(KeyCode.E)&&Use())return;
        float dt=Mathf.Min(.06f,Time.deltaTime);
        timeSinceInput+=dt;
        var look=timeSinceInput<.10f?Vector2.zero:new Vector2(Input.GetAxisRaw("Mouse X"),Input.GetAxisRaw("Mouse Y"));
        if(observing){
            Lens(look,Input.mouseScrollDelta.y);return;
        }
        focus=Mathf.MoveTowards(focus,Input.GetMouseButton(1)?1:0,dt*5);
        look*=1-.6f*focus;
        var motion=new Vector2(Input.GetAxisRaw("Horizontal"),Input.GetAxisRaw("Vertical"));
        Step(motion,look,Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift),dt);
    }
    void Text(string s,float x,float y,float width,float height,float size,Color color,TextAnchor anchor=TextAnchor.MiddleCenter){
        GUIStyle label=new GUIStyle(GUI.skin.label){font=uiFont,fontSize=Mathf.Max(9,(int)size),alignment=anchor,wordWrap=false};
        label.normal.textColor=color;GUI.Label(new Rect(x,y,width,height),s,label);
    }
    void Matte(float x,float y,float w,float h,float alpha=1){
        GUI.color=new Color(.045f,.073f,.104f,alpha);GUI.DrawTexture(new Rect(x,y,w,h),Texture2D.whiteTexture);GUI.color=Color.white;
    }
    void OnGUI(){
        if(hideHud||(TryGetComponent<PassTest>(out var review)&&!review.showUI))return;
        float w=Screen.width,h=Screen.height,k=Mathf.Clamp(Mathf.Min(w/1490f,h/840f),.62f,2.6f);
        var ivory=new Color(.94f,.94f,.88f);var dim=new Color(.63f,.75f,.79f);var accent=new Color(.66f,.862f,.81f);
        if(InPortrait){
            if(showHelp){
                Matte(w*.5f-227*k,h*.5f-116*k,454*k,232*k,.94f);
                Text(survey?"观 测 镜 头    /    FIELD STATION":"人 物 镜 头    /    PORTRAIT",0,h*.5f-99*k,w,45*k,19*k,accent);
                Text("A   D    或   1 – 8     选择机位        T   日照",0,h*.5f-47*k,w,34*k,16*k,ivory);
                Text(survey?"左键转向     滚轮变焦     右键复位     空格慢摇":"左键环绕     滚轮变焦     右键复位     空格慢摇",0,h*.5f-6*k,w,34*k,16*k,ivory);
                Text(survey?"F1   隐藏界面      H   帮助      G   返回":"F1   隐藏界面      H   帮助      P   返回",0,h*.5f+37*k,w,34*k,16*k,ivory);
            }else{
                float b=57*k;
                Matte(0,h-b,w,b,.78f);
                Text("0"+(shotIndex+1)+"   /   0"+ShotCount+"       "+(survey?stations[shotIndex]:captions[Mathf.Min(shotIndex,captions.Length-1)]),w*.039f,h-b,w*.38f,b,16*k,accent,TextAnchor.MiddleLeft);
                Text("A  D   机位      拖动   "+(survey?"转向":"环绕")+"      滚轮   变焦      空格   "+(drift?"暂停":"慢摇")+"      T   日照      F1   隐藏      "+(survey?"G":"P")+"   返回",w*.206f,h-b,w*.755f,b,15*k,ivory,TextAnchor.MiddleRight);
            }
            return;
        }
        if(overview){
            float b=(1-eyes.rect.height)*h*.5f;
            if(b<53*k){b=49*k;Matte(0,0,w,b,.82f);Matte(0,h-b,w,b,.82f);}
            Text("雾 汀     /     C L O U D F A L L",w*.043f,0,w*.6f,b,20*k,ivory,TextAnchor.MiddleLeft);
            Text("云 岭 观 测 站       ·       0 7",w*.5f,0,w*.456f,b,14*k,dim,TextAnchor.MiddleRight);
            Text("点击进入   /   ENTER",w*.043f,h-b,w*.38f,b,18*k,accent,TextAnchor.MiddleLeft);
            Text("G  风景      P  人物      WASD  行走      V  视角      T  日照      H  按键",w*.3f,h-b,w*.656f,b,15*k,dim,TextAnchor.MiddleRight);
        }else if(!inControl){
            Matte(0,h-64*k,w,64*k,.84f);
            Text(Application.isEditor?"点击继续     ·     TAB   全景":"点击继续     ·     TAB   全景     ·     Q   退出",0,h-64*k,w,64*k,16*k,ivory);
        }
        if(!overview&&inControl&&!showHelp){
            if(observing){
                Matte(w*.5f-14*k,h*.5f-.65f,28*k,1.3f,.67f);Matte(w*.5f-.65f,h*.5f-14*k,1.3f,28*k,.67f);
                Matte(w*.5f-197*k,h-78*k,394*k,41*k,.74f);
                Text((Mathf.Tan(34*Mathf.Deg2Rad)/Mathf.Tan(lens*.5f*Mathf.Deg2Rad)).ToString("F1")+" ×     滚轮变焦     ·     E  离开观测镜",0,h-78*k,w,41*k,16*k,ivory);
            }else if(ScopeNear||RadioNear||ChartNear){
                Matte(w*.5f-106*k,h-84*k,212*k,43*k,.77f);
                Text(ScopeNear?"E    使用观测镜":ChartNear?"E    查看观测台":(soundscape.IsOn?"E    关闭电台":"E    收听电台"),0,h-84*k,w,43*k,16*k,ivory);
            }
        }
        if(!overview&&Time.unscaledTime<cueUntil){
            Matte(w/2-104*k,28*k,208*k,42*k,.76f);
            Text(cue,0,28*k,w,42*k,16*k,ivory);
        }
        if(showHelp){
            float x=w*.5f-211*k,y=h*.5f-219*k;
            Matte(x,y,422*k,438*k,.95f);
            Text("探 索 说 明    /    FIELD NOTES",x+30*k,y+19*k,363*k,41*k,18*k,accent,TextAnchor.MiddleLeft);
            string[] lines={"W A S D    /    Shift           移动与快走","鼠标    /    V                      环视与切换人称","E    /    右键                    互动与按住放大","G    /    P                         风景与人物镜头","Tab    /    R                      原图机位与返回起点","T    /    M                         切换日照与静音","F1    /    F2    /    H         界面、倒影与帮助","Esc    /    Q                     释放鼠标后退出"};
            for(int i=0;i<lines.Length;i++)Text(lines[i],x+30*k,y+(62+43*i)*k,371*k,41*k,16*k,ivory,TextAnchor.MiddleLeft);
        }
    }
}
