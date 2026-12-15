from pathlib import Path
p=Path('cine.metal')
s=p.read_text()
s=s.replace(' if(m==7){out=eye', ''' if(m==21){
  float3 q=normalize(a.a);float2 h=q.xz;
  float dist=length(h),r=dist/.475;
  float ang=atan2(h.y,h.x);
  float fib=fb(float2(ang*37.+.81*cos(r*8.),r*3.1));
  float thread=fb(float2(ang*92.+.7*sin(ang*25.-r*7.),r*6.));
  float3 iris=base*(.226+.67*pow(fib,2.1f)+.45*thread+.167*(1.-r));
  iris=iris*mix(.29f,1.52f,smoothstep(-.44,.32,-h.y));
  iris=mix(iris*.205+.004,iris,1.-smoothstep(.793,.999,r+.041*fib));
  iris+=float3(.17,.105,.04)*(.221+1.47*thread)*exp(-abs(r-.413)*13.);
  iris=mix(float3(.002,.005,.01),iris,smoothstep(.369,.431,r+.094*fib));
  float3 sclera=float3(.46,.416,.371)*(.41+.59*nv);
  sclera*=mix(float3(1.),float3(.497,.256,.186),smoothstep(.61,1.,dist));
  float vis=shadowing(P,N,saturate(dot(N,L)),u,sm);
  sclera*=.33+.41*saturate(N.z)+.68*vis*saturate(dot(N,L));
  sclera*=.57+.28*(1.-smoothstep(-.084,.52,h.y));
  out=mix(iris,sclera,smoothstep(1.02,1.06,r));
  float3 R=reflect(-V,N);
  out+=smoothstep(.62,.865,R.z)*float3(.064,.118,.153)*(.78+.3*sin(R.y*11.2));
  float3 soft=normalize(V*.45+L*.77+float3(-.6,.05,.46));
  float3 side=normalize(V+u.rt.xyz*.953+u.up.xyz*.357);
  out+=float3(.777,.877,1.)*(pow(saturate(dot(R,soft)),298.)*1.96+pow(saturate(dot(R,side)),711.)*.925);
  out+=keycol(u)*pow(saturate(dot(R,L)),731.)*1.523;
  out*=1.-.46*smoothstep(.071,.355,h.y);
 }else if(m==7){out=eye''')
s=s.replace('if(m==0||m==8||m==9||m==15){','''if(m==20||m==27){
   float dermis=N3(p*48.)*.42+N3(p*126.)*.28+N3(p*351.)*.23+N3(p*691.)*.07;
   float pores=N3(p*1352.);float fine=1.-smoothstep(.00021,.00181,der);
   shade=.857+dermis*.273+(pores-.5)*.143*fine;
   float freckle=smoothstep(.76,.94,N3(p*927.)*.694+N3(p*86.)*.306);
   base*=float3(1.043,.987,.947)*(.994-.24*freckle*fine);
   detail=(float3(pores,N3(p*1143.),N3(p*975.))-.5)*.087*fine;
   rough=m==20?.472-.147*a.a.x-.057*dermis:.333;spec=.015;
  }else if(m==22){
   float u1=a.a.x;float v1=a.a.y;
   float grain=noise(float2(v1*136.+sin(u1*9.)*.92,u1*4.));
   float bands=sin(v1*571.+.074*sin(u1*26.5)+.59*grain);
   shade=.712+.397*grain+.091*bands;
   rough=.487;spec=.126;
  }else if(m==26){
   spec=.01;rough=.73;
  }else if(m==0||m==8||m==9||m==15){''')
s=s.replace('  if(m==15)out+=','''  if(m==20){
   float wrap=saturate((.32+dot(L,N))*.752);
   float edge=pow(saturate(1.-nv),3.2);
   float lum=smoothstep(.014,.164,dot(base,luma));
   out+=base*float3(1.,.551,.46)*((.095+.177*wrap)*mix(.63f,1.f,vis)+edge*.126);
   out+=float3(.492,.233,.148)*(.022+.037*edge)*lum;
   out*=.92-.285*a.a.z;
  }
  if(m==22){
   float3 strand=normalize(dfdx(P)*dfdy(a.a.y)-dfdy(P)*dfdx(a.a.y)+float3(1e-19));
   float3 h=normalize(V+L);float w=dot(h,strand);
   float shimmer=pow(saturate(1.-sq(w-.064)),39.f);
   out+=mix(float3(.21),base,.68)*(.804+.183*sin(a.a.y*143.))*(shimmer*(.165+.36*vis)*saturate(dot(L,N)+.42)+.21*F);
   out+=base*.146;
  }
  if(m==26)out*=.437;
  if(m==15)out+=''')
p.write_text(s)
