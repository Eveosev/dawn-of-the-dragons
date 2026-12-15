from portraits import *
from fibre import *
from occlude import bake
def audition(name='cast',actors='YNAKS',n=10,dress=False):
 g=Skin();fr=[]
 for k in actors:
  a=A[k]
  if not dress:
   modelHead(g,a);tresses(g,a)
   if Path('regalia.py').exists():
    from regalia import crests
    crests(g,a)
  else:
   fullmodel(g,a)
  print('built',k,g.n)
  if k=="Y":
   from solo import flit
   flit(g)
  for j in [0,1,2,3]:
   u,b=portrait(k,j%3)
   c=headPos(a,b,[0,-23,-24. if j<3 else -112])
   f=1 if j<3 else 1.65
   ang={'Y':.701,'A':-.254,'K':.562,'N':-.62,'S':-.673}[k]
   yaw=(ang if not j else (.08 if j==1 else 1.371 if j==2 else -.192))
   cam=c+rz(yaw)@V([0,-.771,-.023 if k in 'AS' else .038])*a.scale*f
   L=rz(yaw)@V([.753 if k in 'YN' else -.922,-.331,.62])
   u=camera(cam,c,25.,focus=headPos(a,b,[0,-89,-8]),sc=c,extent=.347*a.scale*f,mask=maskOf[k],mode=2,t=j,blur=12.4,exposure=.815,sun=L,power=1.89)
   u[11]=[*(c+rz(yaw)@V([-.464 if k in 'YN' else .419,.348,.209])),.622 if k in 'AN' else -.616]
   u[12]=[*(c+rz(yaw)@V([.05,-.429,-.081])),-.061 if k!='S' else .078]
   fr.append((u,b))
 g.save(name);save_anim(name,g.bones,fr)
 if int(n)>0:bake(name,int(n))
if __name__=='__main__':audition(*sys.argv[1:])
