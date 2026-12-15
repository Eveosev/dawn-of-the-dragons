from passage import *
cuts=[round(q[0]*24) for q in grove_start]
pairs=[(cuts[5],cuts[9]),(cuts[19],cuts[23]),(cuts[27],cuts[28]),(6304,6484)]
def filmFrames():
 return [j for a,e in pairs for j in range(a,e)]
def test():
 titles=[];fr=[];times=[];labels=[]
 for a,e in pairs:
  print(a,e,flush=True)
  for i in range(a,e):
   j=int(np.searchsorted(cuts,i,side="right")-1)
   if i==cuts[j] or i==a:times.append(len(fr));labels.append(grove_start[j][1])
   u,b=forests(j,i/24.,(i-cuts[j])/(cuts[j+1]-cuts[j]))
   u[19,0]=.027+.973*smooth(-1,6,i-a)*(1.-smooth(e-8,e,i))
   fr.append((u,b))
 times.append(len(fr))
 print('trial',len(fr),times,labels)
 assert len(fr)==768
 reportframes('testfilm','woods',fr)
 Path('sample.cuts').write_text(''.join(str(int(x))+'\n' for x in times))
 Path('sample.labels').write_text('\n'.join(labels))
def build():
 import studio
 times=np.loadtxt('sample.cuts',dtype=int)[:-1]
 labels=Path('sample.labels').read_text().splitlines()
 s,groups,U=studio.init_scene('02  萨尔的左掌','woods','testfilm')
 studio.shoot(s,U,times,labels)
 studio.save(s,'testfilm.blend',506)
def subs():
 from titles import File,text_pic,gold
 fo=File('sample.bin')
 pos=0
 for a,e in pairs:
  for x,z,r,v,*_ in CUES:
   if round(x*24)>=e or round(z*24)<=a:continue
   if round(z*24)<a+7:continue
   im=text_pic(v,84,4,-1,'#fff6df',7)
   fo.panel(max(0.,(pos-a)/24+x,pos/24+.09),min((pos-a)/24+z,(pos+e-a)/24-.143),im,y=1950,fade=(.071,.126))
  pos+=e-a
 fo.close()
def film():
 from film_render import encode
 encode('sample','prayer_v.mp4',0,768,11,6272,3840,'x264')
if __name__=='__main__':
 for a in sys.argv[1:]:globals()[a]()
