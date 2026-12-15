from pathlib import Path
import bpy,numpy as np,hashlib
def validate(p):
 bpy.ops.wm.open_mainfile(filepath=str(Path(p).resolve()),load_ui=False)
 h=hashlib.sha256();a=hashlib.sha256();coords=[]
 for s in bpy.data.scenes:
  bpy.context.window.scene=s
  for t in [1,123,417,802] if s.frame_end==960 else [1,1635,2851,3444,4596,5680,6242,6901,7200]:
   s.frame_set(t)
   h.update(np.asarray(s.camera.matrix_world,dtype='f').tobytes())
   for rig in sorted([x for x in s.objects if x.type=='ARMATURE'],key=lambda o:o.name):
    m=np.empty(len(rig.pose.bones)*16,'f')
    rig.pose.bones.foreach_get('matrix',m);h.update(m.tobytes())
  for o in sorted([o for o in s.objects if o.type=='MESH'],key=lambda x:x.name):
   m=o.data
   n=len(m.vertices)
   vert=np.empty(n*3,'f')
   m.vertices.foreach_get('co',vert)
   colors=np.empty(n*4,'f')
   m.attributes['原色'].data.foreach_get('color',colors)
   if o.get('代号')=='N':
    coords.append([vert[0],colors[0]])
    vert[0]=0.;colors[0]=0.
   js=np.empty(n,'i');m.attributes['关节索引'].data.foreach_get('value',js)
   h.update(js.tobytes());h.update(vert.tobytes());h.update(colors.tobytes())
  for tm in s.timeline_markers:h.update(str((tm.frame,tm.name)).encode())
  if s.sequence_editor:
   for strip in s.sequence_editor.strips:assert strip.sound.packed_file
 for j in sorted(bpy.data.actions,key=lambda o:o.name):
  a.update(j.name.encode())
  for la in j.layers:
   for st in la.strips:
    for cb in st.channelbags:
     for f in cb.fcurves:
      a.update(f.data_path.encode())
      keys=np.empty(len(f.keyframe_points)*2,'f')
      f.keyframe_points.foreach_get('co',keys);a.update(keys.tobytes())
 return h.hexdigest(),a.hexdigest(),np.array(coords)
a,b,c=validate('../../outputs/巨龙的黎明·第一集/01 独归者.blend')
d,e,f=validate('test-sync.blend')
print(a,d,b,e,c,f)
assert a==d and b==e and np.allclose(f[:,0]-c[:,0],.004,atol=.000001) and np.allclose(f[:,1],.125)
print('SYNC AND REOPEN OK')
