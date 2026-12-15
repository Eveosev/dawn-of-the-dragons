from core import *
def light(col,label,typ,power,rgb):
 l=bpy.data.lights.new(label,typ)
 l.energy=power;l.color=rgb
 o=obj(label,l,col);o.rotation_mode='QUATERNION'
 return o
def constant_light(col,name,xyz,rgb,pwr,deg=13.):
 l=light(col,name,'SUN',pwr,rgb);l.data.angle=math.radians(deg)
 l.rotation_quaternion=Vector(xyz).to_track_quat('Z','Y')
 return l
attrs={1:'场景模式和粒子数',5:'景深',6:'曝光',8:'阴影范围',9:'雾',10:'色温',11:'时沙光',12:'法术光',13:'施法强度',14:'沙源',15:'法阵',16:'吐息',17:'目光',18:'落地尘',19:'淡入淡出',20:'附加甲',21:'附加乙'}
def shoot(s,U,cuts,titles):
 col=collec('00   摄影与灯光',s)
 n=len(U);frames=np.arange(n)+1
 c=bpy.data.cameras.new(s.name+' · 变焦')
 cam=obj('摄影机  /  '+s.name,c,col)
 s.camera=cam
 c.clip_start=.026;c.clip_end=1500.;c.sensor_fit='HORIZONTAL';c.sensor_width=36.
 c.show_passepartout=True;c.passepartout_alpha=1.
 c.dof.use_dof=False;c.dof.aperture_fstop=5.6
 cam.rotation_mode='QUATERNION'
 a=action(cam,'摄影  /  轨道与摇臂')
 keys(a,'机位','location',frames,U[:,3,:3])
 q=quat(np.stack([U[:,4,:3],U[:,5,:3],-U[:,6,:3]],axis=2))
 keys(a,'抬摇与横滚','rotation_quaternion',frames,q);assign(cam,a)
 a=action(c,'摄影  /  焦距和焦点')
 keys(a,'变焦','lens',frames,36.*.28125/U[:,3,3])
 keys(a,'焦点','dof.focus_distance',frames,np.maximum(.027,U[:,4,3]));assign(c,a)
 for fr,t in zip(cuts,titles):s.timeline_markers.new(t,frame=int(fr+1))
 L=light(col,'主光  /  '+s.name,'SUN',4.,(1.,.725,.422));L.data.angle=.075
 u=U[:,7]
 idx=np.r_[0,1+np.where(np.any(np.diff(u,axis=0)!=0,axis=1))[0]]
 a=action(L,'太阳  /  方位')
 keys(a,'方位','rotation_quaternion',frames[idx],np.array([tuple(Vector(k).to_track_quat('Z','Y')) for k in u[idx,:3]]),0);assign(L,a)
 a=action(L.data,'太阳  /  光照')
 keys(a,'明暗','energy',frames[idx],u[idx,3],0);assign(L.data,a)
 s['太阳']=L.name
 constant_light(col,'冷光  /  冰川',[-.49,-.54,.72],(.314,.576,1.),1.07,27.)
 constant_light(col,'轮廓  /  山脊',[.17,1.,.138],(.991,.764,.481),2.232)
 for k in (11,12):
  li=light(col,'时沙  /  '+str(k-10),'POINT',42.,(1.,.51,.123));li.data.shadow_soft_size=.396
  v=U[:,k,:]
  a=action(li,'局部光  /  位置')
  keys(a,'移动','location',frames,v[:,:3]);assign(li,a)
  a=action(li.data,'局部光  /  强度')
  keys(a,'明暗','energy',frames,abs(v[:,3])*48.)
  rgbs=np.where((v[:,3]>0)[:,None],V([1.,.389,.063]),V([.12,.506,1.]))
  keys(a,'色彩','color',frames,rgbs,0);assign(li.data,a)
 fx=obj('效果控制  /  '+s.name,None,col);fx.empty_display_size=.25
 a=action(fx,'效果  /  天色、时沙与法阵')
 for k,attr in attrs.items():
  data=U[:,k,:]
  fx[attr]=list(map(float,data[0]))
  for j in range(4):
   if not np.ptp(data[:,j]):continue
   if k in (5,6,9,10) and j<3:continue
   curve(a,attr,'["'+attr+'"]',j,frames,data[:,j],0 if k==1 else 1)
 assign(fx,a)
 s['合成器']=fx.name
 s['通道表']=json.dumps(attrs,ensure_ascii=False)
 # Environment for native Blender previews
 nt=s.world.node_tree;nodes=nt.nodes;link=nt.links.new
 bg=nodes.get('Background');bg.location=(190,210)
 nodes.get('World Output').location=(520,210)
 tex=nodes.new('ShaderNodeTexCoord');tex.location=(-770,172)
 sep=nodes.new('ShaderNodeSeparateXYZ');sep.location=(-570,192)
 ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-188,205)
 mp=nodes.new('ShaderNodeMath');mp.operation='MULTIPLY_ADD';mp.location=(-397,187)
 mp.inputs[1].default_value=-1.72;mp.inputs[2].default_value=.16
 link(tex.outputs['Normal'],sep.inputs[0]);link(sep.outputs['Z'],mp.inputs[0]);link(mp.outputs[0],ramp.inputs[0])
 ramp.color_ramp.elements[0].color=(.584,.478,.347,1)
 ramp.color_ramp.elements[1].color=(.044,.111,.217,1)
 ramp.color_ramp.elements.new(.46).color=(.259,.428,.686,1)
 link(ramp.outputs['Color'],bg.inputs[0])
 return cam
