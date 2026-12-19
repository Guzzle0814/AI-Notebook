Shader "Cloudfall/Pigment" {
Properties { [HideInInspector] _Life("Motion",Float)=0 _Kind("Surface",Float)=0 _Grain("Weather",2D)="gray"{} }
SubShader {
 Tags {"RenderType"="Opaque" "Queue"="Geometry"}
 Pass {
  Tags {"LightMode"="ForwardBase"}
  Cull Off
  CGPROGRAM
  #pragma vertex vert
  #pragma fragment frag
  #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
  #pragma target 3.0
  #include "UnityCG.cginc"
  #include "Lighting.cginc"
  #include "AutoLight.cginc"
  sampler2D _Grain,_LakeMirror;
  float _LakeEnabled;
  float _Kind;
  float4 _SkyColor,_MistColor;
  float _Solar, _StationOn, _Life;
  struct vertex {float4 vertex:POSITION;float3 normal:NORMAL;float4 color:COLOR;};
  struct vary {float4 pos:SV_POSITION;float3 world:TEXCOORD0;half3 normal:TEXCOORD1;half4 color:COLOR;SHADOW_COORDS(2) float4 screen:TEXCOORD4;};
  vary vert(vertex v){
   vary o;
   float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;
   if (_Life>=2){
     float spread=abs(v.vertex.x*.439-v.vertex.z*.899);
     float wing=sin(_Time.y*9.43+_Life*45)*(.46+.42*sin(_Time.y*2+_Life*14));
     v.vertex.y+=spread*wing;
   } else if(_Life>.5){
     float b=.0055*sin(_Time.y*1.397)+.0011*sin(_Time.y*2.794+.3);
     float mask=(1-smoothstep(.036,.37,abs(w.x+.395)))*smoothstep(.87,1.13,w.y);
     mask=lerp(mask,.095,smoothstep(.52,.621,-w.x));
     v.vertex.xy+=b*mask*float2(.69,1);
     if(_Kind==10){
       float loose=smoothstep(.045,.198,abs(w.z))*saturate((1.36-w.y)*7);
       float breeze=sin(_Time.y*1.75+10*w.z+12*w.x)*.0033+sin(_Time.y*2.58-11*w.y)*.0017;
       v.vertex.xyz+=loose*breeze*float3(.65,.43,.61);
     }
   }
   if(_Kind==13){
      v.vertex.x+=.128*sin(_Time.y*.58+1.654*w.z);
      v.vertex.y+=.126*sin(_Time.y*.65+3.254*w.x);
      v.vertex.z+=.072*cos(_Time.y*.815+w.z*2.1);
   }
   if (_Kind==5 || _Kind==6){
     float k=sin(w.x*1.37+w.y*1.49+w.z*1.8+_Time.y*1.63)*.52+sin(w.x*4.41+w.z*3.12+_Time.y*3.34)*.17;
     v.vertex.x+=k*(_Kind==5?.031:.012);
   }
   // The chime is tethered to the underside of the awning.
   if(abs(w.x-3.006)<.146 && abs(w.z+5.052)<.14 && w.y>1.81 && w.y<2.625){
     float dist=max(0,2.59-w.y);
     float swing=.058*sin(2.39*_Time.y+31*w.x)+.042*sin(1.73*_Time.y);
     v.vertex.x+=dist*swing;
     v.vertex.z+=dist*.05*cos(_Time.y*2.05+w.x*24);
   }
   if(_Kind==8 && w.y>2.57 && w.y<3.22 && w.z< -4.76 && w.x>-.53 && w.x<3.23){
      float wind=sin(w.x*3.1+1.88*_Time.y+.79*w.z);
      v.vertex.y+=.026*wind*saturate(1-abs(w.z+5.681)*1.23);
      v.vertex.z+=.019*wind*saturate((2.88-w.y)*7);
   }
   if (_Kind==4)v.vertex.y+=.016*sin(w.x*2+w.z*.85+_Time.y*2.6);
   o.pos=UnityObjectToClipPos(v.vertex);
   o.world=mul(unity_ObjectToWorld,v.vertex).xyz;
   o.normal=UnityObjectToWorldNormal(v.normal);
   o.screen=ComputeScreenPos(o.pos);o.color=v.color;TRANSFER_SHADOW(o);return o;
  }
  // Linear luminaires: use the nearest point on the luminous tube and inverse-square rolloff.
  half lineLamp(float3 p,half3 normal,float3 center,float3 extent,half intensity){
    float3 nearest=center+extent*clamp(dot(p-center,extent)/(dot(extent,extent)+.00001),-1,1);
    float3 toLight=nearest-p;
    float dist2=dot(toLight,toLight);
    return intensity*(.23+.77*saturate(dot(normal,toLight)*rsqrt(dist2+.02)))*
        saturate(1-dist2*.14)/(.48+dist2);
  }
  half4 frag(vary i, float facing:VFACE):SV_Target {
   float3 p=i.world;
   half3 n=normalize(i.normal)*(facing>0?1:-1);
   float3 tocam=_WorldSpaceCameraPos.xyz-p;float dist=length(tocam);half3 v=tocam/(dist+.00001);
   half3 l=_WorldSpaceLightPos0.xyz;
   half3 halfv=normalize(l+v);
   half3 base=i.color.rgb;
   float2 uv=p.xz+float2(.317,.67)*p.y;
   float2 rockuv=p.xy*float2(.65,1.21)+float2(-.41,.55)*p.z;
   half3 noise=tex2D(_Grain,uv*.72).rgb;
   half3 rock=tex2D(_Grain,rockuv*.22).rgb;
   half sh=SHADOW_ATTENUATION(i);
   half nl=dot(n,l);
   half sun=saturate((nl+.12)/1.12);
   half rim=1-saturate(dot(n,v));rim=pow(rim,3.0);
   half3 spec=0;
   if(_Kind==1){ // sediment and fractured basalt
      half pat=tex2D(_Grain,rockuv*float2(.14,.81)+.084*rock.g).r;
      base*=.64+.37*rock.g+.29*pat+.11*noise.b;
      base*=1+.118*smoothstep(.54,.67,rock.r)*saturate(n.y);
      // Pale quartz bedding and damp seams on vertical faces.
      half layer=tex2D(_Grain,float2(.062*(p.x-.67*p.z),p.y*.3+rock.r*.27+.041*p.x)).g;
      half mineral=smoothstep(.589,.68,layer)*(.51+.49*noise.g);
      half alpine=smoothstep(72,142,dist);
      base*=.89+.2*layer;
      base+=mineral*half3(.118,.151,.143)*(1-.63*alpine);
      half moss=smoothstep(.48,.655,.67*rock.r+.33*noise.g)*smoothstep(.02,.71,n.y);
      base=lerp(base,half3(.325,.49,.273)*(.72+.6*noise.r),moss*(1-alpine)*.42);
      half steep=1-saturate(n.y);
      base*=1-alpine*.18*steep;
      base+=alpine*half3(.13,.15,.16)*smoothstep(.38,.62,rock.g)*saturate(n.y);
   }else if(_Kind==2){
      half wood=tex2D(_Grain,uv*float2(.23,3.83)+.12*noise.g).r;
      base*=.74+.37*wood+.143*noise.b;
      spec=.13*pow(saturate(dot(halfv,n)),21);
   }else if(_Kind==3 || _Kind==11){
      base*=.945+.11*noise.g;
      spec=.48*pow(saturate(dot(halfv,n)),56);
      base+=rim*.13*half3(.73,.82,1);
   }else if(_Kind==5 || _Kind==6){
      base*=.84+.21*rock.g+.14*noise.r;
      sun=saturate(.21+.79*sun);
      base+=rim*.088*half3(.9,1,.41);
   }else if(_Kind==8){
      base*=.962+.071*noise.b;
      base+=rim*.032;
   }else if(_Kind==9){
      sun=saturate(.37+nl*.63);
      base*=half3(1,.98,.98);
   }else if(_Kind==10){
      spec=.078*pow(saturate(dot(halfv,n)),24)*half3(1,.87,.75);
   }
   half sky=clamp(.65+.35*n.y,.26,1);
   float shelter=saturate((-p.x-.36)*.53)*step(-6.8,p.z)*step(p.z,1.3)*step(-1.5,p.y);
   half3 fill=lerp(half3(.30,.351,.48),half3(.68,.80,.98),sky)*_SkyColor.rgb;
   fill*=1-.36*shelter;
   half3 light=_LightColor0.rgb*(.39*sun+.245*smoothstep(.02,.2,nl))*(.06+.94*sh);
   half3 color=base*(fill+light)+spec*sh*_LightColor0.rgb;
   // The painted portrait uses a soft wrap with a warm second bounce.
   // Shoulder and cheek tones must survive the noon key light in gamma space.
   if(_Kind==9){
      half hemi=saturate(.55+.45*n.y);
      half3 softSky=lerp(half3(.633,.627,.693),half3(.781,.807,.863),hemi)*lerp(_SkyColor.rgb,half3(1,1,1),.15);
      half window=smoothstep(-.63,1.06,nl);
      half3 softKey=_LightColor0.rgb*half3(.208,.227,.191)*window*(.48+.52*sh);
      half3 peach=half3(.087,.042,.027)*(1-hemi*.66)*lerp(.48,1.0,saturate(_Solar));
      half3 subsurface=half3(.074,.033,.012)*rim*saturate(.36+nl);
      color=base*(softSky+softKey+peach+subsurface);
      color+=.023*pow(saturate(dot(halfv,n)),27)*sh*_LightColor0.rgb;
   }else if(_Kind==10){
      half glint=smoothstep(.42,.97,dot(n,halfv))*(.74+.26*noise.r);
      half3 silk=half3(.84,.814,.856)*_SkyColor.rgb*(.84+.19*sky);
      color=base*(silk+_LightColor0.rgb*(.126+.261*sun)*(.64+.36*sh));
      color+=(_LightColor0.rgb*half3(1,.798,.604))*(glint*.056+rim*.066)*(.4+.6*sh)+spec*sh;
   }else if(_Kind==8&&p.x<1.24&&p.x> -1.33&&abs(p.z)<.57&&p.y>.61){
      color=base*(half3(.716,.735,.806)*_SkyColor.rgb*(.83+.178*sky)+_LightColor0.rgb*(.037+.29*saturate(.44+nl*.56))*(.3+.7*sh));
      color+=.026*rim;
      float2 bed=(p.xz-float2(.577,-.064))/float2(.166,.065);
      color*=1-.24*exp(-2*dot(bed,bed))*(1-smoothstep(.742,.759,p.y));
   }
   half openness=saturate(i.color.a);
   color*=lerp(half3(openness+.045*(1-openness),openness,openness),half3(1,1,1),sun*sh*.23);
   half3 bounce=half3(.98,.5,.216);
   color+=base*bounce*(.92*pow(saturate(1-distance(p,float3(-3.77,1.4,-.05))/2.78),2)+.72*pow(saturate(1-distance(p,float3(-1.645,.325,.84))/.72),2));
   if(shelter>.003){
      half warming=lineLamp(p,n,float3(-6.83,2.09,-2.34),float3(0,0,.768),1.25)
                 +lineLamp(p,n,float3(-5.23,2.512,.47),float3(.95,0,0),.84)
                 +lineLamp(p,n,float3(-4.23,2.46,-6.19),float3(.52,0,0),1.08)
                 +lineLamp(p,n,float3(-7,1.291,-.41),float3(.04,0,.04),.431);
      color+=base*half3(1,.67,.322)*warming*shelter*(.78+.28*(1.3-_Solar));
      color+=half3(1,.56,.192)*(.054*warming);
   }
   color+=half3(1,.43,.19)*(.31+.052*sin(_Time.y*3.31))*pow(saturate(1-distance(p,float3(-1.55,.996,.56))/.557),2);
   if(abs(p.x+1.735)<.428&&abs(p.z+1.234)<.205&&abs(p.y-1.117)<.072){
      float2 local=p.xz-float2(-1.735,-1.234);
      float scan=frac(_Time.y*.195-(local.x+.416)*1.201);
      float glassMask=step(abs(dot(local,float2(.9986,-.05234))),.405)*step(abs(dot(local,float2(.05234,.9986))),.16);
      color+=half3(.017,.126,.104)*exp(-scan*17)*glassMask;
   }
   if(p.x>-.59 && p.x<3.35 && p.z< -4.34 && p.y<3.08 && p.y>-.6){
      half dusk=1-smoothstep(.55,.86,_SkyColor.r);
      half glow=lineLamp(p,n,float3(1.36,2.39,-4.93),float3(1.52,0,0),1.08);
      color+=(base*half3(1,.62,.24)+half3(.17,.075,.024))*min(glow,.86)*(.15+.93*dusk);
   }
   if(_Kind==4){
      float2 a=uv*.1+_Time.y*float2(.007,.011);
      half rip=tex2D(_Grain,a*float2(.7,2.2)).r*.66+tex2D(_Grain,a*.381-_Time.y*.008).g*.34;
      half wave=tex2D(_Grain,float2(uv.x*.025,uv.y*.181)+_Time.y*float2(-.008,.017)).r;
      half waveB=tex2D(_Grain,uv*float2(.08,.321)-_Time.y*float2(.015,.039)).g;
      float2 coord=i.screen.xy/max(.001,i.screen.w)+float2(.017*(wave-.5),.023*(waveB-.5));
      half3 reflectColor=tex2D(_LakeMirror,saturate(coord)).rgb;
      half3 water=lerp(base*half3(.63,.96,1.06)*_SkyColor.rgb,_MistColor.rgb,.09+.15*rim+.16*rip);
      half shelf=saturate(6.3*(base.g-base.b+.047));
      half deep=smoothstep(.21,.79,rip*.6+wave*.4);
      water=lerp(water,half3(.13,.51,.62)*_SkyColor.rgb,.12+.22*(1-deep));
      water=lerp(water,half3(.42,.86,.758)*_SkyColor.rgb,.12+.44*shelf);
      color=lerp(water,reflectColor*half3(.836,1.05,1.15),_LakeEnabled*(.212+.41*rim+.09*wave));
      color+=half3(.04,.096,.081)*shelf*deep;
      color+=half3(.22,.27,.29)*smoothstep(.6,.8,rip+.056*waveB)*_Solar;
      color+=half3(.27,.31,.31)*smoothstep(.645,.763,waveB*.38+wave*.62)*_Solar;
   }
   if(_Kind==7){
      color=base*1.58;
      if(abs(p.x+1.735)<.425&&abs(p.z+1.234)<.181&&abs(p.y-1.124)<.047){
        float across=(p.x+1.735)*1.201+.5;
        float beam=frac(_Time.y*.195-across);
        color=base*(1.115+.52*exp(-beam*14.2)+.084*sin(38*across+2*_Time.y));
      }
      if(abs(p.x+5.51)<.24&&abs(p.z-.54)<.136&&abs(p.y-1.116)<.057)
          color*=.24+_StationOn*(.63+.37*sin(_Time.y*8.93+114*p.x));
   }
   if(_Kind==13)color=lerp(color,base*1.31,(.61+.38*sin(_Time.y*1.25+p.x*3.15))*smoothstep(.62,1.63,dist));
   if(_Kind==12)color=base*_SkyColor.rgb*(1.012+.151*sin(p.x*2.15+p.z+.77*_Time.y));
   half fog=1-exp(-max(dist-5.9,0)*.0077);
   fog+=.048*(.5+rock.r)*smoothstep(51,102,dist)*(1-smoothstep(-29,-3,p.y));
   fog=saturate(fog+max(-p.y-7,0)*.00055);
   if(_Kind==4)fog*=.67;
   if((_Kind==5||_Kind==6) && dist>20) {
      color*=half3(.919,1.04,.91);
      fog*=.84;
   }
   color=lerp(color,_MistColor.rgb,fog);
   return half4(color,1);
  }
  ENDCG
 }
 Pass {
  Tags {"LightMode"="ShadowCaster"}
  ZWrite On ZTest LEqual Cull Off
  CGPROGRAM
  #pragma vertex vert
  #pragma fragment frag
  #pragma multi_compile_shadowcaster
  #include "UnityCG.cginc"
  struct v2f { V2F_SHADOW_CASTER;};
  v2f vert(appdata_base v){v2f o;TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)return o;}
  float4 frag(v2f i):SV_Target{SHADOW_CASTER_FRAGMENT(i)}
  ENDCG
 }
}
}
