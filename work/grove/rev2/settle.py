from pathlib import Path
p=Path('vestments.py')
s=Path('gownv1.py').read_text().replace("r=.132 if k=='S' else .093 if k=='K' else .087","r=.139 if k=='S' else .089 if k=='K' else .085").replace('[-1.41,.94],[-1.23,1.02]','[-1.13,1.096],[-1.02,1.11]').replace('g.tube([P,P-v*(.021 if j%8==0 else .012 if j%4==0 else .006)],.00106','g.tube([P,P-v*(.021 if j%8==0 else .012 if j%4==0 else .006)],.000836')
s=s.replace("1.58 if a.orc else 1.,1.566 if a.orc else 1.,u","1.58 if a.orc else 1.,1.566 if a.orc else .912 if k=='A' else 1.,u")
s=s.replace('p=fp([[0,-.172,-.224]', 'p=fp([[0,-.169,-.224]').replace('[-.151,-.137', '[-.151,-.137')
s=s.replace('P=samples(p,61)+Y*.002-X*s*j*.008-Z*j*.008','P=samples(p,61)+Y*.002-X*s*j*.008-Z*j*.008\n   P[:,1]+=step(-.19,-.30,P[:,2]-O[2])*.028\n   g.tube(P+Y*.013,V(np.linspace(.0126,.0047,len(P))),"642426",35,n=8)')
s=s.replace('g.plate(Q,-v*.046,d,.0081,.00476','g.plate(Q,-v*.039,d,.0066,.00376')
# shoulder shape additional dressing 
s=s.replace(' # a lighter second layer',' # a lighter second layer')
p.write_text(s)
p=Path("drape.py")
s=Path('gownbackup.py').read_text().replace('fingers(g,a,s,sd)','''g.bone(arm)
 # a loop of bunched fabric above the elbow gives a noncircular contour
 P=[];Rr=[]
 for j,t0 in enumerate([.216,.275,.375,.51,.554,.60,.69,.736,.793,.887,.92]):
  P.append(mix(B,E,t0));Rr.append(r*[.832,1.134,1.27,1.213,1.24,1.13,1.033,1.135,1.229,1.108,.96][j])
 Q=weave(g,P,V(Rr),tone(a.coat,.858 if not a.orc else 1.29),23,n=36,q=24,folds=.00426 if k in "NAK" else .00346,spin=.343,up=Y)
 d=g.v[-1];wv=step(E[2]+.126,E[2]-.018,d[:,2])*.48
 g.weight([(arm,1-wv),(lo,wv)],d)
 if k in 'NSK':
  for idx in [4,8,13]:
   p=Q[idx].copy();p[:,2]+=s*.0086*np.sin(np.linspace(0.,pi*2,len(p))+.13*idx)
   g.tube(np.vstack([p,p[:1]]),.00364 if k!='S' else .00531,'734731' if k in 'SN' else '23324c',24,n=6)
 if k in 'AK':
  for d in g.v[L:]:
   if d[0,7]==28:d[:,8:11]*=.68
 fingers(g,a,s,sd)''').replace("fac=step(-.096,.088,(d[:,0]-B[0])*s)*.71+.183","""fac=step(-.096,.088,(d[:,0]-B[0])*s)*.71+.183
  if k in 'NSK':
   fac=1.-(1.-fac)*(1.-step(B[2]+.045,B[2]-.06,d[:,2]))*.696""")
p.write_text(s)
