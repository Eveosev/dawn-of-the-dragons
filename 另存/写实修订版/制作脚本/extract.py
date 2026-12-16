import bpy,numpy as np,json,sys,runpy,os
from pathlib import Path
path,prefix,tag=sys.argv[sys.argv.index('--')+1:]
s=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
data={'names':json.loads(s['关节名称']),'props':json.loads(s['通道表']),'rigs':{},'meshes':[], 'cam':s.camera.name, 'fx':s['合成器'],'lens':s.camera.data.sensor_width}
for o in s.objects:
 if o.type=='ARMATURE' and '角色' in o:
  data['rigs'][o.name]=[dict(name=b.name,id=b['关节索引'],base=[list(row) for row in b.matrix_local],parent=b.parent['关节索引'] if b.parent else -1) for b in o.data.bones]
 if o.type=='MESH' and '编号' in o: data['meshes'].append([o['编号'],o.name,len(o.data.vertices),len(o.data.polygons),o['镜头掩码']])
data['meshes'].sort()
Path(tag+'.json').write_text(json.dumps(data,ensure_ascii=False))
runpy.run_path(path)['animation'](s,tag,0)
