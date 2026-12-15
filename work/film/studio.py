from stage import *
def model(id,k=0):
 angle=-.235+.7*sin(k)
 return pose(id,1.,(0,0,0),1,angle,headpos=(2.698,.016,5.092),headR=(.142,-.114,.064),op=.823,glance=-.21,dip=.067,jaw=.062 if id!='Z' else .09,fold=.684 if id!='R' else .537,beat=.57,breath=.17)
def create():
 g=Craft();frames=[]
 for i,id in enumerate('NTZR'):
  mask=2**i;beast(g,id,mask)
  b=model(id)
  for j in range(3):
   if j==0:at=V(2.177,-.495,5.862 if id in "NR" else 5.615);p=at+V(4.05 if id!='Z' else 4.75,-7.551 if id!='Z' else 7.23,.56);fov=33.3 if id in "NR" else 31.6
   elif j==1:at=V(-.286,0,3.571);p=at+V(7.323,-19.802,2.025);fov=26.
   else:at=V(2.469,-.447,5.412);p=at+V(7.957,-5.21,-1.353);fov=30.
   U=camera(p,at,fov,mode=2,mask=mask,sun=(.588,.58,.399),power=4.899,fog=.0037,sc=(0,0,3.8),extent=11.,exposure=1.004,blur=2.436,roll=-.046 if j==0 else .0,t=1.8)
   U[11]=[4.833,-4.2,7.886,15.73];U[12]=[-3.94,-4.183,7.,-41.773]
   if id=="Z" and j==0:U[7,3]=2.64
   frames.append((U,b))
 g.group('造型台 · 测绘环',16,'台.')
 g.tube([(0,0,-.61),(0,0,-.32),(0,0,-.11),(0,0,-.052),(0,0,-.052)],[6.4,6.8,6.754,6.72,.0001],'152331',9,n=184)
 for j,r in enumerate((3.107,3.18,4.21,6.348,6.65)):
  g.ring((0,0,-.042),r,.023 if j!=4 else .038,'bf9144' if j!=1 else '5393a6',3,n=172,m=8)
 for j in range(72):
  a=j*pi/36
  g.box([6.471*cos(a),6.471*sin(a),-.034],[.136 if j%6==0 else .072,.013 if j%3 else .018,.008],'ce9150',3,rz(a))
  if j%6==0:
   rune(g,[5.68*cos(a),5.68*sin(a),-.035],rz(a-pi/2),.311,3,'cf934c',j//6)
   g.ring([5.68*cos(a),5.68*sin(a),-.033],.4,.02,'ce9150',3,n=42)
 g.save('design')
 save_anim('design',g.bones,frames)
if __name__=='__main__':create()
