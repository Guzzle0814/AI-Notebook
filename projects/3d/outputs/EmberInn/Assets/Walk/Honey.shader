Shader "Ember/Handcrafted" {
Properties { _Grain("Grain",2D)="gray"{} _Shade("Contact",2D)="white"{} }
SubShader {
 Tags {"RenderType"="Opaque"}
 CGPROGRAM
 #pragma surface surf BlinnPhong vertex:shape fullforwardshadows addshadow
 #pragma target 3.0
 sampler2D _Grain,_Shade;
 struct Input {float2 uv_Grain; float4 tint : COLOR; float3 worldPos;};
 void shape(inout appdata_full v){

   if(v.color.a>.42 && v.color.a<.46){
     float center=floor(v.vertex.y*10)*.1+.05;
     float t=frac((center-.61)/1.37+_Time.y*.51);
     v.vertex.y=.61+t*1.34+(v.vertex.y-center);
     v.vertex.x+=sin(center*47+t*7)*t*.12;
   }
   if(v.color.a>.365 && v.color.a<.39){
     float a=v.vertex.x*10+v.vertex.z*19;
     float h=max(0,v.vertex.y-.5);
     v.vertex.y+=h*(.14*sin(a+_Time.y*7)+.095*sin(_Time.y*13-a*1.53));
     v.vertex.x+=h*h*(.11*sin(a*.52+_Time.y*5)+.08*sin(_Time.y*3-a));
   }
 }
 void surf(Input IN,inout SurfaceOutput o){
   float2 uv=IN.uv_Grain;
   half mat=round(IN.tint.a*16.0);
   half3 col=IN.tint.rgb;
   half n=tex2D(_Grain,uv*.55).r;
   half fine=tex2D(_Grain,uv*4).g;
   half m=1;
   if(mat==1){
     float2 wood=uv*float2(.26,2.53)+.14*n;
     half grain=tex2D(_Grain,wood).r;
     half streak=tex2D(_Grain,wood*float2(2,4)).g;
     m=.68+grain*.38+streak*.19+fine*.075;
     m-=.101*smoothstep(.72,.96,grain);
   }
   if(mat==3)m=.86+fine*.18+n*.085;
   if(mat==4)m=.71+n*.36+fine*.206;
   half shade=tex2D(_Shade,IN.worldPos.xz/float2(12,10)+.5).r;
   m*=lerp(shade,1,saturate(IN.worldPos.y*2.68));
   half metal=mat==2?1:0;
   half glass=mat==8?1:0;
   o.Albedo=col*m;
   o.Gloss=.025+metal*.49+glass*.69;
   o.Specular=.13+metal*.2+glass*.32;
   if(mat==5||mat==6||mat==7){
     o.Albedo=0;o.Gloss=0;
     o.Emission=col*(mat==6?1.22:1.04);
   }
   o.Alpha=1;
 }
 ENDCG
}
Fallback "Diffuse"
}



