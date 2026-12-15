import bpy,json,os,sys
from pathlib import Path
s=next(s for s in bpy.data.scenes if s.name.startswith('02'))
assert len(bpy.data.images)>=6
imgs=[i.name for i in bpy.data.images if i.source=='FILE']
assert len(imgs)==6 and all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert s.frame_start==1 and s.frame_end==7200 and s.render.fps==24
assert s.render.resolution_x==3840 and s.render.resolution_y==2160
assert len(bpy.data.sounds)==3 and all(snd.packed_file for snd in bpy.data.sounds)
assert len(s.sequence_editor.strips)==3
for tr in s.sequence_editor.strips:
 assert tr.type=='SOUND' and tr.frame_final_duration==7200 and tr.frame_start==1 and not tr.mute
assert len(s.timeline_markers)==95
assert [m.frame for m in sorted(s.timeline_markers,key=lambda x:x.frame)]==[x['first']+1 for x in json.load(open('sequence.json'))]
assert all(o.parent and o.parent.type=='ARMATURE' for o in s.objects if o.type=='MESH' and '静景编号' not in o)
for arm in (o for o in s.objects if o.type=='ARMATURE'):
 assert len(arm.pose.bones)>0
 if arm['角色']=='S':assert len(arm.pose.bones)==67
print('scene',s.name,s.frame_current,'materials',len(bpy.data.materials),'armatures',len(bpy.data.armatures),'images',imgs,'sounds',[x.name for x in bpy.data.sounds],flush=True)
print('Structure checks passed',flush=True)
