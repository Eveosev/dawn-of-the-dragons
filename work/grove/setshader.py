from pathlib import Path
import sys
src=Path('cast_v3.metal').read_text()
def fix(a,b,n=1):
 global src
 assert a in src,a
 src=src.replace(a,b,n)
fix('clothB [[texture(5)]]','clothB [[texture(5)]],texture2d<float> terrain [[texture(6)]]')
fix(' if(a.n.w==11.){',''' if(a.n.w==55.||a.n.w==66.||a.n.w==69.||a.n.w==67.){
   float ph=1.362*u.opt.x+1.36*p.y+.312*p.x+.086*p.z;
   float h=a.n.w==55.?.024:a.n.w==66.?.123:a.n.w==69.?.047:.072;
   float w=a.a.x*h;
   p+=float3(sin(ph)+.29*cos(2.15*ph+.26*p.x),.35*cos(ph),.49*sin(1.28*ph+p.x))*w;
 }
 if(a.n.w==62.){
   float fl=u.opt.x*7.4+p.z*.9+p.y*1.971;
   p+=a.a.y*a.a.y*float3(.016*sin(fl),.032*cos(fl),.064*sin(1.141*fl));
 }
 if(a.n.w==11.){''')
fix('float3 fog(float3 c', '''float3 fog(float3 c''')
fix(' if(u.opt.y>1.5)return mix(c,float3(.014,.034,.085),a);','''
 int set=int(u.opt.y+.5);
 if(set==5){
   float d=dep*u.sr.w;
   float low=saturate((36.-pos.z)/69.);
   float w=fb(float2(pos.x*.017+pos.z*.02,pos.y*.008+u.opt.x*.027));
   float k=d*(.54+.88*low)*(.774+.551*w);
   float3 hi=mix(float3(.161,.256,.345),float3(.347,.359,.411),low);
   float3 dust=hi+keycol(u)*(.183+.591*haze);
   c=mix(c,dust,1.-exp(-k));
   return c+(.021+.157*haze)*keycol(u)*smoothstep(0.,.6,d)*(w+.49);
 }
 if(set==6||set==7){
   float cool=(set==6?.79:.52);
   float sep=length(ray-u.sun.xyz);
   float z=pos.z;
   float md=1.-exp(-max(0.f,dep-(set==6?1.86:1.012))*u.sr.w);
   float air=fb(pos.xy*.217+pos.z*.056+u.opt.x*.031);
   md=saturate(md*(.871+.331*air));
   float3 haze1=set==6?float3(.061,.104,.161):float3(.118,.206,.228);
   float glint=pow(saturate(dot(ray,u.sun.xyz)),6.f);
   float3 hl=haze1+(.064+.668*glint)*keycol(u);
   float2 beam=float2(dot(ray,u.sr.xyz),dot(ray,u.su.xyz));
   float column=fb(beam*float2(12.,14.)+float2(u.opt.x*.018,.284));
   float inner=pow(saturate(.11+column),4.);
   float shaft=inner*saturate(md*3.4)*(.004+.29*glint);
   if(set==6){
     hl=float3(.072,.113,.167)+keycol(u)*(.013+.34*glint);
     shaft*=.584;
   }
   return mix(c,hl,md)+shaft*float3(1.,.794,.494);
 }
 if(set==8||set==9||set==11||set==12){
   float3 dark=set==8?float3(.011,.029,.053):set==9?float3(.004,.017,.026):set==11?float3(.014,.089,.116):float3(.037,.016,.037);
   return mix(c,dark,a);
 }
 if(u.opt.y>1.5)return mix(c,float3(.014,.034,.085),a);''')
fix(' if(u.opt.y>9.5&&u.opt.y<10.5){',''' int set=int(u.opt.y+.5);
 if(set==5||set==6||set==7){
   float y=saturate(ray.z+.167);float d=length(ray-u.sun.xyz);
   float h=pow(saturate(sun),5.);
   float sunbeam=saturate(sun);
   float3 zenith=set==5?float3(.022,.114,.224):float3(.056,.164,.291);
   float3 horizon=set==6?float3(.233,.36,.519):float3(.392,.56,.704);
   float3 sky=mix(horizon,zenith,sqrt(y));
   float2 uv=ray.xy/(.183+max(0.f,ray.z))*.967;
   float w1=fb(uv*2.37+t*float2(.012,.0));
   float w2=fb(uv*6.91+1.72*w1-t*.016);
   float w3=fb(uv*16.4+w2+.423*w1+t*.001);
   float f=.64*w1+.23*w2+.13*w3;
   float clouds=smoothstep(.361,.61,f)*smoothstep(-.119,.18,ray.z);
   float3 gold=keycol(u);
   float3 vapor=mix(float3(.159,.233,.354),float3(.806,.758,.741),smoothstep(.25,.639,1.-w1)+.391*w3);
   vapor+=gold*(.215*h+pow(sunbeam,12.)*.825);
   sky=mix(sky,vapor,clouds);
   sky+=gold*(.49*h+.372*pow(sunbeam,17.)+exp(-d*6.)*1.59+exp(-d*23.)*3.7)*(1.-.521*clouds);
   sky+=float3(1.,.833,.572)*(1.-smoothstep(.029,.033,d))*21.*(1.-.684*clouds);
   if(set==6||set==7){
    float2 angS=float2(atan2(ray.y,ray.x),ray.z);
    float limbs=fb(angS*float2(12.1,3.25))+fb(angS*67.)*.216;
    float gate=smoothstep(.33,.721,limbs);
    sky=mix(sky,float3(.144,.248,.251)+float3(.172,.186,.206)*w2,gate*.871);
    if(set==6)sky=sky*.428+float3(.039,.07,.141);else sky*=1.62;
   }
   return float4(sky,1499.);
 }
 if(set==8||set==9||set==11||set==12){
   float2 a=ray.xy/(.238+abs(ray.z))+.42;
   float q=fb(a*4.93+float2(.08,t*.021));
   float3 c=set==8?float3(.008,.019,.046):set==9?float3(.011,.041,.056):float3(.025,.008,.031);
   if(set==11){
    float slope=max(.001f,ray.z);
    float2 b=ray.xy/(slope+.17);float k=fb(b*3.41+t*.28);
    float m=pow(saturate(1.-abs(fb(b*5.41+k+t*.31)-.461)*15.),2.f);
    float v=smoothstep(.0,.87,slope);
    float r=pow(saturate(dot(ray,u.sun.xyz)),4.);
    float light=(.43+.75*q+.31*m)*v*(.6+1.96*r);
    c=float3(.002,.013,.018)+float3(.18,.64,.713)*light;
   }else c*=.381+1.03*q+.41*ray.z;
   return float4(c,925.);
 }
 if(u.opt.y>9.5&&u.opt.y<10.5){''')
