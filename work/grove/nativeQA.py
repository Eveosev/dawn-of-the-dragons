"""Offline studio renders for Blender's own F12 preview."""
from pathlib import Path
import bpy,sys,os
args=sys.argv[sys.argv.index('--')+1:]
f=args[0]
s=bpy.context.scene
if len(args)>4:
 s=next(x for x in bpy.data.scenes if x.name.startswith(args[4]))
 bpy.context.window.scene=s
s.frame_set(int(f))
s.render.resolution_x=int(args[2])
s.render.resolution_y=s.render.resolution_x*9//16
s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.use_denoising=True;s.cycles.samples=int(args[3])
s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=5
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.filepath=str(Path('prev/'+args[1]+'.jpg').resolve())
print('Camera',s.camera.name,'engine',s.render.engine,'lights',[(o.name,o.data.type,o.data.energy) for o in s.objects if o.type=='LIGHT'],flush=True)
bpy.ops.render.render(write_still=True)
