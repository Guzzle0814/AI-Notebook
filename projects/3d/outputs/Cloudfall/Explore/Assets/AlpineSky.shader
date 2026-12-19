Shader "Cloudfall/AlpineSky" {
 Properties{ _Grain("Weather",2D)="gray"{} }
 SubShader{
  Tags{ "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
  Cull Off ZWrite Off
  Pass{
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _Grain;float4 _SkyColor,_MistColor,_SunDir;
   struct v2f{float4 pos:SV_POSITION;float3 dir:TEXCOORD0;};
   v2f vert(appdata_base v){v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.dir=v.vertex.xyz;return o;}
   float sparkle(float2 p){
    float2 a=frac(p*float2(.1031,.1030));
    a+=dot(a,a.yx+33.33);
    return frac((a.x+a.y)*a.x);
   }
   half4 frag(v2f i):SV_Target{
    float3 n=normalize(i.dir);half sun=saturate(dot(n,_SunDir.xyz));
    half h=saturate(n.y+.011);
    half3 c=lerp(_MistColor.rgb,half3(.23,.55,.84)*_SkyColor.rgb,pow(h,.51));
    float2 uv=n.xz/(max(.01,n.y)+.06)*.136+_Time.y*.00076;
    half cloud=tex2D(_Grain,uv).r*.75+tex2D(_Grain,uv*2.8).g*.25;
    c=lerp(c,half3(1,.997,.98)*_SkyColor.rgb,smoothstep(.46,.715,cloud)*smoothstep(.024,.23,n.y));
    half dusk=1-smoothstep(.49,.765,_MistColor.r);
    half sunset=saturate((_MistColor.r-_MistColor.b)*3.0);
    c=lerp(c,lerp(half3(.275,.453,.685),half3(.038,.089,.228),pow(h,.48)),dusk*.82);
    float2 coord=n.xz/(.28+h)*186;
    float2 cell=floor(coord);
    float sn=sparkle(cell);
    float rad=length(frac(coord)-.5);
    half stars=smoothstep(.982,.998,sn)*(1-smoothstep(.0,.24,rad));
    c+=stars*dusk*smoothstep(.09,.37,h)*(.62+.26*sin(_Time.y*1.31+sn*821));
    half moon=saturate(dot(n,normalize(float3(.91,.266,-.401))));
    c+=half3(.81,.91,1)*dusk*(.93*smoothstep(.99926,.99941,moon)+.218*pow(moon,157));
    c=lerp(c,half3(.994,.615,.373),sunset*(1-smoothstep(.0,.643,h))*.46);
    c+=(1-dusk)*half3(1,.83,.55)*(.19*pow(sun,26)+.47*pow(sun,228)+.86*smoothstep(.99975,.99991,sun));
    return half4(c,1);
   }
   ENDCG
  }
 }
}