fix(' float bright=1.;float streak=1.;float angle=6.28*r.z+t*.45;',''' float bright=1.;float streak=1.;float angle=6.28*r.z+t*.45;
 int set=int(u.opt.y+.5);''')
fix(' if(u.opt.y>9.5&&u.opt.y<10.5){\n   if(id>98)',''' if(set>=5 && set!=10){
   float range=set==5?33.:set==8?32.:set==7?8.:set==11?12.:5.;
   p=(r-.5)*float3(2.,2.,1.3)*range+float3(0.,0.,set==5?7.:set==8?4.:2.5);
   p+=range*float3(.037*sin(1.13*t+13.1*h.y),.048*cos(t*.581+43.*h.x),.091*sin(t*.562+9.*h.y)+.014*cos(u.opt.x*3.1+h.z*42.));
   rad=(.00032+.0026*sq(h.x))*range*.26;
   cl=gold*(.113+1.89*pow(h.y,4.12))*(.74+.43*cos(t*1.781+h.y*39.1));
   if(set==7)cl*=float3(1.23,1.794,1.53);
   if(set==8||set==11)cl=mix(blue,whitehot,.26*h.y)*(.24+2.38*sq(h.z));
   if(set==12||set==9)cl=mix(gold,blue,.92*h.y)*(.34+1.437*sq(h.z));
   if(set==6&&u.effect.x>.001&&id>300){
     float phase=fract(h.y+t*.26);
     float a=tau*r.y+t*(1.+8.7*h.x);
     float dist=.134+phase*(.061+.63*sq(r.z));
     float z=dist*(r.x-.5)*1.635;
     p=u.anchor.xyz+float3(dist*cos(a),dist*sin(a),z+.096*sin(a*5.));
     rad=.00116+.0069*sq(h.z);
     bright=u.effect.x*sq(1.-phase);
     cl=mix(float3(.018,.358,1.),float3(.354,.878,1.),h.x)*(1.91+3.8*sq(h.z));streak=1.94;angle=-a;
   }
 }else if(u.opt.y>9.5&&u.opt.y<10.5){
   if(id>98)''')

