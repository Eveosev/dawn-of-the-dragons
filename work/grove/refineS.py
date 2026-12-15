from pathlib import Path
def patch(f,edits):
 s=Path(f).read_text()
 for search,rep in edits:
  assert search in s,search
  s=s.replace(search,rep)
 Path(f).write_text(s)
patch('people.py',[('  C=at(a,[s*33,-98,17])',"""  if a.orc:
   T('lid.'+sd,H@about(center,rx(.196*bl-.243*look[1]*(1.-bl)),off=u*V(0,-1.487*bl,-3.26*bl)))
   T('lowerlid.'+sd,H@about(center,rx(-.129*bl-.063*look[1]*(1-bl)-.031*smile*(1-bl)),off=u*V(0,-1.05*bl,.863*bl)))
  C=at(a,[s*33,-98,17])"""),("'S':3.784","'S':4.074"),(".00173;Q",".00132;Q"),("if a.orc else .126","if a.orc else .126")])
patch("shaman.py",[("2.662+5.11*low","3.897+2.84*low"),("front*1.58","front*(-1.376)"),("step(-59,-80,z)","step(-58,-87,z)"),(" Y-=bell(z,-56."," Y+=3.096*bell(z,-77.,6.781)*step(41.,16.,a)*front\n Y-=bell(z,-56."),("step(-68.,-102.,y)","step(-68.,-102.,y)"),("for j in range(410)","for j in range(0)"),("s,-106.,-75.15","s,-103.37,-73.97"),("s,-111.16,-74.16","s,-106.84,-73.96"),("V(.786*s,.823,.847)","V(.917*s,.673,.966)"),("V([[0.,8,-5.]","V([[0.,8,-5.]"),("[-1.21,.65,36.83]","[.33,-3.627,36.83]")])
patch("setshader.py",[("Path('cine.metal').write_text(src)",'''fix(' if(u.opt.y==6. && u.effect.x>.001 && m!=6',""" if(painted && a.kind==31. && a.a.x>.695){
   float2 ab=float2(abs(a.a.x-.837),a.a.y);
   float eyes=1.-smoothstep(.49,1.,length((ab-float2(.054,.348))*float2(23.,11.61)));
   float front=saturate((-a.b.y-.070)*32.);
   out=mix(out,out*.292+float3(.011,.0127,.0089)*(.607+.693*nv),eyes*front);
 }
 if(u.opt.y==6. && u.effect.x>.001 && m!=6""")
Path('cine.metal').write_text(src)''')])

