from pathlib import Path
s=Path('rev1/cine.metal').read_text()
s=s.replace('sm [[texture(0)]]){','sm [[texture(0)]],texture2d<float> fskin [[texture(1)]],texture2d<float> mskin [[texture(2)]]){',1)
s=s.replace(' float nv=saturate(dot(N,V));\n float der=', ''' bool painted=(m==30||m==31);
 float3 faceColor=float3(1.);
 float lips=.0;
 if(painted){
    constexpr sampler matSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
    faceColor=m==30?fskin.sample(matSam,a.a.xy,bias(-.33)).xyz:mskin.sample(matSam,a.a.xy,bias(-.33)).xyz;
    lips=smoothstep(.092,.267,faceColor.x-faceColor.y)*a.a.z;
    base*=gamut(mix(float3(1.),faceColor,a.a.z));
    m=20;
 }
 float nv=saturate(dot(N,V));
 float der=''')
s=s.replace('rough=m==20?.472-.147*a.a.x-.057*dermis:.333;spec=.015;', '''rough=m==20?.49-.127*(painted?lips:a.a.x)-.039*dermis:.333;spec=.016;
   if(painted){
     float height=dot(faceColor,luma);
     float3 dx=dfdx(P),dy=dfdy(P);
     float3 tx=cross(dy,N),ty=cross(N,dx);
     float det=dot(dx,tx);
     float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
     detail-=grad*.000206*a.a.z*fine;
     shade*=1.+.057*(dermis-.5);
   }''')
s=s.replace('out*=.887-.285*a.a.z;', 'out*=.895-.248*(painted?.0:a.a.z);')
Path('cine.metal').write_text(s)
