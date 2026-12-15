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
    float3 Q=a.a;
    float t=fb(Q.xy*2.24+Q.z*2.);
    float ell=atan2(length(Q.xy),Q.z);
    float ring=sin(54.*ell+4.964*t);
    float streak=noise(float2(ell*26.9+2.771*t,atan2(Q.y,Q.x)*2.08));
    float matte=smoothstep(.57,.78,t);
    float x=N3(p*299.);
    base*=float3(1.062,1.047,.894);
    base*=.711+.329*t+.246*streak+.069*ring+.319*(x-.5);
    base+=float3(.116,.063,.024)*matte;
    detail=(float3(x,N3(p*374.),N3(Q*6.416))-.5)*.073;
    spec=.186;rough=.394;
  }else if(m==33){
