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
 o.c=a.c.xyz;o.a=((a.n.w==1.||a.n.w==2.)?a.n.xyz:a.a.xyz);o.b=a.p.xyz;o.kind=a.n.w;return o;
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
 return mix(float3(1.,.714,.462),float3(.99,.161,.046),u.su.w);
}
float3 scatter(float3 ray,constant U&u){
 float d=saturate(dot(u.sun.xyz,ray));float a=u.su.w;
 float3 zenith=mix(float3(.018,.062,.146),float3(.114,.04,.127),a);
 float3 low=mix(float3(.171,.291,.391),float3(.58,.156,.094),a);
 return mix(low,zenith,smoothstep(-.2,.51,ray.z))+(pow(d,9.f)*.54+pow(d,60.f)*.48)*keycol(u);
}
float3 fog(float3 c,float3 pos,float3 ray,float dep,constant U&u){
 float a=saturate(1.-exp(-max(0.f,dep-2.5f)*u.sr.w));
 float haze=pow(saturate(dot(ray,u.sun.xyz)),13.f);
 if(u.opt.y>1.5)return mix(c,float3(.014,.034,.085),a);
 float3 mist=scatter(ray,u)*(.469+.194*haze);
 float bank=fb(pos.xy*.061+pos.z*.021+float2(.017,-.009)*u.opt.x);
 float broken=smoothstep(-1.6,1.4,1.18+.051*dep-pos.z+6.3*(bank-.52));
 a=mix(a,.818,(1.-u.su.w)*.41*broken*smoothstep(21.,55.,dep));
 mist*=mix(float3(.791,.938,1.09),float3(1.067,.999,.9),haze);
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
 float3 f0=mix(float3(.046),base,metal);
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
  if(m==0||m==8||m==9||m==15){
   float3 tex=p*(m==8?.39:1.);
   float d=N3(tex*2.)*.46+N3(tex*9.1)*.27+N3(tex*38.)*.18+N3(tex*135.)*.09;
   N=normalize(mix(N,gn,.32));
   shade=.48+d*.94;
   float band=sin(tex.z*7.+d*6.+tex.x*1.21);
   if(m==8||m==0){
    shade*=.84+.16*band;
    float snow=smoothstep(.58,.81,N.z+d*.411-.215+P.z*.005);
    if(m==8){
      float scree=fb(float2(tex.x+.71*tex.y,tex.z*.376)*4.12);
      float ridge=abs(.5-scree)*1.94;
      base=mix(base*float3(.691,.79,.938),float3(.79,.837,.857),snow*(.87+.13*ridge));
      float3 seam=float3(p.x+.27*p.z,p.y-.18*p.z,p.z*.76);
      float shale=N3(seam*float3(2.49,1.18,.521));
      float bed=N3(seam*float3(.81,.96,3.23)+shale*.56);
      float facets=1.-smoothstep(.014,.172,abs(.48-shale));
      float channel=1.-smoothstep(.018,.146,abs(.48-bed));
      float dust=smoothstep(.33,.719,N.z+.226*shale+.31*bed-.416+.005*P.z);
      base=mix(base,float3(.614,.732,.81),dust*.61);
      shade*=.629+.657*scree+.12*shale-.223*facets-.16*channel;
      N=normalize(N+float3(shale-.5,bed-.5,scree-.5)*.322);
     }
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
  N=normalize(N+detail);
  float ndl=saturate(dot(N,L));
  float vis=shadowing(P,N,ndl,u,sm);
  float a=u.su.w;
  float3 ambient=mix(float3(.033,.032,.037),float3(.139,.203,.294),.5+.5*N.z);
  ambient=mix(ambient,ambient*float3(.83,.523,.911),a);
  float3 R=reflect(-V,N);
  float3 rim=mix(float3(.344,.613,1.),float3(.652,.238,1.),a);
  float3 key=keycol(u)*u.sun.w;
  float3 fillL=normalize(float3(-.66,-.39,.683));
  float3 skyK=normalize(float3(.09,.95,.33));
  base*=shade;
  if(m==1||m==2||m==18){float glint=smoothstep(.018,.309,dot(base,luma));spec*=.32+.68*glint;rough+=.109*(1.-glint);}
  out=ambient*base*(1.085-.431*spec);
  out+=direct(base,N,V,L,key,spec,rough)*vis;
  out+=direct(base,N,V,fillL,rim*.183,spec,rough)*(.58+.42*vis);
  out+=direct(base,N,V,skyK,rim*.41,spec,rough);
  float F=pow(1.-nv,3.7f);
  float env=smoothstep(-.4,.42,R.z);
  out+=(mix(float3(.027),base,spec)*(1.-F)+F)*(.044+env*.26)*rim;
  out+=key*(.096+.741*vis)*pow(saturate(dot(R,L)),23.f)*(.038+.071*spec);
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

  if(m==10){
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
   }
  for(int i=0;i<2;i++){
   float4 li=i==0?u.light:u.light2;float3 dif=li.xyz-P;
   float3 col=li.w>0.?float3(1.,.615,.24):float3(.23,.54,1.);
   out+=direct(base,N,V,normalize(dif),col*abs(li.w)/(.31+dot(dif,dif)),spec,.47);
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
 if(m==1||m==2||m==4||m==5){
    float tint=saturate(dot(N,u.rt.xyz)*.65+dot(N,u.up.xyz)*.61+.41);
    float line=pow(1.-nv,2.36)*tint;
    float core=pow(saturate(dot(N,normalize(-u.rt.xyz*.67+u.up.xyz*.71-u.fw.xyz*.55))),2.7);
    out+=base*(.342*core*float3(1.0,.756,.554));
    out+=line*float3(.11,.074,.038)*(.51+.49*saturate(dot(N,L)));
    out*=.878+.197*tint;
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
 float3 sky=scatter(ray,u)*float3(.736,.82,.846);
 float2 p=ray.xy/(.17+max(-.08f,ray.z))*.902;
 float a=u.su.w;
 float2 wind=float2(t*.008,-t*.006);
 float f=fb(p+wind),w=fb(p*1.89+f+.32*wind),d=fb(p*6.+w+wind);
 float c=smoothstep(.365,.67,.62*f+.29*w+.09*d)*smoothstep(-.085,.25,ray.z);
 float tendril=fb(p*7.05+.45*f+wind*.44);
 float ridge=fb(p*17.16+.51*tendril+wind*1.24);
 float3 cloud=mix(float3(.067,.133,.192),float3(.36,.052,.058),a);
 c=saturate(c*1.098+.37*(tendril-.51)+.217*(ridge-.5));
 cloud*=.789+.442*ridge;
 sky=mix(sky,cloud*(1.36-.73*w)+keycol(u)*(.326+.524*d)*(.197+pow(saturate(sun),5.f)),c);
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
 if(u.opt.y>1.5){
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
  rad=(.0128+.048*pow(h.x,4.f))*(1.-.442*macro);
  rad*=.91+.116*h.y;
  cl=mix(gold,whitehot,.17)*(1.56+6.9*sq(h.x)+17.*pow(h.z,21.))*(1.-.11*macro)*u.anchor.w*smoothstep(0.,.166,1.-f);
  bright=.55+.45*sq(sin(7.*t+r.y*133.));
  streak=1.071+.29*h.y;angle=1.067+f*1.275;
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
