from pathlib import Path
s=Path('face_v2.metal').read_text()
s=s.replace(' return float4(shadCoord(place(vi,u,v,b),u),1);',' if(v[vi].n.w==32.)return float4(2.,2.,2.,1.);return float4(shadCoord(place(vi,u,v,b),u),1);')
s=s.replace(' bool painted=(m==30||m==31);',''' bool fly=m==32;
 if(fly){
  float t=a.a.x,seed=a.a.z;
  float y=a.a.y;
  float wave=(y+.051*sin(t*14.+seed*9.1)*sin(t*11.+seed*1.1)+.041*sin(seed+t*23.7));
  float w=noise(float2(wave*29.+seed,t*1.561))*.614+noise(float2(wave*91.2,t*7.))*.386;
  float f=.33+sq((y-.5))*1.48+.136*smoothstep(.4,1.,t);
  if(w<f)discard_fragment();
  m=22;
 }
 bool painted=(m==30||m==31);''')
s=s.replace('r=dist/.493','r=dist/.474').replace('iris=iris*mix(.29f,1.52f,smoothstep(-.44,.32,-h.y))','iris=iris*mix(.114f,1.245f,smoothstep(-.44,.3,-h.y))').replace('smoothstep(.414,.49,r+.084*fib)','smoothstep(.467,.538,r+.063*fib)').replace('sclera*=.33+.41*saturate(N.z)+.68*vis*saturate(dot(N,L));','sclera*=.252+.31*saturate(N.z)+.55*vis*saturate(dot(N,L));')
s=s.replace('pos=h-float2(-.15,.156)','pos=h-float2(-.134,.117)').replace('float3(1.74,1.81,2.1)*exp(-dot(pos,pos)*372.)','float3(1.64,1.71,1.81)*exp(-dot(pos,pos)*628.)').replace('pos=h-float2(.237,.086)','pos=h-float2(-.041,.116)').replace('float3(.74,.542,.421)*exp(-dot(pos,pos)*866.)','float3(1.34,1.043,.781)*exp(-dot(pos,pos)*1146.)')
s=s.replace('float grain=noise(float2(v1*136.+sin(u1*9.)*.92,u1*4.));','float grain=noise(float2(v1*166.+sin(u1*9.)*1.44,u1*2.3));').replace('shade=.712+.397*grain+.091*bands;','shade=.254+1.177*grain+.233*bands;').replace('rough=.487;spec=.126;', 'rough=.625;spec=.054;')
s=s.replace('float3 strand=normalize(dfdx(P)*dfdy(a.a.y)-dfdy(P)*dfdx(a.a.y)+float3(1e-19));','float3 strand=normalize((dfdx(P)*dfdy(a.a.y)-dfdy(P)*dfdx(a.a.y))+float3(1e-19));').replace('out+=mix(float3(.21),base,.68)*(.804+.183*sin(a.a.y*143.))*(shimmer*(.165+.36*vis)*saturate(dot(L,N)+.42)+.21*F);','''float streak=noise(float2(a.a.y*162.3,sin(a.a.x*5.1)));
   out+=mix(float3(.141),base,.59)*(.254+.883*streak)*shimmer*(.156+.396*vis)*saturate(dot(L,N)+.42);
   out+=(fly?.125:.061)*key*(.48+.55*vis)*pow(saturate(1.-sq(dot(strand,normalize(V+L)))),23.f)*(.109+1.135*streak)*saturate(dot(N,L)+.245);
   out+=(fly?.225:.018)*F*keycol(u)*streak;
   out*=fly?1.26:1.;''')
# Less plastic grazing, cooler fill, more decay into the shadows
s=s.replace('out+=(mix(float3(.027),base,spec)*(1.-F)+F)*(.044+env*.26)*rim;', '''out+=(mix(float3(.027),base,spec)*(1.-F)+F)*(.044+env*.26)*rim*(u.opt.y<1.5?1.:m==22?.162:m==20?.316:.38+.75*spec);''')
s=s.replace('out+=key*(.096+.741*vis)*pow(saturate(dot(R,L)),23.f)*(.038+.071*spec);','''out+=key*(.096+.741*vis)*pow(saturate(dot(R,L)),23.f)*(.038+.071*spec)*(m==22?.126:m==20?.453:1.);''')
s=s.replace('out+=direct(base,N,V,normalize(dif),col*abs(li.w)/(.31+dot(dif,dif)),spec,.47);','''out+=direct(base,N,V,normalize(dif),col*abs(li.w)/(.31+dot(dif,dif)),spec,m==22?.65:.47);
   if(u.opt.y>1.5&&m==22){
    float nvl=saturate(dot(normalize(dif),-V)*.76+.45);
    out+=col*nvl*abs(li.w)/(.51+dot(dif,dif))*(fly?.464:.055)*(.15+.89*F);
   }''')
s=s.replace('float3(.492,.233,.148)*(.022+.037*edge)*lum','float3(.492,.293,.208)*(.016+.029*edge)*lum')
s=s.replace('c=mix(luma.xxx*0.+dot(c,luma),c,1.002);','''c=mix(luma.xxx*0.+dot(c,luma),c,u.opt.y>1.5?.893:1.002);
 if(u.opt.y>1.5){
  c=c*float3(.981,1.,1.016)+float3(.004,.006,.0081);
  c=c*.838+.183*(c*c)/(c+.136);
 }''')
Path('cine.metal').write_text(s)
