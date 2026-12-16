"""Depth-aware aperture and environmental finish for the two episode kits."""
def update(p,k):
 start=p.index(' if(coc>.66){')
 end=p.index(' if(z<55.',start)
 bokeh="""
 if(coc>.57){
  // Filter in a disk. Prefilter only outside the focus slab to keep hair and lashes sharp.
  float down=smoothstep(2.4,7.6,coc);
  float wide=smoothstep(8.,22.,coc);
  float huge=smoothstep(18.,44.,coc);
  float3 tot=c*mix(.758,.08,wide);float w=mix(.758,.08,wide);
  int taps=coc>9.?43:(coc>3.?29:15);
  float phase=(h2(float2(gid)+.83)-.5)*.79;
  for(int i=0;i<taps;i++){
   float a=i*2.399963+.31+phase;
   float2 direction=float2(cos(a),sin(a));
   float2 d=direction*sqrt((i+.5)/taps)*coc;
   float2 q=uv+d*px;
   float4 k=src.sample(lin,q);
   uint2 sid=uint2(clamp(q*u.dims.xy, float2(0.),u.dims.xy-1.));
   float4 kNear=src.read(sid);
   if(abs(kNear.w-k.w)>.05*min(kNear.w,k.w))k=kNear;
   float cutoff=max(.001f,min(z,focus*1.06));
   float weight=smoothstep(.79,1.02,k.w/cutoff);
   // Background disks may overlap other background objects, never a character in the focus slab.
   float nearLimit=saturate((z/focus-1.0)*.62);
   float sourceBlur=1.-focus/max(k.w,.001f);
   weight*=smoothstep(-.018,.084+.267*nearLimit,sourceBlur+(.185*(1.-smoothstep(1.02,1.287,z/focus))));
   if(z<focus*.944)weight=mix(.182,1.,1.-smoothstep(.91,1.36,k.w/z));
   if(down>.002){
    float4 s2=h2x.sample(lin,q);
    float4 s4=h4.sample(lin,q);
    float4 k2=mix(s2,s4,wide);
    if(huge>.02)k2=mix(k2,h8.sample(lin,q),huge*.67);
    float agree=smoothstep(.65,.965,min(k2.w,k.w)/max(max(k2.w,k.w),.001f));
    float safe=mix(1.,smoothstep(1.24,1.875,k2.w/focus),nearLimit);
    safe*=smoothstep(.37,.967,min(k2.w,k.w)/max(.001f,max(k2.w,k.w)));
    k.xyz=mix(k.xyz,k2.xyz,down*agree*safe);
   }
   weight*=1.+.26*smoothstep(.436,1.33,dot(k.xyz,luma));
   tot+=k.xyz*weight;w+=weight;
  }
  c=mix(c,tot/max(.001f,w),smoothstep(.57,1.52,coc));
 }
"""
 p=p[:start]+bokeh+p[end:]
 if 'dst.write(x*.125,gid);' in p:
  p=p.replace('dst.write(x*.125,gid);', """float4 result=x*.125;
 uint2 sz=uint2(src.get_width()-1,src.get_height()-1);
 uint2 st=gid*2;
 float Z00=src.read(min(sz,st)).w, Z11=src.read(min(sz,st+uint2(1,1))).w;
 float Z01=src.read(min(sz,st+uint2(0,1))).w, Z10=src.read(min(sz,st+uint2(1,0))).w;
 result.w=min(min(Z00,Z01),min(Z10,Z11));
 dst.write(result,gid);""")
 p=p.replace('c*=1.-min(.49f,contact*.061);','c*=1.-min(.55f,contact*.069)*(1.-smoothstep(1.18,5.94,coc));')
 
 p=p.replace('float3(.63,.731,.812),snow*(.67+.33*ridge)','float3(.79,.837,.857),snow*(.87+.13*ridge)')
 if k==1:
  p=p.replace('if(m==8){\n      float scree=', 'if(m==8){\n      float scree=')
  p=p.replace('shade*=.75+.51*scree;', '''float3 seam=float3(p.x+.27*p.z,p.y-.18*p.z,p.z*.76);
      float shale=N3(seam*float3(2.49,1.18,.521));
      float bed=N3(seam*float3(.81,.96,3.23)+shale*.56);
      float facets=1.-smoothstep(.014,.172,abs(.48-shale));
      float channel=1.-smoothstep(.018,.146,abs(.48-bed));
      float dust=smoothstep(.33,.719,N.z+.226*shale+.31*bed-.416+.005*P.z);
      base=mix(base,float3(.614,.732,.81),dust*.61);
      shade*=.629+.657*scree+.12*shale-.223*facets-.16*channel;
      N=normalize(N+float3(shale-.5,bed-.5,scree-.5)*.322);''')
  p=p.replace('if(m==11)out+=.26*key*base*abs(dot(L,N));','''if(m==10){
    float needles=N3(p*float3(7.26,6.42,13.13));
    float dust=N3(p*float3(3.1,3.3,2.81));
    out=out*float3(.811,.941,.944)*(.63+.671*needles);
    out+=float3(.113,.129,.148)*smoothstep(.59,.881,dust)*saturate(N.z+.06);
    out+=base*(.1+.385*vis)*key*pow(saturate(dot(L,-V)),4.)*needles;
   }
   if(m==11){
    float warp=sin((p.x*.573+p.y)*342.+.41*sin(611.*p.z));
    float weave=cos(p.z*304.+.33*warp);
    base*=.921+.047*warp+.031*weave;
    out+=.26*key*base*abs(dot(L,N));out*=.746+.336*N3(p*17.);
   }
   if(m==3){
    float grit=N3(p*4.53);float stain=N3(p*26.72+.37*grit);
    out*=.676+.491*grit+.16*stain;
    float patina=smoothstep(.585,.884,grit*.69+stain*.31);
    out=mix(out,out*float3(.344,.751,.883)+float3(.007,.014,.016),patina);
   }''')
  p=p.replace('float3 mist=scatter(ray,u)*(.53+.24*haze);','''float3 mist=scatter(ray,u)*(.469+.194*haze);
 float bank=fb(pos.xy*.061+pos.z*.021+float2(.017,-.009)*u.opt.x);
 float broken=smoothstep(-1.6,1.4,1.18+.051*dep-pos.z+6.3*(bank-.52));
 a=mix(a,.818,(1.-u.su.w)*.41*broken*smoothstep(21.,55.,dep));
 mist*=mix(float3(.791,.938,1.09),float3(1.067,.999,.9),haze);''')
  p=p.replace('float3 sky=scatter(ray,u);','float3 sky=scatter(ray,u)*float3(.736,.82,.846);')
  p=p.replace('float3 cloud=mix(float3(.092,.159,.242),float3(.36,.052,.058),a);','''float tendril=fb(p*7.05+.45*f+wind*.44);
 float ridge=fb(p*17.16+.51*tendril+wind*1.24);
 float3 cloud=mix(float3(.067,.133,.192),float3(.36,.052,.058),a);
 c=saturate(c*1.098+.37*(tendril-.51)+.217*(ridge-.5));
 cloud*=.789+.442*ridge;''')
  p=p.replace('(.42+.51*d)*(.27+pow(saturate(sun),4.f))','(.326+.524*d)*(.197+pow(saturate(sun),5.f))')
  p=p.replace('(.016+.054*pow(h.x,4.f))','(.013+.054*pow(h.x,4.f))')
  p=p.replace('float3 low=mix(float3(.203,.321,.414)','float3 low=mix(float3(.171,.291,.391)')
  p=p.replace('float3 ambient=mix(float3(.038,.035,.04),float3(.156,.216,.32)','float3 ambient=mix(float3(.033,.032,.037),float3(.139,.203,.294)')
  p=p.replace('return float4(fog(max(0.f,out),P,-V,z,u),z);','''if(m==1||m==2||m==4||m==5){
    float tint=saturate(dot(N,u.rt.xyz)*.65+dot(N,u.up.xyz)*.61+.41);
    float line=pow(1.-nv,2.36)*tint;
    float core=pow(saturate(dot(N,normalize(-u.rt.xyz*.67+u.up.xyz*.71-u.fw.xyz*.55))),2.7);
    out+=base*(.342*core*float3(1.0,.756,.554));
    out+=line*float3(.11,.074,.038)*(.51+.49*saturate(dot(N,L)));
    out*=.878+.197*tint;
   }
   return float4(fog(max(0.f,out),P,-V,z,u),z);''')
 return p
