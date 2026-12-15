import sys,math,os,re,struct,json,time, pathlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Matrix,Vector
from scipy.spatial.transform import Rotation
from craft import tf,V,mx,X,Y,Z,triad
from functools import lru_cache
from skin import maps,unit
from story import OUT,people
clock=time.time()
def log(*a):print('%8.2fs'%(time.time()-clock),*a,flush=True)
def obj(name,data,col):
 o=bpy.data.objects.new(name,data);col.objects.link(o);return o
def collec(name,s):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
def action(o,name):
 a=bpy.data.actions.new(name);o.animation_data_create().action=a
 return a
def assign(o,a):
 if len(a.slots)>0:o.animation_data.action_slot=a.slots[0]
 else:o.animation_data_clear();bpy.data.actions.remove(a)
def curve(a,g,path,idx,t,x,interp=1):
 f=a.fcurves.new(path,index=idx,action_group=g)
 k=f.keyframe_points;k.add(len(x))
 p=np.empty((len(x),2),'f');p[:,0]=t;p[:,1]=x
 k.foreach_set('co',p.ravel());k.foreach_set('interpolation',np.full(len(x),interp,'i'))
 f.update()
 return f
def keys(a,g,path,t,x,interp=1):
 if x.ndim==1:x=x[:,None]
 for j in range(x.shape[1]):curve(a,g,path,j,t,x[:,j],interp)
def quat(rot):
 q=Rotation.from_matrix(rot).as_quat()[:,[3,0,1,2]]
 neg=np.r_[False,(q[1:]*q[:-1]).sum(axis=1)<0]
 q[np.cumsum(neg,dtype='i')%2==1]*=-1.
 return q
def reducekeys(x,ok,tol=1e-5,forced=None):
 # Refine all segments whose maximum deviation exceeds tolerance.
 valid=np.where(ok)[0]
 if not len(valid):raise ValueError('empty channel')
 if len(valid)==1:return valid
 keep=np.zeros(len(ok),bool)
 keep[valid[[0,-1]]]=True
 gap=np.flatnonzero(np.diff(valid)>1)
 keep[valid[gap]]=True;keep[valid[gap+1]]=True
 if forced is not None:keep[forced]=True;keep &=ok
 # dyadic reduction. Each combined interval is checked against all original samples.
 keep[valid[::64]]=True
 keep[valid[-1]]=True
 for k in range(6):
  left=np.flatnonzero(keep)[:-1];right=np.flatnonzero(keep)[1:]
  length=right-left
  span=(length>1)&(length<=64)&ok[left+1]
  left=left[span];right=right[span];length=length[span]
  if not len(left):break
  for d in np.unique(length):
   l=left[length==d];r=l+d
   want=x[l,None]+(x[r]-x[l])[:,None]*np.arange(1,d)[None,:,None]/d
   got=x[l[:,None]+np.arange(1,d)]
   bad=np.any(np.abs(want-got)>tol,axis=(1,2))
   keep[l[bad]+d//2]=True
 return np.flatnonzero(keep)
def animate(a,o,nm,loc,q,scale,ok,exact=False):
 b=o.pose.bones[nm];b.rotation_mode='QUATERNION';b.location=loc[np.argmax(ok)];b.rotation_quaternion=q[np.argmax(ok)]
 s0=scale[np.argmax(ok)]
 b.scale=(s0,)*3
 path=b.path_from_id()+'.'
 # keep only channels that actually move
 for prop,data,tol in [('location',loc,.000172),('rotation_quaternion',q,.000043),('scale',scale[:,None],.000062)]:
  tol*=.021 if exact else .328
  if np.ptp(data[ok],axis=0).max()<min(.0000005,tol*.18):continue
  idx=reducekeys(data,ok,tol,forced=_macro)
  for c in range(3 if prop=='scale' else data.shape[1]):
   x=data[idx,c if prop!='scale' else 0]
   if np.ptp(x)<min(.0000005,tol*.18):continue
   curve(a,nm,path+prop,c,idx+1,x)
def visibility(o,ok):
 f=np.r_[0,np.where(ok[1:]!=ok[:-1])[0]+1]
 if len(f)<2 and ok[0]:return
 a=action(o,'出场  /  '+o.name)
 for path in ['hide_render','hide_viewport']:
  keys(a,'镜头切换',path,f+1,(~ok[f]).astype('f'),0)
 assign(o,a)
def configure(s,nf):
 s.render.engine='CYCLES'
 s.cycles.samples=32;s.cycles.use_denoising=True
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.render.fps=24;s.render.fps_base=1
 s.frame_start=1;s.frame_end=nf
 s.render.use_motion_blur=False;s.render.use_sequencer=False
 s.render.image_settings.file_format='PNG';s.render.filepath='//frames/'
 s.render.film_transparent=False
 s.sync_mode='AUDIO_SYNC'
 s.world=bpy.data.worlds.new('天光  /  '+s.name)
 s.world.use_nodes=True
 bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.196,.30,.467,1.);bg.inputs[1].default_value=.55
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.unit_settings.system='METRIC'
def attrib(m,name,kind,data,prop='vector'):
 a=m.attributes.new(name,kind,'POINT')
 a.data.foreach_set(prop,np.ascontiguousarray(data,dtype=np.int32 if kind=='INT' else np.float32).ravel())
 return a

