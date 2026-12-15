import bpy,sys,numpy as np,pathlib
root=pathlib.Path('../../outputs/巨龙的黎明·第一集').resolve()
lib=root/'角色资产库/龙族角色.blend'
film=[s for s in bpy.data.scenes]
with bpy.data.libraries.load(str(lib),link=False,assets_only=True) as (data,items):
 items.collections=data.collections[:];items.actions=data.actions[:]
for c in items.collections:
 rig=next(o for o in c.objects if o.type=='ARMATURE')
 mesh=next(o for o in c.objects if o.type=='MESH')
 code=rig['角色']
 for s in film:
  existing=next((o for o in s.objects if o.type=='ARMATURE' and o.get('角色')==code),None)
  if existing is None:continue
  pa=lambda b:b.parent.name if b.parent else None
  err=max(np.abs(np.asarray(b.matrix_local)-np.asarray(existing.data.bones[b.name].matrix_local)).max() for b in rig.data.bones)
  pa_ok=all(pa(b)==pa(existing.data.bones[b.name]) for b in rig.data.bones)
  shot=next(o for o in s.objects if o.type=='MESH' and o.parent==existing)
  print('Match',s.name,c.name,'bones',len(rig.data.bones),'max error',err,'parents',pa_ok,'meshes',len(mesh.data.vertices),len(shot.data.vertices))
  print('Rig',rig.name,existing.name,'Mesh',mesh.name,shot.name)
  if code=='N':print([x.name for x in rig.data.bones])
  assert pa_ok and err<.0001
print('RIG COMPATIBILITY OK')
