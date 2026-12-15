from cinematic import *
import core,uuid,io,unicodedata
from movement import pose
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi,exp
from craft import smooth,lerp
out=scene_dir/'角色资产库'
out.mkdir(exist_ok=True)
who={'N':'诺兹多姆','T':'提克','Z':'兹里昂','D':'永恒之影','R':'焰帆'}
profiles={'N':'青铜龙王 · 日轮冠','T':'青铜龙 · 赤翼','Z':'青铜龙 · 断角','R':'红龙 · 原创试作','D':'时间幻象 · 月蚀'}
levels={'N':1.108,'T':.89,'Z':.742,'D':1.63,'R':1.}
thumb={'N':'design000','T':'design003','Z':'design006','R':'design009','D':'inspect/5634'}
catalog={}
def catalog_id(name):
 if name not in catalog:catalog[name]=str(uuid.uuid5(uuid.NAMESPACE_DNS,'dawn-cast-1/'+name))
 return catalog[name]
def save_cats():
 body=['# Blender Asset Catalog for the Dawn project','VERSION 1','']
 for n,key in catalog.items():body.append(f"{key}:{n}:{n.split('/')[-1]}")
 (out/'blender_assets.cats.txt').write_text('\n'.join(body)+'\n',encoding='utf8')
def make_preview(item,code,title):
 im=Image.open('prev/'+thumb[code]+'.jpg').convert('RGBA')
 w,h=im.size;side=min(w,h)
 x=round(min(w-side,max(0,w*(.548 if code not in ['Z','D'] else .494)-side/2)))
 im=im.crop((x,0,x+side,side)).resize((256,256),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(im);d.rectangle((0,208,255,255),fill='#06121d')
 d.rectangle((0,206,255,208),fill='#cfa25e')
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',25,index=1)
 d.text((128,232),title,fill='#f5deae',font=font,anchor='mm')
 pr=item.preview_ensure();pr.image_size=(256,256)
 vals=np.ascontiguousarray(np.asarray(im,dtype=np.float32)[::-1]/255.)
 pr.image_pixels_float=vals.ravel()
def mark(item,code,cat,title,descr,extra=()):
 item.asset_mark()
 a=item.asset_data;a.author='巨龙的黎明  /  角色组';a.description=descr
 a.catalog_id=catalog_id(cat)
 for tag in [who[code],code,'龙族 1.0',*extra]:a.tags.new(tag)
 make_preview(item,code,title)
def movement(code,style,t,d):
 u=t/d;phase=2*pi*u;id=code
 hand={'N':.83,'T':1.12,'Z':.96,'R':1.03,'D':.886}[code]
 br=sin(2*phase);mv=sin(phase);v=sin(phase+1.41)
 blink=max([exp(-((u-p)/.014)**2) for p in (.311,.808)])
 args=dict(headpos=(2.68+.109*mv,.246*mv,5.082+.122*br),headR=(.093+.03*mv,.148*mv,.06*v),op=(.837-.095*mv)*(1.-blink),glance=-.142+.049*br,dip=.031*v,jaw=.026+.018*br,fold=.929+.029*mv,beat=.349+.143*br,breath=br,wave=v,curl=.251,feeling=.31*mv)
 tailphase=phase
 if style=='飞行':
  b=phase*2;tailphase=b
  args.update(root=(0,0,.22*cos(b)+.043*mv),air=1.,bank=.056*sin(phase),pitch=.051+.031*cos(b),headpos=(4.862,.15*mv,2.794+.061*cos(b)),headR=(-.071,.061*mv,.034*mv),fold=.028,beat=.142+sin(b)*.738,tip=.12+.83*sin(b-1.041),op=.741-.067*v,breath=.221*sin(b),wave=.733*sin(phase),curl=.052)
 elif style=='收翼':
  ff=smooth(.041,.87,u);p=1.-ff;tailphase=phase
  args.update(air=p,fold=.037+.911*ff,beat=.141+.22*math.cos(phase+.4),tip=.2*cos(phase-1.15),headpos=(4.80-ff*2.12,.041*mv,2.81+ff*2.31),headR=(-.05+.18*ff,.092*mv,.089*br),breath=.33*br)
 elif style=='说话':
  a=.0
  for j,pos in enumerate((.104,.19,.254,.341,.579,.708,.791,.873)):a+=.233*(.633+.38*cos(j*2.2))*exp(-((u-pos)/.035)**2)
  args.update(headpos=(2.876+.125*br,.178*mv,5.145+.156*br-.241*a),headR=(.081+.074*mv+.063*a,.165*mv,.076*br),jaw=.024+a*hand,feeling=br*.49,glance=-.205+.052*mv)
 elif style=='俯身':
  ff=smooth(.08,.46,u)*(1.-smooth(.637,.969,u))
  args.update(headpos=(2.723+1.53*ff,.148*mv,5.209-3.224*ff+.068*br),headR=(.149+.342*ff,.078*v+.014,.106*br),op=(.796-.093*ff)*(1-blink),dip=.022+.121*ff,fold=.926-.13*ff)
 elif style=='警觉':
  ff=smooth(.116,.257,u)*(1.-smooth(.565,.89,u))
  args.update(headpos=(2.726-.416*ff,.499*ff,5.11+.533*ff),headR=(.128-.299*ff,.431*ff,.113*ff),jaw=.029+.096*ff,feeling=.79*ff,fold=.928-.315*ff,beat=.12+.477*ff,op=.713+.213*ff)
 elif style=='伏地':
  args.update(headpos=(4.366+.078*mv,.0,.704+.087*br),headR=(.049+.039*mv,-.026,-.199),fall=1.,fold=.948,beat=.389+.076*br,breath=br*.443,wave=mv*.364,op=(.298-.158*mv)*(1.-blink))
 return pose(code,t,**args,cycle=tailphase)
def skeleton_motion(code,names,style,frames):
 n=frames+1;motion=np.zeros((n,len(names),4,4),'f')
 for i in range(n):
  b=movement(code,style,i/24.,frames/24.)
  motion[i]=np.stack([b.get(nm,np.eye(4)) for nm in names])
 if style!='收翼':motion[-1]=motion[0]
 return motion
def compact_asset_vertices(code,meta,v,f):
 names=meta['bones'];groups=meta['groups']
 for i,(name,mask,j,k) in enumerate(groups):
  if not names[int(v[j,3])].startswith(code+'.'):continue
  j1,k1=groups[i+1][-2:] if i+1<len(groups) else (len(v),len(f))
  ids=[x for x,n in enumerate(names) if n.startswith(code+'.')]
  sub=v[j:j1].copy();sub[:,3]-=ids[0]
  return name,sub,f[k:k1]-j,[names[r] for r in ids]
 raise KeyError(code)
def attach(rig,a):
 rig.animation_data_create().action=a;assign(rig,a)
def action_bake(rig,code,names,motion,style):
 bones=rig.data.bones;n=len(motion)
 a=action(rig,who[code]+'  ·  '+style)
 ok=np.ones(n,bool)
 for b in bones:
  nm=b.name;i=names.index(nm);B=np.asarray(b.matrix_local)
  bind=np.array(b['原点变换']).reshape(4,4)
  mat=motion[:,i].astype(float)@np.linalg.inv(bind)
  if b.parent:
   par=names.index(b.parent.name)
   P=np.array(b.parent['原点变换']).reshape(4,4)
   mat=(P@invSE(motion[:,par].astype(float)))@mat
  base=np.linalg.inv(B)@mat@B
  loc=base[:,:3,3];sc=np.linalg.norm(base[:,:3,0],axis=1)
  q=quat(base[:,:3,:3]/sc[:,None,None])
  # Each clip explicitly controls all ten local channels, including the constant ones.
  for prop,data,tol in [('location',loc,.000054),('rotation_quaternion',q,.00002),('scale',sc[:,None],.000034)]:
   idx=reducekeys(data,ok,tol)
   for c in range(3 if prop=='scale' else data.shape[1]):
    x=data[idx,c if prop!='scale' else 0]
    if np.ptp(x)<.0000007:curve(a,nm,rig.pose.bones[nm].path_from_id()+'.'+prop,c,[1,n],[x[0],x[0]])
    else:curve(a,nm,rig.pose.bones[nm].path_from_id()+'.'+prop,c,idx+1,x)
 a.use_frame_range=True;a.frame_start=1;a.frame_end=n;a.use_cyclic=style!='收翼'
 a.use_fake_user=True
 if style!='收翼':
  for f in a.fcurves:f.modifiers.new('CYCLES')
 assign(rig,a)
 return a
def create():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 core._macro=np.array([],int)
 main=bpy.context.scene
 data1=read('sun','all')[:3];data2=read('design','turn')[:3]
 catalog_id('龙族角色');catalog_id('龙族动作')
 for j,code in enumerate(who):
  ident=who[code];log('building',ident)
  s=main if not j else bpy.data.scenes.new(ident);s.name='%02d  %s'%(j+1,ident)
  bpy.context.window.scene=s;configure(s,144)
  s['骨架']='龙族 1.0';s['角色']=ident;s['比例建议']=levels[code]
  name,v,f,names=compact_asset_vertices(code,*(data2 if code=='R' else data1))
  coll=collec(code+'  '+ident,s)
  mat=make_material('鳞甲  /  '+ident,True)
  mot=skeleton_motion(code,names,'待机',144)
  item=rig_mesh(coll,code,name,v,f,names,mot,np.ones(145,bool),0,mat,0)
  rig=item.parent;rig.hide_set(False);rig.show_in_front=False;rig.data.show_names=False
  rig['表演尺度']=levels[code];rig['正面']='+X'
  delete=rig.animation_data.action;rig.animation_data_clear();bpy.data.actions.remove(delete)
  first=None
  clips=[('待机',144),('飞行',120),('收翼',84),('说话',96),('俯身',144),('警觉',96)]
  if code=='Z':clips.append(('伏地',144))
  for style,nf in clips:
   motion=mot if style=='待机' else skeleton_motion(code,names,style,nf)
   a=action_bake(rig,code,names,motion,style)
   if first is None:first=a
   action_type='循环' if style!='收翼' else '一次'
   a['动作类型']=action_type
   a['兼容骨架']=code+'  /  龙族 1.0'
   mark(a,code,'龙族动作/'+code+' '+ident,ident+' · '+style,ident+'  ·  '+style+'，'+action_type+'，24 fps，共 '+str(nf)+' 帧，含末端接缝关键帧。',['表演',action_type,style])
   log(code,style,len(a.fcurves),'channels')
  attach(rig,first)
  mark(coll,code,'龙族角色',ident,profiles[code]+'，完整角色，含 90 根骨骼。正面 +X，上方 +Z。默认在原点待机。',['角色','含骨架',profiles[code].split(' · ')[0]])
  col=collec('试镜灯光  /  '+ident,s)
  constant_light(col,'日照',[.73,-.141,.53],(1.,.703,.411),4.1,6.)
  constant_light(col,'背光',[-.08,.99,.45],(.722,.881,1.),5.8,6.)
  constant_light(col,'补光',[-.497,-.91,.35],(.369,.544,1.),1.77,11.)
  cam=obj('试镜  /  '+ident,bpy.data.cameras.new('镜头  /  '+ident),col)
  cam.location=(9.7,-16.135,6.615);cam.rotation_euler=(Vector((-.24,0,3.465))-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=37.8;s.camera=cam
  s.timeline_markers.new(ident+'  /  待机',frame=1)
  s.frame_set(1)
  bpy.context.view_layer.objects.active=rig
  rig.select_set(True)
  for light in col.objects:light.hide_set(True)
 prep_ui(main,1)
 for s in bpy.data.scenes:
  bpy.context.window.scene=s
  for o in s.objects:
   if o.type=='ARMATURE':
    o.hide_set(False);bpy.context.view_layer.objects.active=o
 bpy.context.window.scene=main
 save_cats()
 text=bpy.data.texts.new('00  使用说明')
 text.write('''龙族角色库  /  第一集独归者
1    每个场景都是一套角色试镜。资产浏览器中的角色集合只含网格和骨架，不带灯光和相机。
2    将角色集合追加到新文件，或用资产浏览器拖入。若要独立摆姿，请用追加，并在导入时关闭集合实例化。
3    选中骨架，在动作编辑器中选择同一角色的动作。时间基准为 24 fps。循环片段最后一帧为首帧副本。
4    使用姿态模式编辑骨骼。按 Shift + Alt + Z 以外的操作以当前键位为准，视图右上角可打开叠加层与骨骼显示。
5    角色面向 X 正方向，Z 轴向上。骨架对象整体变换可控制走位。网格通过修改器绑定骨架。
6    根骨使用角色前缀。root 为总控，chest 为躯干，neck 和 tail 为弯曲链，wing 为翼指，skull 为头部，jaw 为下颌，eye 为眼球。
7    另见同目录说明文件。'''.replace('按 Shift + Alt + Z 以外的操作以当前键位为准，',''))
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'龙族角色.blend'),compress=True)
 log('done',len(bpy.data.actions))
if __name__=='__main__':create()