def light(col,label,typ,power,rgb):
 l=bpy.data.lights.new(label,typ)
 l.energy=power;l.color=rgb
 o=obj(label,l,col);o.rotation_mode='QUATERNION'
 return o
def constant_light(col,name,xyz,rgb,pwr,deg=13.):
 l=light(col,name,'SUN',pwr,rgb);l.data.angle=math.radians(deg)
 l.rotation_quaternion=Vector(xyz).to_track_quat('Z','Y')
 return l
attrs={1:'场景模式和粒子数',5:'景深',6:'曝光',8:'阴影范围',9:'雾',10:'色温',11:'近景灯一',12:'近景灯二',13:'施法强度',14:'沙源',15:'法阵',16:'仪式',17:'发光位置',18:'落地尘',19:'淡入淡出',20:'轮廓光',21:'风和水'}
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
 constant_light(col,'冷光  /  天空',[-.49,-.54,.72],(.314,.576,1.),.55,27.)
 constant_light(col,'轮廓  /  山脊',[.17,1.,.138],(.991,.764,.481),1.46)
 for k in (11,12):
  li=light(col,'局部  /  '+str(k-10),'POINT',42.,(1.,.51,.123));li.data.shadow_soft_size=.223
  v=U[:,k,:]
  a=action(li,'局部光  /  位置')
  keys(a,'移动','location',frames,v[:,:3]);assign(li,a)
  a=action(li.data,'局部光  /  强度')
  keys(a,'明暗','energy',frames,abs(v[:,3])*48.)
  rgbs=np.where((v[:,3]>0)[:,None],V([1.,.389,.063]),V([.12,.506,1.]))
  keys(a,'色彩','color',frames,rgbs,0);assign(li.data,a)
 fx=obj('效果控制  /  '+s.name,None,col);fx.empty_display_size=.25
 a=action(fx,'效果  /  天色、萤火与法阵')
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
BLADES={30:'fa',31:'ma',40:'cloth',41:'cloth',42:'cloth',43:'cloth',45:'robes',46:'robes2'}
_MAT={};_TEXT={}
TITLE={0:'岩层',1:'鳞片',2:'幼鳞',3:'锻金',4:'棘角',5:'翼膜',6:'辉光',7:'龙眼',11:'薄冰',12:'炽光',14:'星光',20:'肤质',21:'虹膜',22:'长发',23:'织物',24:'皮革',25:'缎面',26:'口腔',27:'牙釉',28:'宝石',29:'铠甲',30:'妆面一',31:'妆面二',32:'碎发',33:'角质',34:'翎羽',35:'金属',36:'矿石',40:'提花一',41:'提花二',42:'粗纺',43:'鎏金',44:'丝线',45:'羽衣与鳞甲',46:'织锦与皮革'}
TITLE.update({47:'皮索',48:'珠饰',50:'树皮',51:'青苔',52:'石壁',53:'古木',54:'彩窗',55:'叶脉',56:'水面',57:'琥珀灯',58:'长桌',59:'书页',60:'血滴',61:'符文',62:'飞散的纸',63:'瀑布',64:'泥土',65:'光脉',66:'冠层',67:'树心',68:'萤光',69:'幡旗',71:'峰峦',72:'气泡',73:'石英',74:'时沙',75:'叶簇'})
def material(i):
 i=int(i)
 if i in _MAT:return _MAT[i]
 m=bpy.data.materials.new('%02d · '%i+TITLE.get(i,'场景材质'))
 _MAT[i]=m;m.use_nodes=True
 nt=m.node_tree;ls=nt.links.new
 def node(kind,x,y,name):
  r=nt.nodes.new('ShaderNode'+kind);r.location=x,y;r.label=name;return r
 bs=nt.nodes.get('Principled BSDF');bs.location=(166,321);nt.nodes.get('Material Output').location=(543,321)
 bs.inputs['Metallic'].default_value=.782 if i in (3,35,43) else .23 if i in (28,36,29) else .013
 bs.inputs['Roughness'].default_value=.306 if i in (3,35,43) else .181 if i in (7,12,21,28) else .415 if i in (20,30,31,45,46) else .61
 c=node('VertexColor',-559,335,'手绘底色与遮蔽');c.layer_name='色层' if i in (7,21) else '原色'
 rgb=c.outputs['Color']
 if i in BLADES:
  key=BLADES[i]
  if key not in _TEXT:
   src=Path('geo/'+key+'.png').resolve()
   img=bpy.data.images.load(str(src))
   img.colorspace_settings.name='sRGB';img.pack();img.filepath='//造型贴图/'+src.name
   _TEXT[key]=img
  tex=node('TexImage',-1031,62,'妆发与衣料');tex.image=_TEXT[key]
  uv=node('UVMap',-1311,78,'贴图坐标');uv.uv_map='衣纹';ls(uv.outputs[0],tex.inputs['Vector'])
  wt=node('Attribute',-792,558,'覆盖率');wt.attribute_name='覆盖率'
  mix=node('MixRGB',-270,200,'漫反射');mix.blend_type='MULTIPLY';ls(wt.outputs['Fac'],mix.inputs[0])
  ls(rgb,mix.inputs[1]);ls(tex.outputs['Color'],mix.inputs[2]);rgb=mix.outputs['Color']
  bump=node('Bump',-241,-168,'表面细节');bump.inputs['Strength'].default_value=.184
  bump.inputs['Distance'].default_value=.00023 if i in (30,31) else .00087
  ls(tex.outputs['Color'],bump.inputs['Height']);ls(bump.outputs['Normal'],bs.inputs['Normal'])
 if i in (20,30,31):
  bs.inputs['Subsurface Weight'].default_value=.137
  bs.inputs['Subsurface Scale'].default_value=.008
 if i in (22,44,32):
  if 'Anisotropic IOR Level' in bs.inputs:bs.inputs['Anisotropic IOR Level'].default_value=.498
 if i in (50,51,52,53,58,64,67,71):
  if 'grove' not in _TEXT:
   img=bpy.data.images.load(str(Path('geo/grove.png').resolve()))
   img.pack();img.filepath='//造型贴图/grove.png';_TEXT['grove']=img
  region={50:0,51:1,52:2,53:3,58:3,64:2,67:0,71:2}[i]
  tex=node('TexImage',-771,42,'林地与岩层');tex.image=_TEXT['grove']
  p=node('TexCoord',-2204,133,'模型坐标')
  shift=node('VectorMath',-1987,92,'斜向投影')
  shift.operation='MULTIPLY_ADD';shift.inputs[1].default_value=(.0,.0,.0)
  sep=node('SeparateXYZ',-2381,-302,'高度')
  ls(p.outputs['Object'],sep.inputs[0]);ls(sep.outputs['Z'],shift.inputs[0])
  shift.inputs[1].default_value=(.411,1.0,.0)
  ls(p.outputs['Object'],shift.inputs[2])
  prev=shift.outputs[0]
  factor={50:1.24,51:.821,52:.597,53:1.13,58:.825,64:56.,67:.09,71:.067}[i]
  for j,(op,val) in enumerate([('SCALE',factor),('FRACTION',0),('SCALE',.487),('ADD',(.006+(region%2)*.5,.006+(.5 if region<2 else 0),0))]):
   vec=node('VectorMath',-1761+j*237,104,'区域取样')
   vec.operation=op;ls(prev,vec.inputs[0])
   if op=='SCALE':vec.inputs['Scale'].default_value=val
   if op=='ADD':vec.inputs[1].default_value=val
   prev=vec.outputs[0]
  ls(prev,tex.inputs['Vector'])
  mix=node('MixRGB',-267,246,'岩层与木纹');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.66
  ls(rgb,mix.inputs[1]);ls(tex.outputs['Color'],mix.inputs[2]);rgb=mix.outputs[0]
  bump=node('Bump',-217,-67,'细纹');bump.inputs['Strength'].default_value=.264;bump.inputs['Distance'].default_value=.0035/factor
  ls(tex.outputs[0],bump.inputs['Height']);ls(bump.outputs[0],bs.inputs['Normal'])
 if i in (54,56,72,73):
  bs.inputs['Transmission Weight'].default_value=.81 if i in (72,73) else .337
  bs.inputs['IOR'].default_value=1.336 if i in (56,72) else 1.47
  bs.inputs['Roughness'].default_value=.051 if i in (72,73) else .164
 if i==60:
  bs.inputs['Roughness'].default_value=.223
  bs.inputs['Coat Weight'].default_value=.443
 ls(rgb,bs.inputs['Base Color'])
 e={6:1.41,7:.673,12:3.5,14:6.,17:1.8,19:1.26,21:.094,28:.105,54:.592,57:3.3,60:.236,61:2.9,62:.31,65:2.481,68:1.53,74:.41}
 if i in e:ls(rgb,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=e[i]
 return m
def channel_color(m,label,c):
 a=m.color_attributes.new(name=label,type='FLOAT_COLOR',domain='POINT')
 if c.shape[1]==3:c=np.column_stack([c,np.ones(len(c),'f')])
 a.data.foreach_set('color',np.ascontiguousarray(c,'f').ravel());return a
def mesh_g(name,v,f):
 from PIL import Image
 from scipy.ndimage import map_coordinates
 m=bpy.data.meshes.new(name);n=len(v)
 m.vertices.add(n);m.vertices.foreach_set('co',np.ascontiguousarray(v[:,:3],'f').ravel())
 m.loops.add(3*len(f));m.loops.foreach_set('vertex_index',np.ascontiguousarray(f,'i').ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,3*len(f),3,dtype='i'))
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.update(calc_edges=True)
 kind=v[:,7].astype('i')
 attrib(m,'表面类型','INT',kind,'value')
 attrib(m,'固有法线','FLOAT_VECTOR',v[:,4:7])
 attrib(m,'附加坐标','FLOAT_VECTOR',v[:,12:15])
 if np.any(kind==44):
  attrib(m,'发向','FLOAT_VECTOR',v[:,[11,15,3]])
 # Joint numbers and bind weights in the high precision mesh reference.
 channel_color(m,'编号集',v[:,16:20]);channel_color(m,'权重集',v[:,20:24])
 pigment=np.maximum(0,v[:,8:11])**2.2
 channel_color(m,'原色',pigment)
 vals=np.unique(kind);lookup={}
 for i in vals:
  lookup[int(i)]=len(m.materials);m.materials.append(material(i))
 m.polygons.foreach_set('material_index',np.searchsorted(vals,kind[f[:,0]]).astype('i'))
 pos=v[:,12:15].copy()
 eye=kind==21
 if eye.any():
  q=pos[eye];rad=np.linalg.norm(q[:,[0,2]],axis=1)
  iris=pigment[eye]*(.719-.518*q[:,2:3])
  iris[rad<.231]=[.004,.011,.013];iris[rad>.512]=[.244,.195,.166]
  iris[(q[:,0]+.15)**2+(q[:,2]-.13)**2<.008]=[1.,.976,.864]
  pigment[eye]=iris
 mask=kind==7
 if mask.any():
  q=pos[mask];pigment[mask]*=np.where((q[:,0]>.23)&(abs(q[:,1])>.118),1.52,.031)[:,None]
 if set(vals)&set(BLADES):
  attrib(m,'覆盖率','FLOAT',np.clip(pos[:,2],0.,1.),'value')
  for i in set(vals)&set(BLADES):
   ix=kind==i;uv=pos[ix,:2]
   if i in [40,41,42,43]:
    uv=abs((uv*.5%1.)*2.-1.)*.4948+.0026+V([.5 if i in (41,43) else 0.,.5 if i>41 else 0.])
    pos[ix,:2]=uv
   tex=np.asarray(Image.open('geo/'+BLADES[i]+'.png').convert('RGB'))
   sample=np.column_stack([map_coordinates(p,[uv[:,1]*len(tex)-.5,uv[:,0]*tex.shape[1]-.5],order=1,mode='nearest') for p in np.moveaxis(tex,-1,0)]).astype('f')/255.
   blend=np.clip(pos[ix,2:3],0,1);operand=.27 if i in [45,46] else 1.
   pigment[ix]*=(blend*sample+operand*(1.-blend))**2.2
  m.uv_layers.new(name='衣纹',do_init=False)
  pos[:,1]=1.-pos[:,1]
  m.uv_layers['衣纹'].data.foreach_set('uv',np.ascontiguousarray(pos[f.ravel(),:2],'f').ravel())
 channel_color(m,'色层',pigment)
 m.color_attributes.render_color_index=3;m.color_attributes.active_color_index=3
 m.update()
 return m

