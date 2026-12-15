from pathlib import Path
p=Path('pigment.py')
s=p.read_text();s=s[:s.index(' # keep albedo')]+''' # fade across flat-lit skin before the hairline in the source material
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
 # preserve diffuse reflectance and baked attenuation even at a curved UV transition
 c=paint(c,sample*tint,blend)/np.maximum(.06,paint(np.ones_like(c),sample,blend))
 return uv,blend,c
'''
p.write_text(s)
p=Path('people.py');s=p.read_text().replace('-.095*jaw-.064*chin','-.062*jaw-.047*chin').replace('1.217+.259*jaw+.13*cheek+.852*nose+.29*muzzle','1.226+.277*jaw+.142*cheek+.811*nose+.257*muzzle').replace('14.5*nose-16.8*brow-22.3*muzzle-24.1*chin-10.*jaw-6.03*lip','14.5*nose-15.3*brow-16.5*muzzle-21.4*chin-9.1*jaw-4.143*lip').replace('9.1*nose+3.2*lip','6.94*nose+.9*lip').replace('  if k==\'S\':pos+=Y*(.003 if i else -.001)','  if k==\'S\':pos+=Y*(.002 if i else .0034)').replace(' g.orb(at(a,(0,-84,H)),np.array([28.5,14.65,21.7])*u',' g.orb(at(a,(0,-84,H)),np.array([28.5,12.5,16.7])*u')
s=s.replace('z+.043*z*jaw+1.26*nose+2.7*muzzle','z-.019*z*jaw+1.26*nose+2.7*muzzle')
s=s.replace("  bl=1.-(1.-blink)*op","  bl=1.-(1.-blink)*(op*(.904 if a.fem else .978))")
s=s.replace('V(0,3.9*smooth(.57,1.,blink)','V(0,5.1*smooth(.57,1.,blink)')
# Slight UV shadow rim at lid margin
s=s.replace("if k in 'NS':\n  wr=", "if k in 'NS':\n  wr=")
p.write_text(s)
p=Path('occlude.py');s=p.read_text().replace('a[:,7]==20','np.isin(a[:,7],[20,30,31])');p.write_text(s)
