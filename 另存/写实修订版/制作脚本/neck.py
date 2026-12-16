"""Painted face and unpainted clavicle share a shading path across the neck."""
def blend(p):
 marker=' bool painted=(m==30||m==31);'
 assert p.count(marker)==1
 p=p.replace(marker,''' bool clavicle=(m==20 && abs(p.x)<.194 && p.z>1.246 && p.z<1.56 && a.c.b>a.c.g*1.055 && a.c.b>a.c.r*.891);
 if(clavicle){
   // The body has no facial atlas. A zero mask gives it the same light response, with vertex pigment only.
   a.a=float3(.241,.926,0.);a.kind=30.;m=30;
 }
 bool painted=(m==30||m==31);''')
 p=p.replace('if(a.a.x<.5 && m==30)base*=float3(.963,1.121,.97);','''if(a.a.x<.5 && m==30){
       float w=smoothstep(1.49,1.61,p.z);
       base*=mix(float3(.926,.876,.914),float3(.963,1.121,.97),w);
    }''')
 marker='     shade*=1.+.072*(dermis-.5);'
 p=p.replace(marker,'''     shade*=1.+.072*(dermis-.5);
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
     }''')
 return p
