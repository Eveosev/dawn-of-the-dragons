import sys,numpy as np,struct,subprocess as sp
arg=sys.argv[1:];b,c=arg[:2]
x=np.memmap(c+'.anim','i4','r',shape=4)
fr=np.memmap(c+'.anim','f','r',offset=16,shape=(x[0],x[1]*16+x[2]))
with open('stills.anim','wb') as f:
 f.write(struct.pack('4I',len(arg)-4,*x[1:]))
 for t in arg[4:]:fr[round(float(t)*24)].tofile(f)
sp.run([sys.executable,'still.py',b,'stills',arg[2],arg[3],'4096'],check=True)
