from speech import *
# Speech landmarks measured on the supplied studio stems. Width and rounding are independent of aperture.
# Frame, bilabial closure, rounding, spreading (relative to the original acting).
phonemes={
 36:[(4510,0,0,0),(4514,.19,.12,.05),(4519,0,-.06,.16),(4525,0,.21,-.05),(4530,.58,.04,0),(4534,0,0,0)],
 37:[(4590,0,0,0),(4595,0,-.03,.3),(4600,.16,.08,.02),(4606,0,-.04,.21),(4612,0,.26,-.09),(4618,0,.155,-.07),(4624,0,0,.08),(4628,.73,0,0),(4638,.98,0,0),(4640,1.,.044,0),(4644,0,.27,.03),(4649,.05,-.04,.15),(4653,0,0,.13),(4657,.63,0,0),(4664,0,.39,-.052),(4668,.18,.15,0),(4671,.84,0,.01),(4674,0,.02,.27),(4683,0,.04,.194),(4688,0,.233,-.024),(4693,0,0,.209),(4696,.07,.15,.01),(4700,0,.11,.013),(4706,.13,0,.04),(4709,.7,0,0),(4711,0,0,0)],
 45:[(5561,0,0,0),(5565,.088,.16,0),(5569,0,.094,.071),(5572,.03,.14,.03),(5576,.055,.19,.04),(5579,0,0,.13),(5581,.81,.046,0),(5584,0,.03,.145),(5589,.47,0,0),(5591,0,0,0)],
 46:[(5650,0,0,0),(5655,0,-.03,.33),(5658,.097,0,.01),(5660,1.,.024,0),(5663,0,-.08,.14),(5669,0,0,.21),(5676,0,-.04,.271),(5681,.18,.154,0),(5686,0,.455,-.131),(5691,.65,.111,0),(5695,0,0,0)],
 50:[(6087,0,0,0),(6091,0,.299,-.09),(6096,0,.137,.002),(6102,0,-.115,.31),(6106,.731,0,.04),(6110,.758,.04,.03),(6114,.11,.174,.024),(6118,0,.093,.079),(6124,0,-.029,.297),(6129,.16,0,.189),(6132,0,-.08,.212),(6135,.33,.04,.04),(6141,0,.036,.04),(6147,.98,0,0),(6148,0,0,0)],
 52:[(6309,0,0,0),(6314,.01,.29,-.14),(6317,0,.133,.13),(6320,0,.3,-.065),(6322,0,.05,.133),(6326,.063,.257,0),(6332,0,0,.164),(6337,0,0,.216),(6342,.06,.064,.074),(6347,0,.031,.281),(6354,.69,0,.083),(6356,0,0,0)],
 53:[(6404,0,0,0),(6409,0,.37,-.122),(6415,0,.195,.017),(6419,0,.242,-.01),(6425,0,.152,.006),(6432,0,-.092,.253),(6437,.23,.14,.009),(6443,0,.036,.138),(6446,.75,.013,0),(6448,0,0,0)]}
def articulation(s):
 for row in cues(2):
  pid=row['预设'];c=pid[0];num=int(row['录音号'])
  if c not in 'YNAKS':continue
  ids,aperture,noise,voiced=envelope(row)
  head=s.idx[c+'.head'];jaw=s.idx[c+'.jaw'];chin=s.P[c+'.jaw']
  mm={'Y':1.01,'N':1.062,'A':1.026,'K':1.008,'S':1.336}[c]*.001
  H=s.M[ids,head].astype('d');J=np.linalg.inv(H)@s.M[ids,jaw];scale=.109 if c=='S' else .126
  current=np.arctan2(J[:,2,1],J[:,1,1])/scale
  amount=(.719 if 'soft' in pid else .922)
  env=np.clip(aperture*amount+.015,0.,1.049)
  strong=num in phonemes
  closure,rounding,wide=keys(phonemes[num],ids+1).T if strong else np.zeros((3,len(ids)))
  emphasis=.55 if strong else .287
  target=(current*(1.-emphasis)+env*emphasis)*(1.-.91*closure)+.008*closure
  if strong:
   target=np.where((voiced<.022)&(noise<.179),.017+.125*current,target)
  gate=smooth(0.,3.,np.arange(len(ids)))*smooth(0.,3.,np.arange(len(ids))[::-1])
  gate*=((s.U[ids,0,3].astype('i')&(1<<'YNAKS'.index(c)))!=0)&(s.U[ids,1,1]!=11)
  for a,i in enumerate(ids):
   if gate[a]<=0:continue
   diff=(target[a]-current[a])*gate[a]
   purse=(rounding[a]+noise[a]*(.041 if strong else .018))*gate[a];spread=wide[a]*gate[a]
   shut=closure[a]*gate[a]
   old=s.M[i,jaw].copy().astype('d')
   rel=at(chin,rot('x',scale*diff));rel[:3,3]+=mm*diff*np.array([0,-1.95,-.865])
   s.M[i,jaw]=H[a]@rel@J[a]
   top=s.idx[c+'.toplip'];bot=s.idx[c+'.btmlip']
   s.M[i,top,:3,3]+=H[a,:3,:3]@(mm*np.array([0,-2.75*purse,1.65*diff+.29*spread-.41*purse-1.16*shut]))
   b=s.M[i,jaw]@np.linalg.inv(old)@s.M[i,bot]
   b[:3,3]+=H[a,:3,:3]@(mm*np.array([0,-2.22*purse,-.71*diff+.67*purse+1.53*shut]))
   s.M[i,bot]=b
   for side,sd in [(1,'L'),(-1,'R')]:
    z=s.idx[c+'.corner.'+sd]
    s.M[i,z,:3,3]+=H[a,:3,:3]@(mm*np.array([side*(2.71*spread-3.871*purse),-2.66*purse-.85*diff,-3.953*diff]))
