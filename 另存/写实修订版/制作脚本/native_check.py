"""Verify the saved files without writing to the project. Runs in Blender before an independent one-shot export."""
import json,bpy,sys,hashlib
from pathlib import Path
fp=Path(bpy.data.filepath).resolve();k=int(fp.name[:2]);s=next(s for s in bpy.data.scenes if s.name.startswith(f'{k:02}'))
root=Path(__file__).resolve().parents[3]
def packed(d):return bool(getattr(d,'packed_file',None)) or bool(getattr(d,'packed_files',[]))
references=[x for x in bpy.utils.blend_paths(absolute=True,packed=False) if x and x!='<builtin>' and not Path(x).is_file()]
meta=dict(file=fp.name,blender=bpy.app.version_string,scene=s.name,scenes=len(bpy.data.scenes),armatures=len(bpy.data.armatures),
  start=s.frame_start,end=s.frame_end,fps=s.render.fps/s.render.fps_base,
  marks=len(s.timeline_markers),tracks=len(s.sequence_editor.strips) if s.sequence_editor else 0,
  sound=sum(packed(x) for x in bpy.data.sounds),images=sum(packed(x) for x in bpy.data.images),
  frame=s.frame_current,referenceCount=len(references),
  joints=len(json.loads(s['关节名称'])),camera=s.camera.name)
assert (s.render.resolution_x,s.render.resolution_y)==(3840,2160)
assert all(t.frame_final_duration==7200 and packed(t.sound) for t in s.sequence_editor.strips)
meta['embeddedAudio']={}
for snd in bpy.data.sounds:
 path=Path(bpy.path.abspath(snd.filepath)).resolve()
 assert snd.filepath.startswith('//') and fp.parent in path.parents and path.is_file(),path
 hash1=hashlib.sha256(snd.packed_file.data).hexdigest()
 assert hash1==hashlib.sha256(path.read_bytes()).hexdigest()
 meta['embeddedAudio'][path.name]=hash1
for image in bpy.data.images:
 if packed(image):
  ref=root/'work/grove/geo'/image.name
  if ref.is_file():assert hashlib.sha256(image.packed_file.data).digest()==hashlib.sha256(ref.read_bytes()).digest()
if k==2:
 rig=next(o for o in s.objects if o.type=='ARMATURE' and 'S.chest' in o.pose.bones)
 meta['cords']=[b.name for b in rig.pose.bones if b.name.startswith('S.cord')]
 meta['keyframeVisibility']={o.name:not o.hide_render for o in s.objects if o.type=='MESH' and o.get('编号',-1) in [6,36,37,38,51]}
 assert len(meta['cords'])==3 and meta['frame']==5577 and all(meta['keyframeVisibility'].values()),meta
print('Native audit',meta,flush=True)
if references:print('References',references[:10],flush=True)
(root/'临时/修订'/str(k)/'native.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
assert (meta['start'],meta['end'],meta['fps'],meta['sound'],meta['tracks'])==(1,7200,24.,3,3)
assert meta['images']==(0 if k==1 else 6)
assert meta['marks']==(60 if k==1 else 95)
assert not references