fix(' if(m==44){',''' if(m>=50){
   constexpr sampler textureSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(2));
   float3 R=reflect(-V,N);float3 tint=keycol(u);
   float3 lamp=float3(1.,.458,.129);
   float3 g=base;float gloss=.041;float rough=.792;
   float lit=0.,trans=0.;
   int set=int(u.opt.y+.5);
   float3 add=0.;
   float sky=.5+.5*N.z;
   float f=pow(saturate(1.-nv),4.61);
   float h=0.;float amount=0.;
   if(m<=53||m==58||m==64||m==67||m==71){
     int type=m==58?3:m==64?2:m==67?0:m==71?2:m-50;
     float3 q=p;
     if(m==67)q*=.081;if(m==71)q*=.067;
     float2 uv0=(abs(N.x)>abs(N.y)?q.yz:q.xz);
     if(abs(N.z)>.67)uv0=q.xy;
     if(type==1)uv0=q.xy*.86+q.z*.386;
     if(type==2)uv0*=m==64?65.:.76;
     if(type==0)uv0*=1.18;
     if(m==58)uv0=q.xy*1.386;
     if((m==53||m==50||m==67)&&a.a.z>.2)uv0=a.a.xy;
     float2 off=float2(type==1||type==3?.5:.0,type>=2?.5:.0);
     float freq=type==0?1.68:.986;
     float2 warp=uv0*.67+float2(.841,.24);
     float grain=fb(warp*freq);
     float noise1=noise(warp*12.812);
     float2 A=uv0+float2(grain,noise1)*float2(.027,.01);
     float2 B=uv0*1.464+float2(.45,.120);
     float2 uv=off+.0038+abs(fract(A*.5)*2.-1.)*.4924;
     float2 alt=off+.0041+abs(fract(B*.5)*2.-1.)*.4918;
     float3 al=terrain.sample(textureSam,uv,bias(-.48)).xyz;
     float3 al2=terrain.sample(textureSam,alt,bias(-.42)).xyz;
     float strength=type==3?.113:type==1?.682:.56;
     al=mix(al,al2,strength*smoothstep(.307,.683,grain));
     h=dot(al,luma);amount=(type==1?.0073:type==2?.0094:type==0?.0064:.00135);
     if(m==64)amount=.000139;
     if(m==71||m==67)amount*=9.9;
     if(type==0){g*=gamut(al*1.714+.121);g*=.582+.695*grain;rough=.807;}
     if(type==1){
       g*=gamut(al*1.573+.068)*float3(.88,.981,1.24);
       float earth=smoothstep(.364,.55,N3(q*1.86));
       float soil=smoothstep(.41,.67,h);
       g=mix(g,base*float3(.582,.339,.232)*(.137+.686*h)*(.72+.931*noise1),.441*earth);
       g*=.738+.637*grain;trans=.076;
     }
     if(type==2){
       g*=gamut(al*1.971+.177)*(.716+.561*grain);
       if(m==64)g=mix(g,base*(.23+1.17*h),.822);
       rough=m==64?.553:.731;
       gloss=m==64?.075:.13;
     }
     if(type==3){
       float lines=smoothstep(.421,.69,al.r)*smoothstep(.19,.39,al.r-al.b);
       g*=gamut(al*float3(1.717,1.968,2.041)+.126);
       g+=lines*float3(.17,.091,.042);
       rough=.419-.137*lines;gloss=.184+.44*lines;
     }
   }else if(m==54){
     float2 st=a.a.xy;
     float edge=fb(st*9.+.873);
     float3 shade=mix(float3(.122,.192,.433),float3(.571,.716,.948),edge);
     out=base*(.84+2.291*edge+.44*N3(P*35.))*shade;
     out+=float3(.112,.171,.211)*smoothstep(.1,.36,nv);
     return float4(fog(out,P,-V,z,u),z);
   }else if(m==55||m==66||m==69){
     float vein=.48+.52*cos(28.*a.a.x-8.*abs(a.a.y));
     float w=fb(float2(19.*P.x+P.y*6.,P.z*24.2-P.x*2.));
     float s=.77+.554*w+.064*vein;
     g*=s;trans=m==55?.68:.434;
     rough=.497;gloss=.041;
     if(m==66){g*=.879+.355*N3(p*.71);gloss=.0;}
     if(m==69){g*=.634+.58*noise(float2(P.z*36.,P.x*52.+P.y*22.));trans=.19;}
   }else if(m==56||m==63){
     bool rapids=m==63;
     float2 st=(rapids?float2(q0_placeholder,P.z):P.xy)*(set==5?.417:2.47);
     float2 flow=rapids?float2(.014,2.627):float2(.271,.063);
     float broad=fb(st*float2(4.38,.734)+time*flow);
     float tide=fb(st*float2(16.43,2.172)+time*flow*1.444+1.381*broad);
     float micro=noise(st*float2(40.61,3.561)+time*flow*2.531+3.188*tide);
     float height=.44*broad+.419*tide+.141*micro;
     float3 n=normalize(N+.308*float3(broad-.47,tide-.47,micro-.47));
     float3 refl=reflect(-V,n);
     float f1=.16+.81*pow(1.-saturate(dot(n,V)),3.);
     float spec=pow(saturate(dot(refl,L)),314.);
     float3 clouds=mix(float3(.066,.142,.187),float3(.683,.827,1.),smoothstep(.04,.45,refl.z));
     clouds+=tint*(1.91*pow(saturate(dot(L,refl)),18.)+spec*6.);
     float reflectTrees=smoothstep(.239,.44,fb(refl.xy*9.44+.05*broad)-refl.z);
     clouds=mix(clouds,float3(.013,.049,.062),.82*reflectTrees);
     float3 sheet=mix(g*(.339+height),clouds,f1);
     if(rapids)sheet+=float3(.423,.681,.779)*(.24+.86*smoothstep(.31,.667,height));
     sheet+=float3(.55,.762,.799)*smoothstep(.679,.759,height)*.81;
     return float4(fog(sheet,P,-V,z,u),z);
   }else if(m==57){
     float v=1.94+3.46*nv+.99*sin(5.61*time+P.z);
     float k=noise(float2(P.z*34.+sin(P.x*9.),P.y*42.));
     return float4(fog(base*v*(.596+.54*k),P,-V,z,u),z);
   }else if(m==59||m==62){
     float2 tex=a.a.xy;
     float x=fb(tex*6.82);
     float l=fract(tex.y*26.2);
     float ink=smoothstep(.33,.82,noise(tex*float2(83.,110.)))*smoothstep(.24,.36,l)*(1.-smoothstep(.68,.9,l));
     float lines=smoothstep(.075,.116,tex.x)*(1.-smoothstep(.843,.928,tex.x));
     float rim=1.-smoothstep(.004,.028,abs(abs(tex.x-.5)-.446));
     g*=.591+.579*x+.081*N3(p*61.)-.569*lines*ink-.426*rim;
     if(m==62)add+=g*(.213+.241*x);
     trans=.124;
   }else if(m==60){
     float rage=u.effect.z;
     float n=N3(p*86.+float3(.3,-.514,.82)*time);
     float m0=fb(p.xz*29.+n);
     float cracks=smoothstep(.626,.811,m0);
     float hot=(rage*.861+.139)*(cracks+.74*f);
     out=base*(.52+.892*n)+float3(1.,.059,.009)*.723*hot;
     out+=float3(.38,.541,.872)*pow(saturate(dot(R,normalize(float3(.461,.083,.81)))),81.);
     out+=float3(.982,.152,.043)*pow(saturate(dot(R,L)),17.)*.64;
     out+=.111*f;
     return float4(out,z);
   }else if(m==61||m==65||m==68){
     float rate=m==61?u.effect.x:m==65?u.effect.y:1.;
     float gloss=(.867+.374*nv+.287*sin(time*5.1+P.z*21.857+P.x*4.27))*(m==61?4.1:m==65?3.92:1.86);
     out=base*gloss*(.141+.859*rate);
     return float4(fog(out,P,-V,z,u),z);
   }
   if(amount>0.){
     float3 dx=dfdx(P),dy=dfdy(P);
     float3 tx=cross(dy,N),ty=cross(N,dx);
     float D=dot(dx,tx);
     float3 grad=(tx*dfdx(h)+ty*dfdy(h))/max(abs(D),.000000000012)*sign(D);
     float r=length(grad)*amount;
     N=normalize(N-grad*amount/(1.+r*1.144));
   }
   float ndl=saturate(dot(N,L));float sh=shadowing(P,N,ndl,u,sm);
   float3 env=mix(float3(.041,.039,.055),float3(.222,.326,.433),sky);
   if(set==6)env*=float3(.701,.668,.741);
   if(set==7)env=mix(float3(.076,.069,.044),float3(.216,.318,.347),sky);
   if(set==8||set==9||set==12)env*=.31;
   float lightShadow=sh;
   if(set==7){
    float2 rel=P.xy-P.z*L.xy/max(.112f,L.z);
    float b=fb(rel*.651+float2(.026,.041)*time);
    float fleck=fb(rel*6.526+3.*b+.064*time);
    lightShadow*=.17+.83*smoothstep(.494,.637,.75*b+.25*fleck);
   }
   out=g*env+direct(g,N,V,L,tint*u.sun.w,gloss,rough)*lightShadow+add;
   out+=g*trans*(.11+.377*lightShadow)*tint*u.sun.w*pow(saturate(dot(-V,L)),2.7);
   out+=gloss*float3(.079,.123,.17)*f;
   if(set==6){
     float phi=atan2(P.y,P.x);
     float fall=exp(-abs(length(P.xy)-4.81)*1.78-abs(P.z-1.73)*1.079);
     out+=(g+.014)*lamp*fall*(.592+.387*cos(12.*phi+.23))*.628;
   }
   for(int i=0;i<2;i++){
     float4 li=i==0?u.light:u.light2;float3 dif=li.xyz-P;
     float3 hue=li.w>=0.?float3(1.,.526,.184):float3(.159,.528,1.);
     out+=direct(g,N,V,normalize(dif),hue*abs(li.w)/(.29+dot(dif,dif)),gloss,rough);
   }
   if(set==6 && u.effect.x>.001){
    float3 d=u.anchor.xyz-P;
    out+=float3(.071,.418,1.)*g*u.effect.x*(.368+.632*saturate(dot(N,normalize(d))))*.716/(.123+dot(d,d));
   }
   return float4(fog(max(0.f,out),P,-V,z,u),z);
 }else if(m==44){'''.replace('q0_placeholder','P.x+.514*P.y'))
