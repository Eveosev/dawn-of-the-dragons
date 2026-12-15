from pathlib import Path
s=Path('rev2/cine.metal').read_text()
s=s.replace('vertex Vary geometry(uint vi [[vertex_id]],','vertex Vary geometry(uint vi [[vertex_id]],uint idx [[instance_id]],').replace(' o.c=a.c.xyz;',Path('hair_shader.txt').read_text()+' o.c=a.c.xyz;')
s=s.replace(' if(m==21){',Path('hair_fragment.txt').read_text()+' if(m==21){')
s=s.replace('fabrics [[texture(3)]])','fabrics [[texture(3)]],texture2d<float> clothA [[texture(4)]],texture2d<float> clothB [[texture(5)]])')
s=s.replace(' bool cloth=(m>=40 && m<=43);',''' bool drape=(m==45||m==46);
 float gownSpec=.1;
 if(drape){
    constexpr sampler cSam(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear,max_anisotropy(4));
    float3 ctex=(m==45?clothA.sample(cSam,a.a.xy,bias(-.46)).xyz:clothB.sample(cSam,a.a.xy,bias(-.46)).xyz);
    float gm=saturate((ctex.r-.118-ctex.b)*4.38)*smoothstep(.284,.636,ctex.r);
    float high=smoothstep(.223,.692,dot(ctex,luma));
    gownSpec=.046+gm*.439+high*.263;
    float3 albedo=ctex*1.142+.014;
    base*=gamut(mix(float3(.23),albedo,a.a.z));
    m=23;
 }
 bool cloth=(m>=40 && m<=43);''').replace('  N=normalize(N+detail);','''  if(drape){
    rough=.55-.32*gownSpec;
    spec=gownSpec;
    float height=pow(max(.0001,dot(base,luma)),.47);
    float3 dx=dfdx(P),dy=dfdy(P);
    float3 tx=cross(dy,N),ty=cross(N,dx);
    float det=dot(dx,tx);
    float3 grad=(tx*dfdx(height)+ty*dfdy(height))/(max(abs(det),.0000000001))*sign(det);
    detail-=grad*.000561*(1.-smoothstep(.00096,.0041,der));
  }
  N=normalize(N+detail);''')
s=s.replace('float3(.046),base,metal','float3(.037),base,metal').replace('out*=.895-.248*(painted?.0:a.a.z);','''out*=.913-.218*(painted?.0:a.a.z);
   out+=base*float3(.118,.091,.086);
   float back=saturate(.072-dot(L,N));
   out+=base*float3(.35,.156,.103)*back*vis;''')
s=s.replace('rough=m==20?.49-.127','rough=m==20?.591-.114').replace('shade=.857+dermis*.273+(pores-.5)*.143','shade=.888+dermis*.227+(pores-.5)*.106').replace('float3(.018,.061','float3(.018,.061')
s=s.replace('base*=shade;','''base*=shade;
  if(u.opt.y>1.5&&m==22){spec=.018;rough=.768;}
  if(u.opt.y>1.5&&m==3){base*=.795;rough=.317;}''')
s=s.replace('(.067+.427*edge+.55*curtain+.694*pow(f,5.f))','(.042+.203*edge+.425*curtain+.693*pow(f,5.f))')
s=s.replace('out+=base*(1.-nv)*.292;','out+=base*(1.-nv)*.133;')
s=s.replace('sclera*=.252+.31','sclera*=.181+.254')
s=s.replace('vec3(1.1','vec3(1.1')
Path('cine.metal').write_text(s)
