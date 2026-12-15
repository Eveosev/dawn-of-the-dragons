#include <metal_stdlib>
using namespace metal;
constant float pi=3.14159265, tau=6.2831853;
struct U{
 float4 dims,opt,jit;
 float4 cam,rt,up,fw;
 float4 sun,center,sr,su;
 float4 light,light2,effect,anchor,axisA,axisB,axisC,drift,grade,aim,velocity;
};
struct Vertex {float4 p,n,c,a;};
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
 Vertex a=v[vi];float3 p=(bones[int(a.p.w)]*float4(a.p.xyz,1)).xyz;
 if(a.n.w==11.){float w=u.opt.x*2.2+.7*p.y+1.6*p.x+.75*p.z;p+=a.a.x*float3(sin(w*1.2)*.105,cos(w)*.33+.073*sin(w*3.3),sin(w*1.5)*.223);}
 return p;
}
vertex float4 shadeVertex(uint vi [[vertex_id]],constant U&u [[buffer(0)]],device const Vertex*v [[buffer(1)]],device const float4x4*b [[buffer(2)]]){
 return float4(shadCoord(place(vi,u,v,b),u),1);
}
vertex Vary geometry(uint vi [[vertex_id]],constant U&u [[buffer(0)]],device const Vertex*v [[buffer(1)]],device const float4x4*b [[buffer(2)]]){
 Vertex a=v[vi];float4x4 m=b[int(a.p.w)];Vary o;
 o.p=place(vi,u,v,b);o.pos=project(o.p,u);o.n=normalize((m*float4(a.n.xyz,0)).xyz);
 o.c=a.c.xyz;o.a=a.a.xyz;o.b=a.p.xyz;o.kind=a.n.w;return o;
}
float shadowing(float3 p,float3 n,float ndl,constant U&u,depth2d<float> sm){
 float3 proj=shadCoord(p+n*(1.48-ndl)*u.center.w/u.dims.z,u);
 float2 uv=proj.xy*float2(.5,-.5)+.5;
 if(any(abs(proj.xy)>.998)||proj.z>1.||proj.z<0.)return 1.;
 constexpr sampler ss(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
 float v=0;float rad=1.75/u.dims.z;
 for(int i=0;i<9;i++){
  float a=i*2.4;float2 d=float2(cos(a),sin(a))*rad*sqrt((i+.5)*.111);
  v+=sm.sample_compare(ss,uv+d,proj.z-.000032);
 }
 return v*.111111;
}
float3 keycol(constant U&u){
 return mix(float3(1.,.608,.308),float3(.99,.161,.046),u.su.w);
}
float3 scatter(float3 ray,constant U&u){
 float d=saturate(dot(u.sun.xyz,ray));float a=u.su.w;
 float3 zenith=mix(float3(.054,.139,.238),float3(.114,.04,.127),a);
 float3 low=mix(float3(.44,.555,.599),float3(.58,.156,.094),a);
 return mix(low,zenith,smoothstep(-.2,.51,ray.z))+(pow(d,9.f)*.54+pow(d,60.f)*.48)*keycol(u);
}
float3 fog(float3 c,float3 pos,float3 ray,float dep,constant U&u){
 float a=saturate(1.-exp(-max(0.f,dep-2.5f)*u.sr.w));
 float haze=pow(saturate(dot(ray,u.sun.xyz)),13.f);
 if(u.opt.y>1.5)return mix(c,float3(.014,.034,.085),a);
 float3 mist=scatter(ray,u)*(.71+.28*haze);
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
 float3 f0=mix(float3(.074),base,metal);
 float3 ks=f0+(1.-f0)*pow(1.-saturate(dot(view,h)),5.f);
 return ((1.-.68*metal)*base*saturate(.04+.96*nl)+ks*v*saturate(nl*2.)*(1.2-.43*nv))*light;
}
float3 eye(float3 q,float3 albedo,float3 N,float3 V,float3 P,constant U&u){
 q=normalize(q);
 float2 d=q.yz;float r=length(d);float a=atan2(d.y,d.x);float irr=fb(float2(a*23.,r*7.));
 float k=fb(float2(a*62.+sin(r*12.)*.85,r*4.));
 float shape=abs(d.x)*5.8+sq(d.y*1.44);float k2=pow(1.-saturate(r),1.35);
 float3 base=albedo*(.22+1.8*k2+2.*pow(irr,2.f)+.55*k);
 base*=1.-.87*smoothstep(.56,.86,r+.075*k);
 base+=albedo*(max(.0f,1.f-abs(shape-1.17f)*2.3f)*1.28f+.2f*(1.-smoothstep(.56,.615,r)));
 base=mix(float3(.003,.006,.012),base,smoothstep(.96,1.038,shape));
 base*=smoothstep(.03,.26,q.x);
 float3 R=reflect(-V,N);
 base+=float3(.38,.58,.78)*smoothstep(.11,.65,R.z)*(.41+.14*sin(7.*R.x))+pow(saturate(dot(R,normalize(float3(.6,-.56,.58)))),98.f)*float3(.96,.914,.78)*3.1;
 base+=smoothstep(.97,1.,dot(R,u.sun.xyz))*2.*keycol(u);
 base+=exp(-sq(length(d-float2(-.23,.27)))*362.)*float3(3.2,3.6,3.9);
 return base;
}
fragment float4 material(Vary a [[stage_in]],constant U&u [[buffer(0)]],depth2d<float> sm [[texture(0)]]){
 float3 P=a.p,V=normalize(u.cam.xyz-P),L=u.sun.xyz;
 float z=dot(P-u.cam.xyz,u.fw.xyz);
 float3 N=normalize(a.n);if(dot(N,V)<0.)N=-N;
 int m=int(round(a.kind));
 float3 base=gamut(a.c);
 float3 p=a.b;float3 out;float time=u.opt.x;
 float nv=saturate(dot(N,V));
 float der=max(length(dfdx(p)),length(dfdy(p)));
 float3 gn=normalize(cross(dfdy(P),dfdx(P)));if(dot(gn,V)<0) gn=-gn;
 if(m==7){out=eye(a.a,base,N,V,P,u);}
 else if(m==6||m==12||m==14||m==17){
  float gain=m==6?2.1:m==14?9.:m==17?(.22+u.effect.x*4.8):4.3;
  out=base*gain*(.76+.24*nv);
 }else{
  float spec=0.04,rough=.71,shade=1.;
  float3 detail=float3(0);
  if(m==0||m==8||m==9||m==15){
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
   shade=.78+.21*a1+.168*a2+.11*(a3-.5)*blur;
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
   detail=(float3(a2,a3,N3(p*63.4))-.5)*(.04+blur*(m==2?.156:.241));
   rough+=.18*(a2-.5);
  }
  N=normalize(N+detail);
  float ndl=saturate(dot(N,L));
  float vis=shadowing(P,N,ndl,u,sm);
  float a=u.su.w;
  float3 ambient=mix(float3(.064,.065,.092),float3(.385,.576,.802),.5+.5*N.z);
  ambient=mix(ambient,ambient*float3(.83,.523,.911),a);
  float3 R=reflect(-V,N);
  float3 rim=mix(float3(.361,.644,1.),float3(.652,.238,1.),a);
  float3 key=keycol(u)*u.sun.w;
  float3 fillL=normalize(float3(-.66,-.39,.683));
  float3 skyK=normalize(float3(.09,.95,.33));
  base*=shade;
  out=ambient*base*(1.04-.46*spec);
  out+=direct(base,N,V,L,key,spec,rough)*vis;
  out+=direct(base,N,V,fillL,rim*.58,spec,rough)*(.58+.42*vis);
  out+=direct(base,N,V,skyK,rim*.75,spec,rough);
  float F=pow(1.-nv,3.7f);
  float env=smoothstep(-.4,.42,R.z);
  out+=(mix(float3(.027),base,spec)*(1.-F)+F)*(.088+env*.62)*rim;
  out+=key*(.2+.8*vis)*pow(saturate(dot(R,L)),23.f)*(.05+.105*spec);
  if(m==1||m==2||m==3||m==4||m==5){
   out+=(.12+.66*pow(saturate(dot(L,-V)),2.f))*F*key*(.085+.64*vis);
   if(m==5||m==4)out+=base*pow(saturate(dot(-L,V)),2.f)*(.51+.62*vis);
  }
  if(m==11)out+=.26*key*base*abs(dot(L,N));
  for(int i=0;i<2;i++){
   float4 li=i==0?u.light:u.light2;float3 dif=li.xyz-P;
   float3 col=li.w>0.?float3(1.,.422,.083):float3(.23,.54,1.);
   out+=direct(base,N,V,normalize(dif),col*abs(li.w)/(.31+dot(dif,dif)),spec,.47);
  }
  if(m==15)out+=float3(1.,.11,.016)*smoothstep(.7,.81,N3(p*.74))*1.7;
  if(m==9)out*=.4;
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
 float3 sky=scatter(ray,u);
 float2 p=ray.xy/(.17+max(-.08f,ray.z))*.902;
 float a=u.su.w;
 float2 wind=float2(t*.008,-t*.006);
 float f=fb(p+wind),w=fb(p*1.89+f+.32*wind),d=fb(p*6.+w+wind);
 float c=smoothstep(.365,.67,.62*f+.29*w+.09*d)*smoothstep(-.085,.25,ray.z);
 float3 cloud=mix(float3(.213,.278,.39),float3(.36,.052,.058),a);
 sky=mix(sky,cloud*(1.36-.73*w)+keycol(u)*(.42+.51*d)*(.27+pow(saturate(sun),4.f)),c);
 float sep=length(ray-u.sun.xyz);
 float corona=exp(-sep*8.)*.78+exp(-sep*22.)*1.28;
 sky+=keycol(u)*(corona+.7*pow(saturate(sun),34.f))*(1.-c*.55);
 sky+=float3(1.,.815,.482)*(1.-smoothstep(.045,.046,sep))*7.*(1.-c*.6);
 if(a>.5){
  sky+=float3(1.,.24,.05)*exp(-abs(sep-.079)*68.)*3.4;
  sky=mix(float3(.008,.003,.012),sky,smoothstep(.076,.079,sep));
 }
 return float4(sky,975.);
}
struct Dust{float4 pos [[position]];float3 col;float2 uv;};
vertex Dust moteVert(uint j [[vertex_id]],uint id [[instance_id]],constant U&u [[buffer(0)]]){
 Dust o;o.pos=float4(5,5,5,1);o.col=0;o.uv=0;return o;
}
fragment float4 moteFrag(Dust d [[stage_in]]){
 float r=dot(d.uv,d.uv);
 return float4(d.col*(.19*exp(-4.8*r)+exp(-25.*r)),0);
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
 c+=.085*glow+.195*max(float3(0),glow-.59);
 c+=max(0.f,broad.x-.4)*float3(.022,.017,.011);
 c*=u.fw.w*(1.-smoothstep(.085,.58,dot(v,v))*.47);
 c=mix(luma.xxx*0.+dot(c,luma),c,1.115);
 c=filmic(max(float3(0),c));
 c=c*float3(1.014,1.,.988)+float3(.007,.01,.018);
 c=(c-.5)*1.049+.5;
 c+=(noisev-.5)*.019;
 c*=u.grade.x;
 dst.write(float4(saturate(c),1.),gid);
}