fix(' if(u.opt.y>1.5&&u.axisC.w>0.001){',''' if(u.opt.y==6. && u.effect.x>.001 && m!=6 && m!=12 && m!=14){
   float3 d=u.anchor.xyz-P;
   float s=.154+.846*saturate(dot(N,normalize(d)));
   float3 refl=reflect(-V,N);
   float glint=pow(saturate(dot(refl,normalize(d))),m==21?173.f:14.f);
   float3 spell=float3(.046,.353,1.)*(base*s*.849+.14*glint+.044*pow(1.-nv,2.31));
   out+=u.effect.x*spell*1.038/(.348+dot(d,d));
 }
 if(u.opt.y>1.5&&u.axisC.w>0.001){''')
fix(' for(int i=0;i<16;i++){\n   float a=i*2.4+.3;float2 d=float2(cos(a),sin(a))*sqrt((i+.5)/16.)*coc;',''' int taps=u.opt.y==10.?16:(coc>9.?46:24);
  for(int i=0;i<taps;i++){
   float a=i*2.4+.3;float2 d=float2(cos(a),sin(a))*sqrt((i+.5)/taps)*coc;''')
fix(' c*=u.fw.w*(1.-smoothstep',''' if(u.opt.y==6. && u.effect.x>.0){
    float4 center=project(u.anchor.xyz,u);float2 loc=(center.xy/center.w)*float2(.5,-.5)+.5;
    float2 dp=(uv-loc)*float2(1.7778,1.);
    float d=length(dp);float k=smoothstep(-.36,.041,z-center.w)*step(.06,center.w);
    float h=exp(-6.9*d)*.044+.086*exp(-abs(dp.y)*120.-abs(dp.x)*3.4);
    c+=k*float3(.164,.543,1.)*h*u.effect.x;
 }
 c*=u.fw.w*(1.-smoothstep''')
fix(' if(u.opt.y==6. && u.effect.x>.001 && m!=6',""" if(painted && a.kind==31. && a.a.x>.695){
   float2 ab=float2(abs(a.a.x-.837),a.a.y);
   float eyes=1.-smoothstep(.49,1.,length((ab-float2(.054,.348))*float2(23.,11.61)));
   float front=saturate((-a.b.y-.070)*32.);
   out=mix(out,out*.523+float3(.0154,.0197,.0115)*(.607+.693*nv),eyes*front);
 }
 if(u.opt.y==6. && u.effect.x>.001 && m!=6""")


fix('  if(m==33){',Path("graftS.metal").read_text())
fix('  if(m==26)out*=.43;',"""  if(m==26)out*=.43;
  if(m==48){
    float light=smoothstep(.35,.96,R.z+fb(R.xy*3.13)*.467);
    out+=float3(.092,.076,.074)*light*(.054+.941*F);
    out+=base*float3(.264,.16,.113)*(.32+light);
    out+=float3(.143,.098,.066)*pow(saturate(dot(R,normalize(u.up.xyz*.63-V*.02-u.rt.xyz*.39))),36.);
  }
  if(m==47)out+=.086*base+.011*F;""")

# Forest depth falloff relative to focus, with warm beams and cool diffuse skylight.
fix('dep-(set==6?1.86:1.012)','dep-(set==6?max(1.13f,u.rt.w+.13f):max(.89f,u.rt.w+.39f))')
fix('return mix(c,hl,md)+shaft*float3(1.,.794,.494);',"""if(set==7){
     float a0=dot(ray,u.sr.xyz);
     float k=saturate(.4+.94*dot(ray,u.sun.xyz));
     float2 source=float2(dot(u.cam.xyz,u.sr.xyz),dot(u.cam.xyz,u.su.xyz));
     float2 q=source+beam*min(dep,5.7f);
     float2 line=normalize(beam+.000001);
     float field=fb(q*.48+.011*u.opt.x);
     float gradient=fb(q*2.921+field+float2(0.,.031)*u.opt.x);
     float sweep=smoothstep(.453,.768,.67*field+.33*gradient);
     float law=pow(k,4.f);
     float sun=(.021+.248*pow(saturate(.22+dot(ray,u.sun.xyz)),4.9));
     float3 air=mix(float3(.033,.101,.172),float3(.082,.156,.144),saturate(air_dummy));
     hl=air+float3(1.,.563,.19)*(sun*(.13+.624*inner+.769*sweep)+.041*field);
     shaft=.514*saturate(md*3.19)*sun*(.033+.894*sweep+.308*inner+1.423*pow(sweep,3.83));
     md*=.974;
   }
   return mix(c,hl,md)+shaft*float3(1.,.675,.321);""".replace("air_dummy","field+.41*ray.z"))
fix('lightShadow*=.17+.83*smoothstep(.494,.637,.75*b+.25*fleck);',"""lightShadow*=.092+.908*smoothstep(.452,.613,.708*b+.292*fleck);
    if(m==55||m==66){
      float ward=saturate(dot(L,-V));
      trans*=.943+2.13*ward;
      add+=g*float3(1.,.933,.348)*(.21+2.51*pow(ward,4.))*pow(saturate(1.-abs(dot(N,L))),2.531)*lightShadow;
    }
    env*=.784;""")
fix('if(m==67)q*=.081;', 'if(m==67)q*=.081;')
fix('  if(m==26)out*=.43;',"""  if(u.opt.y==7.){
   float back=pow(saturate(dot(L,-V)),2.11);
   out+=base*float3(.21,.624,.921)*saturate(dot(-L,N)*.41+.45)*.086;
   out+=float3(1.,.602,.236)*(F*.118+pow(saturate(dot(R,L)),33.)*.073)*vis*back;
  }
  if(m==26)out*=.43;""")

