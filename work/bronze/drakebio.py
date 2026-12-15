from adult import *
def dorsal(id):
 return {'T':'676043','N':'4d533b','Z':'51513c','D':'393847','R':'56262b'}[id]
def chin_fan(g,id,X,r,n,under):
 # Pleated and rippled throat web carried by twelve neck bones
 col=under if id!='R' else 'a76344'
 coords=[];cols=[];js=[]
 for i in range(1,n):
  x=X[i];h=r[i]
  t=(i-1)/(n-2)
  u=np.linspace(0,1,12)
  pend=.096+.659*max(0.,sin(pi*t))**.966*(1.-.463*t)
  pend*=.762 if id in 'TR' else .916 if id=='Z' else 1.
  z=-h*1.163-(pend+.14*(i%2))*u
  coords.append(np.stack([x-.326*u,.063*np.sin(i*1.389)*u,z],1))
  cols.append(mixc(col,'eee0b7' if id not in 'RD' else col,u)*(.64+.31*(i%2)))
  js.append([g.bindex('neck'+str(i))]*len(u))
  if i%2==1 and i!=n-1:
   g.bone('neck'+str(i))
   p=coords[-1]
   g.tube(p,.063*(1.-u*.821),tone(col,.816),1,n=6)
   keratin(g,[p[-3],p[-1],p[-1]+V(-.173,0,-.153)],[.029,.059,.001],['775134','65523e','35232a'],q=8,n=7)
 g.grid(V(coords),V(cols),5,False,bone=np.array(js))
def mantle(g,id,i,xx,w,f,neck,sc,mid,under):
 sig=-1. if neck else 1.
 patina=dorsal(id)
 rng=random.Random(i+5932)
 k=(.787 if id=='Z' else .957 if id in 'ND' else .841)
 if neck:
  # Every plate is bound to its own link, with a bevel under the trailing edge
  for j in range(9):
   a=pi/2+(.395*(j-4)+.17*(i%2))
   c,s=cos(a),sin(a)
   b=V(xx,w*c*.994,w*s*1.148)
   r=V(.0,c,s)
   u=V(.0,-s,c)
   d=V(-.313,.061*c,.064*s)
   cc=patina if s>.833 else sc if s>.279 else mid
   cheek_scale(g,b,d,u,r,w*.294,h=.106*w+.013,col=tone(cc,rng.uniform(.732,1.23)),ang=.66*j)
  for j in range(8):
   a=pi/2+.38*(j-3.5)
   c,s=cos(a),sin(a)
   b=V(xx+.116,w*c*1.016,w*s*1.163)
   r=V(0,c,s)
   u=V(0,-s,c)
   d=V(-.336,.056*c,.077*s)
   cheek_scale(g,b,d,u,r,.154*w,.076*w,tone(sc if s<.69 else patina,rng.uniform(.85,1.177)))
  if i%2==0 and i>0:
   d=V(xx,0,w*1.104)
   facet(g,[d+V(.162,0,-.086),d+V(-.034,0,.071),d+V(-.283,0,.124),d+V(-.567,0,.223)],.431*w+.036,.226,Z,tone(patina,1.038),rows=11,bend=.267,face=.427)
   keratin(g,[d-Z*.089,d+V(-.119,0,.191),d+V(-.29,0,.354),d+V(-.63,0,.434)],[.094,.155,.121,.003],[patina,tone(patina,1.37),tone(patina,.71)],q=15,n=12,section=1.209)
  if i%2:
   for j in (-1,1):
    a=V(xx,j*w*.71,w*.807)
    facet(g,[a+X*.174,a+V(-.019,j*.076,.028),a+V(-.252,j*.133,.153),a+V(-.48,j*.187,.231)],w*.216+.077,.128,V(.0,j*.668,.806),tone(patina,.93+j*.061),rows=9,bend=.361)
 else:
  if i%2==0 or i<7:
   for j in (-1,1):
    a=V(xx,j*w*.737,w*.721)
    b=V(.458+.13*w,j*.194*w,.117*w)
    facet(g,[a-b*.329,a+.084*b,a+.4*b+Z*.11*w,a+b],w*.436,.14*w,V(.0,j*.737,.687),tone(patina,1.104),rows=8,bend=.272)
  if i>nTail-6:
   h=(1.-abs((i-(nTail-3))/3.))*.555+.426
   for j in range(7):
    a=j*pi/3.5;c,s=cos(a),sin(a)
    b=V(xx,c*w*.95,s*w*.95)
    v=V(.438,c*h*.331,s*h*.331)
    keratin(g,[b-v*.237,b+v*.346,b+v*.748,b+v*1.38],[.043,.142*h,.093*h,.001],[sc,mid,patina],q=10,n=7)
