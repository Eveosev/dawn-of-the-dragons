from core import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='合成测试'
meta,v,f,U,M=read('sun','all');configure(s,len(U))
assemble(s,meta,v,f,U,M)
for t in (0,51,63,78.5,114,126,137,158,181,186,222,238,281):
 s.frame_set(1+round(t*24))
 print(t,[o.name[:3] for o in s.objects if o.type=='MESH' and not o.hide_render])
 log('active',t)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('trial.blend').resolve()),compress=True)
log('已保存')