fix('   if(painted){\n     float height=',Path('dermis.metal').read_text()+'   if(painted){\n     float height=')
fix('   out*=.913-.218*(painted?.0:a.a.z);',"""   out*=.913-.218*(painted?.0:a.a.z);
    if(u.opt.y==7. && !painted && u.axisA.w>0.){
      float3 d=P-u.axisA.xyz;
      float occlusion=exp(-361.*dot(d,d))*u.axisA.w;
      out*=(1.-.792*occlusion);
    }
    if(u.opt.y==7. && !painted && u.axisB.w>0.){
      float3 d=(P-u.axisB.xyz)*float3(.8,2.72,1.16);
      out*=1.-.631*exp(-138.*dot(d,d))*u.axisB.w;
    }""")
fix('if(m==64)g=mix(g,base*(.23+1.17*h),.822);','if(m==64)g=mix(g,base*(.56+1.71*h),.887);')
fix('     if(m==64)amount=.000139;', '     if(m==64)amount=.000346;')

# Granulation and fragments on the clods are evaluated in object space.
fix('if(m==64)amount=.000346;',"""if(m==64){
       amount=.000521;
       float seed=N3(p*1247.);
       float grains=N3(p*2271.);
       float roll=N3(p*481.);
       float clay=fb(p.xy*433.+p.z*171.);
       float crumbles=.27*seed+.29*grains+.187*roll+.253*clay;
       h+=.591*crumbles;
       base*=.19+1.621*crumbles;
       base*=float3(.832,.926,1.044);
       base*=1.-float3(.552)*smoothstep(.606,.791,crumbles);
       base+=smoothstep(.66,.832,.72*grains+.28*seed)*float3(.137,.112,.077);
     }""")
fix('g=mix(g,base*(.56+1.71*h),.887);','g=mix(g,base*(.48+1.071*h),.887);')

fix(' if(m>=50){',""" if(m==72){
   float3 r=reflect(-V,N);
   float surface=pow(saturate(1.-nv),2.8);
   float rim=pow(saturate(dot(r,L)),52.416);
   float top=pow(saturate(dot(r,-L)),12.8);
   float3 e=float3(.277,.834,1.)*(.051+.499*rim+.414*top+.566*surface);
   return float4(fog(e,P,-V,z,u),z);
 }
 if(m>=50){""")
fix('if(set==8||set==9||set==11||set==12){\n   float3 dark',"""if(set==11){
   float dep0=dep*(.89+.41*u.effect.y);
   float2 slide=(pos.xy-pos.z*u.sun.xy)*.821;
   float f=fb(slide*1.62+u.opt.x*.393)+.487*fb(slide*3.38+float2(.41,.16)*u.opt.x);
   float caustic=pow(saturate(1.-16.31*abs(.682-f)),2.1);
   float3 light=float3(.128,.646,.839);
   float3 deep=float3(.0013,.024,.055);
   float3 ca=light*caustic*pow(saturate(ray.z),2.84)*.262;
   float3 body=c*light*(.664+caustic*1.369)+ca*.061;
   float3 sun=light*pow(saturate(dot(ray,u.sun.xyz)),8.136);
   return mix(body,deep+.469*sun,1.-exp(-.189*dep0));
 }
 if(set==8||set==9||set==11||set==12){
   float3 dark""")
fix('c=float3(.002,.013,.018)+float3(.18,.64,.713)*light;',"""float2 n=(ray.xy-u.sun.xy)/(slope+.07);
    float strength=pow(saturate(dot(ray,u.sun.xyz)),28.);
    float2 a=float2(atan2(n.y,n.x),length(n));
    float3 radiance=float3(.093,.64,.764);
    float sw=fb(float2(a.x*14.,a.y*2.7)+.066*t);
    float ripple=fb(b*11.9+.27*wtr+float2(0.,.181*t));
    float bar=pow(saturate(1.-abs(ripple-.54)*9.),3.);
    float broad=smoothstep(.24,.62,wtr)*(.461+.989*ripple);
    float beam=.43*sw+.293*fb(float2(a.x*6.,a.y*2.61)-.19*t);
    float shafts=pow(saturate(.216+beam),2.728)*v*1.846;
    float rim=1.79*exp(-length(n)*12.);
    float gate=smoothstep(.14,.88,slope);
    c=float3(.0,.012,.036)+radiance*(.368*light+shafts+.396*broad*gate+bar*.31*v+rim);
    c+=float3(.656,1.,1.)*(.8*strength+.381*bar*gate+1.16*pow(strength,11.));
    c*=1.-.437*u.effect.y;""".replace("wtr","k"))

fix(' if(m==72){',""" if(m==74){
   float g=fb(p.xz*743.+p.y*632.7);
   float s=N3(p*1761.4);
   float sp=pow(saturate(dot(N,normalize(float3(-.66,-.35,.431)+V))),77.f);
   float k=.633+.236*N.z+.536*g+.341*s;
   float glint=pow(saturate(.5+.5*sin(8.942*time+P.z*173.42+P.x*473.83)),5.8);
   float sparkle=glint*smoothstep(.62,.843,s);
   out=base*float3(1.,.918,.764)*k*(.716+.85*g+1.46*sp+4.437*sparkle)*(.87+1.835*smoothstep(.126,.198,P.z-.944));
   return float4(fog(out,P,-V,z,u),z);
 }
 if(m==73){
   float3 r=reflect(-V,N);
   float edge=pow(1.-nv,2.611f);
   float gold=pow(saturate(dot(r,normalize(float3(.36,-.51,.637)))),46.);
   float blue=pow(saturate(dot(r,normalize(float3(-.76,.43,.331)))),57.);
   float strip=smoothstep(.932,.984,cos(13.649*r.x+2.851*r.z))*smoothstep(.51,.941,r.z);
   if(edge<.314&&gold<.514&&blue<.76&&strip<.629)discard_fragment();
   out=mix(float3(.263,.171,.111),float3(.54,.851,.934),edge*.65);
   out+=float3(1.,.71,.43)*(1.16*gold+.674*strip)+float3(.382,.626,1.)*blue*.94;
   return float4(fog(out,P,-V,z,u),z);
 }
 if(m==72){""")

# Interior. Outside the trellis, the last sunlight fades to cool reflected sky.
fix('hl=float3(.072,.113,.167)+keycol(u)*(.013+.34*glint);','''float streak=fb(beam*float2(4.37,1.02)+.321*pos.xy+pos.z*.099+u.opt.x*.007);
     float through=.413+.859*smoothstep(.3,.67,streak);
     hl=float3(.023,.054,.108)+keycol(u)*(.009+.089*glint)*through;
     hl+=float3(.005,.013,.017)*smoothstep(2.54,11.61,dep);''')
