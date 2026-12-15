from pathlib import Path
p=Path('dragon_body.py')
s=Path('old_body.py').read_text().replace('from beasts import *','from beasts import *\nfrom drakebio import *')
s=s.replace('(.474+.734*(1.-t)**1.611+.028*np.cos(t*6.5))','(.367+.823*(1.-t)**1.756+.026*np.cos(t*6.5))')
s=s.replace('for i,(xx,w) in enumerate(zip(x,r)):', 'if neck:chin_fan(g,id,x,r,n,under)\n for i,(xx,w) in enumerate(zip(x,r)):')
s=s.replace('  length=((.58+.336*f) if king else .467)*(1 if neck else .79*(1.-f)+.15)','  mantle(g,id,i,xx,w,f,neck,sc,mid,under)\n  length=((.42+.238*f) if king else .301)*(.834 if neck else .79*(1.-f)+.15)')
s=s.replace('if (not neck or i>0) and (i%2==0 or i>n-6):','if (not neck or i>0) and (i%2==0 or i>n-6):').replace('],bone,4,n=12,q=12,shade=True)','],dorsal(id),4,n=12,q=12,shade=True)')
s=s.replace('1.079,.91','1.04,.89').replace('.164*np.cos(ang)**2','.317*np.cos(ang)**2')
s=s.replace('if i%2==1:', 'if i%2==1 and i>6:').replace('a+V(-.443,s*.248,.568)','a+V(-.631,s*.248,.368)').replace('],bone,4,n=11,q=11,shade=True)','],dorsal(id),4,n=11,q=11,shade=True)')
s=s[:s.index('   if king and i in')]+s[s.index('  else:\n   for s in (-1,1):\n    if i%2==0:'):]
s=s.replace('for j in range(8,16):','for j in range(0,16):').replace('(.178,1.199,3.56,.88),(.947,1.202,3.639,.91)','(.178,1.291,3.712,.881),(.947,1.279,3.798,.894)').replace('[.914,.628,1.124]','[1.032,.642,1.194]')
s=s.replace('  if id==\'Z\' and s==1:', '''  if s==-1 or id!='Z':
   for k in range(5):
    for j in range(5):
     F=V(1.394-.283*j,1.39-.072*(j-2)**2+.073*sin(k*.77),2.148+.21*k-.084*j)*V(1,s,1)
     L=V(-.831,s*.048,.281-.06*k)
     facet(g,[F,F+.216*L+V(.0,s*.151,.032),F+.55*L+V(0,s*.182,.045),F+L],.231,.129,V(.131,s,.33),tone(sc if k<3 else dorsal(id),.817+.223*cos(j*k)),rows=9,bend=.325,face=.552)
  if id=='Z' and s==1:''')
s=s.replace('(.568 if front else .692) if j==0 else (.383 if j==1 else .274)','(.617 if front else .709) if j==0 else (.346 if j==1 else .23)')
s=s.replace('g.orb(a,[r,r,r*1.055],sc if j else base,1,R,n=15,m=10)','g.orb(a,[r*1.118,r*.88,r*.931],sc if j else base,1,R,n=17,m=12)').replace("g.tube([a-.091*v,a+v*.298,a+v*.687,z],[r*.86,r*1.037,r*.744,r*.7],base,1,n=16,q=11)","sinew(g,[a-.091*v,a+v*.24,a+v*.603,z],[r*.77,r*1.052,r*.798,r*.66],tone(base,1.-.066*j),n=15,q=14)")
s=s.replace('    for t in (.54,.63,.72,.87):','    for t in (.595,.697,.748):').replace('.346-.03*t,.073 if t<.8 else .041','.307-.02*t,.034 if t<.7 else .048')
s=s.replace('  b=a+V(.22,.189*f,-.004)','  b=a+V(.283,.212*f,-.004)').replace('c=b+V(.398-.062*abs(f),.081*f,-.078)','c=b+V(.412-.061*abs(f),.123*f,-.023)').replace("g.tube([c-V(.081,0,-.029),c+V(.038,.009*f,.012),c+V(.322,.053*f,-.112)],[.158,.121,.002],bone,4,n=11,q=9)", "keratin(g,[c-V(.153,0,-.041),c+V(.03,.009*f,.051),c+V(.206,.048*f,.005),c+V(.351,.088*f,-.129)],[.078,.119,.082,.002],['997044','5c4030','211d1c','110d13'],section=1.213,n=15,q=15)")
a=s.index('  g.tube([a,lerp(a,b,.352)');b=s.index(' def finger(j,t):')
s=s[:a]+'''  if not low:wingarm(g,id,j,a,b,r,s,base,sc,light,mid,dark,bone)
  else:g.tube([a,lerp(a,b,.352)+Z*.116,b],[r*1.19,r,r*.681],base,1,n=5,q=3)
'''+s[b:]
s=s.replace('4 if low else 20','4 if low else 31').replace('(.092 if j<5 else .055)','(.156 if j<5 else .078)')
s=s.replace('intensity=1.-.316*u-.235*abs(cos(pi*f))+.101*np.sin(6.*f+u*3.)','''intensity=1.188-.139*u-.42*abs(cos(pi*f))**4+.082*np.sin(6.*f+u*3.)+.036*np.sin(27.*f+u*4.)-.197*u**14''')
s=s.replace('g.tube(Q+Z*.006,(.009+.008*(index!=5))*(1.-u*.888),mid if index!=5 else sc,2,n=5)','''g.tube(Q+Z*.006,(.013+.008*(index!=5))*(1.-u*.933),tone(web,.791 if index!=5 else .718),2,n=5)''')
p.write_text(s)
