"""通过 Blender 后台将单声道或立体声 WAV 的音量包络转成下颌动作，保存一份独立的试演场景。"""
import argparse, json, math, sys, wave
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Quaternion, Matrix
HERE=Path(__file__).resolve().parent
ROLES={'N':'诺兹多姆','T':'提克','Z':'兹里昂','D':'永恒之影','R':'焰帆'}
FPS=24

def arguments():
    p=argparse.ArgumentParser(description='制作一段带声音、口型和试镜灯光的独立 Blender 工程。')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--cue',type=int,choices=range(1,43),metavar='1–42',help='使用第一集单句录音')
    g.add_argument('--wav',type=Path,help='使用外部 16 位 PCM WAV')
    p.add_argument('--role',choices=ROLES,help='角色代号。用 --cue 时可自动选择')
    p.add_argument('--library',type=Path,default=HERE/'龙族角色.blend')
    p.add_argument('--out',type=Path,required=True,help='另存的试演工程文件名')
    p.add_argument('--wide',action='store_true',help='使用全身镜头')
    p.add_argument('--gain',type=float,default=1.,help='嘴部动作幅度系数，取值 0 至 1.5')
    p.add_argument('--pad',type=int,default=8,help='句子前后的空白帧数')
    p.add_argument('--speak',action='store_true',help='内心独白也做张口动作')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    a.line='';a.dialogue=True
    if a.cue:
        cues=json.loads((HERE/'配音设置.json').read_text(encoding='utf-8'))['cues']
        q=cues[a.cue-1]
        a.wav=HERE/q['file']
        a.role=a.role or q['role']
        a.dialogue=a.speak or q['on_screen']
        a.line=q['text']
    if not a.role:p.error('请用 --role 选一个角色')
    for k in ['wav','out','library']:setattr(a,k,getattr(a,k).expanduser().resolve())
    if not a.library.is_file() or not a.wav.is_file():p.error('找不到角色库或单句音频')
    if a.out.exists() or a.out.suffix.lower()!='.blend' or not a.out.parent.is_dir():p.error('请指定尚不存在的 .blend 路径')
    if not 0<=a.gain<=1.5 or not 0<=a.pad<=480:p.error('请检查动作系数或前后空白')
    return a

def speech(a):
    with wave.open(str(a.wav),'rb') as f:
        rate=f.getframerate()
        if f.getsampwidth()!=2 or not 8000<=rate<=192000 or f.getnchannels() not in (1,2) or f.getcomptype()!='NONE':
            raise ValueError('请使用 16 位 PCM WAV，单声道或双声道')
        if f.getnframes()<rate//25:raise ValueError('音频太短')
        samples=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).astype('f')/32768.
    n=math.ceil(len(samples)*FPS/rate)+2*a.pad
    energy=(samples**2).mean(axis=1)
    cumulative=np.r_[0,np.cumsum(energy,dtype='d')]
    pos=((np.arange(n)-a.pad)/FPS+.044)*rate
    i,j=[np.rint(np.clip(pos+z*rate,0,len(energy))).astype(int) for z in (-.025,.025)]
    v=np.sqrt(np.maximum(0,cumulative[j]-cumulative[i])/np.maximum(1,j-i))
    ref=max(float(np.percentile(v[v>.001],82)) if np.max(v)>.001 else .12,.025)
    level=np.clip((v/ref-.064)/.936,0.,1.24)
    w=np.exp(-.5*(np.arange(-2,3)/.71)**2)
    envelope=np.convolve(np.pad(level,(2,2)),w/w.sum(),mode='valid')
    strength=.334 if a.cue in (6,10,11,20) else .136 if a.cue in (38,39,40) else .241
    angles=.022+np.minimum(.398,envelope*strength*a.gain*int(a.dialogue))
    return n,angles

def load_scene(a):
    who=ROLES[a.role]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    empty=bpy.context.scene
    typ='说话' if a.dialogue else '待机'
    with bpy.data.libraries.load(str(a.library),link=False) as (data,items):
        items.scenes=[next(n for n in data.scenes if n.endswith('  '+who))]
        items.actions=[next(n for n in data.actions if n==who+'  ·  '+typ)]
    s=items.scenes[0];bpy.context.window.scene=s
    bpy.data.scenes.remove(empty)
    rig=next(o for o in s.objects if o.type=='ARMATURE' and o.get('角色')==a.role)
    act=items.actions[0].copy()
    if act.asset_data:act.asset_clear()
    rig.animation_data_create()
    rig.animation_data.action=act
    rig.animation_data.action_slot=act.slots[0]
    act.name=who+' · 试演 · '+a.wav.stem
    act.use_cyclic=False;act.use_fake_user=True
    act['动作类型']='单句'
    s.name='试演  '+who
    if a.line:s['台词']=a.line
    return s,rig,act

