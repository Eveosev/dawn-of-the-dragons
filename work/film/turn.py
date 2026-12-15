from studio import *
import json
# A short art-department turntable, one full revolution per performer
if __name__=='__main__':
 names=json.load(open('design.json'))['bones'];frames=[]
 rate=24;duration=10.
 for j,id in enumerate('NTZR'):
  for i in range(int(duration*rate)):
   t=i/rate;u=t/duration;phase=2*pi*u
   rot=-.197+tau*u
   b=pose(id,t,(0,0,0),1,rot,headpos=(2.694+.08*sin(phase*2),.21*cos(phase),5.027+.184*sin(phase*3)),headR=(.127+.033*cos(phase*2),-.136+.201*sin(phase*2+.5),.041),op=.826*(1.-math.exp(-((t-4.11)/.092)**2)),glance=-.12-.073*cos(phase*5.),dip=.05,jaw=.034+.019*sin(phase*3.),fold=.714-.583*math.sin(u*pi)**3,beat=.626+.16*sin(phase*4),tip=.344+.381*cos(phase*4.),breath=math.sin(phase*2.),curl=.321,wave=.8*cos(phase*3.))
   wpen=math.sin(u*pi)**3
   at=V(-.226,.0,3.204+wpen*.833)
   p=at+V(8.665,-22.461-wpen*4.226,4.655+wpen*1.197)
   U=camera(p,at,29.35+wpen*1.89,mode=2,mask=2**j+16,sun=(.646,.35,.591),power=3.17,fog=.0038,sc=(0,0,3.88),extent=14.4,exposure=.97,blur=1.571,t=t)
   U[11]=[5.032,-4.207,7.88,24.079];U[12]=[-3.94,-4.183,7.,-37.111]
   U[19,0]=smooth(0,.46,t)*(1-smooth(duration-.499,duration-.031,t))
   frames.append((U,b))
 save_anim('turn',names,frames)
