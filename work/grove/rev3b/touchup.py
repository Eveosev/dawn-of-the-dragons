from pathlib import Path
def get(n):return Path('rev3/'+n).read_text()
def put(n,s):Path(n).write_text(s)
p=get('crafters.py').replace('[0,-138,57,57,8],[38,-170,63,64,6],[77,-198,107,81,5],[103,-211,164,93,2],[137,-232,188,108,-3]','[0,-83,45,46,7],[16,-119,51,53,5],[38,-161,54,56,5],[64,-187,65,62,3],[82,-201,104,74,2],[103,-218,154,91,1],[137,-249,186,111,-5]').replace('tendon=bell(r,.019+.000366*(131.-t),.013)*bell(t,70,55)*face','tendon=bell(r,.018+.000404*(111.-t),.0091)*bell(t,60,46)*face')
p=p.replace('h=.0053*tendon+.0051*bell(t,103.-r*126.+9.*np.cos(r*36.),9.6)*face-.00384*dip','h=.0056*tendon+.008*bell(t,103.-r*126.+6.*np.cos(r*36.),9.6)*face-.00384*dip-.0031*bell(t,139.-r*108.,16)*face')
p=p.replace(" g.weight({'chest':1-f,'neck':f},d)"," hf=step(a.H-.148*a.scale,a.H-.089*a.scale,z)\n g.weight({'chest':1-f,'neck':f*(1.-hf),'head':hf*f},d)").replace(' flesh(g,a)\n g.bone',' F=flesh(g,a)\n g.bone')
p=p.replace('(.713+.163*step(0.,114.,t)+.024*face-.09*dip+.043*tendon)','(.722+.178*step(38.,114.,t)+.027*face-.131*dip+.063*tendon-.061*bell(t,134,23))')
p=p.replace('U[:,:,1]+=.032*step(a.H-.245,a.H-.18,z)*np.cos(th)','U[:,:,1]+=.044*step(a.H-.336,a.H-.26,z)*np.cos(th)\n U[:,:,1]-=.026*step(a.H-.321,a.H-.395,z)*np.cos(th)\n U[:,:,2]-=.084*step(a.H-.436,a.H-.24,z)*np.maximum(0,np.cos(th))')
p=p.replace('[357,266,146,119,107]','[316,184,114,106,100]').replace('w=np.interp(row,[0,191,382,724],[195.,194.,173.,192.])','w=np.interp(row,[0,191,382,724],[233.,201.,173.,192.])').replace('Q=wrap(g,k,Q,x,row','Q=wrap(g,k,Q,x,382.+(row-depth)/(721-depth)*(716-382)-196*abs(v)*(1.-t)')
p=p.replace(' for l,h in enumerate([-.004,-.044,-.09,-.137]):',''' # Fit draped jewellery just outside the collarbones and sternum
 from scipy.interpolate import LinearNDInterpolator
 F=F[:,36:92].reshape(-1,3)
 surface=LinearNDInterpolator(F[:,[0,2]],F[:,1],fill_value=-.077)
 for l,h in enumerate([-.004,-.044,-.09,-.137]):''')
p=p.replace('P=samples(P+O,29)','''P=samples(P+O,29)
   P[:,2]+=.012
   srf=surface(P[:,[0,2]])
   wt=step(0.,8.,np.arange(len(P)))
   P[:,1]=P[:,1]*(1.-wt)+wt*(srf-.008-.0051*l)''').replace('.000697 if l==3 else .000483','.000937 if l==3 else .000753')
p=p.replace('pcent=V([0,-.108-.021*l,h])+O','pcent=V([0,-.108-.021*l,h])+O')
put('crafters.py',p)
p=get('drape.py').replace(" neck=lathe(g,[0,0,h],rr"," if k=='Y':rr[:4,1:3]*=.799\n neck=lathe(g,[0,0,h],rr")
put('drape.py',p)
p=get('solo.py').replace('look=(.091,-.239),op=.864','look=(.211,-.072),op=.936').replace("roll=.172","roll=.183").replace("(.221,.19,.476,.594,.613)","(.244,.317,.443,.577,.715)").replace("-.067,.06,.972","-.086,-.055,.972").replace(".172,-.211,h-.267",".19,-.244,h-.285").replace(".192,-.225,h-.236",".191,-.276,h-.252").replace('-.013,-.135,.084,-.017','-.033,-.179,-.128,-.08').replace('sun=sun,power=4.41','sun=sun,power=3.32').replace('-.383,-.219,.069])),-.273','-.242,-.278,.18])),-.283').replace('-.371,.261])),.312','-.394,.318])),.461').replace('1.244 if i<4 else -.937','1.241 if i<4 else -1.069')
put('solo.py',p)
p=get('people.py').replace("X=x*(.99-.062*jaw-.047*chin+.091*cheek-.112*nose+.077*lip+.03*eye)","X=x*(.963-.083*jaw-.041*chin+.036*cheek-.154*nose+.122*lip+.044*eye)").replace('Y=y+3.34*nose-3.25*cheek-1.36*lip-1.16*brow+1.69*tem*bell(z,-52,14)','Y=y+1.62*nose-1.94*cheek-1.81*lip-.49*brow+.306*tem*bell(z,-52,14)').replace('Z=z-.064*z*jaw+1.03*lip+2.72*eye*(a-32)/13+1.13*cheek+2.8*nose','Z=z-.061*z*jaw-.19*lip+2.72*eye*(a-32)/13+1.13*cheek+.774*nose')
put('people.py',p)
p=get('hands.py').replace("g.ring(mix(D[0],D[1],.461),.0111*a.handscale,.00161*a.handscale,a.gold,3,R=R,n=24,m=7)","""g.ring(mix(D[0],D[1],.461),.0111*a.handscale,.00161*a.handscale,a.gold,3,R=R,n=24,m=7)
  if a.k=='Y':
   for j in (1,3):
    g.bone(digits[j]+'0.'+side)
    D=fingerbase(a,sgn,side)[j];d=unit(D[1]-D[0]);R=triad(d)[:,[1,2,0]]
    Q=mix(D[0],D[1],.554)
    for i in [-1,0,1]:
     g.ring(Q+d*.00217*i,(.01059 if j==3 else .01124)*a.handscale,.00083,a.gold,3,R=R,n=28,m=6)
    if j==3:
     for t in np.linspace(0.,2*pi,6,endpoint=False):
      p=Q+R@V([.0101*cos(t),.0101*sin(t),0])
      lo=V([.00216,.00231,.00571])
      g.orb(p,lo,a.gold,3,R@rz(t)@ry(.591),n=9,m=5)
      g.orb(Q+1.191*(p-Q),V([.00153]*3),'274c40',28,n=7,m=5)""")
put('hands.py',p)
p=get('fibre.py')
p=p.replace("p[:,0]*=s\n     p[6:","p[:,0]*=s\n     p[6:").replace("p[6:,1]-=V([7,15,22,23,29,32,39])+17*(.5-f)","p[6:,1]-=V([6,16,24,24,29,34,33])+17*(.5-f)\n     if k=='Y':p[5:,0]+=s*V([-2,-11,-24,-23,-19,-32,-32,-39])")
p=p.replace('(-1.14,1.73)+f*5.','(-.94,.83)+f*6.').replace('np.linspace(0,17,len(p))','np.linspace(0,21,len(p))').replace('np.linspace(0,19,len(p))','np.linspace(0,24,len(p))')
put('fibre.py',p)
