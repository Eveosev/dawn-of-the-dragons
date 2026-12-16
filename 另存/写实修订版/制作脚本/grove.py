"""Assemble the full second episode from the extracted source and the three cord joints."""
from stage import *
from cinema import lights
from dialogue import act
import acting,palms,earth,grasp
def make():
 s=Stage(2,'tuned',True)
 for op in (act,acting.run,palms.stagehands,grasp.refine,lights,palms.camera,earth.pour):
  print(op.__module__,op.__name__,flush=True)
  op(s)
 for i in range(0,7200,120):
  assert np.isfinite(s.src[i:i+120]).all()
 s.src.flush()
if __name__=='__main__':make()
