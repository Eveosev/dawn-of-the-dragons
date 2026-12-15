from pathlib import Path
p=Path('studio.py');s=p.read_text()
s=s.replace('2.177,-.495,5.615','2.177,-.495,5.862 if id in "NR" else 5.615').replace('fov=31.6','fov=33.3 if id in "NR" else 31.6').replace('p=at+V(6.954,-18.251,2.883);fov=26.','p=at+V(7.323,-19.802,2.025);fov=26.')
s=s.replace('   frames.append','   if id=="Z" and j==0:U[7,3]=2.64\n   frames.append')
p.write_text(s)
p=Path('dragon_body.py');p.write_text(p.read_text().replace('(.118,.11,.124),gem,6,R,16,11','(.114,.109,.122),gem,19,R,19,12'))
p=Path('cine.metal');s=p.read_text().replace(' else if(m==6||',''' else if(m==19){
  float3 rc=reflect(-V,N);
  float swirl=N3(17.3*p)+.33*N3(51.*p+time*.13);
  float caustic=pow(saturate(dot(rc,normalize(float3(.11,-.32,.76)))),14.f);
  out=base*(.286+1.87*sq(nv))*(.571+.918*swirl)+float3(.127,.863,1.)*pow(saturate(dot(rc,normalize(float3(.2,.717,-.42)))),4.f);
  out+=caustic*float3(3.2,4.,4.);
  out+=float3(.19,.284,.33)*pow(1.-nv,3.f);
 }else if(m==6||''')
p.write_text(s)
