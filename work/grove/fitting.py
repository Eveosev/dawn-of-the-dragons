from pathlib import Path as P
def alter(f,a,c):
 p=P(f+'.py');s=p.read_text();assert a in s,a;p.write_text(s.replace(a,c))
alter('drape','''  return p
 P=lathe(g,[0,0,v],prof*u''','''  # Balance the apron over each knee. Diagonal tension folds at the side,
  # a deeper valley in the centre, and an uneven weighted lower edge.
  front=step(-.34,.514,np.cos(ang))
  extent=step(.19,.67,t)*step(1.34,.841,t)
  knee=bell(abs(np.sin(ang)),.828,.236)*front
  side=abs(np.sin(ang))**1.866
  wave=2.826*np.sin(ang*3.27+t*.823)+.631*np.sin(ang*7.11-.574*t)
  ripple=np.sin(19.23*t+wave)
  across=np.cos(21.*ang-2.116*t+wave)
  strain=(.0166*ripple+.009*across+.013*np.sin(10.*ang-1.44*t**2))*extent*front
  p[:,:,0]+=np.sin(ang)*u*(strain+(.071 if a.orc else .034)*extent*knee+.0087*side*np.sin(31*t+wave)*extent)
  p[:,:,1]-=u*np.cos(ang)*(strain+.041*extent*knee)
  p[:,:,2]+=u*(.842*strain-.086*front*(1.-side*.627)*np.sin(t*pi)**1.61+.036*knee*extent-.053*side*step(.611,1.,t))
  return p
 P=lathe(g,[0,0,v],prof*u''')
alter('drape',"25,fold=.011,n=102,q=32,twist=.146,flutes=24,mod=f)","25,fold=.021,n=164,q=62,twist=.146,flutes=24,mod=f)")
alter('drape',"for i in [1,25,27,30]:lineTrim(g,P[i],a.silk if a.orc else a.gold,.0032*u,True)","""for i in [1,48,52,59,61]:lineTrim(g,P[i],a.silk if a.orc else a.gold,.0032*u,True)
 for j in range(-24,25,4):
  p=P[19:57,j%164]
  g.tube(p,.00133*u,a.coat if j%8 else a.silk,23,n=5)
 for i in [31,32,44]:
  p=P[i,11:57]
  for sign in [-1,1]:
   path=p*V(sign,1.,1.)
   g.tube(path,.0021*u,'996447' if a.orc else '62a490',24,n=5)""")
alter('drape',"for i in [-8,-7,7,8]:","for i in [-14,-12,12,14]:")
alter('presence','bank=Vpose([-.388,-.236,.458],[-.447,-.545,-.791],[-.09,-.155,1.],.31,.4)',"""edge=Vpose([-.508,-.145,.686],[-.242,-1.,-.35],[-.3,-.04,.87],.171,.478)
 bank=Vpose([-.56,.00,.456],[-.106,-.995,-.259],[-.139,-.21,1.],.21+.564*smooth(224.161,224.719,t),.31)""")
alter('presence','(223.037,rp),(224.057,bank),(224.409,bank),(225.488,lift)','(222.914,rp),(223.553,edge),(224.271,bank),(224.421,bank),(225.306,edge),(225.773,lift)')
alter('presence','.106*draw+.037*tutor','.494*draw+.037*tutor')
alter('presence','-.306,-.249,.611','-.348,-.234,.761')
alter('presence','[-.238,-.306,.881]','[-.258,-.301,.902]')
alter('presence','(225.306,edge),(225.773,lift)','(225.287,edge),(225.811,lift)')
alter('presence','rp=poses(t,(222.914','edge[9]+=.734*smooth(224.46,224.891,t)\n rp=poses(t,(222.914')
alter('presence','-.091*contact-.494*draw','-.091*contact-.494*draw')
alter('lichen','[-.86,-.421,.086]','[-.521,-.713,.174]')
alter('passage','[-.846,-.365,.435]','[-.554,-.619,.472]')
alter('passage','q,.431)','q,.434)')
alter('passage','return macro(.235,r(1.081,.745),target,.236,30.,expo=.973,light=.782,blur=8.3,mask=1)','return macro(r(.411,.228),r(1.017,.799),target,.349,33.,expo=.929,light=.832,blur=9.2,mask=1)')
alter('passage','[.126,-.146,r(.886,.248)]','[.048,r(-.076,-.229),r(.828,.046)]')
alter('passage','r(3.1,1.71),a,r(.873,.276)','r(2.781,1.12),a,r(1.291,.789)')
alter('forest_camera','if 224.317<=t','if 223.41<=t')
alter('offering',"def duetBase():return hand_matrix(duet(229.9),'S')","""def duetBase():return hand_matrix(duet(229.9),'S')
@lru_cache(None)
def bankBase():return hand_matrix(duet(224.342),'Y')""")
alter('offering',"y=hand_matrix(b,'Y');s=hand_matrix(b,'S')","y=hand_matrix(b,'Y') if t>224.342 else bankBase();s=hand_matrix(b,'S')")

