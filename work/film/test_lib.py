import bpy,sys,pathlib,numpy as np,json
root=pathlib.Path('../../outputs/巨龙的黎明·第一集/角色资产库').resolve()
def coords(geo):
 dag=bpy.context.evaluated_depsgraph_get()
 evaluated=geo.evaluated_get(dag)
 v=np.empty(len(evaluated.data.vertices)*3,'f')
 evaluated.data.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
# Append as a library into a completely new, empty file.
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
with bpy.data.libraries.load(str(root/'龙族角色.blend'),link=False,assets_only=True) as (data,items):
 items.collections=data.collections[:];items.actions=data.actions[:]
print('APPENDED',len(items.collections),len(items.actions))
assert len(items.collections)==5 and len(items.actions)==31
for c in items.collections:
 s.collection.children.link(c)
 assert len(c.objects)==2
 rig=next(o for o in c.objects if o.type=='ARMATURE')
 m=next(o for o in c.objects if o.type=='MESH')
 code=rig['角色']
 assert m.parent==rig and m.modifiers[0].object==rig
 print(code,rig.name,len(rig.pose.bones),m.name,len(m.data.vertices),len(m.vertex_groups),tuple(c.preview.image_size))
 assert len(rig.pose.bones)==90 and len(m.vertex_groups)==90 and not rig.hide_viewport
 for a in items.actions:
  if not a['兼容骨架'].startswith(code):continue
  rig.animation_data.action=a
  rig.animation_data.action_slot=a.slots[0]
  n=int(a.frame_end);vs=[]
  for f in (1,n//4,n//2,n):
   s.frame_set(f);p=coords(m)
   assert np.isfinite(p).all() and np.max(abs(p))<25
   vs.append(p)
  delta=max(np.max(np.abs(vs[j]-vs[0])) for j in [1,2,3])
  seam=np.max(np.abs(vs[0]-vs[-1]))
  print(' ',a.name,round(delta,4),round(seam,4),tuple(a.preview.image_size))
  assert delta>.062
  if a.use_cyclic:assert seam<.0007
 s.collection.children.unlink(c)
print('APPEND AND ACTION TESTS OK',flush=True)
