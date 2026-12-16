"""Physical highlights scaled for the skin, eyes and textiles in the portrait lens."""
def portraits(p):
 def swap(a,b):
  nonlocal p
  if a not in p:raise ValueError(a)
  p=p.replace(a,b,1)
 swap('float3 iris=base*(.072+', '''base=mix(base,float3(dot(base,luma))*.957,.227);
  float3 iris=base*(.072+''')
 swap('  out+=float3(.011,.014,.017)*exp(-sq((h.y-.121+.24*h.x*h.x)*12.));', '''  out+=float3(.011,.014,.017)*exp(-sq((h.y-.121+.24*h.x*h.x)*12.));
  float window=dot(R,u.rt.xyz),vertical=dot(R,u.up.xyz);
  float strip=exp(-sq((vertical-.41-.22*window)*11.))*exp(-sq((window+.468)*3.91));
  out=mix(out,float3(dot(out,luma)),.103+.091*smoothstep(.35,.91,r));
  out+=float3(1.,.844,.584)*strip*.31;
  out+=float3(.067,.061,.038)*smoothstep(.422,.599,r)*(1.-smoothstep(.608,.76,r))*(.72+.53*filaments)*saturate(-h.y*2.);
  ''')
 swap(' if(painted && a.kind==31. && a.a.x>.695){', ''' if(painted && u.opt.y>4.){
   // A warm window from behind the near cheek. The sky and reflected earth stay soft.
   float3 window=normalize(-.507*u.fw.xyz+.861*u.rt.xyz+.663*u.up.xyz);
   float3 strip=normalize(.637*u.fw.xyz-.934*u.rt.xyz+.671*u.up.xyz);
   float3 specRay=reflect(-V,N);
   float key=saturate(.32+.68*dot(N,window)),halo=saturate(.172+.828*dot(N,strip));
   float sheen=pow(saturate(dot(specRay,window)),12.0);
   float graze=pow(1.-nv,1.75);
   float3 sky=float3(.678,.792,1.);
   float3 sun=float3(1.,.692,.409);
   float3 tint=mix(sky,sun,key);
   float3 warmth=float3(1.133,.993,.848);
   float pigment=N3(p*129.6);
   float aperture=smoothstep(.005,.073,dot(base,luma));
   float nearEye=(a.kind==31.&&a.a.x>.675)?1.45:1.;
   float eyeHeight=a.kind==30.?(a.a.x<.488?1.7123:1.7641):(a.a.x<.327?1.7951:(a.a.x>.675?1.9574:1.7711));
   float2 uv=float2(abs(p.x),p.z-eyeHeight)/nearEye;
   float2 zone=(uv-float2(.047,-.024))*float2(33.,47.);
   float2 brow=(uv-float2(.029,.019))*float2(25.,59.);
   float2 nose=(uv-float2(.0,-.019))*float2(74.,36.);
   float noseShine=exp(-dot(nose,nose));
   float planes=exp(-dot(zone,zone))+.619*exp(-dot(brow,brow))+.512*noseShine;
   float cap=smoothstep(.017,.091,-p.y/nearEye);
   float relief=.692+.632*N3(p*614.+.81*pigment);
   out*=mix(float3(.835,.866,.924),float3(1.154,1.084,1.036),key*key);
   out+=base*pow(key,3.3)*warmth*(.281+.418*planes*cap)*aperture;
   out+=sheen*(.015+.041*planes*cap)*relief*tint*aperture;
   out+=sun*pow(halo,3.)*(.081+.265*graze)*(.61+.51*pigment);
   // Keep blood warmth at the pinna and lip edge, without coloring the eyes.
   float thin=smoothstep(.067,.102,uv.x)*(.45+.55*graze);
   out+=float3(.088,.027,.011)*thin*(.17+.83*halo);
   if(nearEye>1.2){
    float2 creases=(uv-float2(.044,-.015))*float2(32.,73.);
    float crease=exp(-dot(creases,creases));
    float mouth=exp(-sq((uv.y+.067)*63.)-sq(uv.x*21.));
    out*=mix(float3(1.041,1.014,.953),float3(1.16,.96,.81),mouth);
    out+=float3(.031,.016,.008)*crease*cap*relief;
   }
 }
 if(painted && a.kind==31. && a.a.x>.695){''')
 swap('    float lightMask=.551+.449*vis;', '''    float lightMask=.551+.449*vis;''')
 swap('     if(!painted && base.g>.96*base.r && base.g>1.09*base.b){', '''     if(!painted && u.opt.y==7.){
        float caustic=pow(saturate(dot(reflect(-V,N),soft)),9.);
        float lines=N3(p*735.)*.619+N3(p*297.)*.381;
        out+=lightMask*float3(.046,.032,.02)*caustic*(.414+1.071*lines);
        out*=.899+.192*lines;
        out+=sunward*(.032+.073*edge)*rimEdge*lightMask;
     }
     if(!painted && base.g>.96*base.r && base.g>1.09*base.b){''')
 swap('      float scatter=N3(p*557.);' if '      float scatter=N3(p*557.);'in p else 'float scatter=N3(p*557.);','float scatter=N3(p*557.);')
 swap('    if(m!=64)out*=mix(float3(.88,.905,.957),float3(.662,.724,.791),near);','''    if(m!=64){
      out*=mix(float3(.88,.905,.957),float3(.662,.724,.791),near);
      float sun=smoothstep(.506,.683,fleck);
      float gold=smoothstep(.53,.794,N3(p*2.56));
      float hit=saturate(.771*N.z+.34);
      out*=.939+.113*sun;
      out+=float3(.365,.219,.077)*sun*gold*hit*near*lightShadow;
    }''')
 return p
