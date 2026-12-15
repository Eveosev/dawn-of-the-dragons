import bpy, numpy as np
print(bpy.app.version_string,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
obj=bpy.data.objects.new('测试',None)
s.collection.objects.link(obj)
a=bpy.data.actions.new('test')
obj.animation_data_create().action=a
fc=a.fcurves.new('location', index=0,action_group='test')
print('slot', a.slots[:],obj.animation_data.action_slot)
p=fc.keyframe_points;p.add(2)
p.foreach_set('co',np.asarray([1,3,50,-60],'f'))
p.foreach_set('interpolation',np.full(2,1,'i'))
fc.update()
print('interpolation',p[0].interpolation)
print('slots',a.slots[:])
s.frame_set(4)
print('v',obj.location)
obj.animation_data.action_slot=a.slots[0]
s.frame_set(4)
print('v',obj.location)
seq=s.sequence_editor_create()
print('sequences',hasattr(seq,'strips'),hasattr(seq,'sequences'),hasattr(bpy.types.Sound,'pack'))
bpy.ops.object.armature_add()
ar=bpy.context.object
buf=np.zeros(16,'f')
print('bones',ar.pose.bones[0].matrix)
try:
 ar.pose.bones.foreach_get('matrix',buf)
 print(buf)
except Exception as e: print(e)
print('scenes',s.eevee.taa_render_samples)
print('font',dir(bpy.context.scene.world))
