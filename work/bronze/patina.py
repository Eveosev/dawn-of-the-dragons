from pathlib import Path
p=Path('cine.metal')
s=Path('pass2.metal').read_text().replace('if(u.opt.y<2.5){','if(u.opt.y<2.5&&u.dims.w!=128.){')
s=s.replace('o.c=a.c.xyz;o.a=a.a.xyz;', 'o.c=a.c.xyz;o.a=((a.n.w==1.||a.n.w==2.)?a.n.xyz:a.a.xyz);')
s=s.replace('fragment float4 material(','''// A shingle bands into the preceding row, with a fine rim and a dark, tucked-in root.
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
fragment float4 material(''')
s=s.replace('float3 base=albedo*(.048+.87*k2+2.42*pow(irr,3.1f)+.115*k);','''float mesh=fb(float2(a*19.8+sin(k*7.)*.36+irr,r*22.));
 float serration=smoothstep(.12,.773,mesh*.69+k*.31);
 float3 iris=mix(albedo*.72,albedo*float3(.19,.44,.56)+float3(.019,.034,.061),saturate(r*1.34-.36));
 float3 base=iris*(.172+1.29*k2+2.42*pow(irr,3.1f)+.115*k)*(.771+.521*serration);''')
s=s.replace('base*=smoothstep(.03,.26,q.x);','''base*=smoothstep(.03,.26,q.x);
 base*=1.-.62*smoothstep(.116,.438,d.y);
 base*=1.-.49*smoothstep(.312,.608,-d.y);
 base+=mix(albedo,float3(.684,.482,.174),.32)*.145*serration*exp(-16.*abs(shape-1.471));''')
s=s.replace('base+=exp(-sq(length(d-float2(-.23,.19)))*498.)*float3(1.4,1.6,1.9);','''base+=exp(-sq(length(d-float2(-.23,.19)))*1346.)*float3(1.13,1.39,1.75);
 base+=float3(.117,.163,.202)*pow(saturate(1.-abs(R.z-.368)*2.81),4.f)*(1.-.84*step(.368+.052*sin(12.*R.x),R.z));''')
idx=s.index('    float3 q=p*float3(9.16')
end=s.index('    if(m==1){spec=',idx)
s=s[:idx]+'''    float3 q=p*float3(14.71,19.36,22.14);q+=.113*float3(a1,a2,a3);q.y+=q.z*.38;q.x+=q.y*.184+.176*q.z;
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
''' +s[end:]
s=s.replace('(.04+blur*(m==2?.176:.249))','(.031+blur*(m==2?.127:.154))')
s=s.replace('shade*=.85+.39*streak;', '''float hew=N3(p*float3(3.,6.,57.)+a2*.433);
    float fibre=N3(p*float3(62.,109.,45.)+.386*a1);
    shade*=.804+.229*streak+.146*hew+.096*fibre;
    N=normalize(N+float3(.016,.018,.016)*(streak-.5));''')
s=s.replace('float3(.037,.033,.038)','float3(.038,.035,.04)').replace('1.03-.51*spec','1.085-.431*spec')
s=s.replace('base*=shade;','''base*=shade;
  if(m==1||m==2||m==18){float glint=smoothstep(.018,.309,dot(base,luma));spec*=.32+.68*glint;rough+=.109*(1.-glint);}''')
s=s.replace('out+=key*(.2+.8*vis)','out+=key*(.096+.741*vis)').replace('(.05+.105*spec)','(.038+.071*spec)')
p.write_text(s)