def jaw_curves(a,rig,act,n,angles):
    # The rig's hinge is local to the skull. Convert its lateral axis to pose-bone space.
    body=rig.data.bones
    jaw=body[a.role+'.jaw']
    skull=body[a.role+'.skull']
    q=rig.pose.bones[jaw.name]
    inv=jaw.matrix_local.to_3x3().inverted()
    bind=np.asarray(skull['原点变换']).reshape(4,4)
    axis=(inv@Matrix(bind[:3,:3].tolist())@Vector((0,1,0))).normalized()
    rest=Matrix(np.linalg.inv(bind)@np.asarray(jaw['原点变换']).reshape(4,4))
    reference=math.atan2(rest[0][2],rest[0][0])
    samples=np.array([tuple(Quaternion(axis,float(u)-reference)) for u in angles],'f')
    frag=q.path_from_id()+'.rotation_quaternion'
    channels=act.layers[0].strips[0].channelbag(act.slots[0]).fcurves
    changed=0
    for curve in channels:
        if curve.data_path!=frag:continue
        for mod in list(curve.modifiers):curve.modifiers.remove(mod)
        points=curve.keyframe_points;points.clear();points.add(n)
        points.foreach_set('co',np.column_stack([np.arange(1,n+1),samples[:,curve.array_index]]).astype('f').ravel())
        for pt in points:pt.interpolation='LINEAR'
        curve.update();changed+=1
    if changed!=4:raise ValueError('找不到完整的下颌旋转通道')
    act.use_frame_range=True;act.frame_start=1;act.frame_end=n
    act['下颌参考角']=float(reference)
    act['声轨增益']=a.gain
    act['下颌幅度']=float(angles.max()-angles.min())
    print('下颌参考角',round(reference,5),'幅度',round(float(np.ptp(angles)),4),flush=True)

def main():
    a=arguments()
    n,angles=speech(a)
    s,rig,act=load_scene(a)
    jaw_curves(a,rig,act,n,angles)
    s.frame_start=1;s.frame_end=n;s.render.fps=FPS;s.render.fps_base=1.
    s.sync_mode='AUDIO_SYNC';s.render.use_sequencer=False
    s.timeline_markers.clear()
    s.timeline_markers.new(a.line or a.wav.stem,frame=a.pad+1)
    s.timeline_markers.new('收音',frame=n-a.pad)
    seq=s.sequence_editor_create()
    take=seq.strips.new_sound('对白 · '+a.wav.stem,filepath=str(a.wav),channel=1,frame_start=a.pad+1)
    take.show_waveform=True;take.sound.use_memory_cache=True
    cam=s.camera
    if a.wide:
        target=Vector((-.30,0,3.35));delta=Vector((9.,-21.,4.4));cam.data.lens=34.
    else:
        target=Vector((3.41,-.15,4.99))
        delta=Vector((4.52,7.21 if a.role=='Z' else -7.21,.75));cam.data.lens=38.5
    cam.location=target+delta
    cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(-delta).to_track_quat('-Z','Y')
    cam.data.dof.focus_distance=delta.length
    s.frame_set(1)
    rig.hide_set(False);bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=9.
            space.shading.type='SOLID';space.shading.color_type='VERTEX'
            space.shading.show_cavity=True;space.shading.show_object_outline=False
            space.overlay.show_overlays=False
    bpy.ops.file.pack_all()
    if not take.sound.packed_file:raise ValueError('音频未打包')
    take.sound.filepath='//'+(str(a.wav.relative_to(a.out.parent)) if a.wav.is_relative_to(a.out.parent) else a.wav.name)
    bpy.context.preferences.filepaths.save_version=0
    if a.out.exists():raise FileExistsError(a.out)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(a.out),relative_remap=False,compress=True)
    if 'FINISHED' not in result:raise RuntimeError('另存失败')
    print('已生成',a.out,n,'帧，角色',ROLES[a.role],'已打包音频。')
if __name__=='__main__':main()
