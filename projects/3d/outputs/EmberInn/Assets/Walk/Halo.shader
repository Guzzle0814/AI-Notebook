Shader "Ember/Glow" {
 SubShader {
 Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
 Blend SrcAlpha One ZWrite Off Cull Off
 Pass {
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 struct V {float4 pos:SV_POSITION; float2 uv:TEXCOORD0; half4 c:COLOR;};
 V vert(appdata_full v){
 V o;
 float4 eye=mul(UNITY_MATRIX_MV,float4(0,0,0,1));
 float size=length(unity_ObjectToWorld._m00_m10_m20);
 eye.xy+=v.vertex.xy*size;
 eye.z+=.09;
 o.pos=mul(UNITY_MATRIX_P,eye);
 o.uv=v.texcoord.xy*2-1;
 o.c=half4(1,.431,.101,.34*saturate(-eye.z-.12));return o;}
 half4 frag(V i):SV_Target{
 half d=saturate(1-length(i.uv));return half4(i.c.rgb,i.c.a*d*d*d);}
 ENDCG
 }
 }
}
