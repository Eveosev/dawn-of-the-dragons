from pathlib import Path
import bpy,numpy as np,sys,os
root=Path('../../outputs/巨龙的黎明·第一集').resolve()
s=bpy.context.scene
print('Scenes',[(a.name,len(a.objects),a.frame_start,a.frame_end,a.render.fps,len(a.timeline_markers)) for a in bpy.data.scenes],s.name,s.frame_current)
assert s.frame_end==7200 and len(s.timeline_markers)==60 and len(bpy.data.scenes)==2
assert s.render.resolution_x==3840 and s.render.resolution_y==2160 and s.render.fps==24
for strip in s.sequence_editor.strips:
 print('audio',strip.name,strip.frame_final_duration,strip.sound.filepath,bool(strip.sound.packed_file))
 assert strip.frame_final_duration==7200 and strip.sound.packed_file
cam=s.camera
print('opened camera',cam.name,cam.location[:],cam.data.lens)
for t in (1,252,700,1526,1921,3192,3940,4332,5712,6408,7191):
 s.frame_set(t)
 assert np.isfinite(np.array(cam.matrix_world)).all()
 print(t,round(cam.data.lens,1),[o['代号'] for o in s.objects if o.type=='MESH' and not o.hide_render])
# Native preview independent of the Metal pipeline.
s.render.engine='CYCLES';s.cycles.samples=4
s.render.resolution_percentage=26
s.frame_set(1549);s.render.image_settings.file_format='JPEG';s.render.filepath=str(Path('prev/native-bpy.jpg').resolve())
bpy.ops.render.render(write_still=True)
print('Native render ok')
