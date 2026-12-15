from pathlib import Path
s=Path('hair.metal').read_text().replace('mskin [[texture(2)]])','mskin [[texture(2)]],texture2d<float> fabrics [[texture(3)]])')
s=s.replace(' bool fly=m==32;', ''' bool cloth=(m>=40 && m<=43);
 bool repous=(m==43);
 float3 loom=float3(.63);
 if(cloth){
   constexpr sampler matSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
   float2 offset=float2((m==41||m==43)?.5:0.,m>41?.5:0.);
   float2 ctex=abs(fract(a.a.xy*.5)*2.-1.);
   float2 coord=offset+.0026+ctex*.4948;
   loom=fabrics.sample(matSam,coord,gradient2d(dfdx(a.a.xy)*.492,dfdy(a.a.xy)*.492)).xyz;
   base*=gamut(mix(float3(1.),loom,clamp(a.a.z,.0f,1.f)));
   m=m==43?3:23;
 }
 bool fly=m==32;''')
s=s.replace('if(m==20||m==27){','''if(m==33){
   float vein=fb(float2(a.a.x*6.1,a.a.y*151.));
   float tide=N3(p*82.3);
   shade=(.651+.827*vein)*(.76+.43*tide)*(1.+.192*pow(a.a.z,4.f));
   detail=(float3(vein,N3(p*369.),N3(p*313.7))-.5)*.228;
   spec=.309;rough=.379;
  }else if(m==34){
   // peacock blue pennaceous feathers
   float s=a.a.x,t=a.a.y;
   float vane=(s-.181*abs(t)+.04*sq(t))*(126.+a.a.z*22.);
   float glint=sq(sin(vane*3.1415));
   float fibres=.462*glint+.508*noise(float2(vane,t*3.));
   float fall=1.-smoothstep(.00021,.0026,der);
   float hue=.543+.24*sin(6.3*s+3.*a.a.z+dot(N,V)*2.4)+.216*cos(t*2.);
   base=mix(base,base*float3(1.23,.831,1.79),hue*.72);
   base*=1.+(.846*fibres-.428)*fall;
   base*=.76+.402*s;
   detail=fall*(float3(fibres,glint,N3(p*243.))-.5)*.119;
   rough=.442;spec=.336;
  }else if(m==35){
   float k=N3(p*135.),stain=N3(p*51.);
   base*=.76+.61*stain;
   shade=.623+.59*k+.085*N3(p*536.);
   spec=.536;rough=.343;
   detail=(float3(k,N3(p*199.),N3(p*287.))-.5)*.131;
  }else if(m==36){
   float3 stone=p*31.2;float n=fb(stone.zy+.32*N3(stone*2.61));
   base*=.436+n*1.412;shade=.816+.23*N3(p*368.);
   base+=float3(.146,.087,.041)*smoothstep(.426,.49,1.-abs(n-.55)*24.);
   detail=(float3(n,N3(p*311.),N3(p*287.))-.5)*.219;
   rough=.427;spec=.211;
  }else if(m==20||m==27){''')
s=s.replace('  N=normalize(N+detail);','''  if(cloth){
    float height=dot(loom,luma);
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tx=cross(dy,N),ty=cross(N,dx);
    float det=dot(dx,tx);
    float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
    detail-=grad*(repous?.000724:.000233)*(1.-smoothstep(.00042,.0037,der));
    if(!repous){spec=.04+smoothstep(.37,.65,height)*.244;rough=.67-.224*height;}
  }
  N=normalize(N+detail);''')
s=s.replace('  if(m==26)out*=.43;', '''  if(u.opt.y>1.5&&m==3){
   float3 q=reflect(-V,N);
   float f=fb(q.xy*3.43+q.z*3.72);
   float edge=smoothstep(-.42,.73,q.z+f*.81);
   float curtain=pow(saturate(.5+.5*cos(q.y*8.1+q.x*3.69+f*2.)),8.);
   out+=base*(.067+.427*edge+.55*curtain+.694*pow(f,5.f))*(.51+.62*vis);
   out+=base*(1.-nv)*.292;
   out+=float3(.36,.31,.292)*smoothstep(.684,.89,f)*edge;
  }
  if(m==34)out+=base*(.162+.718*pow(1.-nv,2.46))+.052*rim*pow(1.-nv,6.);
  if(m==26)out*=.43;''')
Path('cine.metal').write_text(s)
