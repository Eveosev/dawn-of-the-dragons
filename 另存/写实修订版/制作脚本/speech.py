"""Map measured audio onsets to articulation. Original rig performance supplies the semantic emphasis."""
from probe import *
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter,sosfilt
import soundfile as sf
def envelope(row):
 x,hz=sf.read(root/row['录音相对路径'],always_2d=True)
 x=x.mean(axis=1)
 # Vowels, consonant closure and the high frequency release use separate bands.
 def band(lo,hi):
  y=sosfilt(butter(3,[lo,min(hz*.483,hi)],fs=hz,btype='bandpass',output='sos'),x)
  a=np.concatenate([[.0],np.cumsum(y*y)])
  return lambda i,j: np.sqrt(np.maximum(.0,(a[j]-a[i])/(j-i+1)))
 voiced,noise=band(100,1620),band(3300,7900)
 start=float(row['起声秒'])
 offset=max(0,round(start*24)-3)
 ids=np.arange(offset,min(7200,round((start+len(x)/hz)*24)+4))
 center=((ids/24.-start+.024)*hz).astype(int)
 i=(center-int(.029*hz)).clip(0,len(x));j=(center+int(.026*hz)).clip(0,len(x))
 v,n=voiced(i,j),noise(i,j)
 v=np.clip(v/max(np.percentile(v,93),1.e-6),0,1.21)
 n=np.clip(n/max(np.percentile(n,96),1.e-6),0,1.25)
 occlusion=n/(.23+v+n)
 aperture=smooth(.017,.136,v)*np.power(v,.508)*(1.-.41*occlusion)
 return ids,gaussian_filter1d(aperture,.67),gaussian_filter1d(occlusion,.58),gaussian_filter1d(v,.52)
def gesture(points):
 t=np.array([p[0] for p in points]);a=np.arange(t[0],t[-1]+1);return zip(a-1,keys(points,a))
def angles(s,a,c):
 A=s.M[a,s.idx[c+'.skull']];B=s.M[a,s.idx[c+'.jaw']]
 Q=np.linalg.inv(A)@B
 return np.arctan2(Q[:,0,2],Q[:,0,0])
