Shader "Hidden/PassPrism" {
Properties { _MainTex("Source",2D)="white"{} }
SubShader{
 Cull Off ZWrite Off ZTest Always
 Pass{
 CGPROGRAM
 #pragma vertex vert_img
 #pragma fragment frag
 #pragma target 3.0
 #include "UnityCG.cginc"
 sampler2D _MainTex;
 float4 _MainTex_TexelSize;
 UNITY_DECLARE_DEPTH_TEXTURE(_CameraDepthTexture);
 float _Focus,_PortraitDepth;
 float depthAt(float2 uv){return LinearEyeDepth(SAMPLE_DEPTH_TEXTURE(_CameraDepthTexture,uv));}
 half4 frag(v2f_img i):SV_Target{
    float2 uv=i.uv;float2 inc=abs(_MainTex_TexelSize.xy);
    float2 dv=uv;
    #if UNITY_UV_STARTS_AT_TOP
     if (_MainTex_TexelSize.y<0)dv.y=1-dv.y;
    #endif
    half3 raw=tex2D(_MainTex,uv).rgb;
    float d=depthAt(dv);
    half ao=0,edge=0;half3 glow=0;
    [unroll]for(int k=0;k<8;k++){
       float a=k*.78539816;
       float2 off=float2(cos(a),sin(a))*inc;
       float q=depthAt(dv+off*1.0);
       edge+=saturate((d-q-.011*d)/(.06*d));
       float r=depthAt(dv+off*clamp(61*_Focus/(d+.1),4,19));
       float diff=d-r;
       ao+=smoothstep(.024,.14,diff)*(1-smoothstep(.32,1.29,diff));
       half3 sampleC=tex2D(_MainTex,uv+off*5).rgb;
       glow+=max(0,sampleC-.79);
    }
    if(_PortraitDepth>.01){
        // Use eye-space metres. Keep both eyelids and the ear in focus.
        float rad=smoothstep(.105,.78,d-_PortraitDepth);
        if(rad>.013){
            half3 accum=raw;
            [unroll]for(int j=0;j<18;j++){
                float a=2.39996323*j;
                float2 offset=float2(cos(a),sin(a))*sqrt((j+.5)/18.0);
                accum+=tex2D(_MainTex,uv+offset*inc*rad*min(_ScreenParams.y*.0076,13)).rgb;
            }
            raw=accum*(1.0/19);
            ao*=1-.77*rad;edge*=1-.96*rad;
        }
        ao*=.69;edge*=.58;
    }
    float2 pt=2*(uv-.5);
    half vignette=1-.078*pow(saturate(dot(pt,pt)*.56),2.0);
    half ambient=saturate(1-d*.024);
    raw*=1-.037*ao*ambient-.046*edge*(.32+.68*ambient);
    raw+=glow*(_PortraitDepth>.01?.012:.054);
    raw=lerp(half3(.036,.049,.092),raw,.978);
    return half4(saturate(raw*vignette),1);
 }
 ENDCG
 }
}
}
