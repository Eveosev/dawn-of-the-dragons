from stage import *
from epochs import *
from newscout import flock
g=Craft();peaks(g);summit(g)
for id,mask in zip('NTZD',(4,8,16,32)):beast(g,id,mask)
clock(g);flock(g);vision(g)
g.save('sun')
assert list(g.bones)==json.load(open('../film/sun.json'))['bones']
