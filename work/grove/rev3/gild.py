from pathlib import Path
p=Path('rev2/drape.py').read_text().replace("from vestments import suit,throat\n throat(g,a)\n suit(g,a,body)", "from crafters import attire\n attire(g,a,body)").replace('from vestments import shoulders','from crafters import caps').replace(' shoulders(g,a,s,sd)',' caps(g,a,s,sd)').replace(' # waist cinch',''' if k=='Y':
  data=g.v[-1];vert=data[:,:3]
  fac=(step(top-.275,top-.065,vert[:,2])*step(-.02,-.065,vert[:,1]))
  vert[:,1]+=.061*fac
  vert[:,2]-=.078*fac
 # waist cinch''')
Path('drape.py').write_text(p)
p=Path('rev2/fibre.py').read_text().replace(" # hold the loose side locks beneath the temple braid"," # hold the loose side locks beneath the temple braid")
p+='''
 from groom3 import gather
 gather(g,a,start)
'''
Path('fibre.py').write_text(p)