nTail=26

def wingarm(g,id,j,a,b,r,s,base,sc,light,mid,dark,bone):
 S=V(1,s,1);D=b-a
 # replace the spherical wrist with a continuous bent carpus, tendons and a true alula claw
 if j==0:
  path=[a-.099*D,a+.134*D+Z*.11,a+.446*D+Z*.166,a+.781*D+Z*.113,b,b+.12*D+Z*.076]
  radial=[(.173,.19),(.393,.472),(.403,.384),(.292,.278),(.261,.243),(.036,.073)]
 else:
  path=[a-D*.065,a+.042*D,a+D*.263+Z*.091,a+D*.628+Z*.143,b-D*.117+Z*.061,b,b+V(-.076,s*.236,.117)]
  radial=[(.021,.078),(.247,.27),(.262,.262),(.191,.22),(.178,.172),(.194,.244),(.072,.101)]
 sinew(g,path,radial,tone(base,.914),n=19,q=32,facet=.675)
 for k in range(2):
  ray=V(.049*(1-2*k),.035*s,.086)
  offset=unit(np.cross(D,Z))*(.11-.181*k)
  p=V(path)[1:-1]+offset+ray
  sinew(g,p,np.linspace(.123,.059,len(p)),sc,q=14,n=11)
 for i in range(10 if j else 6):
  u=(i+.17)/(10. if j else 6.)
  p=lerp(a,b,u)+(Z*((.169 if j else .257)+.177*sin(pi*u)))
  for l in (-1,1):
   F=unit(D);O=unit(np.cross(F,Z))*l
   C=p+O*r*.359-Z*.071
   v=.523*F+O*.06+Z*(.08-.11*u)
   facet(g,[C-.121*F,C+.211*v,C+.54*v+Z*.077,C+v],r*.764,r*.411,O*.67+Z*.81,tone(mid if i%4==0 else sc,.79+.195*cos(i*1.49)),rows=8,bend=.287)
 if j==1:
  # asymmetrical leading claw; lit upper edges and shadowed hoof
  Q=V([[-.37,-.306,-.097],[-.066,-.035,.041],[.153,.132,.162],[.322,.294,.473],[.257,.422,.608],[.146,.426,.675]])*S+b
  sinew(g,Q,[(.082,.078),(.195,.234),(.161,.181),(.119,.144),(.081,.091),(.032,.019)],base,facet=.657,n=17,q=28)
  keratin(g,Q[-3]+V([[-.013,-.039,-.037],[-.016,-.003,.083],[-.119,.057,.16],[-.335,.119,.221],[-.597,.16,.172]])*S,[.116,.129,.099,.053,.002],['86644a','43362b','201e21','160e15'],q=22,n=14)
  for l in range(3):
   a1=b+V(-.342-l*.128,-s*.281,-.04)
   facet(g,[a1,a1+V(.16,s*.086,.136),a1+V(.429,s*.312,.192),a1+V(.512,s*.581,.246)],.16,.122,V(-.32,s,.51),tone(sc,.76+.09*l),rows=13,face=.26)
 else:
  keratin(g,[b+V(.087,-s*.063,-.137),b+V(-.063,s*.045,.016),b+V(-.321,s*.163,.161),b+V(-.664,s*.34,.184)],[.123,.173,.087,.001],[base,dark,bone],n=12,q=17)