def dragons(s):
 chin=np.array([-.361,0,-.19])
 for row in cues(1):
  preset=row['预设']
  if 'inner' in preset:continue
  c=preset[0];ids,aperture,noise,v=envelope(row)
  j=angles(s,ids,c);peak=float(np.percentile(j,94))
  strength= {'N_soft':.119,'T_call':.363,'T_fear':.216}.get(preset,.251)
  strength=np.clip(peak*.67+strength*.33,.117,.432)
  # Keep the original mandibular accent. Return to breathing aperture when the voice rests.
  close=.014+.014*noise
  target=.42*j+.58*(close+aperture*strength)
  target=np.where((v<.015)&(j>.062),j*.66+close*.34,target)
  delta=target-j
  delta[:3]*=[0,.36,.88];delta[-3:]*=[.88,.36,0]
  for i,d in zip(ids,delta):s.M[i,s.idx[c+'.jaw']]=s.M[i,s.idx[c+'.jaw']]@at(chin,rot('y',d))
 # Time in Blender frames, ocular azimuth, pitch, lid aperture delta, brow elevation, breathing jaw.
 beats={
 'Z':[
 [(115,0,0,0,0,0),(145,.011,.008,.014,.003,.004),(158,.083,-.039,.068,.007,.014),(165,.077,-.045,.05,.005,.009),(188,-.037,.02,-.068,-.006,.002),(201,-.039,.021,-.046,-.002,.002),(220,0,0,0,0,0)],
 [(2326,0,0,0,0,0),(2372,.056,-.04,.015,-.004,.008),(2401,.118,-.05,.056,.006,.035),(2424,.106,-.044,.045,.007,.011),(2437,.094,-.029,.037,.005,.026),(2445,.086,.02,-.013,-.003,.015),(2466,-.006,.014,-.066,-.004,-.002),(2497,0,0,0,0,0)],
 [(6150,0,0,0,0,0),(6198,.04,-.019,.012,0,.004),(6259,.046,.031,-.024,-.004,.002),(6355,.047,.03,-.018,-.002,0),(6390,.117,-.053,.08,.012,.021),(6417,.126,-.103,.114,.019,.026),(6431,.082,-.09,.106,.012,.027),(6446,.091,-.066,.094,.01,.019),(6480,.02,-.027,.063,.007,.037),(6506,.04,.019,.041,.005,.018),(6549,-.025,.042,-.04,-.002,.017),(6616,0,0,0,0,0)]],
 'N':[
 [(1380,0,0,0,0,0),(1425,-.019,.009,.024,.008,0),(1456,-.043,.061,.043,.01,0),(1466,-.04,.079,.02,.003,.005),(1506,0,0,0,0,0)],
 [(1721,0,0,0,0,0),(1757,.034,.042,-.047,-.009,0),(1800,.039,-.041,-.082,-.015,0),(1860,-.019,-.039,-.058,-.013,0),(1892,-.058,-.048,.012,-.004,0),(1932,0,0,0,0,0)],
 [(5376,0,0,0,0,0),(5456,-.016,.031,-.038,-.003,.004),(5463,-.081,-.057,.064,.011,.016),(5499,-.076,-.052,.073,.013,.031),(5536,0,0,0,0,0)],
 [(5797,0,0,0,0,0),(5843,.021,-.028,.056,.012,.04),(5871,.02,-.027,.041,.011,.029),(5881,-.084,.077,-.038,-.007,.006),(5948,-.08,.069,-.025,-.004,.008),(6013,0,0,0,0,0)],
 [(6254,0,0,0,0,0),(6302,.044,.089,-.064,-.009,0),(6329,.051,.081,-.033,-.006,.009),(6372,.039,.094,-.087,-.012,.021),(6390,0,0,0,0,0)],
 [(6743,0,0,0,0,0),(6789,.034,.056,.016,.004,.019),(6831,.051,.076,-.029,-.004,.011),(6862,.082,.105,-.106,-.012,.003),(6923,.078,.126,-.087,-.009,.001),(6955,0,0,0,0,0)]],
 'T':[
 [(1577,0,0,0,0,0),(1621,.087,.019,.048,.01,.013),(1669,.077,.029,.039,.007,0),(1684,-.037,.08,-.051,-.007,0),(1726,0,0,0,0,0)],
 [(4860,0,0,0,0,0),(4901,-.037,.086,-.062,-.008,.01),(4949,-.032,.091,-.047,-.006,.004),(4963,.054,-.039,.031,.008,.005),(5022,0,0,0,0,0)],
 [(5259,0,0,0,0,0),(5299,-.067,.053,-.04,-.004,.006),(5321,-.077,.067,-.065,-.007,.011),(5334,.059,-.035,.048,.011,.032),(5382,.05,-.034,.06,.008,.001),(5422,.006,-.03,.036,.006,0),(5458,0,0,0,0,0)]]}
 for c,seq in beats.items():
  for event in seq:
   for i,(yaw,pitch,op,brow,jaw) in gesture(event):
    s.M[i,s.idx[c+'.jaw']]=s.M[i,s.idx[c+'.jaw']]@at(chin,rot('y',jaw))
    for side,suffix in [(-1,'R'),(1,'L')]:
     e=np.array([.39,side*.742,.249]);r=rot('z',side*1.062)@rot('y',-.032)@rot('x',side*.31)
     for part,local in [('eye',rot('z',side*yaw)@rot('y',pitch)),('up',rot('y',-op*.687)),('dn',rot('y',op*.457)),('brow',rot('x',side*brow*1.87))]:
      idx=s.idx[c+'.'+part+suffix];d=at(e,r@local@r.T)
      if part=='brow':d[:3,3]+=r[:,2]*brow
      s.M[i,idx]=s.M[i,idx]@d
