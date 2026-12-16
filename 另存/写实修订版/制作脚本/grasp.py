from contact import *
def hinge(s,f,c,digit,rot0,ph=0):
 n=name(c,digit+str(ph));p=central(s,f,c,digit+str(ph))
 b=s.hand(f,c)[:3,:3].astype('d')
 r=b@rot0@np.linalg.inv(b)
 ids=id_tree(s,n)
 s.M[f-1,ids]=at(p,r)@s.M[f-1,ids]
def part_thumb(s):
 for f in range(5440,5621):
  w=smooth(5440,5496,f)*(1.-smooth(5562,5621,f))
  a=keys([(5440,-.128),(5497,-.151),(5516,-.305),(5536,-.251),(5555,-.204),(5620,-.148)],f)[0]
  hinge(s,f,'Y','thumb',rot('y',w*a)@rot('x',.087*w))
def close(s):
 # The thumb rolls across the *outside* of the curled fingers, leaving room for the earth.
 sequence=[(6330,.116,.315,.364,.381,.421,.0),(6363,.136,.337,.391,.41,.437,.084),
   (6375,.188,.519,.563,.597,.674,.235),(6386,.263,.737,.796,.873,1.03,.567),
   (6395,.331,.842,.919,.948,1.138,.757),(6405,.386,.987,1.002,1.016,1.156,.835),
   (6431,.38,.98,1.012,1.032,1.157,.814),(6471,.382,.958,1.007,1.027,1.136,.783),
   (6518,.356,.901,.972,.989,1.073,.749),(6666,.354,.889,.957,.98,1.081,.751)]
 frames=np.arange(6330,6667)
 for f,var in zip(frames,keys(sequence,frames)):
  w=smooth(6330,6365,f)
  grips(s,f,'S',var[:5],.132,w)
  a=var[5]*w
  hinge(s,f,'S','thumb',rot('y',.139*a)@rot('x',a))
  z1,z2=keys([(6330,0,0),(6381,0,0),(6386,.012,.02),(6396,.181,.172),(6405,.322,.247),(6446,.323,.224),(6471,.318,.224),(6510,.27,.174),(6666,.27,.174)],f)
  hinge(s,f,'S','thumb',rot('z',z1))
  hinge(s,f,'S','thumb',rot('y',z2),1)
  for j,d in enumerate(digits[1:]):
   # Slight adduction, independent closing cadence.
   hinge(s,f,'S',d,rot('y',(j-1.54)*a*.129))
def refine(s):
 part_thumb(s);close(s)
if __name__=='__main__':
 s=Stage(2,'tuned');s.src=openanim(s.d/'tuned.anim','r+');s.M=s.src[:,88:].reshape(len(s.src),-1,4,4).swapaxes(2,3);s.U=s.src[:,:88].reshape(-1,22,4)
 refine(s);s.src.flush()
 for f in (5498,5516,5524,5535,6371,6386,6396,6404,6446,6510):
  print(f,hand_dist(s,f,'Y' if f<5577 else 'S'),soil_dist(s,f) if f>=5535 else '')