fix('sky=sky*.428+float3(.039,.07,.141);','sky=sky*.134+float3(.019,.044,.095);')
fix('shaft*=.584;', 'shaft*=.288;')
fix('if(set==6)env*=float3(.701,.668,.741);','if(set==6)env*=float3(.506,.513,.628);')
fix(' if(u.opt.y==6. && u.effect.x>.001 && m!=6 && m!=12 && m!=14){',''' if(u.opt.y==6. && m!=6 && m!=12 && m!=14){
   float nearTable=1.-smoothstep(1.741,2.563,length(P.xy));
   float lift=smoothstep(.44,1.46,P.z);
   float3 v=normalize(float3(.221,-.192,1.985)-P);
   float f=saturate(dot(v,N)*.711+.332);
   float gradient=.123+.243*nearTable+.243*lift;
   float3 temple=float3(1.,.664,.378)*(.936+.068*sin(4.27*u.opt.x+P.x)+.025*sin(11.31*u.opt.x+.6*P.y));
   out+=nearTable*base*temple*(.053+f*gradient)*(.313+.814*u.aim.z);
   out+=pow(1.-nv,3.13)*float3(.61,.843,1.)*(.078+.117*u.aim.z)*saturate(.4+N.z)*nearTable*lift;
 }
 if(u.opt.y==6. && u.effect.x>.001 && m!=6 && m!=12 && m!=14){''')
fix('1.038/(.348+dot(d,d))','1.721/(.338+dot(d,d))')
fix('m==61?4.1:m==65?', 'm==61?2.596:m==65?')
fix('*.341*s;', '*.341*s;') if '*.341*s;' in src else None
fix('(.87+1.835*smoothstep(.126,.198,P.z-.944))','(.74+.46*smoothstep(.126,.198,P.z-.944))')
fix('float3 r=reflect(-V,N);\n   float edge=pow(1.-nv,2.611f);','''float3 r=reflect(-V,N);
   float edge=pow(1.-nv,3.4f);''')
fix('if(edge<.314&&gold<.514&&blue<.76&&strip<.629)discard_fragment();','if(edge<.341&&gold<.702&&blue<.831&&strip<.793)discard_fragment();')
fix('out+=float3(1.,.71,.43)*(1.16*gold+.674*strip)+float3(.382,.626,1.)*blue*.94;', 'out=out*.516+float3(1.,.71,.43)*(.735*gold+.313*strip)+float3(.382,.626,1.)*blue*.528;')

# Summit. The background uses a colder aerial perspective than the morning walk.
fix('||a.n.w==69.||a.n.w==67.', '||a.n.w==69.')
fix('if(m<=53||m==58||m==64||m==67||m==71){','''if(m==75){
     float3 pos=P*.389+time*float3(.031,.017,.006);
     float a0=N3(pos),a1=N3(pos*2.461+a0*.73),a2=N3(pos*5.1+.36*a1);
     float r=fb(P.xy*.873+P.z*.517+time*.018);
     float ndl=saturate(dot(L,N));
     float speck=fb((p.xz+float2(.34,-.57)*p.y)*3.91+float2(.037,.0)*time);
     float back=pow(saturate(dot(L,-V)),3.66);
     float fine=smoothstep(.387,.812,.296*r+.413*speck+.291*a1);
     float val=.403*a0+.263*a1+.191*a2+.143*r;
     float sub=.66*fine+.33*r;
     float tip=smoothstep(.433,.779,val+.176*speck-.093);
     if(mix(nv,1.,.08)<.16+smoothstep(.33,.9,1.-val)*.48&&speck<.64)discard_fragment();
     g=base*(.314+.712*val+1.131*fine);
     g=mix(g,base*float3(2.616,1.773,.906),tip*.62);
     float high=saturate((P.z-62.)/46.);
     float broad=.233+.477*sky+.13*high;
     float3 hemi=mix(float3(.083,.105,.176),float3(.317,.631,.734),broad);
     float3 lumen=hemi*(.813+.29*a0+.199*high)+tint*(.27+1.581*ndl)*(.31+1.461*tip)*u.sun.w*.67;
     float k=back*pow(1.-nv,2.41)+.336*high;
     float3 rim=float3(.91,.829,.257)*k*(.124+2.26*sub)*(.44+1.082*tip)*(.27+.944*a0);
     out=g*(lumen+rim)+.084*pow(1.-nv,2.136)*float3(.174,.563,.867)*fine;
     return float4(fog(out,P,-V,z,u),z);
   }else if(m<=53||m==58||m==64||m==67||m==71){''')
fix('if(set==6)env*=float3(.506,.513,.628);','''if(set==5){
     env=mix(float3(.056,.049,.099),float3(.404,.561,.763),sky);
     if(m==67){
       float grain0=N3(p*.362);
       float sap=fb(float2(p.x+p.y,.313*p.z)*.39)+.114*grain0;
       float moss=smoothstep(.582,.766,sap-.07+.167*N.z);
       g=mix(g,float3(.042,.11,.061)*(.68+1.221*grain0),moss);
       g*=.559+1.103*grain0;
       env+=float3(.082,.046,.093)*saturate(P.z*.043);
     }
     if(m==66||m==55){
       float w=pow(saturate(dot(L,-V)),4.43);
       trans*=.384+1.951*w;
       add+=g*float3(.484,.758,.697)*.155;
     }
   }
   if(set==6)env*=float3(.506,.513,.628);''')
fix('float3 hi=mix(float3(.161,.256,.345),float3(.347,.359,.411),low);','''float3 hi=mix(float3(.103,.174,.309),float3(.209,.289,.388),low);''')
fix('float3 dust=hi+keycol(u)*(.183+.591*haze);','''float3 dust=hi+keycol(u)*(.071+.383*haze);
   float lift=fb(float2(pos.y*.029+pos.x*.021,pos.z*.061)+float2(.024,.0)*u.opt.x);
   k=k*(.897+.439*lift);
   k+=smoothstep(39.,155.,dep)*exp(-.024*abs(pos.z-14.))*(.391+.61*lift);
   k*=.886+.124*smoothstep(50.,140.,dep);''')
fix('return c+(.021+.157*haze)*keycol(u)*smoothstep(0.,.6,d)*(w+.49);','return c+(.013+.122*haze)*keycol(u)*smoothstep(0.,.6,d)*(w+.334);')

