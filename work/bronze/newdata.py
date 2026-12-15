import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from export import animation
for k,base in [('01','master'),('02','cast')]:
 s=next(s for s in bpy.data.scenes if s.name.startswith(k))
 animation(s,'verified-'+base)