def expression(s,c,curve):
 # Tensile lift at lip corners and release of the medial brow. Eye complements are blink-safe.
 for i,(smile,relax,yaw,raise_eye) in gesture(curve):
  H=s.M[i,s.idx[c+'.head']].astype('d');Hi=np.linalg.inv(H)
  for side,sd in [(1,'L'),(-1,'R')]:
   def adjust(n,delta):
    j=s.idx[c+'.'+n+'.'+sd];s.M[i,j]=H@delta@Hi@s.M[i,j]
   j=c+'.eye.'+sd;e=s.P[j]
   t=at(e,rot('z',yaw)@rot('x',-raise_eye))
   adjust('eye',t)
   brow=at(s.P[c+'.brow.'+sd],rot('y',side*.109*relax))
   brow[:3,3]+=np.array([side*.0014*relax,0.,.00414*relax+.0003*smile])
   adjust('brow',brow)
   dx=smile*(1.033 if side>0 else .943)
   adjust('corner',T(v=np.array([side*.00371,.00253,.00667])*dx))
   adjust('lowerlid',at(e,rot('x',-.014*smile-.067*raise_eye)))
   adjust('lid',at(e,rot('x',.008*smile-.218*raise_eye)))
def act(s):
 articulation(s)
 expression(s,'S',[(4520,0,0,0,0),(4539,0,.39,.029,.051),(4575,.011,.203,-.025,.028),(4604,.01,.294,.022,.028),(4627,.014,.266,.029,.016),(4645,.073,.394,.003,-.016),(4672,.11,.316,-.013,-.012),(4705,.158,.21,.01,.017),(4732,.05,.08,.004,.014),(4760,0,0,0,0)])
 expression(s,'S',[(5617,0,0,0,0),(5653,.021,.31,.019,-.011),(5694,.041,.214,.002,-.018),(5721,.014,.114,.018,.002),(5780,0,0,0,0)])
 expression(s,'S',[(5998,0,.0,.0,.0),(6048,.092,.13,-.014,-.029),(6073,.131,.261,.012,.017),(6084,.282,.365,.026,.036),(6106,.46,.614,.014,.047),(6113,.51,.676,.012,.051),(6124,.46,.526,.008,.049),(6144,.564,.487,.013,.044),(6156,.609,.492,.017,.046),(6184,.375,.329,.019,.036),(6237,.25,.223,.024,.028),(6325,.228,.32,.012,.037),(6368,.214,.25,.009,.019),(6417,.159,.306,.013,.027),(6457,.214,.324,.016,.034),(6501,.124,.112,.01,.012),(6556,0,0,0,0)])
 expression(s,'Y',[(5487,0,0,0,0),(5537,-.014,.08,.013,-.009),(5560,.031,.099,.012,-.041),(5574,.049,.16,.006,-.047),(5589,.086,.22,.017,.015),(5601,.155,.27,.014,.023),(5624,.106,.17,.004,.017),(5650,0,0,0,0)])
 expression(s,'Y',[(6247,0,0,0,0),(6283,.112,.115,-.009,.02),(6317,.137,.14,.013,.006),(6390,.024,.044,.009,.014),(6497,.127,.112,.01,.011),(6531,.117,.13,.008,.014),(6579,0,0,0,0)])