def read_files(base,animation,limit=None):
 meta,v,f=maps(base)
 with open(animation+'.anim','rb') as h:n,b,u,_=struct.unpack('4I',h.read(16))
 if limit is not None:n=min(n,limit)
 assert len(meta['bones'])==b and u==88
 w=np.memmap(animation+'.anim','f','r',offset=16,shape=(n,b*16+88))
 return meta,v,f,w[:,:88].reshape(-1,22,4),w[:,88:].reshape(-1,b,4,4).transpose(0,1,3,2)
def bone_group(name):
 x=name.split('.',1)[-1].split('.')[0]
 if x in ('jaw','eye','lid','lowerlid','brow','corner','toplip','btmlip'):return '表情与口型'
 if x in ('tresses','tail','lock','hem0','hem1','hem2','lap'):return '发丝与衣摆'
 if x in ('hand','thumb0','thumb1','thumb2') or x.startswith(('index','little','middle','ring')):return '手指'
 if x in ('head','root','neck','chest','hip'):return '躯干与视线'
 if x in ('arm','thigh','foot','shin','fore'):return '四肢'
 return '其他'
def create_rig(col,code,display,meta,M,active,pivots,ok,force=False):
 names=meta['bones']
 arm=bpy.data.armatures.new(display+'  /  骨骼')
 rig=obj('骨架 · '+display,arm,col)
 arm.display_type='STICK'
 rig.show_in_front=True;rig['角色']=code;rig['骨架版本']='世界之树 3.0'
 rig['坐标说明']='单位米，Z 轴向上。面朝负 Y，正 X 为人物左侧。'
 bpy.context.view_layer.objects.active=rig;rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 eb=arm.edit_bones;parents={}
 for i in active:
  nm=names[i];dad,h,d=pivots[nm]
  if np.linalg.norm(d)<.000121:d=Z*.011
  b=eb.new(nm);b.head=h;b.tail=V(h)+d
  if dad:parents[i]=names.index(dad)
 for i,par in parents.items():
  b=eb[names[i]];b.parent=eb[names[par]];b.use_connect=False
 bpy.ops.object.mode_set(mode='OBJECT')
 rig.select_set(False)
 cats={}
 for i in active:
  nm=names[i];B=arm.bones[nm]
  B['关节索引']=i
  kind=bone_group(nm)
  if kind not in cats:cats[kind]=arm.collections.new(kind)
  cats[kind].assign(B)
  B.color.palette='THEME0'+str(1+(list(cats).index(kind)+1)%8)
 a=action(rig,'表演 · '+display)
 for i in active:
  nm=names[i];B=np.asarray(arm.bones[nm].matrix_local)
  mat=M[:,i].astype('d')
  if i in parents:
   mat=np.linalg.inv(M[:,parents[i]].astype('d'))@mat
  base=np.linalg.inv(B)@mat@B
  sc=np.linalg.norm(base[:,:3,0],axis=1)
  if sc.min()<1.e-10:raise ValueError(nm+' has a singular matrix')
  rot=base[:,:3,:3]/sc[:,None,None]
  if np.max(np.abs(rot[ok].transpose(0,2,1)@rot[ok]-np.eye(3)))>.0002:
   log('rotation reduced to SO(3)',nm)
  q=quat(rot);loc=base[:,:3,3]
  exact=code in ('N','A','Y','K','S','glow') or force
  animate(a,rig,nm,loc,q,sc,ok,exact=exact)
 assign(rig,a)
 return rig
