"""A native Blender tabletop. Every 120 frames show the same static pose from all 120 angles."""
from pathlib import Path
import bpy,sys,json,math,types
sys.path.insert(0,str(Path.cwd()))
import perform
from mathutils import Vector,Quaternion
a=types.SimpleNamespace(library=Path('library34.blend').resolve(),role='S',bare=False,wav=Path('展台.wav'),line='',wide=False,angle=0,pad=0)
s,rig,act=perform.load_scene(a)
perform.setup_camera(s,a,rig)
import dias
dias.make(s,rig)
s.name='04   萨尔 · 造型室'
s.frame_start=1;s.frame_end=480
s.frame_set(1)
pose={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
rig.animation_data_clear()
for b in rig.pose.bones:b.matrix_basis=pose[b.name]
# Exact frontal stance, as in the character asset. Preserve shoulder pose and ring torsion.
for part in ['root','hip','chest','neck','head','tresses','tail','lock','jaw','toplip','btmlip','corner.L','corner.R']:
 b=rig.pose.bones['S.'+part];b.matrix_basis=__import__("mathutils").Matrix.Identity(4)
from mathutils import Matrix
for sign,key in [(1,'L'),(-1,'R')]:
 b=rig.pose.bones['S.eye.'+key]
 m=b.bone.matrix_local.to_3x3()
 b.rotation_quaternion=(m.inverted()@Matrix.Rotation(-sign*.024,3,'Z')@m).to_quaternion()
for h in bpy.data.actions:
 if h==act:h.use_fake_user=False
rig.rotation_mode='XYZ'
for n in (0,120,240,360,480):
 rig.rotation_euler=(0,0,-2*math.pi*n/120.)
 rig.keyframe_insert(data_path='rotation_euler',index=2,frame=1+n,group='造型室')
 rig['显示仪式兜帽']=(n%240)==0
 rig.keyframe_insert(data_path='["显示仪式兜帽"]',frame=1+n,group='衣装')
rig.animation_data.action.name='萨尔   /   旋转与换装'
fx=bpy.data.objects[s['合成器']];cam=s.camera
c=cam.data
for n,wide in [(1,False),(241,True)]:
 a.wide=wide
 if wide:aim=Vector((0.,0.,1.014));d=7.322;fov=19.94;up=.011;anchor=Vector((0,0,1.70));focus=7.09
 else:aim=Vector((0.,.002,1.857));d=2.403;fov=21.75;up=.039;anchor=aim;focus=2.285
 cam.location=aim+Vector((0.,-d,up))
 cam.rotation_quaternion=(aim-cam.location).to_track_quat('-Z','Y')
 c.dof.focus_distance=focus;c.lens=36.*.28125/math.tan(math.radians(fov*.5))
 for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=n)
 for prop in ('lens','dof.focus_distance'):c.keyframe_insert(data_path=prop,frame=n)
 def pos(q):return list(anchor+Vector(q)*(1.611 if wide else 1.336))
 vals={'景深':[0.,0.,0.,.36 if wide else 3. ],
    '阴影范围':list(aim)+[1.61 if wide else .845],
    '近景灯一':pos((-.586,-.781,.581))+[5.07 if wide else 2.379],
    '近景灯二':pos((.853,-.523,.19))+[-1.507 if wide else -.685]}
 for name,v in vals.items():
  fx[name]=v;fx.keyframe_insert(data_path='["'+name+'"]',frame=n)
for obj in (rig,fx,cam,c):
 action=obj.animation_data.action
 for fc in action.layers[0].strips[0].channelbag(obj.animation_data.action_slot).fcurves:
  for p in fc.keyframe_points:
   p.interpolation='LINEAR' if fc.data_path=='rotation_euler' else 'CONSTANT'
for i,name in enumerate(('近景 · 兜帽','近景 · 发辫','全身 · 兜帽','全身 · 发辫')):
 s.timeline_markers.new(name,frame=i*120+1)
text=bpy.data.texts.new('造型室 · 使用说明')
text.write('萨尔    /    林中冥想服装\n\n24 帧每秒。每帧旋转 3°。\n1 至 120 帧    近景 · 仪式兜帽\n121 至 240 帧    近景 · 发辫\n241 至 360 帧    全身 · 仪式兜帽\n361 至 480 帧    全身 · 发辫\n\n同机位的相邻造型相隔 120 帧。\n点选骨架，在物体属性中修改「显示仪式兜帽」并在选定帧插入关键帧。\n成片环境光可用重渲染目录的 rebuild.py --turntable 重现。')
s.frame_set(8);rig.hide_set(False);bpy.context.view_layer.objects.active=rig;rig.select_set(True)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.overlay.show_overlays=False;sp.show_gizmo=False
   sp.shading.type='SOLID';sp.shading.color_type='VERTEX'
   sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.shading.show_object_outline=False
   sp.clip_start=.01
   if screen.name.startswith(('Layout','Animation')):
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12.
  elif area.type=='PROPERTIES':area.spaces.active.context='OBJECT'
bpy.ops.file.pack_all()
for item in bpy.data.images:
 if item.packed_file:item.filepath='//贴图/'+item.name
bpy.context.preferences.filepaths.save_version=0
filepath=str(Path('slate.blend').resolve())
bpy.ops.wm.save_as_mainfile(filepath=filepath,relative_remap=False,compress=True)
bpy.ops.wm.open_mainfile(filepath=filepath,load_ui=False)
s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE')
h=next(o for o in s.objects if '仪式兜帽' in o.name)
for i in [1,40,61,120,121,157,240,241,360,361,480]:
 s.frame_set(i)
 print(i,rig.rotation_euler[2],s.camera.data.lens,h.hide_render,h.hide_viewport,flush=True)
 assert abs(rig.rotation_euler[2]+(i-1)*math.pi/60.)<.00001
 assert (s.camera.data.lens<54)==(i<=240)
 assert abs(s.camera.data.dof.focus_distance-(2.285 if i<=240 else 7.09))<.001
 assert h.hide_render==h.hide_viewport==((i-1)%240>=120)
import export
export.animation(s,'slate')
Path('show.cuts').write_text('0\n120\n240\n360\n480\n')
