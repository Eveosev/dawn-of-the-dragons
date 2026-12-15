from pathlib import Path
s=Path('../film/cine.metal').read_text()
s=s.replace('float3(1.,.571,.274)','float3(1.,.714,.462)').replace('float3(1.,.422,.083)','float3(1.,.615,.24)').replace('1.18);\n c=filmic','1.002);\n c=filmic')
s=s.replace('float3(.38,.58,.78)*smoothstep','float3(.145,.256,.372)*smoothstep').replace('albedo*(.099+1.44*k2+3.11*pow(irr,3.1f)+.26*k)','albedo*(.048+.87*k2+2.42*pow(irr,3.1f)+.115*k)').replace('*1.18f+.16f*','*.821f+.131f*').replace('float3(3.2,3.6,3.9)','float3(1.4,1.6,1.9)').replace('9.24+sq(d.y*1.79)','8.61+sq(d.y*1.61)')
s=s.replace('float3(.074),base','float3(.046),base').replace('rough=.387','rough=.446').replace('rough=.304','rough=.362').replace('spec=.235;rough=.244','spec=.154;rough=.393')
s=s.replace('float3(12.641,14.022,17.11)','float3(9.16,13.46,16.48)').replace('q.x+=q.y*.326','q.x+=q.y*.166+.207*q.z').replace('(.51+.284*bevel+.174*edge+.089*(1.-cel.x))','(.376+.313*bevel+.245*edge+.144*(1.-cel.x))').replace(')*.085/max(.018,der*9.',')*.145/max(.027,der*10.')
s=s.replace(' if(m==11)out+=', ''' if(m==5){
   float vein=abs(sin(47.*p.x+34.*p.y+5.86*N3(p*4.83)+2.61*N3(p*6.03)));
   float trans=.23+.543*pow(saturate(dot(-L,V)),2.f)+.367*saturate(dot(-L,N));
   out+=base*float3(1.,.882,.664)*(.16+.714*trans)*(.86+.16*vein);
  }
  if(m==11)out+=''')
s=s.replace('out+=(.12+.66*pow','out+=(.083+.454*pow').replace('*.234,spec,rough)','*.183,spec,rough)')
s=s.replace('  float2 sp=ray.xz', '''  if(u.opt.y<2.5){
    float2 v=(coord.xy/u.dims.xy-.5)*float2(1.69,1.);
    float field=fb(ray.xz*7.33+.576*ray.yy);
    float a=exp(-2.487*dot(v+float2(-.047,.086),v+float2(-.047,.086)));
    float streak=fb(ray.zx*float2(7.,4.)+field);
    float3 c=mix(float3(.0035,.006,.009),float3(.071,.104,.162),a*(.371+.447*field+.342*streak));
    c+=float3(.069,.051,.026)*smoothstep(-.27,.61,v.x)*a;
    return float4(c,950.);
  }
  float2 sp=ray.xz''')
s=s.replace('float3(.048,.034,.044)','float3(.037,.033,.038)').replace('float3(.183,.257,.396)','float3(.156,.216,.32)')
Path('cine.metal').write_text(s)
