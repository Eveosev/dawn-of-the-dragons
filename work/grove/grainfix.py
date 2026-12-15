from pathlib import Path as P
p=P('offering.py')
s=p.read_text().replace("ys=.039+.27*(Zs+.107)-.109*Xs+2.2*Xs**2","ys=np.interp(Zs,[-.18,-.154,-.132,-.109,-.087,-.069,-.041],[.002,.019,.029,.034,.043,.05,.049])-.037*Xs+2.14*Xs**2")
s=s.replace("recv[spill,0]*=1.137\n recv[spill,2]-=.041","""recv[spill,0]*=1.117
 recv[spill,2]-=.018
 r[spill]*=.416
 recv[spill,1]-=.009
 # A few crumbs fall away from the open side after bouncing on the palm.
 recv[spill,0]=-.033+.008*rng.normal(size=sum(spill))
 recv[spill,2]=-.129+.013*rng.normal(size=sum(spill))""")
s=s.replace("mosaic(g,rp,r*V([1.32,.881,1.17]),col","mosaic(g,rp,r*V([1.32,.852,1.17]),tone(col,1.163)")
s=s.replace("for k in range(5 if r>=.007 else 3):","for k in range(17 if r>=.007 else 9):")
s=s.replace("r*rnd.uniform(.17,.526)","r*rnd.uniform(.082,.384 if k>=3 else .518)")
s=s.replace("tone(col,rnd.uniform(.681,1.67))","tone(col,rnd.uniform(.537,2.061))")
s=s.replace(" for j,q in enumerate(particles):b['earth.'+q[0]]=pos[j]",""" if t>229.61:
  _,_,_,_,_,release,T,_,_=prepared()
  for i in range(124,len(particles)):
   dt=t-release[i]-T[i]-.026
   if dt<=0:continue
   p=particles[i][2]
   loc=tf(pos[i],p)
   aim=tf(duetBase(),p)
   s0=smooth(.0,.032,dt)
   N=min(dt,.243)
   # briefly skitter past the fingers and out of sight.
   Q=aim+V([-.773*N,-.389*N+.216*N*sin(i*24.77),.224*N-4.905*N*N])
   sc0=.00091+.99909*(1.-smooth(.161,.243,dt))
   pos[i,:3,:3]*=sc0
   pos[i,:3,3]=mix(loc,Q,s0)-pos[i,:3,:3]@p
 for j,q in enumerate(particles):b['earth.'+q[0]]=pos[j]""")
s=s.replace('def clods(b,t):',"""@lru_cache(None)
def duetBase():return hand_matrix(duet(229.9),'S')
def clods(b,t):""");p.write_text(s)
p=P('forest_camera.py')
s=p.read_text().replace('u[1,3]=particles',"""u[1,3]=particles
 if mask&SOIL:u[15]=[*(palm(b,'S')+Z*.012),smooth(229.69,230.266,t)]
 if 187.637<t<190.184 and 'Y.hand.R' in b:u[16]=[*(palm(b,'Y')-Y*.016+X*.027),hold(t,187.604,188.126,189.36,189.962)]
 if kind=='Y':u[6,3]*=.89
 if kind=='hands':u[20,3]=0.""")
s=s.replace("'blockingA','glade3'","'blockingB','glade3'");p.write_text(s)
p=P('presence.py');s=p.read_text().replace('fist[9]=1.077','fist[9]=1.378').replace('settle[9]=.914','settle[9]=1.147')
p.write_text(s)
