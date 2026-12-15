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
   float loose=pow(rnd.z,8.f);
   float weight=smoothstep(.0,.12,t)*(1.-smoothstep(.8,1.1,t));
   float wave=sin(seed*.531+t*(8.4+8.*rnd.y));
   float d=sin(theta)*rad+(.00031+.0037*loose)*wave;
   float dz=cos(theta)*rad+.00048*wave+loose*(.0027+.0091*weight+.0021*wave);
   float3 pp=o.p+o.n*dz+S*d;
   float3 ray=normalize(pp-u.cam.xyz);
   float3 side=normalize(cross(ray,T));
   float th=(.000034+.000061*rnd.y)*(1.-.91*smoothstep(.76,1.01,t));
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
 float3 iris=mix(albedo*.72,albedo*float3(.19,.44,.56)+float3(.019,.034,.061),saturate(r*1.34-.36));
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
 base+=exp(-sq(length(d-float2(-.23,.19)))*1346.)*float3(1.13,1.39,1.75);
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
fragment float4 material(Vary a [[stage_in]],constant U&u [[buffer(0)]],depth2d<float> sm [[texture(0)]],texture2d<float> fskin [[texture(1)]],texture2d<float> mskin [[texture(2)]],texture2d<float> fabrics [[texture(3)]],texture2d<float> clothA [[texture(4)]],texture2d<float> clothB [[texture(5)]]){
 float3 P=a.p,V=normalize(u.cam.xyz-P),L=u.sun.xyz;
 float z=dot(P-u.cam.xyz,u.fw.xyz);
 float3 N=normalize(a.n);if(dot(N,V)<0.)N=-N;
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
 bool painted=(m==30||m==31);
 float3 faceColor=float3(1.);
 float lips=.0;
 if(painted){
    constexpr sampler matSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
    faceColor=m==30?fskin.sample(matSam,a.a.xy,bias(-.33)).xyz:mskin.sample(matSam,a.a.xy,bias(-.33)).xyz;
    lips=smoothstep(.092,.267,faceColor.x-faceColor.y)*a.a.z;
    base*=gamut(mix(float3(1.),faceColor,a.a.z));
    if(a.a.x<.5 && m==30)base*=float3(.963,1.121,.97);
    m=20;
 }
 float nv=saturate(dot(N,V));
 float der=max(length(dfdx(p)),length(dfdy(p)));
 float3 gn=normalize(cross(dfdy(P),dfdx(P)));if(dot(gn,V)<0) gn=-gn;
 if(m==44){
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
  out*=.51+.382*p.x;
 }else
 if(m==21){
  float3 q=normalize(a.a);float2 h=q.xz;
  float dist=length(h),r=dist/.512;
  float ang=atan2(h.y,h.x);
  float fib=fb(float2(ang*37.+.81*cos(r*8.),r*3.1));
  float filaments=fb(float2(ang*92.+.7*sin(ang*25.-r*7.),r*6.));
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
  out+=float3(.78,.86,.91)*exp(-dot(pos,pos)*916.);
  pos=h-float2(-.045,.096);
  out+=float3(.85,.661,.406)*exp(-dot(pos,pos)*1696.);
  out+=float3(.011,.014,.017)*exp(-sq((h.y-.121+.24*h.x*h.x)*12.));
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
  if(m==33){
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
   if(painted){
     float height=dot(faceColor,luma);
     float3 dx=dfdx(P),dy=dfdy(P);
     float3 tx=cross(dy,N),ty=cross(N,dx);
     float det=dot(dx,tx);
     float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
     detail-=grad*.000103*a.a.z*fine;
     shade*=1.+.057*(dermis-.5);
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
    float cov=m==2?.83:.744;
    float relief=mix(micro,mid.y*(.863+.247*mid.z),cov);
    float hgt=.19*bevel+.124*edge-cel.x*.093+crest*.78;
    float2 dv=float2(dfdx(hgt),dfdy(hgt));
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tangent=cross(dy,N),bitangent=cross(N,dx);
    float det=dot(dx,tangent);
    float3 grad=sign(det)*(dv.x*tangent+dv.y*bitangent)/max(.000000003f,abs(det));
    float dp=length(grad);
    float3 ns=normalize(N-grad*(.007977f/(1.f+.011f*dp)));
    N=normalize(mix(N,ns,blend*.946));
    float erosion=N3(p*float3(2.6,3.17,3.67)+.081*a2);
    float stain=smoothstep(.476,.939,erosion*a1*.652+erosion*.577+a2*.174);
    base=mix(base,base*float3(.553,.821,.741),.446*stain);
    shade*=mix(.958,relief*(.839+.191*micro),blend);
    if(m==1){spec=.117;rough=.446;}
    if(m==2){spec=.21;rough=.362;}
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
  if(m==26)out*=.43;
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
 if(u.opt.y>9.5&&u.opt.y<10.5){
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
 dst.write(x*.125,gid);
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
 if(coc>.66){
  float3 tot=c;float w=1.;
  for(int i=0;i<16;i++){
   float a=i*2.4+.3;float2 d=float2(cos(a),sin(a))*sqrt((i+.5)/16.)*coc;
   float4 k=src.sample(lin,uv+d*px);
   float weight=smoothstep(.03,.43,abs(focus/k.w-1.)+.34*min(1.f,k.w/z));
   tot+=k.xyz*weight;w+=weight;
  }
  c=tot/w;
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
  c*=1.-min(.43f,contact*.054);
 }
 float3 broad=h32.sample(lin,uv).xyz;
 float3 glow=h2x.sample(lin,uv).xyz*.09+h4.sample(lin,uv).xyz*.135+h8.sample(lin,uv).xyz*.165+h16.sample(lin,uv).xyz*.275+broad*.335;
 c+=.052*glow+.176*max(float3(0),glow-.59);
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
 c*=u.fw.w*(1.-smoothstep(.085,.58,dot(v,v))*.605);
 c=mix(luma.xxx*0.+dot(c,luma),c,u.opt.y>1.5?.893:1.002);
 if(u.opt.y>1.5){
  c=c*float3(.981,1.,1.016)+float3(.004,.006,.0081);
  c=c*.838+.183*(c*c)/(c+.136);
 }
 c=filmic(max(float3(0),c));
 c=c*float3(1.014,1.,.988)+float3(.007,.01,.018);
 c=(c-.5)*1.049+.5;
 c+=(noisev-.5)*.019;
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
