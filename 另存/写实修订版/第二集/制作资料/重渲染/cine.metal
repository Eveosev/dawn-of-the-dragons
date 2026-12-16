#include <metal_stdlib>
using namespace metal;
constant float pi=3.14159265, tau=6.2831853;
struct U{
 float4 dims,opt,jit;
 float4 cam,rt,up,fw;
 float4 sun,center,sr,su;
 float4 light,light2,effect,anchor,axisA,axisB,axisC,drift,grade,aim,velocity;
};
struct Vertex {float4 p,n,c,a,j,w;};
float4x4 skin(Vertex a,device const float4x4 *b){
 float4x4 m=b[int(a.j.x)];
 if(a.w.x>.99999f)return m;
 m=m*a.w.x+b[int(a.j.y)]*a.w.y;
 if(a.w.z>0)m=m+b[int(a.j.z)]*a.w.z;
 if(a.w.w>0)m=m+b[int(a.j.w)]*a.w.w;
 return m;
}
struct Vary {float4 pos [[position]]; float3 p,n,c,a,b; float kind [[flat]];};
constant float3 luma=float3(.2126,.7152,.0722);
float sq(float x){return x*x;}
float2 rot(float2 p,float a){float c=cos(a),s=sin(a);return float2(c*p.x-s*p.y,s*p.x+c*p.y);}
float hash(float x){x=fract(x*.1031f);x*=x+33.33;x*=x+x;return fract(x);}
float h2(float2 x){float3 p=fract(x.xyx*float3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float3 r3(float x){float3 p=fract(x*float3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.xxy+p.yzz)*p.zyx);}
float noise(float2 x){
 float2 u=fract(x),q=floor(x);u=u*u*(3.-2.*u);
 return mix(mix(h2(q),h2(q+float2(1,0)),u.x),mix(h2(q+float2(0,1)),h2(q+1.),u.x),u.y);
}
float fb(float2 p){
 float s=noise(p)*.5;p=rot(p,1.07)*2.11;
 s+=noise(p)*.255;p=rot(p,.47)*1.97;
 s+=noise(p)*.131;p=rot(p,.61)*2.07;
 s+=noise(p)*.07+noise(p*2.15)*.044;return s;
}
float N3(float3 x){
 float3 b=floor(x),u=fract(x);u=u*u*(3.-2.*u);
 float2 p=b.xy+float2(137,71)*b.z;
 float n0=mix(mix(h2(p),h2(p+float2(1,0)),u.x),mix(h2(p+float2(0,1)),h2(p+1.),u.x),u.y);p+=float2(137,71);
 float n1=mix(mix(h2(p),h2(p+float2(1,0)),u.x),mix(h2(p+float2(0,1)),h2(p+1.),u.x),u.y);
 return mix(n0,n1,u.z);
}
float3 gamut(float3 x){return pow(max(0.f,x),2.2f);}
float4 project(float3 p,constant U& u){
 float3 dir=p-u.cam.xyz;float z=dot(dir,u.fw.xyz);
 float2 xy=float2(dot(dir,u.rt.xyz)*u.dims.y/u.dims.x,dot(dir,u.up.xyz))/u.cam.w;
 xy+=u.jit.xy*2./u.dims.xy*z;return float4(xy,z-.026,z);
}
float3 shadCoord(float3 p,constant U& u){
 float3 d=(p-u.center.xyz)/u.center.w;
 return float3(dot(d,u.sr.xyz),dot(d,u.su.xyz),.5-dot(d,u.sun.xyz)*.18);
}
float3 place(uint vi,constant U& u,device const Vertex *v,device const float4x4 *bones){
 Vertex a=v[vi];float3 p=(skin(a,bones)*float4(a.p.xyz,1)).xyz;
 if(a.n.w==55.||a.n.w==66.||a.n.w==69.){
   float ph=1.362*u.opt.x+1.36*p.y+.312*p.x+.086*p.z;
   float h=a.n.w==55.?.024:a.n.w==66.?.123:a.n.w==69.?.047:.072;
   float w=a.a.x*h;
   p+=float3(sin(ph)+.29*cos(2.15*ph+.26*p.x),.35*cos(ph),.49*sin(1.28*ph+p.x))*w;
 }
 if(a.n.w==62.){
   float fl=u.opt.x*7.4+p.z*.9+p.y*1.971;
   p+=a.a.y*a.a.y*float3(.016*sin(fl),.032*cos(fl),.064*sin(1.141*fl));
 }
 if(a.n.w==11.){float w=u.opt.x*2.2+.7*p.y+1.6*p.x+.75*p.z;p+=a.a.x*float3(sin(w*1.2)*.105,cos(w)*.33+.073*sin(w*3.3),sin(w*1.5)*.223);}
 return p;
}
vertex float4 shadeVertex(uint vi [[vertex_id]],constant U&u [[buffer(0)]],device const Vertex*v [[buffer(1)]],device const float4x4*b [[buffer(2)]]){
 if(v[vi].n.w==32.)return float4(2.,2.,2.,1.);return float4(shadCoord(place(vi,u,v,b),u),1);
}
vertex Vary geometry(uint vi [[vertex_id]],uint idx [[instance_id]],constant U&u [[buffer(0)]],device const Vertex*v [[buffer(1)]],device const float4x4*b [[buffer(2)]]){
 Vertex a=v[vi];float4x4 m=skin(a,b);Vary o;
 o.p=place(vi,u,v,b);o.pos=project(o.p,u);o.n=normalize((m*float4(a.n.xyz,0)).xyz);
 if(a.n.w==44.){
   float2 j=float2(a.c.w,a.a.w);float zd=1.-abs(j.x)-abs(j.y);
   if(zd<0.)j=(1.-abs(j.yx))*sign(j.xy);
   float3 T=normalize((m*float4(j,zd,0)).xyz);
   float3 S=normalize(cross(T,o.n));
   float t=a.a.x;float k=a.a.z;
   float seed=k+float(idx)*113.7;float3 rnd=r3(seed),h=r3(seed+17.4);
   float theta=6.28318*rnd.x+(t-.5)*(.83*h.y+.79)+.136*sin(t*14.+seed);
   float rad=abs(a.a.y)*sqrt(h.x)*.958;
   float loose=pow(rnd.z,5.3f);
   float weight=smoothstep(.0,.12,t)*(1.-smoothstep(.8,1.1,t));
   float wave=sin(seed*.531+t*(8.4+8.*rnd.y));
   float d=sin(theta)*rad+(.00031+.0043*loose)*wave;
   float dz=cos(theta)*rad+.00048*wave+loose*(.0027+.0091*weight+.0021*wave);
   float3 pp=o.p+o.n*dz+S*d;
   float3 ray=normalize(pp-u.cam.xyz);
   float3 side=normalize(cross(ray,T));
   float th=(.000037+.000053*rnd.y)*(1.-.91*smoothstep(.76,1.01,t));
   float px=2.*length(pp-u.cam.xyz)*u.cam.w/u.dims.y;
   float scale=max(1.f,px*.34/th);
   o.p=pp+side*th*min(scale,1.32f)*sign(a.a.y);
   o.pos=project(o.p,u);
   o.n=normalize(o.n*(1.+.21*cos(theta))+S*.318*sin(theta));
   o.a=T;
   o.c=a.c.xyz*(.861+.571*h.z);
   o.b=float3(.46+.63*rnd.z,rnd.y,rnd.x);
   o.kind=44.;
   return o;
 }
 o.c=a.c.xyz;o.a=((a.n.w==1.||a.n.w==2.)?a.n.xyz:a.a.xyz);o.b=a.p.xyz;o.kind=a.n.w;return o;
}
float shadowing(float3 p,float3 n,float ndl,constant U&u,depth2d<float> sm){
 float3 proj=shadCoord(p+n*(1.48-ndl)*u.center.w/u.dims.z,u);
 float2 uv=proj.xy*float2(.5,-.5)+.5;
 if(any(abs(proj.xy)>.998)||proj.z>1.||proj.z<0.)return 1.;
 constexpr sampler ss(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
 // Penumbra width from blocker separation, with stable 8-sample interleaving.
 float tx=1./u.dims.z;
 float minrad=1.7*tx;
 float scatter=.0;float occ=.0;
 float rnd=u.jit.z*2.399963;
 float rad=minrad;
 if(u.opt.y>=1.5){
  constexpr sampler zread(coord::normalized,address::clamp_to_edge,filter::nearest);
  float search=min(.0375f,.027/u.center.w);
  for(int i=0;i<6;i++){
   float t=6.283185*(i+.33)/6.+rnd;
   float2 q=uv+float2(cos(t),sin(t))*search*(.131+.18*i);
   float smp=sm.sample(zread,q);
   float dz=proj.z-smp;
   if(dz>.00033){
    scatter+=min(.19f,dz);occ+=1.;
   }
  }
  rad=min(max(minrad,.392*scatter/max(.71f,occ)),search*1.24);
 }
 float v=0.;
 for(int i=0;i<12;i++){
  float a=i*2.399963+.714*rnd;float2 d=float2(cos(a),sin(a))*rad*sqrt((i+.5)/12.);
  float zb=dot(d,float2(-dot(u.sr.xyz,n),dot(u.su.xyz,n)))*.363/max(.15f,ndl);
  v+=sm.sample_compare(ss,uv+d,proj.z-clamp(zb,-.006f,.006f)-.000031);
 }
 return v/12.;
}
float3 keycol(constant U&u){
 return mix(float3(1.,.714,.462),float3(.99,.161,.046),u.su.w);
}
float3 scatter(float3 ray,constant U&u){
 float d=saturate(dot(u.sun.xyz,ray));float a=u.su.w;
 float3 zenith=mix(float3(.018,.062,.146),float3(.114,.04,.127),a);
 float3 low=mix(float3(.203,.321,.414),float3(.58,.156,.094),a);
 return mix(low,zenith,smoothstep(-.2,.51,ray.z))+(pow(d,9.f)*.54+pow(d,60.f)*.48)*keycol(u);
}
float3 fog(float3 c,float3 pos,float3 ray,float dep,constant U&u){
 float a=saturate(1.-exp(-max(0.f,dep-2.5f)*u.sr.w));
 float haze=pow(saturate(dot(ray,u.sun.xyz)),13.f);

 int set=int(u.opt.y+.5);
 if(set==5){
   float d=dep*u.sr.w;
   float low=saturate((36.-pos.z)/69.);
   float w=fb(float2(pos.x*.017+pos.z*.02,pos.y*.008+u.opt.x*.027));
   float k=d*(.54+.88*low)*(.774+.551*w);
   float3 hi=mix(float3(.103,.174,.309),float3(.209,.289,.388),low);
   float3 dust=hi*float3(.916,.967,1.026)+keycol(u)*(.016+.127*haze);
   float canopy=step(42.,pos.z);
   float tree=length(pos.xy-float2(.0,59.));
   float soft=1.-smoothstep(64.,97.,tree);
   k*=1.-soft*.656;
   float lift=fb(float2(pos.y*.029+pos.x*.021,pos.z*.061)+float2(.024,.0)*u.opt.x);
   k=k*(.897+.439*lift);
   k+=smoothstep(53.,192.,dep)*(.051+.426*(1.-soft))*exp(-.027*abs(pos.z-14.))*(.215+.91*lift);
   k+=smoothstep(106.,241.,tree)*(.527+1.911*lift);
   float layer=fb(float2(pos.x*.021+pos.y*.014-u.opt.x*.017,pos.z*.089));
   float hill=1.-smoothstep(7.,42.,abs(pos.z-7.11)-(layer-.49)*14.);
   float bank=1.-exp(-max(.0f,dep-21.)*.016);
   float spiral=saturate(.379+.921*layer);
   k+=pow(max(.0f,hill),2.)*bank*spiral*(.079+.269*(1.-soft));
   dust=mix(dust,float3(.141,.172,.337)+float3(.26,.094,.036)*pow(haze,1.3),.77*smoothstep(68.,111.,tree));
   dust+=float3(.223,.172,.111)*hill*bank*(.137+.713*haze);
   dust+=float3(.324,.276,.318)*max(.0f,lift-.374)*hill*spiral;
   k*=.886+.124*smoothstep(50.,140.,dep);
   c=mix(c,dust,1.-exp(-k));
   return c+(.006+.097*haze)*keycol(u)*smoothstep(0.,.8,d)*(w+.293);
 }
 if(set==6||set==7){
   float cool=(set==6?.79:.52);
   float sep=length(ray-u.sun.xyz);
   float z=pos.z;
   float md=1.-exp(-max(0.f,dep-(set==6?max(1.13f,u.rt.w+.13f):max(.89f,u.rt.w+.39f)))*u.sr.w);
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
     float streak=fb(beam*float2(4.37,1.02)+.321*pos.xy+pos.z*.099+u.opt.x*.007);
     float through=.413+.859*smoothstep(.3,.67,streak);
     hl=float3(.023,.054,.108)+keycol(u)*(.009+.089*glint)*through;
     hl+=float3(.005,.013,.017)*smoothstep(2.54,11.61,dep);
     shaft*=.288;
   }
   if(set==7){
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
     float3 air=mix(float3(.027,.073,.119),float3(.058,.105,.114),saturate(field+.41*ray.z));
     hl=air+float3(1.,.563,.19)*(sun*(.13+.624*inner+.769*sweep)+.041*field);
     shaft=.429*saturate(md*3.19)*sun*(.033+.894*sweep+.308*inner+1.423*pow(sweep,3.83));
     md*=.86;
   }
   return mix(c,hl,md)+shaft*float3(1.,.675,.321);
 }
 if(set==11){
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
   float3 dark=set==8?float3(.011,.029,.053):set==9?float3(.004,.017,.026):set==11?float3(.014,.089,.116):float3(.037,.016,.037);
   if(set==9){
     float3 dif=u.anchor.xyz-pos;
     float band=exp(-.272*length(dif.xy));
     float k=fb(pos.xy*.12+sin(pos.z*.08)+float2(.0,u.opt.x*.06));
     float shaft=smoothstep(.46,.716,k)*band;
     dark+=float3(.009,.024,.061)*(.617+1.57*shaft)*(1.-saturate(u.effect.w*1.782));
     if(u.effect.w>.95)c+=float3(1.,.347,.017)*.148/(.521+dot(dif,dif));
   }
   return mix(c,dark,a);
 }
 if(u.opt.y>1.5)return mix(c,float3(.014,.034,.085),a);
 float3 mist=scatter(ray,u)*(.63+.28*haze);
 float dist=distance(pos,u.cam.xyz);
 if(dist>22&&u.opt.y<1.5){
  float w=smoothstep(17.f,48.f,dist);
  float band=fb(pos.xy*.034+float2(1,-.21)*u.opt.x*.026+pos.z*.032);
  float gap=smoothstep(-5.f,7.f,-pos.z+14.f*(band-.54));
  a=mix(a,.96,w*gap*.89);mist*=1.+.34*(band-.5);
 }
 return mix(c,mist,a)+.15*haze*keycol(u)*saturate(.019*dep);
}
float3 direct(float3 base,float3 n,float3 view,float3 L,float3 light,float metal,float rough){
 float nl=dot(n,L);float3 h=normalize(L+view);float nh=saturate(dot(n,h));float nv=saturate(dot(n,view));
 float m=mix(14.f,580.f,pow(1.-rough,3.f));float v=(.055+m*.015)*pow(nh,m);
 float3 f0=mix(float3(.037),base,metal);
 float3 ks=f0+(1.-f0)*pow(1.-saturate(dot(view,h)),5.f);
 return ((1.-.68*metal)*base*saturate(.04+.96*nl)+ks*v*saturate(nl*2.)*(1.21-.36*nv))*light;
}
float3 eye(float3 q,float3 albedo,float3 N,float3 V,float3 P,constant U&u){
 q=normalize(q);
 float2 d=q.yz;float r=length(d);float a=atan2(d.y,d.x);float irr=fb(float2(a*23.,r*7.));
 float k=fb(float2(a*62.+sin(r*12.)*.85,r*4.));
 float shape=abs(d.x)*8.61+sq(d.y*1.61);float k2=pow(1.-saturate(r),1.35);
 float mesh=fb(float2(a*19.8+sin(k*7.)*.36+irr,r*22.));
 float serration=smoothstep(.12,.773,mesh*.69+k*.31);
 albedo=mix(albedo,dot(albedo,luma)*float3(.73,.974,1.071),.187);
 float3 iris=mix(albedo*.68,albedo*float3(.19,.44,.56)+float3(.019,.034,.061),saturate(r*1.34-.36));
 float3 base=iris*(.172+1.29*k2+2.42*pow(irr,3.1f)+.115*k)*(.771+.521*serration);
 base*=1.-.87*smoothstep(.49,.847,r+.095*k);
 base+=albedo*(max(.0f,1.f-abs(shape-1.17f)*2.3f)*.821f+.131f*(1.-smoothstep(.56,.615,r)));
 base=mix(float3(.003,.006,.012),base,smoothstep(.96,1.038,shape));
 base*=smoothstep(.03,.26,q.x);
 base*=1.-.62*smoothstep(.116,.438,d.y);
 base*=1.-.49*smoothstep(.312,.608,-d.y);
 base+=mix(albedo,float3(.684,.482,.174),.32)*.145*serration*exp(-16.*abs(shape-1.471));
 float3 R=reflect(-V,N);
 base+=float3(.145,.256,.372)*smoothstep(.11,.65,R.z)*(.41+.14*sin(7.*R.x))+pow(saturate(dot(R,normalize(float3(.6,-.56,.58)))),98.f)*float3(.96,.914,.78)*3.1;
 base+=smoothstep(.97,1.,dot(R,u.sun.xyz))*2.*keycol(u);
 float2 reflection=float2(dot(R,u.rt.xyz),dot(R,u.up.xyz));
 float moisture=exp(-sq((reflection.y-.20-.088*reflection.x)*25.))*exp(-sq((reflection.x+.373)*3.18));
 base+=moisture*float3(.247,.364,.441);
 base+=float3(1.,.767,.493)*pow(saturate(dot(R,normalize(-u.fw.xyz+u.up.xyz*.376-u.rt.xyz*.371))),368.)*1.95;
 base+=float3(.049,.074,.096)*pow(1.-saturate(dot(N,V)),3.88);
 base+=exp(-sq(length(d-float2(-.23,.19)))*2314.)*float3(.41,.49,.59);
 base+=float3(.117,.163,.202)*pow(saturate(1.-abs(R.z-.368)*2.81),4.f)*(1.-.84*step(.368+.052*sin(12.*R.x),R.z));
 return base;
}
float3 cells(float3 q){
 float3 id=floor(q),s=fract(q);
 float d0=8.,d1=8.,v=0.;
 for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){
  float3 f=float3(i,j,k),b=fract((id+f)*float3(.1031,.103,.0973));
  b+=dot(b,b.zyx+31.42);float3 h=fract((b.xxy+b.yzz)*b.zyx);
  float3 d=f+.224+h*.552-s;
  float r=dot(d,d);
  if(r<d0){d1=d0;d0=r;v=h.y;}else d1=min(r,d1);
 }
 return float3(sqrt(d0),sqrt(d1)-sqrt(d0),v);
}
// A shingle bands into the preceding row, with a fine rim and a dark, tucked-in root.
float3 patina(float2 q){
 float x=floor(q.x),phase=fract(q.y+.5*x);
 float y=phase-.5;
 float cut=.415-.438*pow(1.-2.*abs(y),1.64f);
 if(fract(q.x)<cut){x-=1.;y=fract(phase+.5)-.5;}
 float root=.415-.438*pow(1.-2.*abs(y),1.64f);
 float end=1.415-.438*pow(2.*abs(y),1.64f);
 float u=saturate((q.x-x-root)/(end-root));
 float a=2.*abs(y);
 float seed=h2(float2(x,floor(q.y+.5*x)));
 float tuck=smoothstep(.0,.16,u);
 float lip=smoothstep(.01,.109,1.-u);
 float ridge=pow(saturate(1.-a),1.46f);
 float rounding=.76+.247*ridge;
 float height=tuck*(.68+.32*u)*lip*rounding;
 float pigment=.751+.282*tuck+.066*u+.093*ridge-.181*(1.-lip);
 return float3(height,pigment,seed);
}
fragment float4 material(Vary a [[stage_in]],constant U&u [[buffer(0)]],depth2d<float> sm [[texture(0)]],texture2d<float> fskin [[texture(1)]],texture2d<float> mskin [[texture(2)]],texture2d<float> fabrics [[texture(3)]],texture2d<float> clothA [[texture(4)]],texture2d<float> clothB [[texture(5)]],texture2d<float> terrain [[texture(6)]]){
 float3 P=a.p,V=normalize(u.cam.xyz-P),L=u.sun.xyz;
 float z=dot(P-u.cam.xyz,u.fw.xyz);
 float3 N=normalize(a.n);
 if(dot(N,V)<0.&&a.kind!=30.&&a.kind!=31.)N=-N;
 int m=int(round(a.kind));
 float3 base=gamut(a.c);
 float3 p=a.b;float3 out;float time=u.opt.x;
 bool drape=(m==45||m==46);
 float gownSpec=.1;
 if(drape){
    constexpr sampler cSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
    float3 ctex=(m==45?clothA.sample(cSam,a.a.xy,bias(-.46)).xyz:clothB.sample(cSam,a.a.xy,bias(-.46)).xyz);
    float2 small=a.a.xy;
    if(m==45 && small.x>.66666){
       float2 q=(small*float2(3.,1.)-float2(2.5,0.))*724.;
       float rad=length((q-float2(-123.,231.))/float2(104.,104.));
       float buckle=length((q-float2(-19.,367.))/float2(81.,84.));
       float blend=max(1.-smoothstep(.768,1.085,rad),1.-smoothstep(.706,1.09,buckle));
       if(blend>.0001){
        float2 uvv=float2((2.5+(184.-abs(q.x+112.)*.36)/724.)/3.,small.y*.699+.151);
        ctex=mix(ctex,clothA.sample(cSam,uvv,bias(-.69)).xyz,blend);
       }
    }
    float3 rest=a.b;
    float2 woven=float2(rest.x+.712*rest.y,rest.z-.415*rest.y)+.011*float2(N3(rest*13.),N3(rest*19.3));
    bool clock=m==46&&small.x<.5;
    bool earth=m==46&&!clock;
    bool blue=m==45&&small.x>.666;
    bool red=m==45&&small.x>.334&&!blue;
    if(m==46 || blue || red){
       float2 weaveuv=abs(fract(woven*(earth?2.06:2.513))*2.-1.);
       float2 anchor=clock||red?float2(.0,.0):earth?float2(.0,.5):float2(.5,0.);
       float3 stitch=fabrics.sample(cSam,anchor+.003+weaveuv*.491,bias(-.46)).xyz;
       float marks=smoothstep(.183,.415,dot(stitch,luma));
       if(clock){
        float yellow=smoothstep(.121,.341,ctex.r-ctex.b)*smoothstep(.27,.488,ctex.r);
        ctex*=float3(1.073,1.132,1.086)+float3(.033,.113,-.186)*yellow;
        ctex=mix(ctex,stitch*float3(1.04,.986,.884),marks*.294);
       }
       if(blue)ctex=ctex*float3(.836,.907,.967)+stitch*float3(.247,.224,.236)*marks;
       if(red)ctex*=float3(1.062,.945,.946);
       if(earth)ctex=ctex*.742+stitch*.256;
       ctex*=.891+(.447-(red?.106:.0))*dot(stitch,luma);
       float micro=fb(float2(rest.z*1937.+rest.x*164.,rest.x*604.+rest.y*348.));
       ctex*=.866+.26*micro;
    }
    float gm=saturate((ctex.r-.118-ctex.b)*4.38)*smoothstep(.284,.636,ctex.r);
    float high=smoothstep(.223,.692,dot(ctex,luma));
    gownSpec=.046+gm*.439+high*.263;
    float3 albedo=ctex*1.109+.014;
    base*=gamut(mix(float3(.23),albedo,a.a.z));
    m=23;
 }
 bool cloth=(m>=40 && m<=43);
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
 bool fly=m==32;
 if(fly){
  float t=a.a.x,seed=a.a.z;
  float y=a.a.y;
  float wave=(y+.051*sin(t*14.+seed*9.1)*sin(t*11.+seed*1.1)+.041*sin(seed+t*23.7));
  float w=noise(float2(wave*29.+seed,t*1.561))*.614+noise(float2(wave*91.2,t*7.))*.386;
  float f=.644+sq((y-.5))*2.12+.136*smoothstep(.4,1.,t);
  if(w<f)discard_fragment();
  m=22;
 }
 bool clavicle=(m==20 && abs(p.x)<.194 && p.z>1.246 && p.z<1.56 && a.c.b>a.c.g*1.055 && a.c.b>a.c.r*.891);
 if(clavicle){
   // The body has no facial atlas. A zero mask gives it the same light response, with vertex pigment only.
   a.a=float3(.241,.926,0.);a.kind=30.;m=30;
 }
 bool painted=(m==30||m==31);
 float3 faceColor=float3(1.);
 float lips=.0;
 if(painted){
    constexpr sampler matSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
    faceColor=m==30?fskin.sample(matSam,a.a.xy,bias(-.33)).xyz:mskin.sample(matSam,a.a.xy,bias(-.33)).xyz;
    lips=smoothstep(.092,.267,faceColor.x-faceColor.y)*a.a.z;
    base*=gamut(mix(float3(1.),faceColor,a.a.z));
    if(a.a.x<.5 && m==30){
       float w=smoothstep(1.49,1.61,p.z);
       base*=mix(float3(.926,.876,.914),float3(.963,1.121,.97),w);
    }
    m=20;
 }
 float nv=saturate(dot(N,V));
 float der=max(length(dfdx(p)),length(dfdy(p)));
 float3 gn=normalize(cross(dfdy(P),dfdx(P)));if(dot(gn,V)<0) gn=-gn;
 if(m==74){
   float g=fb(p.xz*743.+p.y*632.7);
   float s=N3(p*1761.4);
   float sp=pow(saturate(dot(N,normalize(float3(-.66,-.35,.431)+V))),77.f);
   float k=.633+.236*N.z+.536*g+.341*s;
   float glint=pow(saturate(.5+.5*sin(8.942*time+P.z*173.42+P.x*473.83)),5.8);
   float sparkle=glint*smoothstep(.62,.843,s);
   out=base*float3(1.,.918,.764)*k*(.716+.85*g+1.46*sp+4.437*sparkle)*(.74+.46*smoothstep(.126,.198,P.z-.944));
   return float4(fog(out,P,-V,z,u),z);
 }
 if(m==73){
   float3 r=reflect(-V,N);
   float edge=pow(1.-nv,3.4f);
   float gold=pow(saturate(dot(r,normalize(float3(.36,-.51,.637)))),46.);
   float blue=pow(saturate(dot(r,normalize(float3(-.76,.43,.331)))),57.);
   float strip=smoothstep(.932,.984,cos(13.649*r.x+2.851*r.z))*smoothstep(.51,.941,r.z);
   if(edge<.341&&gold<.702&&blue<.831&&strip<.793)discard_fragment();
   out=mix(float3(.263,.171,.111),float3(.54,.851,.934),edge*.65);
   out=out*.516+float3(1.,.71,.43)*(.735*gold+.313*strip)+float3(.382,.626,1.)*blue*.528;
   return float4(fog(out,P,-V,z,u),z);
 }
 if(m==72){
   float3 r=reflect(-V,N);
   float surface=pow(saturate(1.-nv),2.8);
   float rim=pow(saturate(dot(r,L)),52.416);
   float top=pow(saturate(dot(r,-L)),12.8);
   float3 e=float3(.277,.834,1.)*(.051+.499*rim+.414*top+.566*surface);
   return float4(fog(e,P,-V,z,u),z);
 }
 if(m>=50){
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
   if(m==75){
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
     out=g*(lumen+rim+float3(.057,.104,.116))+.084*pow(1.-nv,2.136)*float3(.174,.563,.867)*fine;
     return float4(fog(out,P,-V,z,u),z);
   }else if(m<=53||m==58||m==64||m==67||m==71){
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
     if(m==64){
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
     }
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
       if(m==64)g=mix(g,base*(.48+1.071*h),.887);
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
     float2 st=(rapids?float2(P.x+.514*P.y,P.z):P.xy)*(set==5?.417:2.47);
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
     if(set==5&&!rapids){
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
     float3 sheet=mix(g*(.339+height),clouds,f1);
     if(set==5&&!rapids){
       float2 wave=P.xy*float2(.141,.692);
       float shimmer=fb(wave+time*.314+height*.593);
       float scene=smoothstep(13.,99.,P.y+76.);
       float glint=pow(saturate(dot(refl,L)),24.);
       sheet*=float3(.666,.743,.927)*(.511+.633*shimmer);
       sheet+=float3(.638,.299,.19)*glint*(.083+.84*shimmer);
       sheet+=float3(.376,.177,.096)*pow(saturate(dot(normalize(float3(-V.xy,.317)),L)),4.18)*.21;
     }
     if(rapids){
       float pulse=fb(st*float2(18.2,.974)+time*flow*1.43+2.*broad);
       sheet=mix(sheet,float3(.212,.371,.513),.642);
       sheet*=.27+.722*pulse;
       sheet+=float3(.211,.419,.565)*(.046+.793*smoothstep(.34,.709,height));
     }
     sheet+=float3(.55,.762,.799)*smoothstep(.698,.813,height)*.61;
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
     float gloss=(.867+.374*nv+.287*sin(time*5.1+P.z*21.857+P.x*4.27))*(m==61?2.596:m==65?3.92:1.86);
     out=base*gloss*(.141+.859*rate);
     if(set==9&&m==65&&u.effect.w>.95){
       float trail= u.anchor.y-P.y;
       float tip=exp(-2.43*abs(trail));
       float wave=sin(12.676*P.y-time*15.846+2.*P.x+1.33*P.z);
       float intensity=.023+.452*smoothstep(-2.13,.42,trail)*exp(-.338*abs(trail))+.682*tip;
       out*=intensity*(1.14+.323*wave);out+=tip*float3(1.08,.436,.062);
     }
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
   if(set==5){
     env=mix(float3(.056,.049,.099),float3(.404,.561,.763),sky);
     if(m==67){
       float grain0=N3(p*.362);
       float sap=fb(float2(p.x+p.y,.313*p.z)*.39)+.114*grain0;
       float moss=smoothstep(.66,.846,sap*.581+.389*grain0+.083*N.z);
       g=mix(g,float3(.048,.074,.029)*(.47+.985*grain0),moss*.662);
       g*=.559+1.103*grain0;
       env+=float3(.082,.046,.093)*saturate(P.z*.043);
     }
     if(m==66||m==55){
       float w=pow(saturate(dot(L,-V)),4.43);
       trans*=.384+1.951*w;
       add+=g*float3(.484,.758,.697)*.155;
     }
   }
   if(set==6)env*=float3(.506,.513,.628);
   if(set==7)env=mix(float3(.076,.069,.044),float3(.216,.318,.347),sky);
   if(set==8||set==9||set==12)env*=.31;
   float lightShadow=sh;
   if(set==7){
    float2 rel=P.xy-P.z*L.xy/max(.112f,L.z);
    float b=fb(rel*.651+float2(.026,.041)*time);
    float fleck=fb(rel*6.526+3.*b+.064*time);
    lightShadow*=.092+.908*smoothstep(.452,.613,.708*b+.292*fleck);
    if(m==55||m==66){
      float ward=saturate(dot(L,-V));
      trans*=.943+2.13*ward;
      add+=g*float3(1.,.933,.348)*(.21+2.51*pow(ward,4.))*pow(saturate(1.-abs(dot(N,L))),2.531)*lightShadow;
    }
    env*=.784;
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
   if(set==9 && u.effect.w<.1){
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
    if(set==6 && u.effect.x>.001){
    float3 d=u.anchor.xyz-P;
    out+=float3(.071,.418,1.)*g*u.effect.x*(.368+.632*saturate(dot(N,normalize(d))))*.716/(.123+dot(d,d));
   }
   if(set==6){
    float back=smoothstep(.8,4.3,z);
    out*=mix(float3(.961,.947,.949),float3(.718,.744,.818),back);
   }
   if(set==7){
    float near=smoothstep(.63,2.54,z);
    float fleck=fb(float2(p.x+p.z*.33,p.y*.41+p.z)*.73);
    if(m==55||m==66){
     float sun=smoothstep(.41,.767,fleck);
     float outer=saturate(1.-abs(dot(V,N)));
     out*=mix(float3(.624,.718,.842),float3(.906,.886,.771),sun);
     out=mix(out,float3(dot(out,luma))*.933,.172);
     out+=float3(.19,.128,.068)*pow(outer,3.)*sun*lightShadow;
    }
    if(m!=64){
      out*=mix(float3(.88,.905,.957),float3(.662,.724,.791),near);
      float sun=smoothstep(.506,.683,fleck);
      float gold=smoothstep(.53,.794,N3(p*2.56));
      float hit=saturate(.771*N.z+.34);
      out*=.939+.113*sun;
      out+=float3(.365,.219,.077)*sun*gold*hit*near*lightShadow;
    }
    if(m==64){
     float granule=N3(p*1391.);
     float clay=N3(p*357.);
     float scatter=N3(p*557.);
     float sheen=pow(saturate(dot(reflect(-V,N),normalize(-u.fw.xyz+u.up.xyz*.747-u.rt.xyz*.33))),23.);
     float mineral=smoothstep(.632,.86,granule*.47+.53*scatter);
     out=out*float3(1.113,1.101,1.117)*(.643+.624*clay+.371*granule);
     out+=float3(.057,.044,.026)*mineral+float3(.028,.022,.016)*sheen;
     float upBounce=saturate(.529+.471*N.z);
     float damp=fb(float2(p.x+p.y*.67,p.z)*538.);
     float fill=.224+.76*upBounce+.233*clay;
     out+=float3(.024,.012,.006)*fill*(.4+.633*damp);
     out*=.926+.216*smoothstep(.12,.77,scatter);
    }
   }
   return float4(fog(max(0.f,out),P,-V,z,u),z);
 }else if(m==44){
  float3 T=normalize(a.a);
  float3 H=normalize(V+L);
  float s=dot(H,T);
  float primary=pow(saturate(1.-sq(s+.082)),112.f);
  float secondary=pow(saturate(1.-sq(s-.117)),26.f);
  float diffuse=.16+.84*sqrt(saturate(1.-sq(dot(T,L))));
  float vis=shadowing(P,N,saturate(dot(N,L)),u,sm);
  float forward=pow(saturate(dot(L,-V)),3.);
  float3 col=keycol(u)*u.sun.w;
  float3 env=float3(.18,.244,.336)*(.67+.31*N.z);
  float3 shine=(primary*float3(.043,.052,.05)+secondary*mix(float3(.027),base,.15))*(.41+.74*p.y);
  float3 body=base*(.151+.89*diffuse);
  out=base*env+(shine+body)*col*(.092+.908*vis)*(.45+.55*saturate(dot(N,L)));
  out+=col*forward*vis*mix(float3(.66,.853,.956),base,.55)*(.004+.106*p.x)*diffuse*pow(p.y,2.26);
  for(int i=0;i<2;i++){
   float4 lit=i==0?u.light:u.light2;
   float3 delta=lit.xyz-P;float3 D=normalize(delta);float d=saturate(dot(D,-V));
   float3 E=normalize(D+V);
   float spec=pow(saturate(1.-sq(dot(E,T)+.07)),88.);
   float scatter=.77+.23*saturate(dot(D,N));
   float3 tint=lit.w>0?float3(1.,.58,.27):float3(.348,.533,.861);
   out+=tint*abs(lit.w)/(.373+dot(delta,delta))*(base*.42+.24*spec+.004+.154*sq(d)*sq(p.x)*(.38+.67*p.z))*scatter;
  }
  float3 halo=normalize(u.up.xyz*.642-u.rt.xyz*.874+u.fw.xyz*.781);
  float3 hv=normalize(V+halo);
  float grazing=pow(saturate(1.-sq(dot(T,hv)+.061)),61.);
  float amber=pow(saturate(dot(N,halo)*.69+.31),2.6);
  float sheen=saturate(dot(N,-u.rt.xyz)*.414+.35);
  out*=.535+.374*p.x;
  out+=float3(1.,.62,.304)*(.003+.123*grazing+.03*sheen)*(.47+.62*p.y)*amber;
  out*=float3(.938,.914,.929);
 }else
 if(m==21){
  float3 q=normalize(a.a);float2 h=q.xz;
  float dist=length(h),r=dist/.512;
  float ang=atan2(h.y,h.x);
  float fib=fb(float2(ang*37.+.81*cos(r*8.),r*3.1));
  float filaments=fb(float2(ang*92.+.7*sin(ang*25.-r*7.),r*6.));
  base=mix(base,float3(dot(base,luma))*.957,.227);
  float3 iris=base*(.072+.57*pow(fib,2.3f)+.162*filaments+.09*(1.-r));
  iris*=.66+.74*filaments+.17*sin(ang*127.+fib*3.);
  iris*=.8+.21*cos((r+fib*.253)*32.);
  iris=iris*mix(.114f,1.245f,smoothstep(-.44,.3,-h.y));
  iris=mix(iris*.205+.004,iris,1.-smoothstep(.741,.979,r+.035*fib));
  iris+=float3(.17,.105,.04)*(.221+1.47*filaments)*exp(-abs(r-.413)*13.);
  iris=mix(float3(.002,.005,.01),iris,smoothstep(.492,.573,r+.044*fib));
  float3 sclera=float3(.446,.395,.34)*(.41+.59*nv);
  sclera*=mix(float3(1.),float3(.497,.256,.186),smoothstep(.61,1.,dist));
  float vis=shadowing(P,N,saturate(dot(N,L)),u,sm);
  sclera*=.214+.274*saturate(N.z)+.55*vis*saturate(dot(N,L));
  sclera*=.4+.197*(1.-smoothstep(-.084,.52,h.y));
  out=mix(iris,sclera,smoothstep(1.02,1.06,r));
  float3 R=reflect(-V,N);
  out+=smoothstep(.62,.865,R.z)*float3(.064,.118,.153)*(.78+.3*sin(R.y*11.2));
  float3 soft=normalize(V*.45+L*.77+float3(-.6,.05,.46));
  float3 side=normalize(V+u.rt.xyz*.953+u.up.xyz*.357);
  out+=float3(.778,.855,.94)*(pow(saturate(dot(R,soft)),298.)*1.96+pow(saturate(dot(R,side)),711.)*.925);
  out+=keycol(u)*pow(saturate(dot(R,L)),731.)*1.523;
  out*=1.-.59*smoothstep(-.069,.284,h.y);
  out*=.784+.216*vis;
  if(a.c.y>a.c.x*1.4 && a.c.y>a.c.z*1.068){out+=float3(.038,.097,.048)*(1.-smoothstep(.787,.968,r))*(.172+.965*filaments)*smoothstep(.223,.51,r);}
  float2 pos=h-float2(-.136,.153);
  float3 tearSource=normalize(-u.fw.xyz+u.up.xyz*.55-u.rt.xyz*.56);
  float tear=pow(saturate(dot(R,tearSource)),217.);
  float streak=exp(-sq((R.z-.337+.085*R.x)*17.))*exp(-sq((dot(R,u.rt.xyz)+.34)*3.7));
  out*=mix(float3(.907,.914,.895),float3(.894,1.032,1.044),smoothstep(.12,.66,h.y));
  out+=float3(.863,.878,.937)*tear*.438+float3(.104,.152,.186)*streak;
  out+=float3(.687,.821,.94)*exp(-dot(pos,pos)*1286.);
  pos=h-float2(-.045,.096);
  out+=float3(.521,.413,.258)*exp(-dot(pos,pos)*2137.);
  out+=float3(.011,.014,.017)*exp(-sq((h.y-.121+.24*h.x*h.x)*12.));
  float window=dot(R,u.rt.xyz),vertical=dot(R,u.up.xyz);
  float strip=exp(-sq((vertical-.41-.22*window)*11.))*exp(-sq((window+.468)*3.91));
  out=mix(out,float3(dot(out,luma)),.103+.091*smoothstep(.35,.91,r));
  out+=float3(1.,.844,.584)*strip*.31;
  out+=float3(.067,.061,.038)*smoothstep(.422,.599,r)*(1.-smoothstep(.608,.76,r))*(.72+.53*filaments)*saturate(-h.y*2.);
  
 }else if(m==7){out=eye(a.a,base,N,V,P,u);}
 else if(m==19){
  float3 rc=reflect(-V,N);
  float swirl=N3(17.3*p)+.33*N3(51.*p+time*.13);
  float caustic=pow(saturate(dot(rc,normalize(float3(.11,-.32,.76)))),14.f);
  out=base*(.286+1.87*sq(nv))*(.571+.918*swirl)+float3(.127,.863,1.)*pow(saturate(dot(rc,normalize(float3(.2,.717,-.42)))),4.f);
  out+=caustic*float3(3.2,4.,4.);
  out+=float3(.19,.284,.33)*pow(1.-nv,3.f);
 }else if(m==6||m==12||m==14||m==17){
  float gain=m==6?2.1:m==14?9.:m==17?(.22+u.effect.x*4.8):4.3;
  out=base*gain*(.76+.24*nv);
 }else{
  float spec=0.04,rough=.71,shade=1.;
  float3 detail=float3(0);
  if(m==47){
    constexpr sampler sa(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
    float2 st=a.a.xy;
    float2 uv=float2(.004,.504)+.491*abs(fract(st*1.031)*2.-1.);
    float3 fibre=fabrics.sample(sa,uv,bias(-.61)).xyz;
    float2 raw=float2(.511,.081)+abs(2.*fract(st*.641)-1.)*float2(.46,.745);
    float3 tint=clothB.sample(sa,raw,bias(-.414)).xyz;
    float x=dot(fibre,luma);
    float noisev=dot(tint,luma);
    float fine=1.-smoothstep(.00028,.0029,der);
    float fuzz=N3(p*812.4);
    float height=.264*x+.521*noisev+.122*fuzz;
    float h2=smoothstep(.316,.536,x);
    float weave=sin(471.2*st.x+1.421*fuzz)*sin(451.*st.y+.946*fuzz);
    shade=.481+.757*noisev+.662*x+.221*h2+.14*(fuzz-.47)*fine;
    base*=.701+.377*a.a.z+.136*weave*fine;
    base=mix(base,float3(.39,.247,.128),.43*h2*a.a.z);
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tx=cross(dy,N),ty=cross(N,dx);
    float det=dot(dx,tx);
    float3 grad=(tx*dfdx(height)+ty*dfdy(height))/max(abs(det),.0000000001)*sign(det);
    detail-=grad*.000862/(1.+length(grad)*.00087);
    detail+=(float3(fuzz,N3(p*393.),N3(p*171.))-.5)*.146;
    spec=.013;rough=.807;
  }else if(m==48){

    float3 stoneCoord=p*float3(39.,42.,32.)+.13*a.a;
    float grain=N3(stoneCoord*3.313);
    float strata=N3(stoneCoord*1.16+grain*.319);
    float bedding=N3(stoneCoord*float3(1.,1.2,2.6)+strata*.913);
    float3 vein=cells(stoneCoord*1.283+.334*strata+grain*.163);
    float crevice=1.-smoothstep(.005,.039,vein.y);
    float silicate=smoothstep(.52,.834,bedding*.584+strata*.416);
    float band=1.-smoothstep(.0,.039,abs(strata-.514));
    float3 pigment=mix(float3(.031,.027,.032),float3(.132,.105,.075),smoothstep(.289,.771,strata));
    pigment=mix(pigment,float3(.238,.224,.188),silicate);
    float value=saturate(dot(base,luma)*4.4);
    base=pigment*(.634+.83*value+.261*grain);
    base=mix(base,float3(.014,.009,.007),crevice*.847);
    base+=float3(.242,.166,.103)*(band*.46+crevice*silicate)*smoothstep(.23,.61,grain);
    N=normalize(mix(N,gn,.52));
    detail=(float3(grain,N3(p*547.),N3(p*417.))-.5)*.114;
    spec=.142+.15*strata;rough=clamp(.44+.172*crevice-.116*grain,.25f,.58f);
  }else if(m==33){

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
   float hue=.413+.19*sin(6.3*s+3.*a.a.z+dot(N,V)*2.4)+.216*cos(t*2.);
   base=mix(base,base*float3(1.124,.943,1.32),hue*.72);
   base*=1.+(1.24*fibres-.57)*fall;
   base*=.813+.271*s;
   detail=fall*(float3(fibres,glint,N3(p*243.))-.5)*.119;
   rough=.442;spec=.336;
  }else if(m==35){
   float k=N3(p*135.),stain=N3(p*51.);
   base*=.76+.61*stain;
   shade=.623+.59*k+.085*N3(p*536.);
   spec=.536;rough=.343;
   detail=(float3(k,N3(p*199.),N3(p*287.))-.5)*.131;
  }else if(m==36){
   float3 stone=p*47.3;float n=fb(stone.zy+.32*N3(stone*2.61));
   base*=.436+n*1.412;shade=.816+.23*N3(p*368.);
   base+=float3(.271,.179,.091)*smoothstep(.294,.72,1.-abs(n-.55)*39.);
   detail=(float3(n,N3(p*311.),N3(p*287.))-.5)*.219;
   rough=.427;spec=.211;
  }else if(m==20||m==27){
   float dermis=N3(p*48.)*.42+N3(p*126.)*.28+N3(p*351.)*.23+N3(p*691.)*.07;
   float pores=N3(p*1352.);float fine=1.-smoothstep(.00021,.00181,der);
   shade=.888+dermis*.227+(pores-.5)*.106*fine;
   float freckle=smoothstep(.76,.94,N3(p*927.)*.694+N3(p*86.)*.306);
   base*=float3(1.043,.987,.947)*(.994-.24*freckle*fine);
   detail=(float3(pores,N3(p*1143.),N3(p*975.))-.5)*.087*fine;
   rough=m==20?.591-.114*(painted?lips:a.a.x)-.039*dermis:.333;spec=.016;
   if(m==20 && !painted && u.opt.y==7.){
     // Inverse of the neutral wrist transform. Folds follow the knuckles even when curled.
     bool green=base.g>1.25*base.b && base.g>.8*base.r;
     float cap=green?1.006824:.96376;
     float s0=green?1.598533:.9144477;
     float loc=green?.373:.231;
     float3 local=float3(-(p.y+.001)/(green?1.167:.972),(loc-abs(p.x))/(green?1.16:1.),(p.z-cap)/(green?.949:1.))*(1000./s0);
     float x=local.x,y=local.y,d=-local.z;
     float isArm=step(.166,abs(p.x))*step(p.z,1.909);
     float hand=smoothstep(-.9,18.,d)*isArm;
     float palm=smoothstep(-6.,7.,y);
     float wave=N3(p*58.)-.5;
     float w=fb(float2(x,d)*.11)+.18*fb(float2(x,d)*.48)-.58;
     float large=N3(p*24.);
     float a1=d+.253*x+.0028*x*x+2.43*w;
     float a2=d-.127*x+.0037*x*x+2.16*w;
     float a3=x+5.-.0139*sq(d-52.)-2.*w;
     float a4=x+.063*d+3.83*wave;
     float upPalm=1.-smoothstep(93.,132.,d);
     float s=exp(-sq((a1-91.)*.698))+.81*exp(-sq(a2-72.))+.53*exp(-sq((a3-9.)*.629))+.51*exp(-sq((a2-75.)*1.24));
     s*=upPalm*palm*smoothstep(12.,31.,d);
     float baseJoint=smoothstep(100.,117.,d);
     float dx=d+.096*abs(x)+.0062*sq(x)-.053*x+1.36*w;
     float kn=exp(-sq(.427*(dx-151.)))+.777*exp(-sq(.553*(dx-176.)))+.684*exp(-sq((dx-114.)*.328));
     float crease=kn*(.751+.25*cos(2.68*dx+.133*x));
     float ridge=saturate(1.-abs(.5-fract(.042*(a4+18.+.083*(d-98.))))*6.81);
     float knuckles=smoothstep(25.,60.,d)*(1.-palm)*upPalm;
     float fold=s+.463*crease+.294*ridge*knuckles;
     float scar=exp(-sq((d-35.+x*.22+2.*w)*.517))*palm;
     float fingerprint=sin(12.16*sqrt(.83*sq(y-4.)+.92*sq(x*.059+8.7)+sq(d-81.+.046*x))+.24*w);
     float micro=(fine*(.21*fingerprint+.79*pores)+1.38*w+.487*dermis)*.61;
     float vein=fb(p.zy*10.139+p.x*9.43+.041*w);
     float veins=exp(-sq((vein-.461)*65.))*smoothstep(.13,.58,large)+.38*exp(-sq((vein-.47)*27.));
     float height=(.135*micro-.641*fold+.131*scar+.259*veins)*hand+.061*isArm*micro;
     float3 X=dfdx(P),Y=dfdy(P);float3 tx=cross(Y,N),ty=cross(N,X);float det=dot(X,tx);
     float3 grad=(tx*dfdx(height)+ty*dfdy(height))*sign(det)/max(1.e-10f,abs(det));
     detail-=grad*.000492/(1.+.00057*length(grad));
     float littleLine=sin(d*1.03+.257*x+1.5*w);
     float ridge2=N3(p*721.6);
     float wrinkle2=smoothstep(.71,.91,littleLine)*palm*(.22+.78*ridge2);
     shade*=1.-hand*(.071*wrinkle2+.113*crease+.067*knuckles);
     if(green){
        base*=mix(float3(.968,.987,1.032),float3(.86,.887,.964),hand);
        base*=1.-hand*.093*smoothstep(.51,.747,large);
     }else{
        base*=mix(float3(.984,.927,.879),float3(.92,.813,.758),hand);
        base*=1.-hand*crease*float3(.067,.137,.127);
     }
     float stain=smoothstep(.54,.73,fb(p.xz*73.4+p.y*91.42))*step(.31,dermis);
     float fuzz=1.-smoothstep(.158,.324,der);
     shade*=1.+isArm*(.127*wave+.06*micro-.223*stain+.137*(large-.62));
     shade*=1.-hand*(min(.49,.32*fold)+.084*knuckles+.044*scar);
     base*=1.+isArm*(green?float3(-.219,-.159,-.031):float3(-.133,-.032,-.059));
     base*=1.-(green?.131:.098)*veins*isArm*float3(1.45,.73,.19);
     base*=1.-hand*float3(.08,.173,.144)*kn;
     base*=1.-hand*float3(.091,.116,.162)*step(.37,large);
     if(a.a.x>.017 && hand>0.){
       float c=smoothstep(.036,.5,a.a.x);
       rough=mix(rough,.311,c);spec+=.214*c;
       base=mix(base,green?float3(.233,.211,.119):float3(.322,.157,.144),.671*c);
     }
     if(green&&isArm>.0&&p.z>1.4){
       float2 pt=float2(p.y,p.z-1.712);
       float h=length(pt*float2(.714,.981))+.007*w;
       float a=atan2(pt.y,pt.x);
       float mark=.6*exp(-sq((h-.076-.011*sin(a*3.))*216.))+.71*exp(-sq((h-.061-.014*cos(a*6.))*168.))+.31*exp(-sq((h-.091)*226.));
       mark*=smoothstep(.433,.488,abs(p.x));
       base=mix(base,base*float3(.221,.458,.528),mark*(.633+.19*w));
       float scar=exp(-sq((p.z-1.735-.296*p.y+.002*w)*472.))*smoothstep(.407,.49,abs(p.x));
       base*=1.+scar*.214;
     }
   }
   if(painted){
     float height=dot(faceColor,luma);
     float3 dx=dfdx(P),dy=dfdy(P);
     float3 tx=cross(dy,N),ty=cross(N,dx);
     float det=dot(dx,tx);
     float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
     detail-=grad*.000103*a.a.z*fine;
     shade*=1.+.072*(dermis-.5);
     bool isY=a.kind==30. && a.a.x<.489;
     bool isK=a.kind==31. && a.a.x>.333 && a.a.x<.669;
     if(isY||isK){
       float eyeLine=isY?1.7123:1.7711;
       float down=eyeLine-p.z;
       float tendon=abs(p.x)-(.072-.278*down);
       float hollow=exp(-sq((tendon-.014)*81.));
       float ridge=exp(-sq(tendon*137.));
       float wrinkle=sin(down*442.+1.84*sin(p.x*36.+.23)+.76*dermis);
       float muscle=smoothstep(.101,.156,down)*(1.-smoothstep(.216,.269,down))*(1.-smoothstep(.061,.108,abs(p.x)))*smoothstep(.008,.051,-p.y);
       float adams=exp(-sq((down-.149)*64.)-sq(abs(p.x)*72.));
       shade*=1.+muscle*(.161*ridge-.193*hollow+.141*adams+.025*wrinkle+.131*(dermis-.5));
       base*=mix(float3(1.),isK?float3(.712,.707,.738):float3(.891,.916,.993),muscle);
     }
     bool orc=a.kind==31. && a.a.x>.682;
     bool grove=a.kind==30. && a.a.x<.488;
     bool elder=a.kind==31. && a.a.x<.326;
     float3 position=p*float3(904.,1054.,1017.);
     float mottling=N3(p*127.+float3(.317,.06,.029)*dermis);
     float blemish=N3(p*415.+.71*mottling);
     float pores2=N3(position*1.754+.37*blemish);
     float wrinkle=N3(p*float3(447.,343.,963.)+mottling*.646);
     float pit=smoothstep(.709,.889,pores2)*fine;
     float dry=1.-smoothstep(.0,.099,abs(blemish-.501));
     float height2=pores2*.253+blemish*.337+wrinkle*.17-.43*pit-.077*dry;
     float3 gradient=sign(det)*(tx*dfdx(height2)+ty*dfdy(height2))/max(abs(det),1.e-11f);
     detail-=gradient*(orc?.000218:elder?.000175:.000129)*fine/(1.+.000359*length(gradient));
     float variation=(mottling-.5)*.112+(blemish-.5)*.104;
     shade*=1.+variation-(orc?.276:.171)*pit;
     float eyeLine=(orc?1.957:grove?1.712:elder?1.795:a.kind==30.?1.764:1.771);
     float2 coord=float2(abs(p.x),p.z-eyeLine)/(orc?1.45:1.);
     float2 spot=(coord-float2(.043,-.035))*float2(31.,42.);
     float cheek=exp(-dot(spot,spot))*smoothstep(.027,.071,-p.y);
     float blush=saturate(.41+.123*wrinkle+.336*mottling)*cheek;
     float2 socket=(coord-float2(.036,.002))*float2(36.,53.);
     float eyesocket=exp(-dot(socket,socket))*smoothstep(.031,.064,-p.y);
     float cut=1.-smoothstep(.017,.042,abs(coord.y+.082));
     float wet=saturate(lips*cut+eyesocket*.264);
     float highlight=exp(-sq(coord.x*49.))*smoothstep(.083,.113,-p.y);
     base*=mix(float3(1.,.993,1.),float3(1.135,.877,.814),blush*.85);
     base*=1.-eyesocket*(grove?.21:.141);
     base*=1.-.089*smoothstep(.54,.711,blemish*.537+mottling*.463)*cheek;
     if(orc){
       float green=smoothstep(.97,1.136,base.g/max(.001f,base.r));
       base=mix(base,base*float3(1.068,.854,.841),.76*green+.204);
       base=mix(base,dot(base,luma)*float3(1.046,.983,.891),.151);
       float wrinkleBand=1.-smoothstep(.0,.021,abs(coord.y-.037));
       float forehead=sin(1001.*coord.y+1.8*sin(coord.x*123.)+1.62*mottling);
       shade*=1.-.123*wrinkleBand*smoothstep(.69,1.,forehead);
     }else if(grove){
       base*=float3(.963,.926,.892);
       float2 vine=coord-float2(.042,-.015);
       float dist=abs(vine.y+.003*sin(462.*vine.x)-.44*vine.x-.0014*(wrinkle-.5));
       float vein=(1.-smoothstep(.00011,.00117,dist))*smoothstep(.022,.048,coord.x)*(1.-smoothstep(.057,.071,coord.x));
       base=mix(base,base*float3(.289,.737,.423),vein*.696);
     }else if(elder)base*=float3(.981,1.029,1.01);
     else base*=float3(.916,.993,1.023);
     rough=clamp(.548+.088*(pores2-.5)-.123*wet-.062*highlight+(elder?.054:.013),.324f,.682f);
     spec=.011+.016*wet;

   }
  }else if(m==22){
   float u1=a.a.x;float v1=a.a.y;
   float grain=noise(float2(v1*166.+sin(u1*9.)*1.44,u1*2.3));
   float bands=sin(v1*571.+.074*sin(u1*26.5)+.59*grain);
   shade=.254+1.177*grain+.233*bands;
   rough=.625;spec=.054;
  }else if(m==23||m==24||m==25||m==29){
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
  }else if(m==26){
   spec=.01;rough=.73;
  }else if(m==0||m==8||m==9||m==15){
   float3 tex=p*(m==8?.39:1.);
   float d=N3(tex*2.)*.46+N3(tex*9.1)*.27+N3(tex*38.)*.18+N3(tex*135.)*.09;
   N=normalize(mix(N,gn,.32));
   shade=.48+d*.94;
   float band=sin(tex.z*7.+d*6.+tex.x*1.21);
   if(m==8||m==0){
    shade*=.84+.16*band;
    float snow=smoothstep(.58,.81,N.z+d*.411-.215+P.z*.005);
    if(m==8)base=mix(base,float3(.72,.805,.868),snow);
   }
   if(m==15)base+=float3(1.,.121,.019)*.07*d;
   rough=.58;
   detail=(float3(d,N3(tex*23.4),N3(tex*16.6))-.5)*.39;
  }else if(m>=1&&m<=5){
   spec=m==3?.86:m==2?.49:m==1?.278:.13;
   rough=m==3?.23:m==2?.32:m==4?.38:.52;
   float blur=1.-smoothstep(.006,.04,der);
   float a1=N3(9.7*p);float a2=N3(p*32.5);float a3=N3(p*113.);
   shade=.65+.36*a1+.26*a2+.30*(a3-.5)*blur;
   if(m==1||m==2){
    float3 q=p*float3(14.71,19.36,22.14);q+=.113*float3(a1,a2,a3);q.y+=q.z*.38;q.x+=q.y*.184+.176*q.z;
    float3 cel=cells(q);
    float bevel=smoothstep(.009,.221,cel.y);
    float edge=smoothstep(.002,.052,cel.y);
    float micro=(.572+.282*bevel+.13*edge+.076*(1.-cel.x))*(.87+.243*cel.z);
    float blend=1.-smoothstep(.021,.065,der);
    float3 normW=pow(abs(a.a)+.03,3.5f);
    normW/=max(.0004f,normW.x+normW.y+normW.z);
    float3 coord=p*float3(8.31,10.86,12.73)+float3(a1,a2+a3*.19,a1+a2*.291)*.264;
    float3 mid=patina(float2(-coord.x+coord.z*.128,coord.z+.119*coord.x))*normW.y;
    mid+=patina(float2(-coord.x+.092*coord.y,coord.y+.064*coord.x))*normW.z;
    mid+=patina(float2(-coord.z+.092*coord.y,coord.y+.071*coord.z))*normW.x;
    float crest=mid.x;
    float cov=m==2?.773:.661;
    float relief=mix(micro,mid.y*(.863+.247*mid.z),cov);
    float hgt=.19*bevel+.124*edge-cel.x*.093+crest*.78;
    float2 dv=float2(dfdx(hgt),dfdy(hgt));
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tangent=cross(dy,N),bitangent=cross(N,dx);
    float det=dot(dx,tangent);
    float3 grad=sign(det)*(dv.x*tangent+dv.y*bitangent)/max(.000000003f,abs(det));
    float dp=length(grad);
    float3 ns=normalize(N-grad*(.0117f/(1.f+.014f*dp)));
    N=normalize(mix(N,ns,blend*.946));
    float erosion=N3(p*float3(2.6,3.17,3.67)+.081*a2);
    float stain=smoothstep(.476,.939,erosion*a1*.652+erosion*.577+a2*.174);
    base=mix(base,base*float3(.553,.821,.741),.446*stain);
    shade*=mix(.958,relief*(.839+.191*micro),blend);
    
    // Keratin pits and wear, stuck to the animal's bind coordinates.
    float3 local=p*float3(4.61,6.12,6.85);
    float chips=N3(local*8.9+float3(1.14,4.8,6.2)*erosion);
    float microDetail=1.-smoothstep(.0013,.0127,der);
    float fineRidge=abs(N3(local*30.2+.78*chips)-.49);
    float scratches=N3(p*float3(57.,226.,199.)+stain);
    float fracture=1.-smoothstep(.006,.048,abs(chips-.46));
    float cavity=(1.-smoothstep(.018,.124,cel.y))*.53+fracture*.29;
    float hs=(fineRidge-.22)*.25+(scratches-.5)*.31-cavity*.117;
    float3 g2=sign(det)*(dfdx(hs)*tangent+dfdy(hs)*bitangent)/max(1.e-9f,abs(det));
    N=normalize(N-microDetail*g2*(.00168/(1.+.0027*length(g2))));
    float wear=clamp(.69*erosion+.31*chips,.0f,1.f);
    base*=mix(float3(.60,.69,.78),float3(1.29,1.104,.903),smoothstep(.12,.915,wear));
    shade*=1.-microDetail*(.45*cavity+.08*(.5-scratches));
    shade*=mix(.953,1.158,mid.z);
    float clearcoat=smoothstep(.29,.77,wear)*smoothstep(.29,.69,crest);
    spec=(m==2?.213:.139)+clearcoat*.185;
    rough=clamp((m==2?.382:.478)+.147*(.53-wear)-.133*clearcoat+.10*cavity,.22f,.65f);

   }
   if(m==4){
    float streak=N3(p*float3(13.,88.,29.));
    float hew=N3(p*float3(3.,6.,57.)+a2*.433);
    float fibre=N3(p*float3(62.,109.,45.)+.386*a1);
    shade*=.804+.229*streak+.146*hew+.096*fibre;
    N=normalize(N+float3(.016,.018,.016)*(streak-.5));
    spec=.154;rough=.393;
   }
   if(m==1||m==5){
    float2 v=float2(p.x+.39*p.y,p.z+.725*p.y)*(m==1?31.:14.);
    float2 u1=fract(v*float2(.73,1.))-.5;
    float scale=length(u1);
    float tile=sin((v.x+sin(v.y*3.14)*.32)*6.28)*sin(v.y*3.14);
    shade*=1.-(.078*tile+.053*smoothstep(.45,.5,scale))*blur;
   }
   if(m==2||m==3){
    shade*=1.+(.079*sin(81.*p.x+16.*p.y-52.*p.z+a1*3.1)+.036*sin(277.*p.x+71.*p.y))*blur;
    base=mix(base,base*float3(.41,.77,.86),smoothstep(.63,.94,a1*.74+a2*.28)*.62);
   }
   detail=(float3(a2,a3,N3(p*63.4))-.5)*(.031+blur*(m==2?.127:.154));
   rough+=.18*(a2-.5);
  }
  if(cloth){
    float height=dot(loom,luma);
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tx=cross(dy,N),ty=cross(N,dx);
    float det=dot(dx,tx);
    float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
    detail-=grad*(repous?.000724:.000233)*(1.-smoothstep(.00042,.0037,der));
    if(!repous){spec=.04+smoothstep(.37,.65,height)*.244;rough=.67-.224*height;}
  }
  if(drape){
    rough=.55-.32*gownSpec;
    spec=gownSpec;
    float height=pow(max(.0001,dot(base,luma)),.47);
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tx=cross(dy,N),ty=cross(N,dx);
    float det=dot(dx,tx);
    float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
    detail-=grad*.000561*(1.-smoothstep(.00096,.0041,der));
  }
  N=normalize(N+detail);
  float ndl=saturate(dot(N,L));
  float vis=shadowing(P,N,ndl,u,sm);
  float aura=u.su.w;
  float3 ambient=mix(float3(.038,.035,.04),float3(.156,.216,.32),.5+.5*N.z);
  ambient=mix(ambient,ambient*float3(.83,.523,.911),aura);
  float3 R=reflect(-V,N);
  float3 rim=mix(float3(.344,.613,1.),float3(.652,.238,1.),aura);
  float3 key=keycol(u)*u.sun.w;
  float3 fillL=normalize(float3(-.66,-.39,.683));
  float3 skyK=normalize(float3(.09,.95,.33));
  base*=shade;
  if(u.opt.y>1.5&&m==22){spec=.018;rough=.768;}
  if(u.opt.y>1.5&&m==3){base*=.795;rough=.317;}
  if(m==1||m==2||m==18){float glint=smoothstep(.018,.309,dot(base,luma));spec*=.32+.68*glint;rough+=.109*(1.-glint);}
  out=ambient*base*(1.085-.431*spec);
  out+=direct(base,N,V,L,key,spec,rough)*vis;
  out+=direct(base,N,V,fillL,rim*.183,spec,rough)*(.58+.42*vis);
  out+=direct(base,N,V,skyK,rim*.41,spec,rough);
  float F=pow(1.-nv,3.7f);
  float env=smoothstep(-.4,.42,R.z);
  out+=(mix(float3(.027),base,spec)*(1.-F)+F)*(.044+env*.26)*rim*(u.opt.y<1.5?1.:m==22?.162:m==20?.316:.38+.75*spec);
  out+=key*(.096+.741*vis)*pow(saturate(dot(R,L)),23.f)*(.038+.071*spec)*(m==22?.126:m==20?.453:1.);
  if(m==1||m==2||m==3||m==4||m==5){
   out+=(.083+.454*pow(saturate(dot(L,-V)),2.f))*F*key*(.085+.64*vis);
   if(m==5||m==4)out+=base*pow(saturate(dot(-L,V)),2.f)*(.51+.62*vis);
  }
  if(m==5){
   float vein=abs(sin(47.*p.x+34.*p.y+5.86*N3(p*4.83)+2.61*N3(p*6.03)));
   float trans=.23+.543*pow(saturate(dot(-L,V)),2.f)+.367*saturate(dot(-L,N));
   out+=base*float3(1.,.882,.664)*(.16+.714*trans)*(.86+.16*vein);
  }
  
  // Large overhead source, just behind the horns. Distinct response from bone, plate and membrane.
  if(m==1||m==2||m==4||m==5){
    float3 soft=normalize(-u.fw.xyz*.61+u.up.xyz*.51-u.rt.xyz*.69);
    float3 bounce=normalize(u.up.xyz*.41+u.rt.xyz*.71+u.fw.xyz*.73);
    float fres=pow(saturate(1.-dot(N,V)),3.04);
    float grazing=pow(saturate(dot(bounce,N)*.72+.28),1.8);
    float amber=pow(saturate(dot(R,bounce)),34.);
    float sheen=pow(saturate(dot(R,soft)),21.);
    float cuticle=.55+.63*N3(p*10.2);
    float3 amberColor=mix(float3(1.,.647,.315),float3(.94,.285,.109),u.su.w);
    float fray=(m==4?.66:m==5?.39:1.);
    out+=base*(float3(.70,.812,1.)*.215)*saturate(dot(N,soft)+.26);
    out+=fray*cuticle*(.022+.053*spec)*float3(.71,.845,1.)*sheen;
    out+=fray*amberColor*cuticle*(grazing*fres*.218+amber*(.053+.152*spec))*(.51+.49*vis);
    if(m==4){
      float strata=N3(p*float3(8.73,33.3,83.5)+.17*N3(p*29.));
      out*=.779+.412*strata;
    }
    if(m==5)out*=float3(.91,.823,.738);
  }

  if(m==11)out+=.26*key*base*abs(dot(L,N));
  for(int i=0;i<2;i++){
   float4 li=i==0?u.light:u.light2;float3 dif=li.xyz-P;
   float3 col=li.w>0.?float3(1.,.615,.24):float3(.23,.54,1.);
   out+=direct(base,N,V,normalize(dif),col*abs(li.w)/(.31+dot(dif,dif)),spec,m==22?.65:.47);
   if(u.opt.y>1.5&&m==22){
    float nvl=saturate(dot(normalize(dif),-V)*.76+.45);
    out+=col*nvl*abs(li.w)/(.51+dot(dif,dif))*(fly?.133:.028)*(.15+.89*F);
   }
  }
  if(m==20){
   float wrap=saturate((.32+dot(L,N))*.752);
   float edge=pow(saturate(1.-nv),3.2);
   float lum=smoothstep(.014,.164,dot(base,luma));
   out+=base*float3(1.,.551,.46)*((.095+.177*wrap)*mix(.63f,1.f,vis)+edge*.126);
   out+=float3(.492,.293,.208)*(.016+.029*edge)*lum;
   out*=.913-.218*(painted?.0:a.a.z);
    if(u.opt.y==7. && !painted && u.axisA.w>0.){
      float3 d=P-u.axisA.xyz;
      float occlusion=exp(-361.*dot(d,d))*u.axisA.w;
      out*=(1.-.792*occlusion);
    }
    if(u.opt.y==7. && !painted && u.axisB.w>0.){
      float3 d=(P-u.axisB.xyz)*float3(.8,2.72,1.16);
      out*=1.-.631*exp(-138.*dot(d,d))*u.axisB.w;
    }
   out+=base*float3(.112,.104,.092);
   if(base.b>base.g*1.18 && base.b>base.r*.849)out=mix(out,out*.74+float3(dot(out,float3(.23,.65,.12)))*.285,.84);
   float back=saturate(.072-dot(L,N));
   out+=base*float3(.35,.156,.103)*back*vis;
  }
  if(m==22){
   out*=.665+.349*noise(float2(a.a.y*171.2,a.a.x*2.71));
   float3 strand=normalize((dfdx(P)*dfdy(a.a.y)-dfdy(P)*dfdx(a.a.y))+float3(1e-19));
   float3 h=normalize(V+L);float w=dot(h,strand);
   float shimmer=pow(saturate(1.-sq(w-.064)),39.f);
   float streak=noise(float2(a.a.y*162.3,sin(a.a.x*5.1)));
   out+=mix(float3(.141),base,.59)*(.254+.883*streak)*shimmer*(.156+.396*vis)*saturate(dot(L,N)+.42);
   out+=(fly?.047:.036)*key*(.48+.55*vis)*pow(saturate(1.-sq(dot(strand,normalize(V+L)))),23.f)*(.109+1.135*streak)*saturate(dot(N,L)+.245);
   out+=(fly?.028:.013)*F*keycol(u)*streak;
   out*=fly?.64:1.;
   out+=base*.146;
   float hrough=N3(p*float3(673.,752.,238.))*.72+N3(p*152.)*.28;
   out*=.694+.523*hrough;
  }
  if(u.opt.y>1.5&&m==3){
   float3 q=reflect(-V,N);
   float f=fb(q.xy*3.43+q.z*3.72);
   float edge=smoothstep(-.42,.73,q.z+f*.81);
   float curtain=pow(saturate(.5+.5*cos(q.y*8.1+q.x*3.69+f*2.)),8.);
   out+=base*(.042+.203*edge+.425*curtain+.693*pow(f,5.f))*(.51+.62*vis);
   out+=base*(1.-nv)*.133;
   out+=float3(.36,.31,.292)*smoothstep(.684,.89,f)*edge;
  }
  if(m==34)out+=base*(.21+.831*pow(1.-nv,2.46))+.052*rim*pow(1.-nv,6.);
  if(u.opt.y>1.5&&(m==22||m==20||m==34||m==3||m==33)){
   float r=u.aim.w;
   if(abs(r)>.5){
    float3 k=normalize(u.rt.xyz*r*.941+u.fw.xyz*.813+u.up.xyz*.47);
    float3 q=mix(float3(.336,.61,1.),float3(1.,.594,.263),u.aim.y);
    float wrap=saturate((dot(k,N)+.31)*.86);
    float flash=pow(saturate(dot(R,k)),81.f);
    out+=q*(.076+.46*F+flash*.418)*wrap*(m==22?(fly?1.08:.625):m==20?.552:m==3?1.42:.48);
   }
  }
  if(u.opt.y==7.){
   float back=pow(saturate(dot(L,-V)),2.11);
   out+=base*float3(.21,.624,.921)*saturate(dot(-L,N)*.41+.45)*.086;
   out+=float3(1.,.602,.236)*(F*.118+pow(saturate(dot(R,L)),33.)*.073)*vis*back;
  }
  if(u.opt.y>=5. && (m==20||m==22||m==23||m==24||m==25||m==27||m==28||m==3||m==33||m==34||m==35||m==36||m==47||m==48)){
    float3 soft=normalize(-u.fw.xyz*.81+u.up.xyz*.617+u.rt.xyz*.721);
    float3 kick=normalize(u.fw.xyz*.827+u.up.xyz*.692-u.rt.xyz*.763);
    float shell=pow(saturate(dot(N,soft)*.72+.28),2.);
    float rimEdge=pow(saturate(dot(N,kick)*.68+.32),1.8);
    float edge=pow(1.-nv,2.54);
    float hard=pow(saturate(dot(R,kick)),m==3?49.:31.);
    float fres=pow(saturate(dot(R,soft)),21.);
    float3 sunward=float3(1.,.639,.308);
    float3 blue=float3(.689,.804,1.);
    float lightMask=.551+.449*vis;
    if(m==20){
     if(painted && a.kind==31. && a.a.x>.674){
       float2 zone=float2((abs(p.x)-.061)*19.,(p.z-1.947)*24.);
       float cheek=exp(-dot(zone,zone));
       out+=base*float3(.231,.152,.078)*cheek;
     }
     float3 skinLight=mix(blue,float3(.939,.855,.737),shell);
     float mask=painted?1.:.734;
     float occl=1.-.173*saturate(.376-.762*dot(N,soft));
     float oil=pow(saturate(dot(R,soft)),41.);
     float micro=.734+.478*N3(p*416.);
     out*=occl*(painted?.923:.951);
     out+=mask*base*skinLight*(.307*shell+.0176);
     out+=mask*lightMask*micro*(blue*(.012*fres+.021*oil)+sunward*hard*.043);
     out+=mask*sunward*(.087*edge+.106*rimEdge)*rimEdge*lightMask;
     if(!painted && u.opt.y==7.){
        float caustic=pow(saturate(dot(reflect(-V,N),soft)),9.);
        float lines=N3(p*735.)*.619+N3(p*297.)*.381;
        out+=lightMask*float3(.046,.032,.02)*caustic*(.414+1.071*lines);
        out*=.899+.192*lines;
        out+=sunward*(.032+.073*edge)*rimEdge*lightMask;
     }
     if(!painted && base.g>.96*base.r && base.g>1.09*base.b){
        out*=float3(1.036,.917,.876);
        out=mix(out,float3(dot(out,luma))*.957,.113);
     }
    }else if(m==22){
     float strand=N3(p*707.);
     out*=.807+.242*strand;
     out+=sunward*(.032+.16*edge+.119*hard)*rimEdge*(.51+.63*strand)*lightMask;
    }else if(m==27){
     out=out*float3(1.128,1.126,1.108)+float3(.07,.065,.049)*shell;
     out+=sunward*rimEdge*.057;
    }else if(m==3||m==35||m==48||m==36){
     float stain=N3(p*18.9);
     float pits=smoothstep(.54,.887,N3(p*596.)*.62+stain*.38);
     out*=.724+.413*stain-.189*pits;
     out+=lightMask*(sunward*(hard*.214+rimEdge*edge*.153)+fres*.048*blue);
     if(m==3)out*=float3(1.021,1.009,.961);
    }else{
     float warp=N3(p*97.+.419*N3(p*11.));
     out*=.763+.246*warp;
     out+=sunward*rimEdge*(.116*edge+.042*hard)*lightMask;
     if(m==34)out=mix(out,float3(dot(out,luma))*.983,.114);
    }
  }
  if(m==26)out*=.43;
  if(m==48){
    float light=smoothstep(.35,.96,R.z+fb(R.xy*3.13)*.467);
    out+=float3(.092,.076,.074)*light*(.054+.941*F);
    out+=base*float3(.264,.16,.113)*(.32+light);
    out+=float3(.143,.098,.066)*pow(saturate(dot(R,normalize(u.up.xyz*.63-V*.02-u.rt.xyz*.39))),36.);
  }
  if(m==47)out+=.086*base+.011*F;
  if(m==36){
   float env=pow(saturate(dot(normalize(float3(.34,-.186,.729)),R)),4.);
   out+=base*(.181+.923*env)+float3(.071,.058,.048)*env;
  }
  if(m==27){
   float striae=fb(float2(atan2(p.x,p.z)*331.,p.y*38.));
   float stain=fb(p.zy*142.+p.x*36.);
   out=(out+base*.134)*(.581+.243*striae+.504*stain);
  }
  if(m==23||m==25||m==29){
   float sheen=pow(1.-nv,3.1);
   out+=base*sheen*(.248+.96*saturate(dot(L,N)))+.026*sheen;
  }
  if(m==28){
   float3 h=mix(R,V,.07);
   float3 ct=reflect(-V,gn);
   out+=base*(.366+1.426*pow(saturate(dot(h,skyK)),3.21)+.261*pow(1.-nv,2.));
   if(base.b>base.r*2.4&&base.b>.027){
     float3 h=normalize(float3(.66,-.279,.86));
     float f=fb(R.xz*3.56+R.y*2.16);
     float inclusion=N3(p*214.);
     float x=pow(saturate(dot(ct,h)),8.);
     out=(out*.44+base*(.63*f+inclusion*.58+.12))*float3(.88,.959,.912);
     out+=float3(.387,.554,1.)*x*(.032+.612*f);
     out+=float3(.26,.33,.45)*smoothstep(.681,.92,f);
   }
   out+=float3(.381,.556,.74)*pow(saturate(dot(ct,normalize(u.cam.xyz-P+u.up.xyz*.3))),39.);
  }
  if(m==15)out+=float3(1.,.11,.016)*smoothstep(.7,.81,N3(p*.74))*1.7;
  if(m==9)out*=.4;
 }
 if((m==0||m==3)&&P.z<.095&&P.z>-.28&&u.opt.y<.5){
  float shadow=0.;
  for(int i=0;i<3;i++){
   float2 rel=P.xy-(i==0?u.drift.xy:i==1?float2(4.17,3.54):float2(4.35,-1.04));
   float2 d=rel/float2(3.21,1.46);
   shadow+=exp(-dot(d,d)*1.121)*(i==0?(1.-smoothstep(.0,3.,u.drift.z)):.976);
   float2 toes=(abs(rel)-float2(1.6,1.14))/float2(.62,.37);
   shadow+=exp(-dot(toes,toes)*1.14)*(i==0?(1.-smoothstep(0.,.7,u.drift.z)):.66);
  }
  float2 head=(P.xy-u.axisC.xy)/float2(1.744,.72);
  shadow+=exp(-dot(head,head))*.86;
  out*=max(.184,1.-.675*shadow);
 }
 if(painted && u.opt.y>4.){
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
 if(painted && a.kind==31. && a.a.x>.695){
   float2 ab=float2(abs(a.a.x-.837),a.a.y);
   float eyes=1.-smoothstep(.49,1.,length((ab-float2(.054,.348))*float2(23.,11.61)));
   float front=saturate((-a.b.y-.070)*32.);
   out=mix(out,out*.668+float3(.017,.0185,.0145)*(.607+.693*nv),eyes*front);
 }
 if(u.opt.y==6. && m!=6 && m!=12 && m!=14){
   float nearTable=1.-smoothstep(1.741,2.563,length(P.xy));
   float lift=smoothstep(.44,1.46,P.z);
   float3 v=normalize(float3(.221,-.192,1.985)-P);
   float f=saturate(dot(v,N)*.711+.332);
   float gradient=.123+.243*nearTable+.243*lift;
   float3 temple=float3(1.,.664,.378)*(.936+.068*sin(4.27*u.opt.x+P.x)+.025*sin(11.31*u.opt.x+.6*P.y));
   out+=nearTable*base*temple*(.053+f*gradient)*(.313+.814*u.aim.z);
   out+=pow(1.-nv,3.13)*float3(.61,.843,1.)*(.078+.117*u.aim.z)*saturate(.4+N.z)*nearTable*lift;
 }
 if(u.opt.y==6. && u.effect.x>.001 && m!=6 && m!=12 && m!=14){
   float3 d=u.anchor.xyz-P;
   float s=.154+.846*saturate(dot(N,normalize(d)));
   float3 refl=reflect(-V,N);
   float glint=pow(saturate(dot(refl,normalize(d))),m==21?173.f:14.f);
   float3 spell=float3(.046,.353,1.)*(base*s*.849+.14*glint+.044*pow(1.-nv,2.31));
   out+=u.effect.x*spell*1.721/(.338+dot(d,d));
 }
 if(u.opt.y>1.5&&u.axisC.w>0.001){
  float3 line=u.axisC.xyz-P;
  float d=length(line);
  float3 tint=float3(1.,.541,.132);
  out+=u.axisC.w*tint*(.096+base)*(.00056/(.000376+sq(d)))*(.078+.922*saturate(dot(N,normalize(line))));
 }
 return float4(fog(max(0.f,out),P,-V,z,u),z);
}
vertex float4 skyVertex(uint j [[vertex_id]]){
 return float4(j==1?3.:-1.,j==2?3.:-1.,1.,1.);
}
float3 rayAt(float2 pix,constant U&u){
 float2 uv=(pix*2.-u.dims.xy)/u.dims.y;
 uv-=float2(1,-1)*2.*u.jit.xy/u.dims.y;
 return normalize(u.fw.xyz+u.cam.w*(uv.x*u.rt.xyz-uv.y*u.up.xyz));
}
fragment float4 skyFragment(float4 coord [[position]],constant U&u [[buffer(0)]]){
 float3 ray=rayAt(coord.xy,u);
 float sun=dot(ray,u.sun.xyz);float t=u.opt.x;
 int set=int(u.opt.y+.5);
 if(set==5||set==6||set==7){
   float y=saturate(ray.z+.167);float d=length(ray-u.sun.xyz);
   float h=pow(saturate(sun),5.);
   float sunbeam=saturate(sun);
   float3 zenith=set==5?float3(.031,.052,.132):float3(.056,.164,.291);
   float3 horizon=set==6?float3(.233,.36,.519):float3(.392,.56,.704);
   if(set==5)horizon=float3(.524,.237,.233);
   float3 sky=mix(horizon,zenith,sqrt(y));
   if(set==5){
    sky=mix(mix(float3(.798,.386,.214),float3(.343,.144,.274),smoothstep(-.17,.218,ray.z)),float3(.032,.031,.133),smoothstep(-.033,.68,ray.z));
    sky*=1.+.361*sunbeam;
   }
   float2 uv=ray.xy/(.183+max(0.f,ray.z))*.967;
   float w1=fb(uv*2.37+t*float2(.012,.0));
   float w2=fb(uv*6.91+1.72*w1-t*.016);
   float w3=fb(uv*16.4+w2+.423*w1+t*.001);
   float f=.64*w1+.23*w2+.13*w3;
   float clouds=smoothstep(.361,.61,f)*smoothstep(-.119,.18,ray.z);
   float3 gold=keycol(u);
   float3 vapor=mix(float3(.159,.233,.354),float3(.806,.758,.741),smoothstep(.25,.639,1.-w1)+.391*w3);
   vapor+=gold*(.215*h+pow(sunbeam,12.)*.825);
   if(set==5){
     vapor*=mix(float3(.319,.237,.469),float3(.713,.362,.358),sunbeam);
     vapor+=gold*pow(sunbeam,13.)*1.41;
     float stratus=fb(uv*float2(2.764,6.64)+t*.014);
     clouds*=.219+.598*stratus;
   }
   sky=mix(sky,vapor,clouds);
   sky+=gold*(.49*h+.372*pow(sunbeam,17.)+exp(-d*6.)*1.59+exp(-d*23.)*3.7)*(1.-.521*clouds);
   sky+=float3(1.,.833,.572)*(1.-smoothstep(.029,.033,d))*21.*(1.-.684*clouds);
   if(set==6||set==7){
    float2 angS=float2(atan2(ray.y,ray.x),ray.z);
    float limbs=fb(angS*float2(12.1,3.25))+fb(angS*67.)*.216;
    float gate=smoothstep(.33,.721,limbs);
    sky=mix(sky,float3(.144,.248,.251)+float3(.172,.186,.206)*w2,gate*.871);
    if(set==6)sky=sky*.134+float3(.019,.044,.095);else sky*=1.62;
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
    float2 n=(ray.xy-u.sun.xy)/(slope+.07);
    float strength=pow(saturate(dot(ray,u.sun.xyz)),28.);
    float2 a=float2(atan2(n.y,n.x),length(n));
    float3 radiance=float3(.093,.64,.764);
    float sw=fb(float2(a.x*14.,a.y*2.7)+.066*t);
    float ripple=fb(b*11.9+.27*k+float2(0.,.181*t));
    float bar=pow(saturate(1.-abs(ripple-.54)*9.),3.);
    float broad=smoothstep(.24,.62,k)*(.461+.989*ripple);
    float beam=.43*sw+.293*fb(float2(a.x*6.,a.y*2.61)-.19*t);
    float shafts=pow(saturate(.216+beam),2.728)*v*1.846;
    float rim=1.79*exp(-length(n)*12.);
    float gate=smoothstep(.14,.88,slope);
    c=float3(.0,.012,.036)+radiance*(.368*light+shafts+.396*broad*gate+bar*.31*v+rim);
    c+=float3(.656,1.,1.)*(.8*strength+.381*bar*gate+1.16*pow(strength,11.));
    c*=1.-.437*u.effect.y;
   }else c*=.381+1.03*q+.41*ray.z;
   return float4(c,925.);
 }
 if(u.opt.y>9.5&&u.opt.y<10.5){
   float2 f=ray.xy;float2 st=float2(atan2(f.y,f.x),ray.z);
   float2 v=(coord.xy/u.dims.xy-.5)*float2(1.7778,1.);
   float side=u.aim.w;
   float back=saturate(.46+v.x*side*1.277-v.y*.651);
   float row=fb(float2(st.x*13.+st.y*.71,st.y*1.84)+u.aim.zz);
   float k=fb(st*6.55+float2(u.aim.x,.21));
   float3 dark=float3(.002,.005,.009),glades=float3(.065,.111,.129);
   float3 c=mix(dark,glades,clamp(row*.631+.141*k+.18*back,.01f,.98f));
   float shaft=smoothstep(.4,.921,fb(float2(st.x*7.15-st.y*2.81,st.y*.922)));
   float3 hue=mix(float3(.156,.196,.243),float3(.172,.128,.118),back);
   c+=hue*(.38*k+.44*shaft);
   c*=.39+.74*smoothstep(.2,.67,row);
   c+=float3(.175,.11,.052)*pow(back,4.)*(.3+.97*k);
   for(int j=0;j<4;j++){
    float scale=8.+float(j)*3.96;
    float2 id=st*scale+float(j)*18.867;
    float2 g=floor(id);float seed=h2(g*.678);
    float2 p=fract(id)-.5+(float2(h2(g),h2(g+7.3))-.5)*.54;
    float d=length(p);
    float r=.012+.072*h2(g+4.684);
    float hd=1.-smoothstep(.73*r,1.13*r,d);
    c+=hd*pow(seed,7.1)*(.142+1.16*back)*float3(1.,.616,.262);
   }
   c*=.173+.416*back;
   float screen=0.;
   float branch=0.;
   for(int j=0;j<3;j++){
    float2 d=st*float2(7.9+j*2.2,3.67);
    float amp=smoothstep(.41,.72,fb(d*float2(1.62,1.13)+3.16*j));
    float c0=cos(j*.901+.31);
    float q=abs(fract(d.x+.48*st.y*c0+.16*sin(st.y*8.1+j)+j*.483)-.5);
    float bole=1.-smoothstep(.009,.097+.126*amp,q);
    float br=1.-smoothstep(.0,.106,abs(fract(d.x*.781+d.y*(1.726+j*.73)+.491*amp+.151*sin(d.x*2.2))-.5));
    screen+=.49*bole+.11*br+.14*amp;
    branch+=br*.18;
   }
   float dense=fb(st*24.+fb(st*14.6));float canopy=smoothstep(.327,.651,dense);
   c*=1.13-.66*saturate(screen)-.146*canopy;
   c+=float3(.72,.362,.145)*pow(back,5.1)*pow(1.-saturate(screen+.37*canopy),4.61);
   c+=float3(.019,.041,.046)*smoothstep(-.1,.6,v.y)*dense;
   c+=float3(.37,.21,.096)*smoothstep(.61,.891,dense)*pow(back,2.14);
   
   return float4(c,200.);
 }
 if(u.opt.y>1.5){
  if(u.opt.y<2.5&&u.dims.w!=128.){
    float2 v=(coord.xy/u.dims.xy-.5)*float2(1.69,1.);
    float field=fb(ray.xz*7.33+.576*ray.yy);
    float a=exp(-2.487*dot(v+float2(-.047,.086),v+float2(-.047,.086)));
    float streak=fb(ray.zx*float2(7.,4.)+field);
    float3 c=mix(float3(.0035,.006,.009),float3(.071,.104,.162),a*(.371+.447*field+.342*streak));
    c+=float3(.069,.051,.026)*smoothstep(-.27,.61,v.x)*a;
    return float4(c,950.);
  }
  float2 sp=ray.xz/(.37+abs(ray.y))+.22;
  float seed=fb(sp*4.+t*.009);
  float star=h2(floor(sp*1050.));
  float3 bg=mix(float3(.0011,.003,.009),float3(.011,.142,.213),pow(seed,3.2f)*.64);
  bg+=float3(.26,.32,.59)*step(.9985,star)*sq(saturate(.7+sin(star*364.+t*2.)*.3));
  if(u.opt.y>2.5&&u.opt.y<3.5){
   float2 v=ray.xz/max(.004f,abs(ray.y));
   float a=atan2(v.y,v.x),r=length(v);
   float den=1./(.151+r);
   float intensity=fb(float2(a*3.1+den*.45,den*.52+t*.463));
   float inter=pow(fb(float2(a*8.1-den*.46,den*2.91+t*6.77)),2.2f);
   bg+=mix(float3(.039,.133,.417),float3(.454,.043,.277),smoothstep(154.,163.,t))*(.19+intensity*1.41+inter);
   bg+=float3(.939,.617,.371)*.078*pow(den,1.44f)*(.8+inter)*smoothstep(.0,.51,ray.y);
   bg+=float3(.961,.654,.322)*exp(-r*8.84)*(1.+3.4*smoothstep(159.,163.5,t));
  }else if(u.opt.y>3.5){
   bg+=float3(.115,.038,.241)*sq(seed)*1.86;
   bg+=float3(.31,.098,.351)*exp(-length(sp-.23)*4.);
  }
  return float4(bg,952.);
 }
 float3 sky=scatter(ray,u);
 float2 p=ray.xy/(.17+max(-.08f,ray.z))*.902;
 float a=u.su.w;
 float2 wind=float2(t*.008,-t*.006);
 float f=fb(p+wind),w=fb(p*1.89+f+.32*wind),d=fb(p*6.+w+wind);
 float c=smoothstep(.365,.67,.62*f+.29*w+.09*d)*smoothstep(-.085,.25,ray.z);
 float3 cloud=mix(float3(.092,.159,.242),float3(.36,.052,.058),a);
 sky=mix(sky,cloud*(1.36-.73*w)+keycol(u)*(.42+.51*d)*(.27+pow(saturate(sun),4.f)),c);
 float sep=length(ray-u.sun.xyz);
 float corona=exp(-sep*8.)*.78+exp(-sep*22.)*1.28;
 sky+=keycol(u)*(corona+.7*pow(saturate(sun),34.f))*(1.-c*.55);
 sky+=float3(1.,.815,.482)*(1.-smoothstep(.045,.046,sep))*7.*(1.-c*.6);
 if(a>.5){
  sky+=float3(1.,.24,.05)*exp(-abs(sep-.079)*68.)*3.4;
  sky=mix(float3(.008,.003,.012),sky,smoothstep(.076,.079,sep));
 }
 if(u.grade.z>.001){
  float n=fb(13.*ray.xy+4.*ray.z+float2(.04*t,0.));
  float v=ray.z-.268-.16*ray.x-.31*(n-.47);
  float r=smoothstep(.0,.366,v+.215);
  float3 ink=float3(.049,.016,.105)+float3(.046,.048,.118)*d;
  sky=mix(sky,ink,u.grade.z*r*.96);
  sky+=float3(.519,.275,.947)*exp(-abs(v)*114.)*u.grade.z*1.212;
 }
 return float4(sky,975.);
}
struct Dust{float4 pos [[position]];float3 col;float2 uv;float kind [[flat]];};
vertex Dust moteVert(uint j [[vertex_id]],uint id [[instance_id]],constant U&u [[buffer(0)]]){
 float2 cr[6]={float2(-1,-1),float2(1,-1),float2(1,1),float2(1,1),float2(-1,1),float2(-1,-1)};
 Dust o;o.pos=float4(5,5,5,1);o.col=0;o.uv=cr[j];o.kind=0.;
 float t=u.opt.x;float3 r=r3(.7321*float(id)+42.2);float3 h=r3(.92*float(id)+85.223);float3 p,cl;float rad;
 float3 amber=float3(1.,.39,.066),whitehot=float3(1.,.781,.32);
 float3 gold=mix(amber,whitehot,h.z),blue=float3(.132,.543,1.);
 float3 env=u.anchor.xyz,focus=u.axisA.xyz;
 float bright=1.;float streak=1.;float angle=6.28*r.z+t*.45;
 int set=int(u.opt.y+.5);
 if(set>=5 && set!=10){
   float range=set==5?33.:set==8?32.:set==7?8.:set==11?12.:5.;
   p=(r-.5)*float3(2.,2.,1.3)*range+float3(0.,0.,set==5?7.:set==8?4.:2.5);
   p+=range*float3(.037*sin(1.13*t+13.1*h.y),.048*cos(t*.581+43.*h.x),.091*sin(t*.562+9.*h.y)+.014*cos(u.opt.x*3.1+h.z*42.));
   rad=(.00032+.0026*sq(h.x))*range*.26;
   cl=gold*(.113+1.89*pow(h.y,4.12))*(.74+.43*cos(t*1.781+h.y*39.1));
   if(set==7)cl*=float3(1.23,1.794,1.53);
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
   }
   if(set==8||set==11)cl=mix(blue,whitehot,.26*h.y)*(.24+2.38*sq(h.z));
   if(set==12||set==9)cl=mix(gold,blue,.92*h.y)*(.34+1.437*sq(h.z));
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
   }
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
   if(id>98)return o;
   p=u.center.xyz+(r-.5)*float3(2.2,1.81,1.4);
   p+=float3(.05*sin(t+h.x*7.),.016*cos(t*1.37+5.*h.y),.04*sin(.56*t+h.z*31.));
   rad=.00071+.0043*pow(h.z,2.6);
   cl=mix(float3(1.,.636,.184),float3(.74,1.,.818),.51*h.z)*(.146+.74*h.y);
 }else if(u.opt.y>1.5){
  if(u.opt.y>2.5&&u.opt.y<3.5){
   float a=r.x*tau;float y=r.y*168.-38.-fract(t*.472)*0.;
   float radius=2.31+13.5*r.z;
   a+=.192*t+y*.053;
   p=float3(cos(a)*radius,y,sin(a)*radius);
   cl=(r.y<.735?gold:blue)*(.63+4.*sq(h.z));
   rad=.049+.069*sq(h.y);streak=1.91;angle=a;
  }else{
   float a=r.x*tau+t*(.089+.132*floor(3.*h.y));
   float d=.061+pow(r.z,.777)*9.43;
   p=float3(cos(a)*d,(r.y-.5)*8.66,sin(a)*d);
   p.y+=sin(a*3.+r.x*11.+t*.6)*.673;
   cl=(h.y>.33?gold:blue)*(.167+3.74*sq(h.z));
   rad=.018+.055*sq(h.x);
  }
 }else if(id<2400){
  // wind blows steadily to the east
  p=fract(r+float3(-.073* t*(.4+h.y),.019*t,-.051*t*(.62+h.x)));
  p=(p-.5)*float3(34.,24.,15.)+float3(.0,.0,5.3);
  if(t>19.&&t<52.)p.x+=floor((u.cam.x+12.)/28.)*28.;
  p+=float3(.112*sin(p.z+t),.136*cos(t+.63*p.y),.44*sin(.74*t+h.z*9.)+.161*cos(p.x*1.24+t));
  rad=.012+.081*pow(h.z,6.f);
  cl=mix(float3(.59,.782,1.),float3(1.,.768,.356),h.y*.69+u.su.w*.74)*(.079+.455*sq(h.x))*(.717+.25*sin(t*3.+h.z*19.));
  if(u.opt.y>.55){p.z=6.-p.z;cl=amber*(.3+4.8*sq(h.x));streak=2.3;}
 }else if(id<6800){
  if(u.anchor.w<.0001)return o;
  float f=fract(r.x+t*(.587+.201*h.x));float ray=floor(6.*h.z);float q=f*7.+ray*3.+1.228*t;
  float3 v=float3(-.925-.8*h.z,-.7-.54*h.y,1.823+r.z*1.158);
  float3 launch=env+float3((r.y-.5)*.829,(h.y-.5)*.28,(r.y-.5)*.365+.094*h.z);
  p=launch+f*v+float3(0,0,-5.62*f*f);
  p+=f*float3(sin(q)*.334,cos(q)*.177,.28*sin(ray+f*3.));
  if(p.z<.054){
   p.z=.036+.273*abs(sin((.654-f)*19.))*max(0.f,1.-f)*h.y;
   p.x-=2.6*max(0.f,f-.717)*r.z;
  }
  float3 orb=mix(launch,focus,f);
  orb+=float3(.35*cos(q),sin(q),cos(q))*sin(pi*f)*(.318+.633*h.y);
  p=mix(p,orb,u.effect.x);
  float recoil=u.effect.w;
  if(recoil>0)p+=recoil*float3((h.y-.5)*4.,(r.x-.5)*3.,(r.z-.37)*4.);
  float macro=1.-smoothstep(1.88,6.5,length(env-u.cam.xyz));
  rad=(.016+.054*pow(h.x,4.f))*(1.-.38*macro);
  cl=gold*(1.43+6.4*sq(h.x))*(1.-.11*macro)*u.anchor.w*smoothstep(0.,.166,1.-f);
  bright=.55+.45*sq(sin(7.*t+r.y*133.));
  streak=1.23;angle=1.067+f*1.275;
 }else if(id<10300){
  if(u.axisA.w<=.0001)return o;
  float a=(r.x*2.-1.)*pi+t*(1.916+.464*floor(h.z*2.));
  float d=.211+.941*r.y;float lev=(r.z-.5)*1.621;
  float3 sphere=float3(cos(a)*d,lev, sin(a)*d);
  p=focus+rot(float2(1),a).x*0.+sphere*u.axisA.w;
  float k=fract(t*.667*h.y+r.y);
  if(h.z>.47){
   p=mix(u.axisB.xyz,focus,k)+float3(.16*cos(a),.27*cos(a),.38*sin(a))*sin(k*3.14159);
  }
  rad=.017+.074*sq(h.x);
  cl=mix(gold,blue,u.effect.y*(h.z<.67?1.:.48))*(.431+6.124*pow(h.y,3.f))*u.axisA.w;
  bright=.48+.49*sin(4.*t+r.z*33.);
 }else if(id<13000){
  float g= u.drift.w;
  if(g<.001)return o;
  float r1=(1.+g*(2.+5.*r.x));float a=r.y*tau;
  p=u.drift.xyz+float3(r1*cos(a),r1*sin(a),.144+sin(pi*g)*h.x*1.33);
  rad=.16+.364*sq(r.z);
  cl=float3(.5,.66,.766)*(.041+r.z*.036)*sin(pi*g);
 }else{
  return o;
 }
 float4 pp=project(p,u);
 float z=pp.w;
 if(z<.081)return o;
 float2 offs=o.uv;
 float bokeh=abs(u.rt.w/z-1.)*u.up.w*u.dims.y/1080.;
 float radius=rad*u.dims.y/(2.*z*u.cam.w);
 float size=clamp(max(radius,.85)+bokeh*1.61,.7,183.);
 float att=saturate(1.42*radius/size);
 if(size<1.4)att=max(.32,att);
 if(u.opt.y<1.5&&id<2400)bright*=smoothstep(.41,2.3,z)*(1.-smoothstep(15.f,31.f,z));
 if(id<10300&&bokeh>radius&&radius>1.)o.kind=1.;
 o.col=cl*bright*att*att;
 offs=rot(offs*float2(streak,1),angle);
 pp.xy+=offs*size*2.*pp.w/u.dims.xy;
 o.pos=pp;return o;
}
fragment float4 moteFrag(Dust d [[stage_in]]){
 float r=dot(d.uv,d.uv);
 float k=.192*exp(-5.4*r)+1.004*exp(-29.*r);
 if(d.kind>.5)k=.078*(1.-smoothstep(.712,.941,r))+.063*exp(-abs(r-.61)*8.);
 return float4(d.col*k,0);
}
kernel void resolve(constant U&u [[buffer(0)]],texture2d<float,access::read> src [[texture(0)]],texture2d<float,access::read_write> acc [[texture(1)]],uint2 gid [[thread_position_in_grid]]){
 float4 c=src.read(gid);if(u.jit.z>.5){
  float4 a=acc.read(gid);c.xyz=mix(a.xyz,c.xyz,1./(1.+u.jit.z));c.w=min(a.w,c.w);
 }
 acc.write(c,gid);
}
constexpr sampler lin(filter::linear,address::clamp_to_edge);
kernel void shrink(texture2d<float> src [[texture(0)]],texture2d<float,access::write> dst [[texture(1)]],uint2 gid [[thread_position_in_grid]]){
 float2 s=1./float2(dst.get_width(),dst.get_height());
 float2 uv=(float2(gid)+.5)*s;
 float4 x=src.sample(lin,uv)*4.;
 float2 d=s*.571;
 x+=src.sample(lin,uv+d)+src.sample(lin,uv-d)+src.sample(lin,uv+float2(d.x,-d.y))+src.sample(lin,uv+float2(-d.x,d.y));
 float4 result=x*.125;
 uint2 sz=uint2(src.get_width()-1,src.get_height()-1);
 uint2 st=gid*2;
 float Z00=src.read(min(sz,st)).w, Z11=src.read(min(sz,st+uint2(1,1))).w;
 float Z01=src.read(min(sz,st+uint2(0,1))).w, Z10=src.read(min(sz,st+uint2(1,0))).w;
 result.w=min(min(Z00,Z01),min(Z10,Z11));
 dst.write(result,gid);
}
float3 filmic(float3 x){
 float3 a=(x*(1.72*x+.084))/(x*(1.62*x+.63)+.153);
 return pow(saturate(a),float3(.454545));
}
kernel void develop(constant U&u [[buffer(0)]],texture2d<float> src [[texture(0)]],texture2d<float> h2x [[texture(1)]],texture2d<float> h4 [[texture(2)]],texture2d<float> h8 [[texture(3)]],texture2d<float> h16 [[texture(4)]],texture2d<float> h32 [[texture(5)]],texture2d<float,access::write> dst [[texture(6)]],uint2 gid [[thread_position_in_grid]]){
 float2 uv=(float2(gid)+.5)/u.dims.xy;
 float4 q=src.read(gid);float z=q.w;
 float2 px=1./u.dims.xy;
 float3 c=q.xyz;
 float2 v=uv-.5;
 float noisev=h2(float2(gid)+fract(u.opt.x*.712)*381.);
 float focus=u.rt.w;
 float coc=clamp(abs(focus/z-1.)*u.up.w,0.f,33.f)*u.dims.y/1080.;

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
 if(z<55.){
  float contact=0.;
  for(int i=0;i<14;i++){
   float a=i*2.4;float r=sq((float(i)+.7)/14.);
   float2 off=float2(cos(a),sin(a))*px*(1.+r*u.dims.y*.018);
   float dz=z-src.sample(lin,uv+off).w;
   float scale=max(.01f,r*z*u.cam.w*.064);
   contact+=smoothstep(.01,.47,dz/scale)*(1.-smoothstep(1.5,5.,abs(dz)/scale));
  }
  c*=1.-min(.55f,contact*.069)*(1.-smoothstep(1.18,5.94,coc));
 }
 float3 broad=h32.sample(lin,uv).xyz;
 float3 glow=h2x.sample(lin,uv).xyz*.09+h4.sample(lin,uv).xyz*.135+h8.sample(lin,uv).xyz*.165+h16.sample(lin,uv).xyz*.275+broad*.335;
 c+=.025*glow+.138*max(float3(0),glow-.61);
 c+=max(0.f,broad.x-.4)*float3(.022,.017,.011);
 if(u.opt.y>1.5&&u.axisC.w>.0){
   float4 center=project(u.axisC.xyz,u);float2 loc=(center.xy/center.w)*float2(.5,-.5)+.5;
   float2 dp=(uv-loc)*float2(1.7778,1.);
   float qd=length(dp);float k=smoothstep(-.041,.003,z-center.w);
   float ang=atan2(dp.y,dp.x);
   float v1=pow(saturate(.5+.5*sin(ang*6.)),24.);
   float n1=exp(-89.*qd)+.264*exp(-24.*qd)+.176*v1*exp(-32.*qd);
   c+=k*float3(1.53,.823,.196)*n1*u.axisC.w;
 }
 if(u.opt.y==6. && u.effect.x>.0){
    float4 center=project(u.anchor.xyz,u);float2 loc=(center.xy/center.w)*float2(.5,-.5)+.5;
    float2 dp=(uv-loc)*float2(1.7778,1.);
    float d=length(dp);float k=smoothstep(-.36,.041,z-center.w)*step(.06,center.w);
    float h=exp(-6.9*d)*.044+.086*exp(-abs(dp.y)*120.-abs(dp.x)*3.4);
    c+=k*float3(.164,.543,1.)*h*u.effect.x;
 }

 float exposure=u.fw.w;
 float falloff=1.-smoothstep(.062,.542,dot(v,v))*.479;
 c=max(c,0.f)*exposure*falloff;
 float gray0=dot(c,luma);
 float rgbMax=max(c.r,max(c.g,c.b));
 float rgbMin=min(c.r,min(c.g,c.b));
 float chroma=(rgbMax-rgbMin)/(.071+rgbMax);
 float fScene=u.opt.y;
 float skyBlue=1.-smoothstep(.015,.221,gray0);
 float lit=smoothstep(.141,.891,gray0);
 float shoulder=smoothstep(.692,2.731,gray0);
 float sat=.944-.126*chroma-.103*shoulder;
 if(fScene==2.)sat=.97;
 if(fScene==1.||fScene==3.||fScene==4.)sat-=.096;
 c=mix(float3(gray0),c,sat);
 c*=mix(float3(.896,.991,1.091),float3(1.066,1.008,.946),1.-skyBlue);
 c+=float3(.00255,.00358,.00471)*skyBlue;
 c*=1.+.091*lit;
 float3 lower=filmic(c);
 float t=dot(lower,luma);
 float3 result=lower+(.037*sin((t-.44)*4.62))*smoothstep(.022,.264,t)*(1.-smoothstep(.59,.973,t));
 result=mix(result,float3(dot(result,luma)),.127*shoulder);
 result=result*float3(.974,.976,.981)+float3(.009,.011,.015);
 // The toe remains printable in silhouette, including dark bronze in the shadow of a brow.
 result+=float3(.002,.005,.008)*(1.-smoothstep(.07,.385,t));
 float minor=(noisev-.5)*.009+(h2(float2(gid.yx)*1.416+13.15)-.5)*.005;
 c=result+minor*(.57+.43*smoothstep(.085,.441,t));
 c=mix(c,c*float3(.604,.691,1.)+float3(.061,.008,.058),u.grade.z*.706);
 c=mix(c,float3(1.,.958,.857),u.grade.y);
 c*=u.grade.x;
 dst.write(float4(saturate(c),1.),gid);
}

struct PanelParams { uint x,y,width,height; float opacity; };
kernel void printPanel(constant PanelParams& pp [[buffer(0)]], texture2d<float,access::sample> card [[texture(0)]], texture2d<float,access::read_write> dst [[texture(1)]], uint2 xy [[thread_position_in_grid]]) {
 uint2 idx=xy+uint2(pp.x,pp.y);
 if(idx.x>=dst.get_width()||idx.y>=dst.get_height())return;
 float2 uv=(float2(xy)+.5f)/float2(pp.width,pp.height);
 constexpr sampler LINEAR(coord::normalized, address::clamp_to_edge, filter::linear);
 float4 ink=card.sample(LINEAR,uv);float opacity=pp.opacity*ink.w;
 if(opacity<.000001)return;
 float4 orig=dst.read(idx);
 dst.write(float4(mix(orig.xyz,ink.xyz,opacity),1.),idx);
}
