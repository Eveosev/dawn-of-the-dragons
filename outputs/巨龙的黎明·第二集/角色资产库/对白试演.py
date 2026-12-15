"""在 Blender 后台把单句对白或新录音转换成单人表演。原始角色资产保持不变。"""
import argparse, json, math, sys, wave, os
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Quaternion
HERE=Path(__file__).resolve().parent
ROLES={'N':'诺兹多姆','A':'阿莱克丝塔萨','Y':'伊瑟拉','K':'卡雷苟斯','S':'萨尔'}
# 眼部高度、头部缩放和含头饰全高，单位为米。
PROFILE={'N':(1.795,1.062,2.015),'A':(1.764,1.026,2.123),'Y':(1.712,1.01,2.184),
         'K':(1.771,1.008,1.967),'S':(1.958,1.336,2.196)}
FPS=24

def arguments():
    p=argparse.ArgumentParser(description='追加单人场景，烘焙口型、眉眼和表情，另存一个带声音的 Blender 工程。')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--cue',type=int,choices=range(1,59),metavar='1–58',help='使用第二集已剪好的同号声音')
    g.add_argument('--wav',type=Path,help='外部 16 位单声道或双声道 PCM WAV')
    p.add_argument('--role',choices=ROLES,help='角色代号。以 --cue 选用台词时可自动选择')
    p.add_argument('--library',type=Path,default=HERE/'五人角色.blend')
    p.add_argument('--out',type=Path,required=True,help='新的 .blend 文件名')
    p.add_argument('--wide',action='store_true',help='全身镜头')
    p.add_argument('--bare',action='store_true',help='萨尔摘下兜帽')
    p.add_argument('--mood',choices=['平静','微笑','凝神'],help='默认按本集戏情处理')
    p.add_argument('--gain',type=float,default=1.,help='嘴部动作幅度系数，取值 0 至 1.5')
    p.add_argument('--pad',type=int,default=8,help='句子前后的留白帧数')
    p.add_argument('--speak',action='store_true',help='将回声或内心独白改成说话表演')
    p.add_argument('--angle',type=float,default=15.,help='镜头相对正面的方位角，单位为度')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    a.line='';a.dialogue=True
    if a.cue:
        q=json.loads((HERE/'配音设置.json').read_text(encoding='utf-8'))['cues'][a.cue-1]
        a.wav=HERE/q['file'];a.line=q['text']
        a.role=a.role or q['role'];a.dialogue=a.speak or q['on_screen']
    if a.role not in ROLES:p.error('这句声音没有独立演员，请用 --role 选择代演角色，再用 --speak 指定是否张口。')
    if a.bare and a.role!='S':p.error('--bare 仅适用于萨尔')
    a.mood=a.mood or ('微笑' if a.cue in [44,47,50,51,52,53] else '凝神' if a.cue in [7,8,11,16,19,23,27,38,39,40,41] else '平静')
    for k in ['wav','out','library']:setattr(a,k,getattr(a,k).expanduser().resolve())
    if not a.library.is_file() or not a.wav.is_file():p.error('找不到角色库或单句音频')
    if a.out.exists() or a.out.is_symlink() or a.out.suffix.lower()!='.blend' or not a.out.parent.is_dir():p.error('请指定尚不存在的 .blend 路径')
    if not 0<=a.gain<=1.5 or not 0<=a.pad<=480 or not -180<=a.angle<=180:p.error('请检查动作系数、角度或前后空白')
    return a