fix('float moss=smoothstep(.582,.766,sap-.07+.167*N.z);', 'float moss=smoothstep(.66,.846,sap*.581+.389*grain0+.083*N.z);')
fix('float3(.042,.11,.061)*(.68+1.221*grain0),moss','float3(.048,.074,.029)*(.47+.985*grain0),moss*.662')
fix('float3 dust=hi+keycol(u)*(.071+.383*haze);','''float3 dust=hi*float3(.916,.967,1.026)+keycol(u)*(.016+.127*haze);
   float canopy=step(42.,pos.z);
   float tree=length(pos.xy-float2(.0,59.));
   float soft=1.-smoothstep(64.,97.,tree);
   k*=1.-soft*.656;''')
fix('k+=smoothstep(39.,155.,dep)*exp(-.024*abs(pos.z-14.))*(.391+.61*lift);','''k+=smoothstep(53.,192.,dep)*(.051+.426*(1.-soft))*exp(-.027*abs(pos.z-14.))*(.215+.91*lift);
   k+=smoothstep(106.,241.,tree)*(.527+1.911*lift);''')
fix('(.013+.122*haze)*keycol(u)','(.006+.097*haze)*keycol(u)')
fix('haze)*keycol(u)*smoothstep(0.,.6,d)*(w+.334)','haze)*keycol(u)*smoothstep(0.,.8,d)*(w+.293)')
fix('float3(.022,.114,.224)','float3(.031,.052,.132)')
fix('float3(.392,.56,.704);','float3(.392,.56,.704);\n   if(set==5)horizon=float3(.512,.341,.428);')
fix('sky=mix(sky,vapor,clouds);','''if(set==5){
     vapor*=mix(float3(.619,.492,.637),float3(.783,.624,.633),sunbeam);
     vapor+=gold*pow(sunbeam,13.)*1.41;
     float stratus=fb(uv*float2(2.764,6.64)+time*.014);
     clouds*=.421+.392*stratus;
   }
   sky=mix(sky,vapor,clouds);'''.replace('time*.014','t*.014'))
fix('float3 sheet=mix(g*(.339+height),clouds,f1);','''if(set==5&&!rapids){
       float3 h=reflect(-V,normalize(mix(n,float3(.0,.0,1.),.846)));
       float2 dir=normalize(h.xy);
       float2 rel=float2(.0,59.)-P.xy;
       float dist=dot(dir,rel);
       float mom=length(rel-dir*dist);
       float height0=h.z*max(0.f,dist)+2.*(tide-.5);
       float D=fb(float2(mom*.089,height0*.067)+.317*broad);
       float trunk=1.-smoothstep(7.,19.,mom-22.*exp(-.06*height0)-D*6.);
       float crown=smoothstep(48.,77.,height0+D*12.)*(1.-smoothstep(84.,116.,height0));
       float edge=1.-smoothstep(58.,96.,mom);
       float strength=saturate((trunk+crown)*edge*smoothstep(0.,13.,dist));
       float mountain=1.-smoothstep(11.,51.,height0-13.*D);
       float3 silk=mix(float3(.232,.244,.334),float3(.564,.433,.431),smoothstep(.07,.247,h.z));
       silk+=float3(1.19,.738,.357)*pow(saturate(dot(h,L)),12.43)*(.88+.427*micro);
       silk=mix(silk,float3(.076,.094,.176),mountain*.683);
       silk=mix(silk,float3(.052,.067,.113)*(.6+.67*tide),strength*.943);
       clouds=mix(clouds,silk,.89);
       f1=.451+.441*f1;
     }
     float3 sheet=mix(g*(.339+height),clouds,f1);''')
fix('if(rapids)sheet+=float3(.423,.681,.779)*(.24+.86*smoothstep(.31,.667,height));','''if(rapids){
       float pulse=fb(st*float2(18.2,.974)+time*flow*1.43+2.*broad);
       sheet=mix(sheet,float3(.212,.371,.513),.642);
       sheet*=.27+.722*pulse;
       sheet+=float3(.383,.657,.779)*(.087+.99*smoothstep(.34,.709,height));
     }''')

fix('k+=smoothstep(106.,241.,tree)*(.527+1.911*lift);','''k+=smoothstep(106.,241.,tree)*(.527+1.911*lift);
   float layer=fb(float2(pos.x*.021+pos.y*.014-u.opt.x*.017,pos.z*.089));
   float hill=1.-smoothstep(7.,42.,abs(pos.z-7.11)-(layer-.49)*14.);
   float bank=1.-exp(-max(.0f,dep-21.)*.016);
   float spiral=saturate(.379+.921*layer);
   k+=pow(max(.0f,hill),2.)*bank*spiral*(.079+.269*(1.-soft));
   dust=mix(dust,float3(.141,.172,.337)+float3(.26,.094,.036)*pow(haze,1.3),.77*smoothstep(68.,111.,tree));
   dust+=float3(.223,.172,.111)*hill*bank*(.137+.713*haze);
   dust+=float3(.324,.276,.318)*max(.0f,lift-.374)*hill*spiral;''')
fix('if(set==5)horizon=float3(.512,.341,.428);','if(set==5)horizon=float3(.524,.237,.233);')
fix('float3 sky=mix(horizon,zenith,sqrt(y));','''float3 sky=mix(horizon,zenith,sqrt(y));
   if(set==5){
    sky=mix(mix(float3(.798,.386,.214),float3(.343,.144,.274),smoothstep(-.17,.218,ray.z)),float3(.032,.031,.133),smoothstep(-.033,.68,ray.z));
    sky*=1.+.361*sunbeam;
   }''')
fix('float3(.619,.492,.637),float3(.783,.624,.633)','float3(.319,.237,.469),float3(.713,.362,.358)')
fix('clouds*=.421+.392*stratus;', 'clouds*=.219+.598*stratus;')
fix('float3 sheet=mix(g*(.339+height),clouds,f1);','''float3 sheet=mix(g*(.339+height),clouds,f1);
     if(set==5&&!rapids){
       float2 wave=P.xy*float2(.141,.692);
       float shimmer=fb(wave+time*.314+height*.593);
       float scene=smoothstep(13.,99.,P.y+76.);
       float glint=pow(saturate(dot(refl,L)),24.);
       sheet*=float3(.666,.743,.927)*(.511+.633*shimmer);
       sheet+=float3(.638,.299,.19)*glint*(.083+.84*shimmer);
       sheet+=float3(.376,.177,.096)*pow(saturate(dot(dirSafe,L)),4.18)*.21;
     }'''.replace('dirSafe','normalize(float3(-V.xy,.317))'))
