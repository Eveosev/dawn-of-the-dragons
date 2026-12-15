from skin import *
# anchor coordinates on each polarized skin study
reg={
 #           cx     cy  dist   hair    nose Mouth tip chin   left eye outer width  mouth half-width   face halfwidth
 'Y':(438.,400.,127.4,116.,561.,665.,829.,67.,97.,265.),
 'A':(1282.,386.,124.,124.,545.,651.,830.,66.,101.,267.),
 'N':(368.,288.,101.,68.,419.,510.,666.,46.,82.,207.),
 'K':(1056.,298.,101.,87.,429.,518.,673.,48.,82.,213.),
 'S':(1756.,259.,115.,34.,336.,492.,712.,48.,146.,240.)}
tints={'Y':(.927,.988,1.16),'A':(1.046,1.031,1.026),'N':(1.058,1.07,1.09),'S':(.714,1.025,1.067),'K':(1.019,1.031,1.039)}
def facemap(a,v,w,c,lip,fn):
 k=a.k
 x,y,z=v.T;ab=np.abs(x);f=a.fem;o=a.orc
 cx,cy,dist,top,no,mo,chin,ew,mw,fw=reg[k]
 # projected coordinates on a curved grid, compensate for frontal foreshortening
 m=67.35 if f else 71.18
 lipz=z+m+.00235*ab**2
 # anchor vertical direction at the exact edge of the upper lip
 zc=lipz-m
 fmo=bell(lipz,0,20.)*step(52,24,ab)
 zo=z+(zc-z)*fmo
 shaft=PchipInterpolator([-112,-m-11,-m,-39.,-15,0,18,64.,98.],[chin,mo+(44. if f or o else 29.),mo,no,cy+(no-cy)*.392,cy,cy-(73 if f else 46 if not o else 52),top,top-117])
 ty=shaft(np.clip(zo,-128,100))
 # delta away from the centre of the mouth
 ty+=fmo*np.minimum(1,(ab/24.)**2)*(5.6 if f else 22. if o else 12.)
 # coordinate masks separate by anatomy, e.g. the tusks are separate moving geometry
 diff=ab-32.87
 sf=np.sign(x)
 sx=dist/32.87
 width=V(np.interp(z,[-133,-100,-73,-46,-16,0,32,78,119],[56,55,61,66,69,69,69,65,60]))
 edge=step(33,64,ab)
 sc=sx*(1.-edge)+fw/width*edge
 tx=ab*sc
 # lids, winged eyeliner. suppress iris and sclera contact on the interior of the model.
 lid=step(13.7,4.1,abs(z))*step(21.,12.,abs(diff))
 d=diff/14.5
 off=2 if k!='S' else 1
 tx+=lid*(dist+ew*d-tx)
 yy=z+(0.98 if not f else .12)-.144*diff
 sgn=step(-1.,.65,yy)
 ty+=lid*((1.-sgn)*np.maximum(ty,cy+(28 if f else 16)-d*(6.2 if f else 2.))+sgn*np.minimum(ty,cy-(15 if f else 12.1)-d*(4.1 if f else 2.))-ty)
 # map nose wings and cupid's bow independently
 nose=bell(z,-35,14.5)*step(30,16,ab)
 tx+=nose*(ab*({'N':3.41,'Y':3.39,'A':3.59,'K':3.008,'S':4.34}[k])-tx)
 tx+=fmo*(ab*mw/(25 if f else 28)-tx)
 if k=='K':tx+=2.4*sf*step(40,-24,z)
 if k=='N':tx+=3.2*sf*step(40,-24,z)
 if k=='A':tx+=1.23*sf
 # avoid hair shadows at temple, ears or neck, and exclude the throat and mouth bag
 tint=V(tints[k])
 uv=np.stack([cx+tx*sf,ty],-1)/V([1682,935] if f else [2098,749])
 edgey=step(-34,-61,y)
 blend=step(-118,-98,z)*step(72,59,ab)*edgey*step(72,54,z)*step(top-5,top+27,ty)
 inner=step(-110,-94,y-.014*ab**2)*step(29,21,ab)*step(21,11,abs(lipz))
 blend*=1.-inner
 # mask the lash lines against texture transfer to the blink folds
 inner_lid=step(7.,3.,abs(yy))*step(17.,10.,abs(diff))
 blend*=1.-.908*inner_lid
 c=paint(c,rgb('241b20' if not o else '211d16'),inner_lid*.858)
 # fade across flat-lit skin before the hairline in the source material
 from PIL import Image
 from scipy.ndimage import map_coordinates
 tex=np.asarray(Image.open('geo/'+('fa' if f else 'ma')+'.png').convert('RGB'))
 q=[uv[:,1]*tex.shape[0]-.5,uv[:,0]*tex.shape[1]-.5]
 sample=np.stack([map_coordinates(e,q,order=1,mode="nearest") for e in np.moveaxis(tex,-1,0)],axis=1)/255.
 # edge of texture photographs; limit to face oval
 pupil_x=(ab/65.)**2
 oval=1.13-.287*step(1.,59.,z)-.205*step(-32.,-102.,z)
 coverage=step(oval+.017,oval-.167,ab/64.)
 if k=='S':coverage=step(oval+.097,oval-.1,ab/64.)
 blend*=coverage*step(59,39,z)*step(-46,-69,y)
 blend*=1.-.785*step(39,57,ab)*step(.369,.176,sample.mean(1))
 if k=='S':
  # Avoid carrying the eye white onto the outside of a closed eyelid.
  m=step(11.,4.,abs(yy))*step(21.,12.,abs(diff))
  blend*=1.-.954*m
  c=paint(c,rgb('4b5739'),step(7.,3.3,abs(yy))*step(17.,12.,abs(diff))*.788)
  c=paint(c,rgb('101b15'),bell(yy,.14,.822)*step(17.,13.,abs(diff))*.732)
  # soften the dark stripes where ink meets the cheek and forehead
  ink=step(.26,.069,sample[:,0]-sample[:,2])
  blend*=1.-ink*(.23+.526*step(13.,36.,z))
  blend*=1.-.51*step(18.,36.,z)
  blend*=1.-.37*step(24.,48.,ab)
  c=paint(c,rgb('20251e'),step(-42.,-86.,z)*step(28.,57.,ab)*edgey*.43)
 # preserve diffuse reflectance and baked attenuation even at a curved UV transition
 c=paint(c,sample*tint,blend)/np.maximum(.06,paint(np.ones_like(c),sample,blend))
 return uv,blend,c
