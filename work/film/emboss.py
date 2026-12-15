from pathlib import Path
p=Path('beasts.py')
s=p.read_text().replace('   if T:L*=.722','   if T:\n    if i==3:continue\n    L*=.547').replace('  P=a+O*S','  if T:O[:,1]*=1.141;O[:,2]*=.862\n  P=a+O*S')
s=s.replace('  # swept ear, lower cheek spurs',"""  if T:
   # crescent clasps and filaments
   a0=V(-.489,.839,.078)*S; a1=V(-1.034,1.177,.099)*S
   g.tube([a0,a1,a1+V(-.471,s*.23,.216),a1+V(-.792,s*.329,.274)],[.132,.185,.079,.002],tinted if False else sc,2,n=12,q=20)
   R=rz(-s*.326)@rx(pi/2+.14*s)
   g.ring(a1,.212,.041,'edba70',3,R,n=33,m=9)
   g.ring(a1+V(-.118,s*.015,-.151),.158,.028,'d99445',3,R,n=32,m=8)
   g.tube([a1+V(-.132,.03*s,-.246),a1+V(-.221,s*.123,-.487),a1+V(-.254,s*.15,-.719)],[.031,.092,.002],'309e96',3,n=7)
   q=V([(.661,.638,.289),(.363,.792,.371),(.126,.827,.509),(-.441,.91,.738),(-.827,.951,.839)])*S
   g.tube(q,[.012,.034,.048,.026,.005],'f5c670',3,n=7,q=34)
   for j in range(3):
    A=V(-.191-.231*j,.903+.022*j,.287-.081*j)*S
    g.plate(A,V(-.401,.176*s,.06+.081*j),V(0,s,.239),.139,.087,'cc853e' if j!=1 else '85512b',2)
  if id=='Z':
   for j in range(3):
    A=V(.013-.173*j,.883,.169-.078*j)*S
    g.tube([A+V(-.061,0,.127),A+V(.013,.031*s,.032),A+V(.083,.04*s,-.117),A+V(.095,.024*s,-.243)],[.004,.018,.023,.003],'563521',0,n=8,q=15)
  if big:
   # polished, inlaid scales tracing each temple
   q=V([(.706,.575,.399),(.524,.712,.469),(.196,.763,.623),(-.231,.821,.81),(-.719,.881,.892)])*S
   g.tube(q,[.012,.036,.03,.021,.001],gilt,3,n=10,q=37)
   for j in range(4):
    a=V(-.168-j*.199,.899+j*.053,.184-j*.071)*S
    g.plate(a,V(-.334,.131*s,.123-.016*j),V(0,s,.127),.187,.128,sc if j!=0 else mid,2)
  # swept ear, lower cheek spurs""".replace('tinted if False else sc','sc'))
s=s.replace(' L=.176 if red else .861 if big else .465 if T else .69',' L=.176 if red else .861 if big else .239 if T else .69')
# narrower nose and skull taper
s=s.replace(" H=loft(g,prof,base"," if T:\n  prof=[(x,w*(1-.129*smooth(.5,1.56,x)),hi-.059*smooth(.5,1.44,x),lo) for x,w,hi,lo in prof]\n H=loft(g,prof,base")
# make sure canines connect to tissue
s=s.replace('+.59','+.59').replace("  # high lateral ridges","  # high lateral ridges")
p.write_text(s)
p=Path('dragon_body.py');s=p.read_text()
s=s.replace('   if i%3==0 and i<12:',"""   if king and i in (6,7,8):
    # three articulated collar bands along the outer edge of the throat
    phi=np.linspace(-2.926,-.218,54)
    arr=V([[xx+.109*cos(b)**2,w*cos(b)*1.177,1.388*w*sin(b)] for b in phi])
    g.tube(arr,.053 if i!=7 else .102,gilt if i==7 else mid,3,n=9)
    if i==7:
     for side in (-1,1):
      p=V(xx+.073,side*.923*w,-.854*w)
      R=ry(pi*.5)@rx(.129)
      g.orb(p,(.18,.158,.181),gilt,3,R,22,13)
      g.orb(p+V(0,side*.101,-.091),(.118,.11,.124),gem,6,R,16,11)
   if i%3==0 and i<12:""")
s=s.replace("   g.orb(b,[r*1.178,r*1.061,r*1.219],base,1,n=19,m=12)","""   g.orb(b,[r*1.163,r*1.051,r*1.133],base,1,n=19,m=12)
   for k in range(3):
    a2=b+V(.051-k*.127,s*r*.711,.027+.082*k)
    g.plate(a2,V(-.206,s*.108,.193),V(.11,s,.471),r*.627,r*.361,mid if k==1 else sc,2)
   if j==1:
    g.tube([b,b+V(.138,s*.106,.348),b+V(.097,s*.163,.638),b+V(-.312,s*.321,.848)],[r*.814,r*.561,r*.291,.002],bone,4,n=11,q=15,rib=4)""")
p.write_text(s)
p=Path('studio.py')
s=p.read_text().replace('(.37,-.63,.396),power=2.467','(.588,.58,.399),power=4.899').replace('exposure=.927','exposure=1.004').replace("U[11]=[-1.433,2.782,7.886,43.3];U[12]=[2.549,-3.17,2.,-2.877]","U[11]=[4.833,-4.2,7.886,15.73];U[12]=[-3.94,-4.183,7.,-41.773]").replace('2.368,-.495,5.504','2.177,-.495,5.615').replace('fov=28','fov=31.6').replace('(.113,-.152,.075)','(.142,-.114,.064)')
s=s.replace("p=at+V(4.35,-7.51,.56)","p=at+V(4.05 if id!='Z' else 4.75,-7.551 if id!='Z' else 7.23,.56)")
p.write_text(s)
