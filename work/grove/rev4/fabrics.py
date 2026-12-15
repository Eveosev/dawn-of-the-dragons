from pathlib import Path
p=Path('cine.metal');s=p.read_text().replace('}else if(m==26){','''}else if(m==23||m==24||m==25||m==29){
   float3 uv=float3(a.a.x,a.a.y-.147*a.a.x,a.a.z);
   float f=N3(54.86*p);
   float fine=1.-smoothstep(.0003,.004,der);
   float tex=N3(p*1731.);
   float wv=sin(3166.*p.z+tex*1.36)*sin(3013.*(p.x-p.y)+.57*tex);
   shade=.77+.237*f+.149*N3(p*14.3)+(.089*wv+.18*(tex-.5))*fine;
   spec=m==24?.097:.012;
   rough=m==24?.42:.739;
   if(m==24)detail=(float3(N3(p*306.),N3(p*237.),N3(p*264.))-.5)*.154*fine;
   if(m==25||m==29){
    float2 v=a.a.xy*float2(a.a.z>.5?6.0:41.,17.);
    v.y+=sin(v.x*1.621)*.044;
    float2 z=abs(fract(v)-.5);
    float needle=abs(z.y+z.x*.707-.383);
    float scroll=abs(length(float2(z.x-.216,z.y-.07))-.19);
    float motif=1.-smoothstep(.016,.049,min(needle,scroll));
    float visibility=1.-smoothstep(.001,.037,der);
    base=mix(base,base*1.254+float3(.026,.0185,.0119),motif*visibility);
    spec+=.134*motif*visibility;
    rough-=.14;
   }
  }else if(m==28){
   spec=.414;rough=.128;
   base*=.527+1.211*nv;
  }else if(m==26){''')
s=s.replace('if(m==27)out+=base*.14;', '''if(m==27)out+=base*.14;
  if(m==23||m==25||m==29){
   float sheen=pow(1.-nv,3.1);
   out+=base*sheen*(.248+.96*saturate(dot(L,N)))+.026*sheen;
  }
  if(m==28){
   float3 h=mix(R,V,.07);
   float3 ct=reflect(-V,gn);
   out+=base*(.366+1.426*pow(saturate(dot(h,skyK)),3.21)+.261*pow(1.-nv,2.));
   out+=float3(.381,.556,.74)*pow(saturate(dot(ct,normalize(u.cam.xyz-P+u.up.xyz*.3))),39.);
  }''')
p.write_text(s)
