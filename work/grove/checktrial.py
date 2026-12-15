from pathlib import Path
import json,bpy,sys,numpy as np
sys.path.insert(0,str(Path.cwd()))
import export
for path in ['talk50a','nextS']:
 bpy.ops.wm.open_mainfile(filepath=str(Path(path+'.blend').resolve()),load_ui=False)
 s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE')
 assert len(bpy.data.scenes)==1 and rig['角色']=='S'
 assert all(x.packed_file for x in bpy.data.images if x.source=='FILE')
 assert s.sequence_editor and len(s.sequence_editor.strips)==1 and s.sequence_editor.strips[0].sound.packed_file
 h=next(o for o in s.objects if '仪式兜帽' in o.name)
 prop='显示仪式兜帽';orig=bool(rig[prop]);assert orig==(path=='talk50a')
 for val in [orig,not orig,orig]:
  rig[prop]=val;rig.update_tag();bpy.context.view_layer.update()
  print(path,'hood',val,'hidden?',h.hide_render,h.hide_viewport)
  assert h.hide_viewport==h.hide_render==(not val)
 r0=[];cs=[]
 m=[o for o in s.objects if o.type=='MESH']
 for o in m:
  assert o.parent==rig and '编号' in o
  for mod in o.modifiers:
   if mod.type=='ARMATURE':mod.show_viewport=False
 for i in range(1,s.frame_end+1):
  s.frame_set(i);p=rig.pose.bones
  r0.append(p['S.jaw'].rotation_quaternion.angle)
  cs.append(p['S.toplip'].location[:]+p['S.btmlip'].location[:]+p['S.corner.L'].location[:])
 assert .04<max(r0)<.14 and min(r0)<.005
 assert np.max(np.ptp(cs,axis=0))>.001
 print('OK',s.frame_end,len(m),np.max(r0),np.argmax(r0),flush=True)
 export.animation(s,path)
