Shader "Cloudfall/Veil" {
 Properties { _Kind("Mode",Float)=0 _Grain("Weather",2D)="gray"{} }
 SubShader {
  Tags {"RenderType"="Transparent" "Queue"="Transparent" "IgnoreProjector"="True"}
  Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
  Pass{
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _Grain;
   float _Kind,_Solar;float4 _MistColor,_SkyColor,_SunDir;
   struct v2f{float4 pos:SV_POSITION;float3 p:TEXCOORD0;half4 c:COLOR;float age:TEXCOORD1;float3 norm:TEXCOORD2;};
   v2f vert(appdata_full v){
     v2f o;o.age=0;o.norm=UnityObjectToWorldNormal(v.normal);
     if(_Kind==2){
       // The tint is constant across one droplet and gives each drop its own phase.
       float age=frac(_Time.y*.83+v.color.r*14.14+v.color.g*5.07);o.age=age;
       v.vertex.y-=age*1.48+age*age*1.22;
       v.vertex.x+=sin(_Time.y*2.3+v.vertex.z*2.5)*.024;
     }
     if(_Kind==1){
       float w=sin(v.vertex.y*.9+v.vertex.z+.81*_Time.y)*.045;
       v.vertex.xz+=float2(w,-w*.72);
     }
     if(_Kind==4){
       float plume=sin(_Time.y*.42+v.vertex.z*.41);
       v.vertex.xz+=float2(.48,-.15)*plume;
       v.vertex.y+=.23*cos(_Time.y*.48+v.vertex.x*.67);
     }
     o.p=mul(unity_ObjectToWorld,v.vertex).xyz;o.pos=UnityObjectToClipPos(v.vertex);o.c=v.color;return o;
   }
   half4 frag(v2f i):SV_Target{
     float3 p=i.p;
     float d=length(_WorldSpaceCameraPos-p);
     float along=dot(p.xz,float2(.656,.755));
     float across=dot(p.xz,float2(.755,-.656));
     // Gravity stretches the whitewater texture farther down the wall.
     float head=lerp(9,6,smoothstep(7,13,along));
     float t=sqrt(max(.001,head-p.y+1));
     float2 uv=float2(across+.13*along+.027*sin(p.y*.89+_Time.y),-t+_Time.y*1.65);
     half q=tex2D(_Grain,uv*float2(.292,.093)).r;
     half q2=tex2D(_Grain,uv*float2(.724,.184)+_Time.y*.041).g;
     half f=tex2D(_Grain,uv*float2(1.76,.236)+_Time.y*.065).r;
     half3 sky=lerp(_SkyColor.rgb,_MistColor.rgb,.53);
     half3 c=i.c.rgb*sky*(1.036+.16*q);
     half a=.08;
     if(_Kind==1){
       half ridge=smoothstep(.43,.72,.53*q+.21*q2+.26*f);
       half edge=smoothstep(.53,.735,f*.53+q2*.47);
       a=(.122+.55*ridge+.273*edge)*i.c.a;
       half fade=smoothstep(11.0,64.0,d);
       half3 ice=lerp(half3(.574,.825,.974),half3(.95,1,1),.32+.68*ridge);
       c=lerp(ice*sky*(1.081+edge*.31),_MistColor.rgb,.33*fade);
       c+=half3(.14,.173,.19)*saturate(_Solar)*ridge;
     }
     if(_Kind==2){
       a=(.31+q*.47)*saturate(11*min(i.age,1-i.age));
       c*=1.16;
     }
     half facing=saturate(abs(dot(normalize(i.norm),normalize(_WorldSpaceCameraPos-p))));
     if(_Kind==3){
       float2 uvw=p.xz*.019+float2(.031,.014)*p.y+_Time.y*float2(-.0031,.001);
       half thick=tex2D(_Grain,uvw).r*.64+tex2D(_Grain,uvw*3.771).g*.36;
       a=(.058+.285*smoothstep(.28,.68,thick))*smoothstep(.02,.88,facing);
       c=lerp(_MistColor.rgb,_SkyColor.rgb*1.104,saturate(.47+.54*i.norm.y));
     }
     if(_Kind==4){
       float2 w=float2(across, p.y+along*.23);
       half field=tex2D(_Grain,w*.14+_Time.y*float2(-.029,.023)).r;
       half curl=tex2D(_Grain,w*.39-_Time.y*.045).g;
       a=(.042+.122*smoothstep(.24,.69,field*.74+curl*.26))*facing*facing;
       c=lerp(sky,i.c.rgb*sky,.53)*1.115;
     }
     if(_Kind==5)a=.042;
     a*=smoothstep(.1,.76,d);
     return half4(c,a);
   }
   ENDCG
  }
 }
}
