using System;
using System.Collections;
using System.IO;
using UnityEngine;
public class PassTest:MonoBehaviour {
    public bool showUI;
    public string folder;
    IEnumerator Frame(string id,bool ui=false){
        if(string.IsNullOrEmpty(folder)) yield break;
        showUI=ui;
        yield return null;
        yield return new WaitForEndOfFrame();
        var w=GetComponent<PassWalker>();
        var cam=w.eyes;
        int width=w.InPortrait?1920:(w.IsOverview?2400:1600),height=w.InPortrait?1080:(w.IsOverview?800:900);
        var pic=new Texture2D(width,height,TextureFormat.RGB24,false);
        var active=RenderTexture.active;
        var rect=cam.rect;
        cam.rect=new Rect(0,0,1,1);
        var rt=RenderTexture.GetTemporary(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
        cam.targetTexture=rt;
        cam.Render();
        RenderTexture.active=rt;
        pic.ReadPixels(new Rect(0,0,width,height),0,0,false);
        pic.Apply(false);
        cam.targetTexture=null;cam.rect=rect;
        RenderTexture.active=active;
        RenderTexture.ReleaseTemporary(rt);
        File.WriteAllBytes(Path.Combine(folder,id+".png"),pic.EncodeToPNG());
        Destroy(pic);showUI=false;
    }
    float peak;
    float total;
    int length;
    void LateUpdate(){
        if(Time.realtimeSinceStartup>(filming?280:55)){Debug.LogError("Review timeout");Application.Quit(3);return;}
        if(!Application.isPlaying)return;
        var samples=new float[1024];AudioListener.GetOutputData(samples,0);
        foreach(float a in samples){peak=Mathf.Max(peak,Mathf.Abs(a));total+=a*a;length++;}
    }
    bool Exercise(PassWalker w){
        bool ok=true;
        w.Scenic(false,false);w.Third(false);
        var routes=new[]{
           new[]{1.18f,-3.56f,.03f,0f,1f,-2.77f,-2.55f},
           new[]{1.1f,-4.53f,.03f,180f,1f,-5.67f,-5.35f},
           new[]{-2.21f,-3.06f,.03f,0f,1f,-2.09f,-1.91f},
           new[]{-4.64f,-2.65f,.03f,270f,0f,-6.42f,-6.18f},
           new[]{-4.19f,-4.69f,.03f,180f,1f,-6.09f,-5.82f},
           new[]{8.999f,-4.91f,-.906f,0f,1f,-3.32f,-3.07f},
           new[]{8.999f,-4.91f,-.906f,180f,1f,-6.39f,-6.21f},
           new[]{7.697f,-4.91f,-.906f,0f,1f,-4.17f,-3.86f},
           new[]{-2.2f,-4.91f,.03f,90f,0f,9.86f,9.99f}
        };
        var prev=w.soundscape;w.soundscape=null;
        for(int i=0;i<routes.Length;i++){
            var r=routes[i];
            w.Place(new Vector3(r[0],r[2],r[1]),r[3],5);
            for(int j=0;j<(i==8?310:114);j++)w.Step(Vector2.up,Vector2.zero,true,1f/60);
            var q=w.transform.position;float value=r[4]==0?q.x:q.z;
            bool pass=value>=r[5]&&value<=r[6]&&Mathf.Abs(q.y-(i==8?-.92f:r[2]))<.059f;
            Debug.Log("CLOUDFALL EDGE "+(i+1)+" "+q.ToString("F3")+" pass="+pass);
            ok&=pass;
        }
        w.soundscape=prev;
        return ok;
    }
    void Measure(PassWalker w){
        w.Scenic(false,false);w.Third(false);
        w.Place(new Vector3(8.77f,-.91f,-3.61f),35,19);
        Camera cam=w.eyes;
        var mirror=cam.GetComponent<LakeMirror>();
        var pic=new Texture2D(1,1,TextureFormat.RGB24,false);
        var active=RenderTexture.active;
        var rt=RenderTexture.GetTemporary(1600,900,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
        cam.targetTexture=rt;
        for(int k=0;k<2;k++){
            mirror.enabled=k==1;
            var stopwatch=new System.Diagnostics.Stopwatch();
            for(int j=0;j<39;j++){
                cam.transform.rotation=Quaternion.Euler(19,30+j*.22f,0);
                if(j==7)stopwatch.Start();
                cam.Render();RenderTexture.active=rt;
                pic.ReadPixels(new Rect(800,450,1,1),0,0,false);
            }
            stopwatch.Stop();
            Debug.Log("CLOUDFALL GPU 1600x900 32 frames mirror="+mirror.enabled+" renderAndSyncMs="+(stopwatch.Elapsed.TotalMilliseconds/32).ToString("F2"));
        }
        cam.targetTexture=null;RenderTexture.active=active;RenderTexture.ReleaseTemporary(rt);Destroy(pic);
    }
    bool filming;
    // Capture directly from the running player. This route is used only for review.
    IEnumerator Tour(PassWalker w,bool album=false,bool landscape=false){
        filming=true;
        const int fps=30;
        int width=album?1920:1536,height=album?1080:864,frames=fps*(album?16:26);
        Time.captureFramerate=fps;Application.targetFrameRate=-1;
        var cam=w.eyes;
        var pic=new Texture2D(width,height,TextureFormat.RGB24,false);
        var buffer=RenderTexture.GetTemporary(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Default,4);
        AudioListener.volume=0;
        w.Scenic(false,false);w.Third(false);w.sky.Set(0);
        var steps=new System.Text.StringBuilder();
        float Dt=1f/fps;
        float Smooth(float v)=>Mathf.SmoothStep(0f,1f,v);
        float Ease(float v)=>v*.64f+Smooth(v)*.36f;
        int wood=0,metal=0;
        var start=Time.realtimeSinceStartup;
        int[] order={6,4,3,1,5};int[] lighting={0,1,0,2,0};
        for(int i=0;i<frames;i++){
            float u=i*Dt;
            if(landscape){
                int idx=i/80,k=i%80;
                int[] siteOrder={0,1,2,3,4,5};int[] daylight={0,0,0,1,2,3};
                if(k==0){w.sky.Set(daylight[idx]);w.Survey(siteOrder[idx]);}
                float t=Ease(k/79f),last=Ease(Mathf.Max(0,k-1)/79f);
                float dir=idx%2==0?1:-1;
                w.PhotoLens(dir*(k==0?-8.9f:17.8f*(t-last)),k==0?-1.58f:3.16f*(t-last),k==0?-1.14f:2.41f*(t-last));
                cam.rect=new Rect(0,0,1,1);
            }else if(album){
                int idx=i/96,k=i%96;
                if(k==0){w.sky.Set(lighting[idx]);w.Portrait(order[idx]);}
                float dir=(idx%2==0?1:-1);
                float span=(idx==0||idx==4)?14:24;
                float t=Ease(k/95f),last=Ease(Mathf.Max(0,k-1)/95f);
                w.PhotoLens(dir*(k==0?-.5f*span:span*(t-last)),k==0?-1.17f:2.87f*(t-last),k==0?-1.25f:2.61f*(t-last));
                cam.rect=new Rect(0,0,1,1);
            }else if(i<fps*4){
                float t=Ease(u/4f);
                cam.transform.SetPositionAndRotation(w.lookout+new Vector3(.19f*t,.058f*t,-.147f*t),Quaternion.LookRotation(w.aim+new Vector3(-.022f*t,0,.022f*t),w.cameraUp));
                cam.fieldOfView=Camera.HorizontalToVerticalFieldOfView(43.7f-2.5f*t,16f/9f);
            }else if(i<fps*8){
                if(i==fps*4)w.Portrait(0);
                float t=Ease((u-4f)/4f);
                // A slow arc around the sleeping hiker, using the live photo camera.
                if(i==fps*4)w.PhotoLens(17,-1.8f,-1.49f);
                else w.PhotoLens(-25f/120,2.87f/120,3.29f/120);
            }else if(i<fps*14){
                if(i==fps*8){w.LeavePortrait();w.Place(new Vector3(-2.39f,.035f,-4.9f),90,7);w.Third(true);w.Step(Vector2.zero,Vector2.zero,false,.02f);}
                float speed=Smooth((u-8.031f)*3)*Smooth((13.68f-u)*2.7f);
                w.Step(new Vector2(0,speed),Vector2.zero,false,Dt);
                cam.fieldOfView=54;
            }
else if(i<fps*18){
                if(i==fps*14)w.Third(false);
                float t=Ease((u-14f)*.25f);
                w.Place(new Vector3(8.9f+t*.38f,-.919f,-4.71f+t*1.29f),-32f+70*t,3+17*t);
                cam.fieldOfView=53f-9f*t;
            }else if(i<fps*21){
                float t=Ease((u-18f)/3f);
                if(i==fps*18){w.Place(new Vector3(7.582f,-.92f,-4.312f),24,7);w.Use();}
                cam.transform.rotation=Quaternion.Euler(17.96f-1.37f*t,48.3f+2.23f*t,0);
                cam.fieldOfView=13.6f-4.65f*t;
            }else{
                if(i==fps*21){w.Use();w.Scenic(true,false);w.sky.Set(1);w.sky.Shift();}
                float t=Ease((u-21)/5f);
                cam.rect=new Rect(0,0,1,1);
                cam.transform.SetPositionAndRotation(w.lookout+new Vector3(.16f*(1-t),-.08f*t,0),Quaternion.LookRotation(w.aim+Vector3.down*.013f*t,w.cameraUp));
                cam.fieldOfView=Camera.HorizontalToVerticalFieldOfView(42f+3.6f*t,16f/9f);
            }
            if(w.soundscape.woodSteps!=wood||w.soundscape.metalSteps!=metal){
                steps.AppendLine(i+" "+(w.soundscape.woodSteps!=wood?"wood":"metal"));
                wood=w.soundscape.woodSteps;metal=w.soundscape.metalSteps;
            }
            RenderTexture before=RenderTexture.active;
            cam.targetTexture=buffer;cam.Render();RenderTexture.active=buffer;
            pic.ReadPixels(new Rect(0,0,width,height),0,0,false);pic.Apply(false);
            File.WriteAllBytes(Path.Combine(folder,i.ToString("D4")+".jpg"),pic.EncodeToJPG(95));
            cam.targetTexture=null;RenderTexture.active=before;
            if(i%90==0)Debug.Log("FILM "+i+" / "+frames+" at "+w.transform.position+" time "+(Time.realtimeSinceStartup-start).ToString("F2"));
            yield return null;
        }
        File.WriteAllText(Path.Combine(folder,"footsteps.txt"),steps.ToString());
        Destroy(pic);RenderTexture.ReleaseTemporary(buffer);
        Debug.Log("FILM COMPLETE");Application.Quit();
    }
    IEnumerator Start(){
        string[] arguments=Environment.GetCommandLineArgs();
        int k=Array.IndexOf(arguments,"-frames");
        if(k>=0&&k+1<arguments.Length){folder=arguments[k+1];Directory.CreateDirectory(folder);}
        var w=GetComponent<PassWalker>();var sound=w.soundscape;
        Application.runInBackground=true;
        QualitySettings.vSyncCount=0;Application.targetFrameRate=60;
        yield return new WaitForSeconds(.82f);
        if(!string.IsNullOrEmpty(folder)&&Array.IndexOf(arguments,"-landscape")>=0){yield return Tour(w,true,true);yield break;}
        if(!string.IsNullOrEmpty(folder)&&Array.IndexOf(arguments,"-album")>=0){yield return Tour(w,true);yield break;}
        if(!string.IsNullOrEmpty(folder)&&Array.IndexOf(arguments,"-tour")>=0){yield return Tour(w);yield break;}
        yield return Frame("Welcome",true);
        bool photo=w.ShotCount==8;
        var walkPos=transform.position;var camPos=w.eyes.transform.position;
        var camRot=w.eyes.transform.rotation;
        var beforeRange=QualitySettings.shadowDistance;
        string[] names={"Portrait","Profile","Relax","Pose","Daydream","Straight","Oblique","Silhouette"};
        for(int i=0;i<w.ShotCount&&i<names.Length;i++){
            w.Portrait(i);
            photo &= w.InPortrait&&w.SelectedShot==i&&Vector3.Distance(w.eyes.transform.position,w.shots[i].position)<.0002f;
            photo &= w.eyes.fieldOfView>10f&&w.eyes.fieldOfView<48f;
            yield return Frame(names[i]);
        }
        w.Portrait(0);
        var before=w.eyes.transform.position;
        var fov=w.eyes.fieldOfView;
        w.PhotoLens(18,-6,2.39f);
        photo &= w.eyes.fieldOfView<fov&&Vector3.Distance(before,w.eyes.transform.position)>.14f;
        yield return Frame("Orbit");
        w.Portrait(0);w.ToggleDrift();w.AdvanceDrift(1.75f);
        bool automatic=Vector3.Distance(w.eyes.transform.position,before)>.2f;
        w.ToggleDrift();var stopped=w.eyes.transform.position;w.AdvanceDrift(2);
        automatic&=stopped==w.eyes.transform.position;photo&=automatic;
        Debug.Log("CLOUDFALL PORTRAIT autoArc="+automatic);
        w.Portrait(-1);photo &= w.SelectedShot==7;
        w.Portrait(8);photo &= w.SelectedShot==0;
        w.sky.Set(2);yield return Frame("Gilt");w.sky.Set(0);
        w.LeavePortrait();
        photo &= !w.InPortrait&&w.IsOverview&&QualitySettings.shadowDistance==beforeRange;
        photo &= transform.position==walkPos&&Vector3.Distance(w.eyes.transform.position,camPos)<.0001f&&Quaternion.Angle(w.eyes.transform.rotation,camRot)<.08f;
        w.Scenic(false,false);
        var startSpot=w.eyes.transform.position;
        w.Portrait(2);w.PhotoLens(-12,9,-3);
        w.LeavePortrait();
        photo &= !w.IsOverview&&Vector3.Distance(w.eyes.transform.position,startSpot)<.0001f;
        Debug.Log("CLOUDFALL PORTRAIT count="+w.ShotCount+" orbitZoomAndReturn="+photo);

        yield return Frame("StepIn");
        bool field=w.views.Length==8;
        w.Place(new Vector3(-1.775f,.025f,-2.455f),1.4f,27);
        Vector3 desk=w.transform.position,deskCam=w.eyes.transform.position;
        field &= w.Use()&&w.InSurvey&&w.SelectedShot==0;
        for(int j=0;j<8;j++){
            w.Survey(j);
            field &= w.InSurvey&&w.SelectedShot==j&&Vector3.Distance(w.eyes.transform.position,w.views[j].position)<.0001f;
            field &= w.eyes.fieldOfView>5.1f&&w.eyes.fieldOfView<61;
            yield return Frame("Field"+j);
        }
        w.Survey(-1);field &= w.SelectedShot==7;
        w.Survey(8);field &= w.SelectedShot==0;
        var pose=w.eyes.transform.rotation;
        float baseFov=w.eyes.fieldOfView;
        w.ToggleDrift();w.AdvanceDrift(1.83f);w.ToggleDrift();w.PhotoLens(.61f,1,1.71f);
        field &= Quaternion.Angle(pose,w.eyes.transform.rotation)>3.2f&&w.eyes.fieldOfView<baseFov;
        w.Portrait(5);field &= !w.InSurvey&&w.InPortrait&&w.SelectedShot==5;
        w.Survey(4);w.sky.Set(3);yield return Frame("Moonlight");
        w.Survey(5);yield return Frame("AfterDark");
        w.Survey(1);w.sky.Set(2);yield return Frame("Sundown");
        w.sky.Set(0);
        field &= w.Use()&&!w.InSurvey&&!w.InPortrait&&w.transform.position==desk;
        field &= Vector3.Distance(w.eyes.transform.position,deskCam)<.0001f&&QualitySettings.shadowDistance==beforeRange;
        w.Scenic(true,false);w.Survey(2);w.LeavePortrait();
        field &= w.IsOverview&&Vector3.Distance(w.eyes.transform.position,camPos)<.0001f;
        w.Scenic(false,false);
        Debug.Log("CLOUDFALL FIELD views="+w.views.Length+" deskZoomDriftAndReturn="+field);
        photo &= field;
        w.Place(new Vector3(-.33f,.036f,-4.9f),90,12);
        yield return null;
        for(int i=0;i<355;i++){w.Step(Vector2.up,Vector2.zero,false,1f/60);if(i%4==0)yield return null;}
        var far=transform.position;
        w.Place(new Vector3(7.493f,-.92f,-4.271f),27,3);
        var original=w.transform.position;bool scopeEnter=w.Use()&&w.IsObserving;
        yield return Frame("InFocus");
        w.Lens(new Vector2(-6.12f,-1.9f),2.51f);
        yield return Frame("Zoom");
        bool scopeExit=w.Use()&&!w.IsObserving&&w.transform.position==original;
        w.Place(new Vector3(9.54f,-.92f,-3.571f),14,18);
        yield return Frame("Basin");
        w.sky.Set(2);
        yield return Frame("Late");
        w.Place(far,90,12);
        for(int i=0;i<355;i++){w.Step(Vector2.down,Vector2.zero,false,1f/60);if(i%4==0)yield return null;}
        var home=transform.position;
        w.Place(new Vector3(-5.48f,.024f,-1.132f),0,14);
        bool radio=w.Use();
        yield return new WaitForSeconds(.35f);
        radio=radio&&sound.IsOn;
        yield return Frame("Receiver");
        radio=radio&&w.Use()&&!sound.IsOn;
        Debug.Log("CLOUDFALL INTERACTION viewer="+scopeEnter+" exit="+scopeExit+" radio="+radio);
        w.Third(true);w.Recenter();w.Step(Vector2.zero,new Vector2(23,8),false,.016f);
        yield return new WaitForSeconds(.23f);
        yield return Frame("Traveler");
        w.Scenic(true,false);
        yield return Frame("Sunset");
        w.Scenic(false,false);
        Debug.Log("CLOUDFALL MIX samples="+length+" channelPeak="+peak.ToString("F5")+" rms="+Mathf.Sqrt(total/Mathf.Max(length,1)).ToString("F6"));
        bool pass=photo&&scopeEnter&&scopeExit&&radio&&far.x>9.2f&&far.x<10.2f&&far.y<-.82f&&home.x<1&&home.y>=0&&sound.woodSteps>0&&sound.metalSteps>0&&w.puppet.gameObject.activeSelf&&w.ViewPitch<0;
        Debug.Log("PASS WALK CHECK result="+pass+" balcony="+far.ToString("F3")+" home="+home.ToString("F3")+" woodSteps="+sound.woodSteps+" metalSteps="+sound.metalSteps+" waterPlaying="+sound.water.isPlaying);
        if(Array.IndexOf(arguments,"-bench")>=0)Measure(w);
        bool pass2=Exercise(w);
        Debug.Log("CLOUDFALL ROUTE nine="+pass2+" total="+(pass&&pass2));
        Application.Quit(pass&&pass2?0:1);
    }
}