fix('sheet+=float3(.55,.762,.799)*smoothstep(.679,.759,height)*.81;', 'sheet+=float3(.55,.762,.799)*smoothstep(.698,.813,height)*.61;')
fix('sheet+=float3(.383,.657,.779)*(.087+.99*smoothstep(.34,.709,height));','sheet+=float3(.211,.419,.565)*(.046+.793*smoothstep(.34,.709,height));')
fix('out=g*(lumen+rim)+.084*pow(1.-nv,2.136)', 'out=g*(lumen+rim+float3(.057,.104,.116))+.084*pow(1.-nv,2.136)')

fix('if(set==7)cl*=float3(1.23,1.794,1.53);','''if(set==7)cl*=float3(1.23,1.794,1.53);
   if(set==5){
    if(u.anchor.w>.91){
      float phase=fract(.24*t+h.z);
      p=u.anchor.xyz+(r-.5)*float3(1.67,1.3,1.1)+float3(.174*sin(t*1.3+31.*h.y),.111*cos(t+.81*angle),.311*phase);
      p.z-=.16;
      cl=mix(float3(1.,.19,.019),float3(.681,.91,.37),smoothstep(31.9,35.8,t))*(.079+2.27*sq(h.y));
      rad=.00021+.00167*pow(h.x,3.);
      bright=sin(phase*pi)*(.657+.421*sin(3.67*t+h.x*132.));
    }else if(t>20.417 && t<27.582 || t>163.8) {
      p=(r-.5)*float3(22.,29.,9.)+float3(0.,-27.,3.1);
      p+=float3(.174*sin(.53*t+13.*h.y),.18*cos(.697*t+39.*h.x),.342*sin(.43*t+9.11*h.y));
      rad*=.326;
      float y=fract(h.y+t*.19);
      if(id>942&&u.effect.z>.1){
       p=float3(.0,-25.,.1)+float3((r.x-.5)*2.336+.67*sin(y*6.+h.y*3.14),(r.z-.5)*2.21,4.221*y);
       rad=.0041+.024*pow(h.z,3.);
       cl=gold*(.174+6.41*sq(r.y))*(1.-y);
       bright=sin(pi*y);
      }
    }else{
     p.y+=43.;
     p.z+=37.*h.y;
     rad*=1.65;
    }
   }''')
fix('out=base*gloss*(.141+.859*rate);','''out=base*gloss*(.141+.859*rate);
     if(set==9&&m==65&&u.effect.w>.95){
       float trail= u.anchor.y-P.y;
       float tip=exp(-2.43*abs(trail));
       float wave=sin(12.676*P.y-time*15.846+2.*P.x+1.33*P.z);
       float intensity=.023+.452*smoothstep(-2.13,.42,trail)*exp(-.338*abs(trail))+.682*tip;
       out*=intensity*(1.14+.323*wave);out+=tip*float3(1.08,.436,.062);
     }''')
fix('if(set==12||set==9)cl=mix(gold,blue,.92*h.y)*(.34+1.437*sq(h.z));','''if(set==12||set==9)cl=mix(gold,blue,.92*h.y)*(.34+1.437*sq(h.z));
   if(set==9){
    float rr=u.effect.w>.95?3.7:u.effect.w>.1?1.7:14.;
    p=(r-.5)*float3(1.88,2.65,1.26)*rr+u.anchor.xyz;
    float phase=fract(t*.13+h.z);
    p+=rr*float3(.041*sin(3.13*phase+39.12*h.x),.028*cos(4.*phase+6.1*h.z),.093*sin(6.28*phase+3.1*h.y));
    cl=mix(gold,blue,smoothstep(.49,.89,h.y))*(.162+1.98*sq(h.z))*(.74+.39*sin(1.943*t+42.*h.y));
    rad=(.00047+.00262*sq(h.x))*rr*.46;
    if(u.effect.w>.95){
     p.y-=rr*phase;
     cl=mix(gold,whitehot,h.z)*(.824+3.01*h.x);bright=sin(3.14159*phase);
     rad*=.71;
    }
   }''')
fix('float3 dark=set==8?float3(.011,.029,.053):set==9?float3(.004,.017,.026):','''float3 dark=set==8?float3(.011,.029,.053):set==9?float3(.004,.017,.026):''')
fix('return mix(c,dark,a);','''if(set==9){
     float3 dif=u.anchor.xyz-pos;
     float band=exp(-.272*length(dif.xy));
     float k=fb(pos.xy*.12+sin(pos.z*.08)+float2(.0,u.opt.x*.06));
     float shaft=smoothstep(.46,.716,k)*band;
     dark+=float3(.009,.024,.061)*(.617+1.57*shaft)*(1.-saturate(u.effect.w*1.782));
     if(u.effect.w>.95)c+=float3(1.,.347,.017)*.148/(.521+dot(dif,dif));
   }
   return mix(c,dark,a);''')
fix('float3 N=normalize(a.n);if(dot(N,V)<0.)N=-N;','''float3 N=normalize(a.n);
 if(dot(N,V)<0.&&a.kind!=30.&&a.kind!=31.)N=-N;''')
fix('if(set==6 && u.effect.x>.001){','''if(set==9 && u.effect.w<.1){
     float2 dir=normalize(P.xy+float2(.001,.0));
     float dist=length(P.xy);
     float ring=exp(-.251*abs(dist-11.15)-.193*abs(P.z-5.64));
     float3 white=float3(.341,.603,1.361);
     float3 glimmer=white*abs(dot(N,normalize(float3(-dir,.674))));
     float3 gold=float3(1.231,.501,.176)*saturate(.1+dot(N,normalize(float3(-dir,-.871))));
     float w0=.64+.636*fb(.266*P.xy+P.z*.32);
     out+=ring*(g+.006)*w0*(glimmer*1.766+gold*2.516);
     out+=ring*white*.059*pow(1.-nv,3.612);
     float2 pos=P.xy;
     float torch=exp(-.056*abs(P.z-3.)-.528*max(dist-2.,0.));
     out+=(g+.011)*torch*float3(1.,.483,.218)*.34;
    }
    if(set==6 && u.effect.x>.001){''')
Path('cine.metal').write_text(src)
