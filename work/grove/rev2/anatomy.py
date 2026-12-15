import bpy, numpy as np
from pathlib import Path
for t in bpy.data.texts:print(t.name,t.as_string()[:400])
print('scenes',list(bpy.data.scenes.keys()))
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 m=ob.data
 print(ob.name,ob.data.name,len(m.vertices), 'size',np.array(ob.dimensions).round(3),'groups',len(ob.vertex_groups), 'shapes',list(m.shape_keys.key_blocks.keys())[:8] if m.shape_keys else [],'mat',list(m.materials.keys()),'mod',[a.type for a in ob.modifiers])
 if ob.asset_data:print(' ',ob.asset_data.license,ob.asset_data.author)
for o in bpy.data.collections:
 if o.asset_data:print('Collection',o.name,o.asset_data.license,o.asset_data.author)
