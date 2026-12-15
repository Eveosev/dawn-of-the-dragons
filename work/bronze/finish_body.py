from pathlib import Path
p=Path('dragon_body.py')
s=Path('body3.py').read_text().replace('from drakebio import *','from drakebio import *\nfrom muscle import limb,layered')
s=s[:s.index('def leg(g,id,side,front):')]+'def leg(g,id,side,front):\n limb(g,id,side,front,legs,pal)\n'+s[s.index('# articulated wing'):]
s=s.replace('g.orb([.878,s*.828,2.436],[1.032,.642,1.194],base,1,ry(-.224),20,17)','''sinew(g,V([[1.164,.474,3.673],[1.062,.808,3.412],[.945,.909,3.105],[.791,.882,2.719],[.764,.942,2.078],[.729,.847,1.697],[.803,.625,1.384],[.931,.464,1.213]])*V(1,s,1),[(.11,.181),(.384,.543),(.556,.77),(.642,.998),(.647,.958),(.493,.717),(.192,.468),(.061,.09)],base,q=32,n=27,facet=.811)''')
s=s[:s.index('  for j in range(3):\n   a=V(1.226-j*.222')]+'''  if s==-1 or id!='Z':
   for k in range(6):
    for j in range(5):
     angle=-.78+.356*j
     radius=.633*(1.-.066*abs(k-3.))
     normal=V(sin(angle),s*cos(angle),.083*(k-2))
     center=V(.937-.047*(4-k),s*.907,1.921+.261*k)
     cod=V(sin(angle)*1.033,s*cos(angle)*radius,.0)
     pos=center+cod
     D=V(-.147,-.026*s,-.338)+V(-cos(angle),s*sin(angle),.0)*.322
     layered(g,pos-.25*D,pos+D,.221,.126,normal,tone(sc if k<3 or j==4 else dorsal(id),.89+.168*cos(j*1.774+k)))
''' + s[s.index("  if id=='Z' and s==1:"):]
s=s.replace('xx+.317*np.cos(ang)**2','xx+.31*np.cos(ang)**2+.07*cos(i*.347)*np.cos(ang*2.2)').replace('np.sin(ang)*q*1.15','np.sin(ang)*q*1.157')
p.write_text(s)