def prep_ui(s,frame):
 bpy.context.window.scene=s;s.frame_set(frame)
 for o in s.objects:
  if o.type in ('ARMATURE','LIGHT','EMPTY'):o.hide_set(True)
 bpy.context.view_layer.objects.active=s.camera
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active
    sp.clip_start=.015;sp.clip_end=1600.
    sp.overlay.show_overlays=False;sp.show_gizmo=False
    sp.shading.type='SOLID';sp.shading.color_type='VERTEX'
    sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
    sp.shading.show_specular_highlight=True
    sp.shading.show_object_outline=False
    if screen.name.startswith(('Layout','Animation','Shading')):
     sp.region_3d.view_perspective='CAMERA'
     sp.region_3d.view_camera_zoom=13.
   elif area.type=='PROPERTIES':area.spaces.active.context='RENDER'
   elif area.type=='DOPESHEET_EDITOR':
    try: area.spaces.active.show_seconds=True
    except: pass
def main():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;s.name='01  独归者'
 meta,v,f,U,M=read('sun','all');configure(s,len(U))
 assemble(s,meta,v,f,U,M)
 shoot(s,U,cuts,['%02d  %s'%(i+1,shot[1]) for i,shot in enumerate(S)])
 prep_ui(s,round(64.5*24)+1)
 del v,f,U,M
 ss=bpy.data.scenes.new('02  造型室')
 bpy.context.window.scene=ss
 if os.path.isfile('turn.anim'):
  meta,v,f,U,M=read('design','turn')
  labs=['诺兹多姆','提克','兹里昂','焰帆']
  times=np.arange(4)*int(len(U)/4)
 else:
  meta,v,f,U,M=read('design','design')
  times=np.arange(12)
  labs=[a+'  /  '+b for a in ['诺兹多姆','提克','兹里昂','焰帆'] for b in ['头部','全身','正面']]
 configure(ss,len(U))
 assemble(ss,meta,v,f,U,M,True);shoot(ss,U,times,labs)
 prep_ui(ss,1)
 prep_ui(s,round(64.5*24)+1)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path('shoot.blend').resolve()),compress=True)
 log('Saved')
if __name__=='__main__':main()
