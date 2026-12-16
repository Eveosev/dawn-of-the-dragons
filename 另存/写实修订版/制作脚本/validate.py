from stage import *
def check(k):
 s=Stage(k,'tuned');a=Stage(k,'master')
 diff=np.abs(s.U-a.U);top=diff.max(axis=(0,2))
 print('uniforms',[(i,float(d)) for i,d in enumerate(top) if d>1e-6])
 assert np.array_equal(s.U[:,0,3],a.U[:,0,3])
 report={'frames':len(s.U),'shots':len(s.cuts)-1,'maxUniformDelta':float(top.max()),'visibilityEqual':True}
 peak=np.zeros(len(s.names));mean=0;maxf=0;per=[]
 for i in range(0,7200,120):
  dif=np.abs(s.M[i:i+120]-a.M[i:i+120]);mean+=dif.mean()
  peak=np.maximum(peak,dif.max(axis=(0,2,3)))
  per.extend(dif.max(axis=(1,2,3)))
 print('matrix max, mean, peak frame',peak.max(),mean/60,np.argmax(per)+1,[(s.names[j],round(peak[j],6))for j in np.argsort(-peak)[:6]])
 report.update(maxJointDelta=float(peak.max()),avgJointDelta=mean/60)
 for attr in ('M','U'):assert np.isfinite(getattr(a,attr)).all()
 (s.d/'verification.json').write_text(json.dumps(report,indent=2))
 assert peak.max()<.0009 and top.max()<.0003,"review animation deltas"
if __name__=='__main__':check(int(sys.argv[1]))
