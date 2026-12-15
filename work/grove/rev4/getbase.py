import bpy,numpy as np
from pathlib import Path
o=bpy.data.objects
s=bpy.context.scene
def dump(ob,key):
 # Use only the head region and hands from the CC0 bundle.
 mesh=ob.data
 mods=list(ob.modifiers)
 print('Source',key,ob.name,'obj',np.array(ob.matrix_world).round(5).tolist(),'mod',[(m.type,m.show_viewport,m.levels,m.total_levels) for m in mods])
 for lev in [0,1,2] if mods and 'hand' not in key else [0,1] if mods else [0]:
  if lev:
   orig=ob.copy();orig.data=ob.data.copy()
   s.collection.objects.link(orig);orig.hide_set(False);orig.hide_viewport=False
   m=orig.modifiers[0];m.show_viewport=True;m.levels=min(m.total_levels,lev)
   dg=bpy.context.evaluated_depsgraph_get();dg.update()
   inst=orig.evaluated_get(dg);data=inst.to_mesh()
  else:data=mesh
  v=np.empty(len(data.vertices)*3,'f');data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
  m=np.array(ob.matrix_world);q=v@m[:3,:3].T +m[:3,3]
  print(' coords',key,lev,len(v),'local',v.min(0).round(5),v.max(0).round(5),'global',q.min(0).round(5),q.max(0).round(5))
  key2=key
  data.calc_loop_triangles();f=np.empty(len(data.loop_triangles)*3,'i');data.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
  if key in ('F','M'):
   f=f[(q[f,2]>q[:,2].max()-.298).all(1)]
   ids=np.unique(f.ravel());v=v[ids];f=np.searchsorted(ids,f)
  np.savez('geo/'+key2+str(lev)+'.npz',v=v,f=f,m=m)
  if lev:inst.to_mesh_clear();bpy.data.objects.remove(orig,do_unlink=True)
for name,key in [('GEO-body_male_realistic','M'),('GEO-body_female_realistic','F'),('GEO-body_male_realistic.eye.L','Meye'),('GEO-body_female_realistic.eye.L','Feye'),('GEO-head_animation_realistic','A'),('GEO-head_animation_realistic.sclera.L','Aeye'),('Jaw - Realistic','jaw'),('Hand  - Realistic','hand')]:
 dump(o[name],key)
