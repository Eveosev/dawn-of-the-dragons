from pathlib import Path as P
def fix(name,src,new):
 p=P(name+'.py');s=p.read_text();assert src in s;(p).write_text(s.replace(src,new))
p=P('earthward.py');s=p.read_text()
i=s.index('  th=(np.arange(52)');e=s.index(' # Hanging',i)
s=s[:i]+'''  th=v
  tt=np.linspace(0,1,10)[:,None]
  dz=ht*(.5-tt)+.0112*np.cos(th+nb*.83)+.012*s*np.cos(th+2.31)
  tf=frac-dz/(B-E)[2]
  a0=(tf+.306)*144/(1.927+.306)
  i0=np.floor(a0).astype(int);j0=np.arange(v.size)[None,:]
  Q=P[i0,j0]+(a0-i0)[...,None]*(P[i0+1,j0]-P[i0,j0])
  Q+=circle*(.00561+.00317*(nb%2)+.00116*np.sin(6*th+nb)+.0021*np.sin(tt*pi))[:,:,None]
  k0=len(g.v)
  g.grid(Q,col,24)
  for k in [0,-1]:
   lineTrim(g,Q[k],'c68a4e' if nb in [1,3] else '8a6247',.00237,True)
  for ar in g.v[k0:]:
   z=ar[:,2]
   eb=step(E[2]+.113,E[2]-.087,z)
   g.weight([(arm,1.-eb),(lo,eb)],ar)
''' +s[e:]
s=s.replace('[.226,-.264,-.016],[.214,-.166,.069],[.19,-.074,.113]','[.234,-.29,-.02],[.229,-.201,.073],[.206,-.105,.129]')
p.write_text(s)
fix('setshader','out*.292+float3(.011,.0127,.0089)','out*.523+float3(.0154,.0197,.0115)')
fix('shaman','.019*np.sin(76*v+3*theta**.83)','.0043*np.sin(52*v+3*theta**.83)')
fix('shaman',"rgb('453732'),rng.uniform(.027,.743)","rgb('392f2b'),rng.uniform(.021,.692)")
fix('shaman',"rgb('47443f')*.74","rgb('514e49')*.77")
fix('shaman',"for j in range(187)","for j in range(225)")
fix('shaman',"9,rng,4,1.13","9,rng,4,.883")
fix('unit','BOWER,FAIR','BOWER,HOOD')
fix('portfolio','def hero(k):return character(k,chosen[k])',"""def hero(k):
 u,b=character(k,chosen[k])
 if k=='S':u[0,3]+=1<<23
 return u,b""")
fix('portfolio',"if k=='S':blink=max(blink,1.-smooth(.83,1.39,t))","if k=='S':blink=max(blink,1.-smooth(.83,1.39,t))")
fix('portfolio','u[1,3]=78',"u[1,3]=78\n if k=='S':u[0,3]+=1<<23")
fix('observatory','-.321,-.282,.644,-.083,.008,(.133,.027),.861,.063,.146,-.016,.027,-.237,-.018,-.141,1.129,3.51,1.089','-.218,-.196,.448,-.037,.008,(.082,.002),.871,.137,.113,-.066,.046,-.122,-.016,-.114,1.031,3.659,1.073')
fix('shamantest',""" yield from frames('S')
 for u,b in frames('S'):
  u[0,3]+=1<<23""",""" for u,b in frames('S'):
  u[0,3]=16
  yield u,b
 for u,b in frames('S'):
  u[0,3]=16+(1<<23)""")
fix('library','世界之树 3.0','世界之树 3.1')
fix('library','角色资产库  3.0','角色资产库  3.1')
fix('library','8 组网格，%d 段动作。\'%(len(names),len(listing)+1)',"%d 组网格，%d 段动作。'%(len(names),sum(1 for o in col.objects if o.type=='MESH'),len(listing)+1)")
fix('library','doc+=[desc]',"""doc+=[desc]
  if k=='S':
   doc.append('隐藏“萨尔 · 仪式兜帽”可露出发辫，切换时同步关闭视口和渲染可见性。')
   doc.append('两种造型共享同一套骨骼和动作。合并到新场景时请使用“追加”。')""")

