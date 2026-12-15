import bpy, numpy as np,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
id=rig['角色']
assert len(bpy.data.scenes)==1
assert len(rig.data.bones)==90
assert len(s.sequence_editor.strips)==1
t=s.sequence_editor.strips[0]
print('声音',t.sound.filepath,t.sound.packed_file.size,t.frame_final_duration)
assert t.sound.packed_file and t.sound.packed_file.size>30000
assert len(s.timeline_markers)==2
bio=rig.animation_data.action
print(s.name,len(s.objects),bio.name,s.frame_end)
def transform(k):
 p=rig.pose.bones[id+'.'+k]
 return np.array(p.matrix)@np.linalg.inv(np.array(p.bone.matrix_local))@np.asarray(p.bone['原点变换']).reshape(4,4)
rot=[]
for i in range(1,s.frame_end+1):
 s.frame_set(i)
 J=np.linalg.inv(transform('skull'))@transform('jaw')
 theta=np.arctan2(J[0,2],J[0,0])
 assert np.max(np.abs(J[1,:3]-[0,1,0]))<1.e-4
 rot.append(theta)
 assert np.isfinite(theta) and .02195<theta<.421
assert abs(np.ptp(rot)-bio['下颌幅度'])<.00002
print('开合角',min(rot),max(rot),np.ptp(rot))
if '--' in sys.argv:
 pre=sys.argv[sys.argv.index('--')+1]
 s.render.engine='CYCLES';s.cycles.samples=4;s.render.resolution_percentage=24
 s.render.image_settings.file_format='JPEG'
 for num,j in enumerate((1,np.argmax(rot)+1)):
  s.frame_set(int(j))
  s.render.filepath=str(Path(f'prev/{pre}{num}.jpg').resolve())
  bpy.ops.render.render(write_still=True)
print('VOICE AND JAW OK')