def bind(actor,rig,vt,names):
 # Merge duplicate influences first. Grouping by weight keeps Blender's vertex group writer fast.
 joints=vt[:,16:20].astype('i');weights=vt[:,20:].astype('f').copy()
 for j in range(1,4):
  for i in range(j):
   matched=joints[:,i]==joints[:,j]
   weights[matched,i]+=weights[matched,j];weights[matched,j]=0.
 x,y=np.nonzero(weights>1.e-7)
 js=joints[x,y]
 levels=32768
 pack=js.astype('int64')*(levels+1)+np.maximum(1,np.minimum(levels,np.rint(weights[x,y]*levels))).astype('int64')
 order=np.argsort(pack,kind='stable')
 val=pack[order];verts=x[order];lim=np.r_[0,np.flatnonzero(val[:-1]!=val[1:])+1,len(val)]
 groups={int(j):actor.vertex_groups.new(name=names[j]) for j in np.unique(js)}
 for l,r in zip(lim,lim[1:]):
  number,amount=divmod(int(val[l]),levels+1)
  groups[number].add(verts[l:r].tolist(),amount/levels,'REPLACE')
 mod=actor.modifiers.new(name='骨骼蒙皮',type='ARMATURE')
 mod.object=rig;mod.use_vertex_groups=True;mod.use_deform_preserve_volume=False
 actor.parent=rig
