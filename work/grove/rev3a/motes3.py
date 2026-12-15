from pathlib import Path
s=Path('rev3/cine.metal').read_text().replace('float3(.076,.079,.083)','float3(.048,.06,.058)').replace('(.063+.473*p.x)*diffuse','(.006+.069*p.x)*diffuse*pow(p.y,1.6)').replace('out+=col*forward*vis','out+=col*forward*vis*mix(float3(.66,.853,.956),base,.55)').replace('.007+.286*sq(d)*sq(p.x)','.004+.154*sq(d)*sq(p.x)').replace('out*=.708+.409*p.x;','out*=.582+.383*p.x;')
s=s.replace('float3(.018,.06','float3(.018,.06').replace('float3 dark=float3(.004,.011,.019)','float3 dark=float3(.002,.005,.009)').replace('float r=.036+.128*h2','float r=.012+.072*h2').replace('pow(seed,5.67)','pow(seed,7.1)')
s=s.replace('c*=.284+.502*back;', '''c*=.173+.416*back;
   float screen=0.;
   float branch=0.;
   for(int j=0;j<3;j++){
    float2 d=st*float2(7.9+j*2.2,3.67);
    float amp=smoothstep(.41,.72,fb(d*float2(1.62,1.13)+3.16*j));
    float c0=cos(j*.901+.31);
    float q=abs(fract(d.x+.48*st.y*c0+.16*sin(st.y*8.1+j)+j*.483)-.5);
    float bole=1.-smoothstep(.009,.097+.126*amp,q);
    float br=1.-smoothstep(.0,.106,abs(fract(d.x*.781+d.y*(1.726+j*.73)+.491*amp+.151*sin(d.x*2.2))-.5));
    screen+=.49*bole+.11*br+.14*amp;
    branch+=br*.18;
   }
   float dense=fb(st*24.+fb(st*14.6));float canopy=smoothstep(.327,.651,dense);
   c*=1.13-.66*saturate(screen)-.146*canopy;
   c+=float3(.72,.362,.145)*pow(back,5.1)*pow(1.-saturate(screen+.37*canopy),4.61);
   c+=float3(.019,.041,.046)*smoothstep(-.1,.6,v.y)*dense;
   c+=float3(.37,.21,.096)*smoothstep(.61,.891,dense)*pow(back,2.14);
   ''')
s=s.replace('float2 pos=h-float2(-.134,.117)','float2 pos=h-float2(-.136,.153)').replace('float3(1.64,1.71,1.81)','float3(.97,1.1,1.25)').replace('float3(1.34,1.043,.781)','float3(.85,.661,.406)').replace('r=dist/.474','r=dist/.491')
Path('cine.metal').write_text(s)
