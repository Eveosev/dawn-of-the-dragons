from pathlib import Path
src=Path('fibre_v1.py').read_text()
src=src.replace("av=rn(.000064,.000214)","av=rn(.000055,.000176)").replace("noisy=rn(.0,1.)**3.71*loose","noisy=rn(.0,1.)**1.79*loose").replace("rn(.00014,.000711)+noisy*.0017+(.00021+noisy*.006)","rn(.00047,.001421)+noisy*.0035+(.000944+noisy*.009)").replace('q=min(34,grid.shape[0])','q=min(28,grid.shape[0])').replace('n>31','n>30')
# frizzy fringes on larger locks 
src=src.replace('  g.mesh(p,f,c,22,aux=aux,norm=norm)','''  g.mesh(p,f,c,22,aux=aux,norm=norm)
  if rr.max()>.00371:
   count=min(max(3,count//2),9)
   group=normal[:count]*.42+side[:count]*.58
   wid=rn(.00162,.0051)*(.176+.82*np.sin(t*pi)**.724)*(1.-t**6*.921)
   tail=rn(-.008,.008)*t**3
   pos=path[:count]+(tail+.00149*np.sin(t*rn(3,12)+rn(-1,3)))[...,None]*group
   p=np.stack([pos-group*wid[...,None],pos+group*wid[...,None]],axis=2)
   aux=np.stack(np.broadcast_arrays(t[:,:,None],np.array([0,1])[None,None,:],rn(.58,69.)[...,None]),axis=3)
   f=gridfaces(q,2)[None,:,:]+(np.arange(count)*q*2)[:,None,None]
   g.mesh(p,f,c[:count],32,aux=aux,norm=norm[:count])''')
# keep nape behind ears and brushed into smaller S-curve locks
src=src.replace('p=np.stack([X,Y,Z],axis=1)+rng.uniform(-5,5,(10,3))','''p=np.stack([X,Y,Z],axis=1)+rng.uniform(-5,5,(10,3))
   p[2:,1]+=step(47.,81.,abs(p[2:,0]))*V([31,36,31,26,12,8,4,2])
   if k=='N':
    p[:,2]+=V([0,2,3,4,5,10,13,27,48,93])*rng.uniform(.0,.851)''')
src=src.replace('  ext={','  ext={').replace('41 if a.fem else 25','62 if a.fem else 37').replace('V([2,10,13,15,14,14,13,10.,6,.12])','V([1.5,8,10,11,10,9,8,7.,4,.12])').replace('n=16 if k==\'A\' else 13 if k==\'Y\' else 8','n=23 if k==\'A\' else 21 if k==\'Y\' else 8').replace('17,17,21,19,17','20,22,23,24,27').replace('7.6,8,8.47,12,12,13,11,10,6','6.1,6,6.47,7,9,8,8,7,6')
src=src.replace('p[:,2]*=z0/-434','p[:5,2]*=.759+(.241*z0/-434)\n     p[5:,2]=np.linspace(-112.,z0,len(p)-5)\n     p[2:8,1]-=V([6,4,5,8,13,14])')
src=src.replace('flow(g,a,C,V([.34,1.26,2.3,1.48,1.61,1.4,.7,.04])','flow(g,a,C,V([.27,.51,.994,.831,1.02,.72,.47,.04])').replace('p=[[s*48,-41,71]','p=[[s*48,-41,71]')
src=src.replace('F=V([[24,-78,53],[11,-99,72],[-21,-110,75],[-42,-113,52],[-43,-115,19],[-61,-106,-6],[-64,-99,-37],[-70,-99,-69]])','F=V([[28,-72,64],[16,-93,80],[-13,-103,78],[-28,-114,52],[-45,-115,23],[-59,-106,-5],[-65,-93,-38],[-69,-82,-77]])').replace('p=[(x*.68+14,-78+f*5,49),(x*.7+11,-93+8*f,62)','p=[(x*.68+14,-63+f*8,59),(x*.7+11,-81+8*f,66)').replace('p=[(x,-72+12*abs(x)/50.,58),(x-4,-76+10*abs(x)/50,71)','p=[(x,-60+12*abs(x)/50.,58),(x-4,-71+10*abs(x)/50,74)').replace('[1,4,6.15,7.4,8.2,7.,4.,.1]','[.31,2.7,5.15,6.4,7.2,6.,4.,.1]')
src=src.replace('X=V([54,77,84,89,95,104,120])','X=V([54,69,73,78,91,97,105])').replace('Y=np.linspace(y0,122+rng.uniform(-31,71),7)','Y=np.linspace(y0+21,122+rng.uniform(-21,71),7)').replace('P[2:]+=rng.uniform(-5.1,5.1,(len(P)-2,3))','P[2:]+=rng.uniform(-6.1,6.1,(len(P)-2,3))')
src=src.replace('s*35,-75,65','s*35,-75,65').replace('9.7*np.sin(phi+np.arange(len(C))*1.54+.34*j)','7.2*np.sin(phi+np.arange(len(C))*1.32+.49*j)').replace('C[:,2]*=rng.uniform(.62,1.12)','C[2:,2]*=rng.uniform(.62,1.12)\n    C[:2,1]+=V([11,8])\n    C[1:,1]-=V([5.,6.,6.,11.,12.,11.,8.])').replace('rr=V([1.,3.,5.,5.2,3.19,.06])','rr=V([.77,2.5,3.57,3.79,2.25,.063])')
src=src.replace('g.bone(\'jaw\')\n front=',"g.bone('head')\n front=").replace(' for j in range(55 if not orc else 34):',''' mid=len(g.v)
 g.bone('jaw')
 for j in range(55 if not orc else 34):''').replace(' locks(g,g.v[start:].copy(),12',' locks(g,g.v[mid:].copy(),12').replace(' for j in g.v[start:]:',' for j in g.v[mid:]:')
Path('fibre.py').write_text(src)