def assemble(s,meta,v,faces,U,M,force=False):
 global _macro
 names=meta['bones'];listing=meta['groups'];pivots=meta['joints']
 masks=U[:,0,3].astype('i')
 _macro=np.flatnonzero(np.r_[True,masks[:-1]!=masks[1:]]|np.r_[masks[:-1]!=masks[1:],True])
 s['关节名称']=json.dumps(names,ensure_ascii=False)
 s['镜头层']=json.dumps(listing,ensure_ascii=False)
 by_code={}
 for i,(name,mask,start,tristart) in enumerate(listing):
  end,triend=listing[i+1][-2:] if i+1<len(listing) else (len(v),len(faces))
  code=names[int(v[start,3])].split('.')[0]
  by_code.setdefault(code,[]).append((i,name,mask,start,end,tristart,triend))
 out={}
 for ci,(code,sets) in enumerate(by_code.items()):
  mask=0
  for row in sets:mask |= row[2]
  ok=(masks&mask)>0
  if not np.any(ok):ok=np.ones(len(masks),bool)
  if code in ('N','K','S','A','Y'):display=code+' · '+people[code]
  else:display=sets[0][1].split(' / ')[0]
  col=collec('%02d    '%(ci+1)+display,s)
  ids=[i for i,n in enumerate(names) if n.startswith(code+'.')]
  assert ids,code
  immobile=(len(ids)==1 and np.max(abs(M[:,ids[0]][ok]-np.eye(4)))<1e-7 and code not in ['Y','N','A','K','S','glow'])
  rig=None
  if not immobile:rig=create_rig(col,code,display,meta,M,ids,pivots,ok,force)
  else:col['静景节点']=int(ids[0])
  out[code]=(col,rig)
  log('assemble',code,display,len(ids),'bones')
  for i,nm,mask,start,end,tri,triend in sets:
   if end==start:raise ValueError('Empty '+nm)
   sub=v[start:end];face=faces[tri:triend]-start
   if np.min(face)<0 or np.max(face)>=len(sub):raise ValueError('topology '+nm)
   m=mesh_g(nm,sub,face);a=obj(nm,m,col)
   a['编号']=i;a['镜头掩码']=int(mask);a['代号']=code;a['渲染参数']=meta['flags'].get(nm,0)
   if rig:bind(a,rig,sub,names)
   else:a['静景编号']=int(ids[0])
   visibility(a,(masks&mask)>0)
  log('bound',ci,display,'last index',sets[-1][4])
 return out
def init_scene(name,geo,anim,out=None,limit=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 _MAT.clear();_TEXT.clear()
 s=bpy.context.scene;s.name=name
 meta,v,f,U,M=read_files(geo,anim,limit)
 configure(s,len(U))
 prepared=assemble(s,meta,v,f,U,M)
 return s,prepared,U
def save(s,path,fr):
 prep_ui(s,fr)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(path).resolve()),compress=True)
 log(path,'saved',Path(path).stat().st_size)
if __name__=='__main__':
 s,collections,U=init_scene('02  造型试镜','wardrobe','reel')
 shoot(s,U,np.array([0,144,288,480,624]),['诺兹多姆','阿莱克丝塔萨','伊瑟拉','卡雷苟斯','萨尔'])
 save(s,'trial.blend',397)

