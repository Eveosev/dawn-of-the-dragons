from pathlib import Path
s=Path('cast_v1.metal').read_text()
i=s.index(' if(u.opt.y>1.5){',s.index('fragment float4 skyFragment'))
s=s[:i]+''' if(u.opt.y>9.5&&u.opt.y<10.5){
   float2 f=ray.xy;float2 st=float2(atan2(f.y,f.x),ray.z);
   float2 v=(coord.xy/u.dims.xy-.5)*float2(1.7778,1.);
   float side=u.aim.w;
   float back=saturate(.46+v.x*side*1.277-v.y*.651);
   float row=fb(float2(st.x*13.+st.y*.71,st.y*1.84)+u.aim.zz);
   float k=fb(st*6.55+float2(u.aim.x,.21));
   float3 dark=float3(.004,.011,.019),glades=float3(.082,.141,.146);
   float3 c=mix(dark,glades,clamp(row*.631+.141*k+.18*back,.01f,.98f));
   float shaft=smoothstep(.4,.921,fb(float2(st.x*7.15-st.y*2.81,st.y*.922)));
   float3 hue=mix(float3(.156,.196,.243),float3(.273,.177,.133),back);
   c+=hue*(.38*k+.44*shaft);
   c*=.39+.74*smoothstep(.2,.67,row);
   c+=float3(.175,.11,.052)*pow(back,4.)*(.3+.97*k);
   for(int j=0;j<4;j++){
    float scale=8.+float(j)*3.96;
    float2 id=st*scale+float(j)*18.867;
    float2 g=floor(id);float seed=h2(g*.678);
    float2 p=fract(id)-.5+(float2(h2(g),h2(g+7.3))-.5)*.54;
    float d=length(p);
    float r=.036+.128*h2(g+4.684);
    float hd=1.-smoothstep(.73*r,1.13*r,d);
    c+=hd*pow(seed,5.67)*(.142+1.38*back)*float3(1.,.616,.262);
   }
   c*=.62+.674*back;
   return float4(c,200.);
 }
''' +s[i:]
s=s.replace(' if(u.opt.y>1.5){\n  if(u.opt.y>2.5&&u.opt.y<3.5){\n   float a=r.x*tau;', ''' if(u.opt.y>9.5&&u.opt.y<10.5){
   if(id>98)return o;
   p=u.center.xyz+(r-.5)*float3(2.2,1.81,1.4);
   p+=float3(.05*sin(t+h.x*7.),.016*cos(t*1.37+5.*h.y),.04*sin(.56*t+h.z*31.));
   rad=.00071+.0043*pow(h.z,2.6);
   cl=mix(float3(1.,.636,.184),float3(.74,1.,.818),.51*h.z)*(.146+.74*h.y);
 }else if(u.opt.y>1.5){
  if(u.opt.y>2.5&&u.opt.y<3.5){
   float a=r.x*tau;''')
s=s.replace('  if(m==26)out*=.43;', '''  if(u.opt.y>1.5&&(m==22||m==20||m==34||m==3||m==33)){
   float r=u.aim.w;
   if(abs(r)>.5){
    float3 k=normalize(u.rt.xyz*r*.941+u.fw.xyz*.813+u.up.xyz*.47);
    float3 q=mix(float3(.336,.61,1.),float3(1.,.594,.263),u.aim.y);
    float wrap=saturate((dot(k,N)+.31)*.86);
    float flash=pow(saturate(dot(R,k)),81.f);
    out+=q*(.076+.46*F+flash*.418)*wrap*(m==22?(fly?1.08:.625):m==20?.552:m==3?1.42:.48);
   }
  }
  if(m==26)out*=.43;''')
Path('cine.metal').write_text(s)
