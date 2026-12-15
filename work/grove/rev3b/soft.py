from pathlib import Path
p=Path('cine.metal');s=p.read_text()
i=s.index(' float v=0;float rad=');j=s.index('\n}',i)
s=s[:i]+''' // Penumbra width from blocker separation, with stable 8-sample interleaving.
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
 return v/12.;''' + s[j:]
s=s.replace('out*=.92-.285*a.a.z;','out*=.887-.285*a.a.z;')
s=s.replace('out+=base*.146;', '''out+=base*.146;
   float hrough=N3(p*float3(673.,752.,238.))*.72+N3(p*152.)*.28;
   out*=.694+.523*hrough;''')
p.write_text(s)
