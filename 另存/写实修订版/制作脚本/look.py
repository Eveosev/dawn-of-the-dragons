"""Apply the same photographic response to both Metal pipelines. The originals are read-only."""
from stage import *
# Perspective footprint attenuates high frequency roughness. The tangent gradient is in world units.
scale_layer="""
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
"""
dragonlighting="""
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
"""
# Perceptual rolloff, luminance-preserving shoulder, restrained print grain, blue skylight in the toe.
grade="""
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
"""
def build(k):
 src=orig(k)/'制作资料/重渲染/cine.metal'
 p=src.read_text()
 def sub(a,b,count=1):
  nonlocal p
  if a not in p:raise ValueError((k,a))
  p=p.replace(a,b,count)
 sub('if(m==1){spec=.117;rough=.446;}\n    if(m==2){spec=.21;rough=.362;}',scale_layer)
 sub('if(m==11)out+=.26*key*base*abs(dot(L,N));',dragonlighting+'\n  if(m==11)out+=.26*key*base*abs(dot(L,N));')
 sub('.007977f/(1.f+.011f*dp)', '.0117f/(1.f+.014f*dp)')
 sub('float cov=m==2?.83:.744;', 'float cov=m==2?.773:.661;')
 sub('float3 iris=mix(albedo*.72', 'albedo=mix(albedo,dot(albedo,luma)*float3(.73,.974,1.071),.187);\n float3 iris=mix(albedo*.68')
 sub('base+=exp(-sq(length(d-float2(-.23,.19)))*1346.)*float3(1.13,1.39,1.75);', '''float2 reflection=float2(dot(R,u.rt.xyz),dot(R,u.up.xyz));
 float moisture=exp(-sq((reflection.y-.20-.088*reflection.x)*25.))*exp(-sq((reflection.x+.373)*3.18));
 base+=moisture*float3(.247,.364,.441);
 base+=float3(1.,.767,.493)*pow(saturate(dot(R,normalize(-u.fw.xyz+u.up.xyz*.376-u.rt.xyz*.371))),368.)*1.95;
 base+=float3(.049,.074,.096)*pow(1.-saturate(dot(N,V)),3.88);
 base+=exp(-sq(length(d-float2(-.23,.19)))*2314.)*float3(.41,.49,.59);''')
 # Interleaved polygonal blur. Avoid a bright sky bleeding into a near focal contour.
 if k==1:sub('for(int i=0;i<16;i++){\n   float a=i*2.4+.3;float2 d=float2(cos(a),sin(a))*sqrt((i+.5)/16.)*coc;', '''int taps=coc>10.?42:22;
  for(int i=0;i<taps;i++){
   float a=i*2.399963+.32;float2 d=float2(cos(a),sin(a))*sqrt((i+.5)/taps)*coc;''')
 else:sub('int taps=u.opt.y==10.?16:(coc>9.?46:24);','int taps=u.opt.y==10.?20:(coc>9.?52:28);')
 sub('tot+=k.xyz*weight;w+=weight;', '''weight*=mix(.076,1.,smoothstep(.38,.921,k.w/max(.001f,z)));
   weight*=1.+.33*smoothstep(.436,1.33,dot(k.xyz,luma));
   tot+=k.xyz*weight;w+=weight;''')
 sub('c+=.052*glow+.176*max(float3(0),glow-.59);','c+=.025*glow+.138*max(float3(0),glow-.61);')
 sub('c*=1.-min(.43f,contact*.054);','c*=1.-min(.49f,contact*.061);')
 j=p.index(' c*=u.fw.w*(1.-smoothstep(.085');l=p.index(' c=mix(c,c*float3(.604',j)
 p=p[:j]+grade+p[l:]
 if k==1:
  sub('rad=(.016+.054*pow(h.x,4.f))*(1.-.38*macro);','''rad=(.0128+.048*pow(h.x,4.f))*(1.-.442*macro);
  rad*=.91+.116*h.y;''')
  sub('cl=gold*(1.43+6.4*sq(h.x))','cl=mix(gold,whitehot,.17)*(1.56+6.9*sq(h.x)+17.*pow(h.z,21.))')
  sub('streak=1.23;angle=1.067+f*1.275;', 'streak=1.071+.29*h.y;angle=1.067+f*1.275;')
  sub('float a=saturate(1.-exp(-max(0.f,dep-2.5f)*u.sr.w));','float a=saturate(1.-exp(-max(0.f,dep-2.5f)*u.sr.w));')
  sub('float3 mist=scatter(ray,u)*(.63+.28*haze);','float3 mist=scatter(ray,u)*(.53+.24*haze);')
  sub('if(m==8)base=mix(base,float3(.72,.805,.868),snow);','''if(m==8){
      float scree=fb(float2(tex.x+.71*tex.y,tex.z*.376)*4.12);
      float ridge=abs(.5-scree)*1.94;
      base=mix(base*float3(.691,.79,.938),float3(.63,.731,.812),snow*(.67+.33*ridge));
      shade*=.75+.51*scree;
     }''')
 else:
  import peoplelook
  import facefinish,neck
  p=neck.blend(facefinish.portraits(peoplelook.style(p)))
 import optics
 p=optics.update(p,k)
 dest=kit(k)/'cine.metal';dest.write_text(p)
 (temp/str(k)/'cine.metal').write_text(p)
if __name__=='__main__':build(int(sys.argv[1]))
