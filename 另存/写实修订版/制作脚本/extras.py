"""The pendant, left cord and right cord each have a proper editable pose channel in the main scene."""
def add_cords(s,tmp,names):
 import bpy,json
 items=json.loads((tmp/'extra.json').read_text())
 o=next(o for o in s.objects if o.type=='ARMATURE' and 'S.chest' in o.pose.bones)
 rig=items['rigs'][o.name];bones=[b for b in rig if b['id']>=len(names)]
 if not bones:return
 assert len(bones)==3
 layer=bpy.context.view_layer;active=layer.objects.active
 hidden=o.hide_get();locked=o.hide_select;selected=o.select_get()
 o.hide_select=False;o.hide_set(False);o.select_set(True);layer.objects.active=o
 bpy.ops.object.mode_set(mode='EDIT')
 collection=o.data.collections.new('石珠 · 余摆')
 for v in bones:
  b=o.data.edit_bones.new(v['name']);x,y,z=[r[3] for r in v['base'][:3]]
  b.head=(x,y,z);b.tail=(x,y+.073,z);b.roll=0.
  b.parent=o.data.edit_bones['S.chest'];b.use_connect=False;collection.assign(b)
 bpy.ops.object.mode_set(mode='OBJECT')
 for v in bones:
  name=v['name'];b=o.data.bones[name];b['关节索引']=v['id'];o.pose.bones[name].rotation_mode='QUATERNION'
  assert v['id']==len(names)
  names.append(name)
 o.select_set(selected);o.hide_set(hidden);o.hide_select=locked;layer.objects.active=active
 s['关节名称']=json.dumps(names,ensure_ascii=False)
def weights(o,d,names):
 import numpy as np
 first=int(d['first']);js=d['joint'][first:].astype(int);ws=d['weight'][first:]
 rows=list(range(first,len(o.data.vertices)))
 for g in o.vertex_groups:g.remove(rows)
 for i in range(js.shape[1]):
  j=js[0,i];assert (js[:,i]==j).all()
  group=o.vertex_groups.get(names[j]) or o.vertex_groups.new(name=names[j])
  bins=np.rint(ws[:,i]*2000.).astype(int)
  for v in np.unique(bins):
   if v>0:group.add((np.flatnonzero(bins==v)+first).tolist(),float(v/2000),'REPLACE')
