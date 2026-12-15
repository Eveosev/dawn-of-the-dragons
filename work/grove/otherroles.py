import bpy,sys,json,os
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path.cwd()))
import perform as p
p.HERE=Path('../stage02/角色资产库').resolve()
details={}
for cue in range(1,59):
 sys.argv=['blender','--','--cue',str(cue),'--out','inspection.blend']
 if cue==58:sys.argv+=['--role','K']
 a=p.arguments()
 curve=p.articulation(a)
 n=curve[0]
 for v in curve[1:]:assert len(v)==n and np.isfinite(v).all()
 if a.dialogue:assert np.max(curve[1])>.12
 else:assert np.max(curve[1])==0.
 if cue not in (7,19,25,30,35,40,28,14,20,50,57):continue
 s,rig,act=p.load_scene(a);p.animate(a,rig,act,*curve);p.setup_camera(s,a,rig)
 s.frame_set(int(np.argmax(curve[1]))+1)
 if a.dialogue:assert rig.pose.bones[a.role+'.jaw'].rotation_quaternion.angle>.01
 print('Verified',cue,rig.name,n,len(rig.pose.bones),flush=True)
 meshes=[o for o in s.objects if o.type=='MESH']
 details[a.role]=[len(rig.pose.bones),len(meshes),sum(len(o.data.vertices) for o in meshes),[o.name for o in meshes]]
print('Passed 58 WAVs,',details)
Path('peopleStats.json').write_text(json.dumps(details,ensure_ascii=False))
