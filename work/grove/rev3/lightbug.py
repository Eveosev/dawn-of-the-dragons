from pathlib import Path
s=Path('cine.metal').read_text().replace(' return float4(fog(max(0.f,out),P,-V,z,u),z);',''' if(u.opt.y>1.5&&u.axisC.w>0.001){
  float3 line=u.axisC.xyz-P;
  float d=length(line);
  float3 tint=float3(1.,.541,.132);
  out+=u.axisC.w*tint*(.096+base)*(.00056/(.000376+sq(d)))*(.078+.922*saturate(dot(N,normalize(line))));
 }
 return float4(fog(max(0.f,out),P,-V,z,u),z);''').replace(' c*=u.fw.w*',''' if(u.opt.y>1.5&&u.axisC.w>.0){
   float4 center=project(u.axisC.xyz,u);float2 loc=(center.xy/center.w)*float2(.5,-.5)+.5;
   float2 dp=(uv-loc)*float2(1.7778,1.);
   float qd=length(dp);float k=smoothstep(-.041,.003,z-center.w);
   float ang=atan2(dp.y,dp.x);
   float v1=pow(saturate(.5+.5*sin(ang*6.)),24.);
   float n1=exp(-89.*qd)+.264*exp(-24.*qd)+.176*v1*exp(-32.*qd);
   c+=k*float3(1.53,.823,.196)*n1*u.axisC.w;
 }
 c*=u.fw.w*''')
Path('cine.metal').write_text(s)
