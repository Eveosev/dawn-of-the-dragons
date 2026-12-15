from pathlib import Path
p=Path('hands.py');s=p.read_text()
i=s.index('  baseN=');j=s.index(' # symbolic',i)
s=s[:i]+'''  # On-surface fingertip masks are bound with the same skin as the last joint.
  w2=6.25 if j==0 else 4.52 if j==4 else 5.87
  dv=v[sl]-center
  nails=step(1.37,.779,((dv@w)/w2)**2+((dv@d)/7.91)**2)*step(1.,5.,dv@nr)
  colorN=rgb('aba477' if a.orc else 'd7a282' if a.k=='N' else 'd9a590' if not a.fem else 'af7169' if a.k=='A' else 'cbacbf')
  data[sl,8:11]=paint(data[sl,8:11],colorN,nails*.884)
  data[sl,12]=nails*.526
''' + s[j:]
s=s.replace('if (side==\'L\' and a.k in \'ANK\') or (side==\'R\' and a.fem):','if side=="L" and a.k in "ANKY":')
s=s.replace("V([-sgn*width,1.16","V([-sgn*width,1.16")
p.write_text(s)
p=Path('drape.py');s=p.read_text()
s=s.replace('mix(E,W,.941),W,mix(E,W,1.044)','mix(E,W,.889),mix(E,W,.921),mix(E,W,.936)')
s=s.replace('mix(E,W,.926),mix(E,W,.986),mix(E,W,1.05)','mix(E,W,.888),mix(E,W,.928),mix(E,W,.956)')
s=s.replace('P=weave(g,[mix(E,W,.77)','P=weave(g,[mix(E,W,.77)').replace('(.053 if a.fem','(.056 if a.fem')
s=s.replace(' # dome built',''' # Wrapped transition in front of the hard bracer. Joint is inside the soft cuff.
 g.bone(hand)
 hscale=a.handscale
 g.orb(W+Z*.018*hscale,V(.0266,.035,.041)*hscale,a.skin,20,n=23,m=11)
 g.ring(W+Z*.0182*hscale,V(.029,.034)*hscale,.005*hscale,'6b563d' if a.orc else a.silk,24,n=30,m=7)
 # dome built''')
s=s.replace("g.v[-1][:,8:11]*=(.864","g.v[-1][:,8:11]*=(.864")
s=s.replace('from emblems import couture,fronds',"""def seatedLayer(g,a):
 # Transfer the mantle's box pleats onto a fully cut cloth surface over bent knees.
 if a.k not in 'YS':return
 u=1. if a.fem else 1.229
 v=.404 if a.fem else .488
 base=V([0,-.138*u,v*.944])
 g.joint('lap',base,'hip',.058,-Y)
 w=a.sw/a.scale;D=a.depth/a.scale
 prof=V([[.151,.151,.141,-.006],[.116,.166,.164,-.016],[.107,.263,.246,-.12],[.131,.36,.291,-.167],[.105,.407,.331,-.183],[.022,.45,.339,-.193],[-.056,.458,.344,-.191],[-.123,.439,.341,-.195],[-.215,.384,.323,-.164],[-.274,.328,.309,-.133]])
 if not a.fem:prof[0:2,1:3]*=1.278
 def f(p,ang,t):
  p[:,:,2]+=u*((.031*np.sin(ang*9.4)+.038)*np.sin(pi*t)**2-.061*np.maximum(.0,np.cos(ang))**9*np.sin(pi*t)**3)
  p[:,:,2]+=.062*u*bell(abs(np.sin(ang)),.681,.34)*np.sin(pi*t)**3
  return p
 P=lathe(g,[0,0,v],prof*u,a.coat if a.orc else a.silk,25,fold=.011,n=102,q=32,twist=.146,flutes=24,mod=f)
 for i in [1,25,27,30]:lineTrim(g,P[i],a.silk if a.orc else a.gold,.0032*u,True)
 for i in [-8,-7,7,8]:
  g.tube(P[:,i,:]+V([0,-.002,.004]),.0021*u,a.silk if a.orc else a.gold,3,n=6)
from emblems import couture,fronds""")
s=s.replace('legs(g,a);mantle(g,a)','legs(g,a);mantle(g,a);seatedLayer(g,a)')
p.write_text(s)
p=Path('motion.py');s=p.read_text()
s=s.replace(" w=mx(wr-R@W,R)",""" twist=minimal(R@(W-E),wr-elbow)@R
 f=mx(elbow-twist@E,twist)
 w=mx(wr-R@W,R)""")
s=s.replace(' for j,z in enumerate([.674',''' if k in 'YS':
  u=1. if a.fem else 1.229;v=.404 if a.fem else .488
  p=V(0,-.138*u,v*.944)
  scale=smooth(.128,.93,seat)
  put('lap',M@about(p,I,V(0,.138*u,(a.hip-v)*.59)*(1.-scale),.001+scale*.999))
 for j,z in enumerate([.674''')
s=s.replace('[-s*.485,-1.,-.471]','[-s*.415,-1.,-.436]').replace("-.392 if a.orc else -.282,.67 if a.orc else .594","-.309 if a.orc else -.252,.747 if a.orc else .646")
s=s.replace("-.482,.947","-.511,.953")
p.write_text(s)
