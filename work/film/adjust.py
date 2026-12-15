from pathlib import Path
def edit(path,*items):
 p=Path(path);s=p.read_text()
 for a,b in items:
  assert a in s,a;s=s.replace(a,b)
 p.write_text(s)
edit('blocking.py',("a1=smooth(21,22,t)","a1=smooth(19.4,20.44,t)"))
edit('movement.py',("if name=='neck' and Q[j,0]<.28:YY[j]=unit(Y-Q[j]*Q[j,1])","if name=='neck' and Q[j,0]<.58:YY[j]=unit(lerp(unit(Y-Q[j]*Q[j,1]),YY[j],smooth(.089,.58,Q[j,0])))"))
edit('lens.py',(" if aid=='de':"," if j==4:at=lerp(at,P+V(-.772,.039,.42),.655*smooth(29.4,34.38,t)+.14)\n if aid=='de':"),
("(-18.,3.812,12.899),(-9.,8.,5.34),(-.51,28.,12.86),(-1.,27.,8.317),38.,41.","(-18.,3.812,12.899),(-10.1,8.,7.34),(-9.8,28.,18.16),(-5.6,28.,12.317),40.,34."),
("(-.816,-5.471,-.305),(.922,-4.615,-.039)","(-.321,-5.347,-.114),(1.109,-4.533,-.021)"),
("if 111.99<t<120.25:strength*=.625","if 111.99<t<120.25:strength*=.613"))
edit('beasts.py',
("'b47531','ad6929','dc963d','f8ce79'","'c58b3b','bb7931','ebb14e','ffde91'"),
("'bc8447','edae4a'","'c79956','f3bd58'"),
("'ac582a','b9682d','d18237','f2b965'","'b96a2f','c07934','dd933a','f9c675'"),
("'d39753','cf7d29'","'d8a260','e68d36'"),
("   L=(.125 if i in (0,4,6)","   g.orb(a+V(.0,.003*s,.032),(.106,.107,.074),'461f20',0,n=11,m=8)\n   L=(.146 if i in (0,4,6)"),
("[.031,.072,.063,.001],tusk,4,n=7,q=6","[.027,.068,.052,.001],tusk,4,n=13,q=9"),
("(.652,0,-.14),(1.214,.496,.087)","(.652,0,-.124),(1.214,.501,.114)"),
("  for j in range(3):\n   q=V([(.433","  for j in range(3):\n   q=V([(.433"))
edit('cine.metal',
('rad=.017+.065*pow(h.x,4.f);','float macro=1.-smoothstep(1.88,6.5,length(env-u.cam.xyz));\n  rad=(.016+.054*pow(h.x,4.f))*(1.-.38*macro);'),
('cl=gold*(1.54+6.*sq(h.x))','cl=gold*(1.43+6.4*sq(h.x))*(1.-.11*macro)'),
("float k=.191*exp(-5.2*r)+.998*exp(-28.*r);","float k=.192*exp(-5.4*r)+1.004*exp(-29.*r);"))
