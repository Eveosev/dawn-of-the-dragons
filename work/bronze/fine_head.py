from pathlib import Path
p=Path('adult.py');s=Path('headv2.py').read_text()
s=s.replace('x=.251+i*.1076','x=.318+i*.1034').replace('rad=.039+rng.uniform(-.008,.009)+.019','rad=.034+rng.uniform(-.007,.009)+.014').replace('L=rad*(2.47','L=rad*(2.21').replace('+.074*(i in (2,6,14))','+.068*(i in (2,6,14))').replace('(.878+.078*math.sin','(.863+.047*math.sin')
s=s.replace('length=.089+.051*rng.random()+(.111 if i in (0,2,11)','length=.079+.043*rng.random()+(.094 if i in (0,3,11)').replace('w+.006),z-.042','w-.033),z-.048').replace('i in (1,4,10,13)','i in (1,5,9,13)')
s=s.replace('x=.374+i*.111','x=.416+i*.111')
s=s.replace('  # a pair of front teeth','''  # Short, folded skin at the commissure, skinned between maxilla and mandible
  # Each edge runs with its matching bone even in an open-mouth roar.
  corner=[]
  x=np.linspace(-.63,.535,19)
  w,ht,bot=H(x).T;q,cap,bottom=PchipInterpolator(V(lower)[:,0],V(lower)[:,1:],axis=0)(x).T
  w0=(.47-.061*np.sin(3.28*x))*(1.-.312*hump((x-.187)/.33))
  upper0=np.column_stack([x,w*s*w0,bot+.122])
  upper1=np.column_stack([x,w*s*(w0+.071),bot-.018])
  lower0=np.column_stack([x-.033,q*s*(w0+.065),cap+.039])
  lower1=np.column_stack([x-.043,q*s*w0,cap-.129])
  g.grid(np.stack([upper0,upper1,lower0,lower1]),tone('40171a',.847),0,False,
     bone=np.broadcast_to(np.array([g.bindex('skull')]*2+[g.bindex('jaw')]*2)[:,None],(4,len(x))))
  # a pair of front teeth''')
s=s.replace('  # overlapping malar fins','''  # Lower gingiva and fine grooves parallel to the mandibular edge
  rim=line+V(.046,s*.029,.046)
  sinew(g,rim,[.006,.066,.081,.091,.073,.057,.046,.047,.051,.051,.029,.005],tone(base,.81),q=41,facet=.722)
  # overlapping malar fins''')
s=s.replace('tone(dark,.63),1,R,31,18)','tone(dark,.594),1,R,31,18)')
s=s.replace('  for r in range(3):\n   q=V([(.682', '''  # A bevel of skin follows the rim of the socket, broken by soft concentric folds.
  u=np.linspace(0,2*pi,58,endpoint=False)[None,:];f=np.linspace(0,1,11)[:,None]
  x=.055-.012*f+.018*np.sin(pi*f)+.022*np.sin(3*u+f)*f
  y=(.112+.148*f)*np.cos(u)
  z=(.081+.076*f)*np.sin(u)*(.84+.167*abs(np.sin(u)))
  x+=.016*np.sin(4.3*pi*f+.451*np.sin(3*u))*(1.-f)
  g.grid(np.stack([x,y,z],axis=-1)@R.T+E,mixc(tone(dark,.72),tone(base,.733),np.broadcast_to(f,x.shape)),1)
  for j in range(8):
   u0=(j-3.5)*.285
   center=E+R@V(.043,.203*sin(u0),-.143*cos(u0))
   cheek_scale(g,center,R@V(.001,.074,.016+.043*sin(u0)),R[:,2],R[:,0],.047,.033,tn(base,.261))
  for r in range(3):
   q=V([(.682''')
s=s.replace('(.118*shape)','(.1182*shape)')
s=s.replace('L=1.097 if bull else .691 if hen else .912','L=1.064 if bull else .717 if hen else .862')
s=s.replace('d=V([[0,0,0],[.078,0,.218],[.183,0,.418],[.384,0,.699],[.523,0,.901],[.54,0,1.116]])','d=V([[0,0,0],[.107,0,.218],[.208,0,.414],[.332,0,.68],[.384,0,.917],[.355,0,1.077]])')
s=s.replace('sz=.011+.031*rng.random() if k>23 else .075+.03*rng.random()','sz=.012+.022*rng.random() if k>23 else .058+.033*rng.random()')
s=s.replace('a+V(-shear+.096*sin(4*f),sway*.844,-length)','a+V(-shear+.146*sin(4*f),sway*1.132,-length)')
p.write_text(s)
