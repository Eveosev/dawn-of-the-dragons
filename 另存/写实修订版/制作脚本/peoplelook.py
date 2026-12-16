"""Patinated materials and spatial lighting for the five performers. Keep freckles and pigment anchored to the rig."""
def style(p):
 def sub(x,y):
  nonlocal p
  if x not in p:raise ValueError(x)
  p=p.replace(x,y,1)
 # The same surface follows the necklace and the smaller bracelet as they move.
 i=p.index('    float3 Q=a.a;',p.index('}else if(m==48){'))
 j=p.index('  }else if(m==33){',i)
 p=p[:i]+"""
    float3 stoneCoord=p*float3(39.,42.,32.)+.13*a.a;
    float grain=N3(stoneCoord*3.313);
    float strata=N3(stoneCoord*1.16+grain*.319);
    float bedding=N3(stoneCoord*float3(1.,1.2,2.6)+strata*.913);
    float3 vein=cells(stoneCoord*1.283+.334*strata+grain*.163);
    float crevice=1.-smoothstep(.005,.039,vein.y);
    float silicate=smoothstep(.52,.834,bedding*.584+strata*.416);
    float band=1.-smoothstep(.0,.039,abs(strata-.514));
    float3 pigment=mix(float3(.031,.027,.032),float3(.132,.105,.075),smoothstep(.289,.771,strata));
    pigment=mix(pigment,float3(.238,.224,.188),silicate);
    float value=saturate(dot(base,luma)*4.4);
    base=pigment*(.634+.83*value+.261*grain);
    base=mix(base,float3(.014,.009,.007),crevice*.847);
    base+=float3(.242,.166,.103)*(band*.46+crevice*silicate)*smoothstep(.23,.61,grain);
    N=normalize(mix(N,gn,.52));
    detail=(float3(grain,N3(p*547.),N3(p*417.))-.5)*.114;
    spec=.142+.15*strata;rough=clamp(.44+.172*crevice-.116*grain,.25f,.58f);
""" +p[j:]
 # Natural facial pigment and microrelief. Signed dFdx/dFdy maps a physical height into the tangent plane.
 sub('     shade*=1.+.057*(dermis-.5);', '''     shade*=1.+.072*(dermis-.5);
     bool orc=a.kind==31. && a.a.x>.682;
     bool grove=a.kind==30. && a.a.x<.488;
     bool elder=a.kind==31. && a.a.x<.326;
     float3 position=p*float3(904.,1054.,1017.);
     float mottling=N3(p*127.+float3(.317,.06,.029)*dermis);
     float blemish=N3(p*415.+.71*mottling);
     float pores2=N3(position*1.754+.37*blemish);
     float wrinkle=N3(p*float3(447.,343.,963.)+mottling*.646);
     float pit=smoothstep(.709,.889,pores2)*fine;
     float dry=1.-smoothstep(.0,.099,abs(blemish-.501));
     float height2=pores2*.253+blemish*.337+wrinkle*.17-.43*pit-.077*dry;
     float3 gradient=sign(det)*(tx*dfdx(height2)+ty*dfdy(height2))/max(abs(det),1.e-11f);
     detail-=gradient*(orc?.000218:elder?.000175:.000129)*fine/(1.+.000359*length(gradient));
     float variation=(mottling-.5)*.112+(blemish-.5)*.104;
     shade*=1.+variation-(orc?.276:.171)*pit;
     float eyeLine=(orc?1.957:grove?1.712:elder?1.795:a.kind==30.?1.764:1.771);
     float2 coord=float2(abs(p.x),p.z-eyeLine)/(orc?1.45:1.);
     float2 spot=(coord-float2(.043,-.035))*float2(31.,42.);
     float cheek=exp(-dot(spot,spot))*smoothstep(.027,.071,-p.y);
     float blush=saturate(.41+.123*wrinkle+.336*mottling)*cheek;
     float2 socket=(coord-float2(.036,.002))*float2(36.,53.);
     float eyesocket=exp(-dot(socket,socket))*smoothstep(.031,.064,-p.y);
     float cut=1.-smoothstep(.017,.042,abs(coord.y+.082));
     float wet=saturate(lips*cut+eyesocket*.264);
     float highlight=exp(-sq(coord.x*49.))*smoothstep(.083,.113,-p.y);
     base*=mix(float3(1.,.993,1.),float3(1.135,.877,.814),blush*.85);
     base*=1.-eyesocket*(grove?.21:.141);
     base*=1.-.089*smoothstep(.54,.711,blemish*.537+mottling*.463)*cheek;
     if(orc){
       float green=smoothstep(.97,1.136,base.g/max(.001f,base.r));
       base=mix(base,base*float3(1.068,.854,.841),.76*green+.204);
       base=mix(base,dot(base,luma)*float3(1.046,.983,.891),.151);
       float wrinkleBand=1.-smoothstep(.0,.021,abs(coord.y-.037));
       float forehead=sin(1001.*coord.y+1.8*sin(coord.x*123.)+1.62*mottling);
       shade*=1.-.123*wrinkleBand*smoothstep(.69,1.,forehead);
     }else if(grove){
       base*=float3(.963,.926,.892);
       float2 vine=coord-float2(.042,-.015);
       float dist=abs(vine.y+.003*sin(462.*vine.x)-.44*vine.x-.0014*(wrinkle-.5));
       float vein=(1.-smoothstep(.00011,.00117,dist))*smoothstep(.022,.048,coord.x)*(1.-smoothstep(.057,.071,coord.x));
       base=mix(base,base*float3(.289,.737,.423),vein*.696);
     }else if(elder)base*=float3(.981,1.029,1.01);
     else base*=float3(.916,.993,1.023);
     rough=clamp(.548+.088*(pores2-.5)-.123*wet-.062*highlight+(elder?.054:.013),.324f,.682f);
     spec=.011+.016*wet;
''')
 # Refraction in the cornea with a broad sky and a small warm source. Lower sclera contrast.
 sub('  out+=float3(.78,.86,.91)*exp(-dot(pos,pos)*916.);','''  float3 tearSource=normalize(-u.fw.xyz+u.up.xyz*.55-u.rt.xyz*.56);
  float tear=pow(saturate(dot(R,tearSource)),217.);
  float streak=exp(-sq((R.z-.337+.085*R.x)*17.))*exp(-sq((dot(R,u.rt.xyz)+.34)*3.7));
  out*=mix(float3(.907,.914,.895),float3(.894,1.032,1.044),smoothstep(.12,.66,h.y));
  out+=float3(.863,.878,.937)*tear*.438+float3(.104,.152,.186)*streak;
  out+=float3(.687,.821,.94)*exp(-dot(pos,pos)*1286.);''')
 sub('  out+=float3(.85,.661,.406)*exp(-dot(pos,pos)*1696.);','  out+=float3(.521,.413,.258)*exp(-dot(pos,pos)*2137.);')
 sub('out=mix(out,out*.523+float3(.0154,.0197,.0115)*(.607+.693*nv),eyes*front);','out=mix(out,out*.668+float3(.017,.0185,.0145)*(.607+.693*nv),eyes*front);')
 sub('float loose=pow(rnd.z,8.f);','float loose=pow(rnd.z,5.3f);')
 sub('+.0037*loose)*wave;', '+.0043*loose)*wave;')
 sub('float th=(.000034+.000061*rnd.y)', 'float th=(.000037+.000053*rnd.y)')
 sub('  out*=.51+.382*p.x;', '''  float3 halo=normalize(u.up.xyz*.642-u.rt.xyz*.874+u.fw.xyz*.781);
  float3 hv=normalize(V+halo);
  float grazing=pow(saturate(1.-sq(dot(T,hv)+.061)),61.);
  float amber=pow(saturate(dot(N,halo)*.69+.31),2.6);
  float sheen=saturate(dot(N,-u.rt.xyz)*.414+.35);
  out*=.535+.374*p.x;
  out+=float3(1.,.62,.304)*(.003+.123*grazing+.03*sheen)*(.47+.62*p.y)*amber;
  out*=float3(.938,.914,.929);''')
 # Avoid a rim on every surface: separate a large sky source, kicker and a reflected strip.
 sub('  if(m==26)out*=.43;', '''  if(u.opt.y>=5. && (m==20||m==22||m==23||m==24||m==25||m==27||m==28||m==3||m==33||m==34||m==35||m==36||m==47||m==48)){
    float3 soft=normalize(-u.fw.xyz*.81+u.up.xyz*.617+u.rt.xyz*.721);
    float3 kick=normalize(u.fw.xyz*.827+u.up.xyz*.692-u.rt.xyz*.763);
    float shell=pow(saturate(dot(N,soft)*.72+.28),2.);
    float rimEdge=pow(saturate(dot(N,kick)*.68+.32),1.8);
    float edge=pow(1.-nv,2.54);
    float hard=pow(saturate(dot(R,kick)),m==3?49.:31.);
    float fres=pow(saturate(dot(R,soft)),21.);
    float3 sunward=float3(1.,.639,.308);
    float3 blue=float3(.689,.804,1.);
    float lightMask=.551+.449*vis;
    if(m==20){
     float3 skinLight=mix(blue,float3(.939,.855,.737),shell);
     float mask=painted?1.:.734;
     float occl=1.-.173*saturate(.376-.762*dot(N,soft));
     float oil=pow(saturate(dot(R,soft)),41.);
     float micro=.734+.478*N3(p*416.);
     out*=occl*(painted?.923:.951);
     out+=mask*base*skinLight*(.307*shell+.0176);
     out+=mask*lightMask*micro*(blue*(.012*fres+.021*oil)+sunward*hard*.043);
     out+=mask*sunward*(.087*edge+.106*rimEdge)*rimEdge*lightMask;
     if(!painted && base.g>.96*base.r && base.g>1.09*base.b){
        out*=float3(1.036,.917,.876);
        out=mix(out,float3(dot(out,luma))*.957,.113);
     }
    }else if(m==22){
     float strand=N3(p*707.);
     out*=.807+.242*strand;
     out+=sunward*(.032+.16*edge+.119*hard)*rimEdge*(.51+.63*strand)*lightMask;
    }else if(m==27){
     out=out*float3(1.128,1.126,1.108)+float3(.07,.065,.049)*shell;
     out+=sunward*rimEdge*.057;
    }else if(m==3||m==35||m==48||m==36){
     float stain=N3(p*18.9);
     float pits=smoothstep(.54,.887,N3(p*596.)*.62+stain*.38);
     out*=.724+.413*stain-.189*pits;
     out+=lightMask*(sunward*(hard*.214+rimEdge*edge*.153)+fres*.048*blue);
     if(m==3)out*=float3(1.021,1.009,.961);
    }else{
     float warp=N3(p*97.+.419*N3(p*11.));
     out*=.763+.246*warp;
     out+=sunward*rimEdge*(.116*edge+.042*hard)*lightMask;
     if(m==34)out=mix(out,float3(dot(out,luma))*.983,.114);
    }
  }
  if(m==26)out*=.43;''')
 # Branches and rustling leaves recede behind the characters. Dirt gets its own moist broken facets.
 sub('   return float4(fog(max(0.f,out),P,-V,z,u),z);\n }else if(m==44)', '''   if(set==6){
    float back=smoothstep(.8,4.3,z);
    out*=mix(float3(.961,.947,.949),float3(.718,.744,.818),back);
   }
   if(set==7){
    float near=smoothstep(.63,2.54,z);
    float fleck=fb(float2(p.x+p.z*.33,p.y*.41+p.z)*.73);
    if(m==55||m==66){
     float sun=smoothstep(.41,.767,fleck);
     float outer=saturate(1.-abs(dot(V,N)));
     out*=mix(float3(.624,.718,.842),float3(.906,.886,.771),sun);
     out=mix(out,float3(dot(out,luma))*.933,.172);
     out+=float3(.19,.128,.068)*pow(outer,3.)*sun*lightShadow;
    }
    if(m!=64)out*=mix(float3(.88,.905,.957),float3(.662,.724,.791),near);
    if(m==64){
     float granule=N3(p*1391.);
     float clay=N3(p*357.);
     float scatter=N3(p*557.);
     float sheen=pow(saturate(dot(reflect(-V,N),normalize(-u.fw.xyz+u.up.xyz*.747-u.rt.xyz*.33))),23.);
     float mineral=smoothstep(.632,.86,granule*.47+.53*scatter);
     out=out*float3(1.113,1.101,1.117)*(.643+.624*clay+.371*granule);
     out+=float3(.064,.046,.025)*mineral+float3(.033,.026,.018)*sheen;
    }
   }
   return float4(fog(max(0.f,out),P,-V,z,u),z);
 }else if(m==44)''')
 sub('float3(.033,.101,.172),float3(.082,.156,.144)','float3(.027,.073,.119),float3(.058,.105,.114)')
 sub('shaft=.514*saturate(md*3.19)', 'shaft=.429*saturate(md*3.19)')
 sub('md*=.974;', 'md*=.86;')
 sub('     detail-=grad*.000382/(1.+.00062*length(grad));',"""     detail-=grad*.000492/(1.+.00057*length(grad));
     float littleLine=sin(d*1.03+.257*x+1.5*w);
     float ridge2=N3(p*721.6);
     float wrinkle2=smoothstep(.71,.91,littleLine)*palm*(.22+.78*ridge2);
     shade*=1.-hand*(.071*wrinkle2+.113*crease+.067*knuckles);
     if(green){
        base*=mix(float3(.968,.987,1.032),float3(.86,.887,.964),hand);
        base*=1.-hand*.093*smoothstep(.51,.747,large);
     }else{
        base*=mix(float3(.984,.927,.879),float3(.92,.813,.758),hand);
        base*=1.-hand*crease*float3(.067,.137,.127);
     }""")
 sub('float3(.064,.046,.025)*mineral+float3(.033,.026,.018)*sheen;',"""float3(.057,.044,.026)*mineral+float3(.028,.022,.016)*sheen;
     float upBounce=saturate(.529+.471*N.z);
     float damp=fb(float2(p.x+p.y*.67,p.z)*538.);
     float fill=.224+.76*upBounce+.233*clay;
     out+=float3(.024,.012,.006)*fill*(.4+.633*damp);
     out*=.926+.216*smoothstep(.12,.77,scatter);""")
 sub('if(m==20){\n     float3 skinLight=',"""if(m==20){
     if(painted && a.kind==31. && a.a.x>.674){
       float2 zone=float2((abs(p.x)-.061)*19.,(p.z-1.947)*24.);
       float cheek=exp(-dot(zone,zone));
       out+=base*float3(.231,.152,.078)*cheek;
     }
     float3 skinLight=""")
 return p
