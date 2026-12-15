import bpy,os,math,numpy as np
assets=[c for c in bpy.data.collections if c.asset_data]
acts=[a for a in bpy.data.actions if a.asset_data]
assert len(assets)==5 and len(acts)==34
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
print('data',len(assets),len(acts),len(bpy.data.scenes),[i.name for i in bpy.data.images if i.packed_file],flush=True)
last=bpy.context.window.scene
for sc in bpy.data.scenes:
 if sc.name.startswith('02'): continue
 bpy.context.window.scene=sc
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 assert all(o.parent==arm and not (o.hide_render or o.hide_viewport) and o.modifiers[0].object==arm for o in sc.objects if o.type=='MESH')
 ident=arm.name.split(' · ')[0]
 old=arm.animation_data.action
 for a in [a for a in acts if a.name.startswith(ident)]:
  arm.animation_data.action=a
  arm.animation_data.action_slot=a.slots[0]
  ch=a.layers[0].strips[0].channelbags[0].fcurves
  assert len(ch)==len(arm.pose.bones)*10
  assert a.preview_ensure().image_size[0]>0
  v=np.zeros(16*len(arm.pose.bones),'f')
  d=[]
  for fr in [1,int(a.frame_end/2),int(a.frame_end)]:
   sc.frame_set(fr);arm.pose.bones.foreach_get('matrix',v)
   assert np.isfinite(v).all();d.append(v.copy())
  if a.use_cyclic:assert np.max(abs(d[0]-d[-1]))<.0001
  assert np.max(abs(d[0]-d[1]))>.0001,a.name
 print(ident,len(arm.data.bones),'OK',flush=True)
 arm.animation_data.action=old
 arm.animation_data.action_slot=old.slots[0]
bpy.context.window.scene=last