def articulation(a):
    with wave.open(str(a.wav),'rb') as f:
        rate=f.getframerate()
        if f.getsampwidth()!=2 or not 8000<=rate<=192000 or f.getnchannels() not in (1,2) or f.getcomptype()!='NONE':
            raise ValueError('请使用 16 位 PCM WAV，单声道或双声道')
        if not rate//20<=f.getnframes()<=rate*180:raise ValueError('请使用 0.05 至 180 秒的录音')
        samples=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).astype('f')/32768.
    n=math.ceil(len(samples)*FPS/rate)+2*a.pad
    x=samples.mean(1)
    # 取帧中间的几个短时频谱。低频开口、中低频收圆、中高频横展，辅音保留较小的口型。
    if np.std(x)<np.std(samples)*.19:x=samples[:,0]
    if rate>48000:
        hop=math.ceil(rate/48000)
        x=x[:len(x)//hop*hop].reshape(-1,hop).mean(1);rate=rate/hop
    size=round(.018*rate)
    win=np.hanning(2*size+1);win/=np.sum(win)
    freqs=np.fft.rfftfreq(len(win),d=1./rate)
    bins=[(freqs>=l)&(freqs<h) for l,h in ((60,350),(350,960),(960,2950),(3100,7900))]
    time=np.arange(-10,4*n+10)/(4*FPS)
    starts=np.rint((time-a.pad/FPS+.048)*rate).astype(int)
    vals=np.zeros((len(time),4))
    z=np.pad(x,(size,size))
    use=np.nonzero((starts>=0)&(starts<len(x)))[0]
    for j in range(0,len(use),256):
        select=use[j:j+256]
        y=z[starts[select,None]+np.arange(len(win))]*win
        s=abs(np.fft.rfft(y,axis=1))**2
        vals[select]=np.column_stack([np.sqrt(s[:,mask].sum(1)) for mask in bins])
    sub,low,mid,hi=vals.T
    total=sub+low+mid+hi+1.e-6
    ref=max(.032,float(np.percentile(total[total>.003],84))) if max(total)>.003 else .21
    uv=np.clip((total/(ref*.95)-.057)*1.11,0.,1.31)
    def sm(v,w=3.3,lead=0):
        r=np.arange(-14,15);weights=np.exp(-.5*(r/w)**2)
        return np.convolve(np.pad(v,(14,14)),weights/weights.sum(),'valid')[10+lead:10+lead+n*4:4]
    jaw=sm(uv**.74*(.59+.84*low/total-.24*hi/total),2.8)
    rounded=sm(uv**.55*np.clip((low+sub-mid*1.46-hi*.88)/total*1.32,-.30,1.),3.72,3)
    spread=sm(uv**.55*np.clip((mid*1.76+hi*.65-low*.36-sub*.48)/total,-.19,.99),3.69,1)
    beat=sm(uv,7.8,6)
    gain=a.gain*int(a.dialogue)
    jaw=np.minimum(1.216,jaw*gain)*(.916 if a.role=='S' else .941)
    rounded=rounded*.824*gain
    spread=spread*.925*gain
    return n,jaw,rounded,spread,beat

def load_scene(a):
    who=ROLES[a.role]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    empty=bpy.context.scene
    with bpy.data.libraries.load(str(a.library),link=False) as (data,items):
        items.scenes=[next(n for n in data.scenes if n.endswith('  '+who))]
    s=items.scenes[0];bpy.context.window.scene=s
    bpy.data.scenes.remove(empty)
    rig=next(o for o in s.objects if o.type=='ARMATURE' and o.get('角色')==a.role)
    act=rig.animation_data.action.copy()
    if act.asset_data:act.asset_clear()
    rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
    act.name=who+' · 试演 · '+a.wav.stem
    act.use_cyclic=False;act.use_fake_user=True;act['动作类型']='单句'
    s.name='03   '+who+' · 对白'
    if a.line:s['台词']=a.line
    if a.role=='S':
        rig['显示仪式兜帽']=not a.bare
        rig.id_properties_ui('显示仪式兜帽').update(description='开启为仪式兜帽，关闭为发辫。视口与渲染同步。')
        hood=next(o for o in s.objects if o.name.startswith('萨尔 · 仪式兜帽'))
        for prop in ['hide_viewport','hide_render']:
            f=hood.driver_add(prop);dr=f.driver
            v=dr.variables.new();v.type='SINGLE_PROP';v.name='hood'
            v.targets[0].id=rig;v.targets[0].data_path='["显示仪式兜帽"]'
            dr.expression='1 - hood'
    return s,rig,act

def animate(a,rig,act,n,jaw,rounded,spread,beat):
    channels=act.layers[0].strips[0].channelbag(act.slots[0]).fcurves
    scale=PROFILE[a.role][1]*.001
    x=np.linspace(0,1,n)
    smile={'平静':.045,'微笑':.46,'凝神':-.093}[a.mood]
    smile=.026+smile*(.26+.74*(.5-.5*np.cos(np.minimum(x*1.49,1.)*np.pi)))+.026*beat
    asym=.067*np.sin(np.arange(n)*.093)
    def put(bone,move,angles=None,axis=(1.,0.,0.)):
        key=a.role+'.'+bone
        base=rig.data.bones[key].matrix_local.to_3x3().inverted()
        path=rig.pose.bones[key].path_from_id()
        loc=np.column_stack([np.broadcast_to(v,(n,)) for v in move])*scale@np.asarray(base).T
        data={path+'.location':loc}
        if angles is not None:
            axis=(base@Vector(axis)).normalized()
            data[path+'.rotation_quaternion']=np.array([tuple(Quaternion(axis,float(u))) for u in angles],'f')
        changed=0
        for c in channels:
            if c.data_path not in data:continue
            for m in list(c.modifiers):c.modifiers.remove(m)
            q=data[c.data_path][:,c.array_index];pts=c.keyframe_points;pts.clear();pts.add(n)
            pts.foreach_set('co',np.column_stack([np.arange(1,n+1),q]).astype('f').ravel())
            for pt in pts:pt.interpolation='LINEAR'
            c.update();changed+=1
        if changed!=(3 if angles is None else 7):raise ValueError('动作通道不完整 '+key)
    put('jaw',(0.,-jaw*1.95,-jaw*.865),jaw*(.109 if a.role=='S' else .126))
    put('toplip',(0.,-rounded*2.74,1.65*jaw+.289*spread-.41*rounded))
    put('btmlip',(0.,-rounded*2.21,-.71*jaw+.67*rounded))
    for sign,side in ((1,'L'),(-1,'R')):
        put('corner.'+side,(sign*(2.7*spread-3.87*rounded+2.45*smile),2.16*smile-rounded*2.66-.85*jaw,4.66*smile-jaw*3.95+.351*asym*sign))
        w=.091+.165*beat+.051*np.cos(x*2*np.pi+sign*.3)
        frown=.28 if a.mood=='凝神' else .051
        put('brow.'+side,(-sign*frown*1.65,-.61*abs(w),w*4.22-2.71*frown+asym*sign*1.23-.09),
            sign*(.126*w-.219*frown+.112*sign*asym),(0.,1.,0.))
    act.use_frame_range=True;act.frame_start=1;act.frame_end=n
    act['口型系数']=a.gain;act['情绪']=a.mood;act['下颌最大幅度']=float(jaw.max())
    print('最大张口量',round(float(np.max(jaw)),4),flush=True)
def setup_camera(s,a,rig):
    k=a.role
    height,scale,total=PROFILE[k]
    wide=a.wide
    if wide:
        aim=Vector((0.,0.,total*.487));distance=3.16*total
        focal=aim;extent=1.648;fov=19.94;up=.009
    else:
        aim=Vector((0.,-.03*scale,height-(.066 if k=='S' else .07)*scale))
        focal=Vector((0.,-.098*scale,height-.01*scale));distance=(1.613 if k=='S' else 1.88)*scale
        extent=.716;fov=20.91;up=.025
    rot=Quaternion((0.,0.,1.),math.radians(a.angle))
    cam=s.camera;c=cam.data;c.sensor_fit='HORIZONTAL';c.sensor_width=36.
    for o in s.objects:
        if not o.get('随镜头绕行',False):continue
        o.location=rot@o.location
        o.rotation_euler=(rot.to_matrix()@o.rotation_euler.to_matrix()).to_euler()
        if o.instance_type=='COLLECTION':o.hide_set(True)
    cam.location=aim+rot@Vector((0,-distance,up));cam.rotation_mode='QUATERNION'
    cam.rotation_quaternion=(aim-cam.location).to_track_quat('-Z','Y')
    c.dof.focus_distance=(focal-cam.location).length;c.lens=36.*.28125/math.tan(math.radians(fov*.5))
    c.passepartout_alpha=1.;c.show_passepartout=True
    sun=next(o for o in s.objects if o.type=='LIGHT' and '逆光' in o.name)
    sun.rotation_mode='QUATERNION';sun.rotation_quaternion=(rot@Vector((.731,.823,.596))).to_track_quat('Z','Y')
    sun.data.energy=3.63
    s['太阳']=sun.name
    # 单句场景也可离线使用正片的灯光和材质。
    names=['']*max(335,1+max(int(b['关节索引']) for b in rig.data.bones))
    for bone in rig.data.bones:names[bone['关节索引']]=bone.name
    s['关节名称']=json.dumps(names,ensure_ascii=False)
    s['镜头层']=json.dumps([o.name for o in s.objects if o.type=='MESH' and '编号' in o],ensure_ascii=False)
    fx=bpy.data.objects.new('试镜台 · 光影',None);s.collection.objects.link(fx);s['合成器']=fx.name
    anchor=Vector((0.,0.,total*.774)) if wide else aim
    def place(q):return list(anchor+rot@Vector(q)*(1.611 if wide else scale))
    props={1:('场景模式',[0.,10.,0.,0.]),5:('景深',[0.,0.,0.,.50 if wide else 5.43]),
           6:('曝光',[0.,0.,0.,1.036]),8:('阴影范围',list(aim)+[extent]),
           9:('雾',[0.,0.,0.,.01288]),11:('近景灯一',place((-.586,-.781,.581))+[4.974 if wide else 1.71*scale]),
           12:('近景灯二',place((.853,-.523,.213))+[-1.36 if wide else -.489*scale]),
           19:('淡入淡出',[1.,0.,0.,0.]),20:('轮廓光',[27.,.771,1.23,1.])}
    for name,v in props.values():fx[name]=v
    s['通道表']=json.dumps({j:name for j,(name,_) in props.items()},ensure_ascii=False)
    s['录音起始帧']=a.pad+1

def main():
    a=arguments();pose=articulation(a);n=pose[0]
    s,rig,act=load_scene(a);animate(a,rig,act,*pose)
    s.frame_start=1;s.frame_end=n;s.render.fps=FPS;s.render.fps_base=1.
    s.sync_mode='AUDIO_SYNC';s.render.use_sequencer=False
    s.timeline_markers.clear()
    s.timeline_markers.new(a.line or a.wav.stem,frame=a.pad+1)
    s.timeline_markers.new('收音',frame=n-a.pad)
    seq=s.sequence_editor_create()
    take=seq.strips.new_sound('对白 · '+a.wav.stem,filepath=str(a.wav),channel=1,frame_start=a.pad+1)
    take.show_waveform=True;take.sound.use_memory_cache=True
    setup_camera(s,a,rig)
    s.frame_set(1);rig.hide_set(False);bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.overlay.show_overlays=False;sp.show_gizmo=False
                sp.shading.type='SOLID';sp.shading.color_type='VERTEX'
                sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
                sp.shading.show_object_outline=False;sp.clip_start=.01
                if screen.name.startswith(('Layout','Animation')):
                    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12.
            elif area.type=='PROPERTIES':area.spaces.active.context='OBJECT'
    bpy.ops.file.pack_all()
    if not take.sound.packed_file:raise ValueError('音频未打包')
    take.sound.filepath='//'+(str(a.wav.relative_to(a.out.parent)) if a.wav.is_relative_to(a.out.parent) else a.wav.name)
    for item in bpy.data.images:
        if item.packed_file:item.filepath='//贴图/'+item.name
    bpy.data.texts.new('单句表演说明').write('按空格试听，在动作编辑器中可调整曲线。\n'+
        ('选中主骨架，在物体属性的自定义属性内切换「显示仪式兜帽」。\n' if a.role=='S' else '')+
        ('单击 F12 可试渲萨尔的林间布光。\n' if s.get('造型室预览') else '')+
        '音频和贴图已经打包。预览使用实体顶点色，成片光照使用重渲染目录的 rebuild.py --trial。')
    bpy.context.preferences.filepaths.save_version=0
    if a.out.exists() or a.out.is_symlink():raise FileExistsError(a.out)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(a.out),relative_remap=False,compress=True)
    if 'FINISHED' not in result:raise RuntimeError('另存失败')
    print('已生成',a.out,n,'帧，角色',ROLES[a.role],'已打包音频。')
if __name__=='__main__':main()
