from studio import *
from motion import A,basePose,restArm,seatArm,earthArm,openHand,fold,blendpose,sidePairs,pi,cos,sin,rx,rz,smooth
from roundtrip import curves
from PIL import Image,ImageFont,ImageDraw
import uuid
SEQ='NAYKS'
who=people
out=OUT/'角色资产库'
thumb={k:'actors%03d'%i for i,k in enumerate(SEQ)}
catalog={}
def catalog_id(name):
 if name not in catalog:catalog[name]=str(uuid.uuid5(uuid.NAMESPACE_DNS,'dawn-2.3/'+name))
 return catalog[name]
def save_cats():
 body=['# Blender Asset Catalog for the Dawn project','VERSION 1','']
 for n,key in catalog.items():body.append(f"{key}:{n}:{n.split('/')[-1]}")
 (out/'blender_assets.cats.txt').write_text('\n'.join(body)+'\n',encoding='utf8')
def make_preview(item,code,title):
 im=Image.open('prev/'+thumb[code]+'.jpg').convert('RGBA')
 w,h=im.size;side=min(w,h)
 x=(w-side)//2
 im=im.crop((x,0,x+side,side)).resize((256,256),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(im);d.rectangle((0,208,255,255),fill='#091418')
 d.rectangle((0,206,255,208),fill='#cfa25e')
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',24,index=1)
 d.text((128,232),title,fill='#f5deae',font=font,anchor='mm')
 pr=item.preview_ensure();pr.image_size=(256,256)
 vals=np.ascontiguousarray(np.asarray(im,dtype=np.float32)[::-1]/255.)
 pr.image_pixels_float=vals.ravel()
def mark(item,code,cat,title,descr,extra=()):
 item.asset_mark()
 a=item.asset_data;a.author='巨龙的黎明  /  角色组';a.description=descr
 a.catalog_id=catalog_id(cat)
 for tag in [who[code],code,'世界之树 3.1',*extra]:a.tags.new(tag)
 make_preview(item,code,title)
def attach(rig,a):
 rig.animation_data_create().action=a;assign(rig,a)
def bake(rig,k,names,motion,style,repeat):
 n=len(motion)
 a=action(rig,who[k]+' · '+style)
 ok=np.ones(n,bool)
 for b in rig.data.bones:
  nm=b.name;i=names.index(nm);B=np.asarray(b.matrix_local)
  mat=motion[:,i].astype(float)
  if b.parent:
   par=names.index(b.parent.name)
   mat=np.linalg.inv(motion[:,par].astype(float))@mat
  base=np.linalg.inv(B)@mat@B
  loc=base[:,:3,3];sc=np.linalg.norm(base[:,:3,0],axis=1)
  q=quat(base[:,:3,:3]/sc[:,None,None])
  for prop,data,tol in [('location',loc,.000012),('rotation_quaternion',q,.000012),('scale',sc[:,None],.000026)]:
   idx=reducekeys(data,ok,tol)
   for c in range(3 if prop=='scale' else data.shape[1]):
    x=data[idx,c if prop!='scale' else 0]
    path=rig.pose.bones[nm].path_from_id()+'.'+prop
    if np.ptp(x)<.0000007:curve(a,nm,path,c,[1,n],[x[0],x[0]])
    else:curve(a,nm,path,c,idx+1,x)
 a.use_frame_range=True;a.frame_start=1;a.frame_end=n;a.use_cyclic=repeat
 a.use_fake_user=True
 if repeat:
  for f in a.fcurves:f.modifiers.new('CYCLES')
 assign(rig,a)
 return a
frames=[0,144,288,480,624,768]
lip=np.load('mouth.npy')
def clip(k,style,f,n):
 a=A[k]
 u=f/n;t=f/24;ph=u*pi*2
 cyc=sin(ph);ca=cos(ph);sb=sin(ph*2+.1)
 sig=1 if k in 'KNY' else -1
 blink=max(math.exp(-((u-p)/.018)**2) for p in (.347,.87))
 arg=dict(t=t,tilt=.014*cyc,roll=.025*cos(ph+.63),turn=.059*cyc,twist=.025*sb,nod=.019+.026*sb,look=(.033*cyc,.04*ca-.046),blink=blink,op=.825+.022*sb,smile=.064+.096*cyc,brow=.038+.094*cyc)
 if style=='行走':
  arg.update(walk=1.,stepangle=ph,blink=0.,twist=.0,turn=-.048*ca,tilt=.0,breath=.46)
 if style=='倾听':
  s=smooth(.11,.386,u)*(1.-smooth(.671,.951,u))
  arg.update(turn=.628*sig*s,twist=.24*sig*s,brow=.372*s,nod=-.141*s+.054*cyc,look=(.128*sig*s,.087*s),roll=-.073*sig*s,smile=-.086*s)
 if style=='对白':
  start={'Y':238.87,'S':257.56,'K':116.39,'A':100.11,'N':74.49}[k]
  ja,p,sp,em=lip[round(start*24)+f,'YNAKS'.index(k)]
  arg.update(turn=.112*cyc-.07,look=(.05*cyc,-.036*sb),jaw=ja,pucker=p,spread=sp,brow=.129+em*.147,nod=.048*cyc+em*.054)
 if style=='示意':
  seg=smooth(.04,.44,u)*(1.-smooth(.635,.966,u))
  sd='L' if sig==1 else 'R'
  arg.update(twist=-sig*seg*.114,gesture={sd:blendpose(restArm(a,sig),openHand(a,sig),seg)},turn=sig*.183*seg,nod=.181*seg,look=(.123*sig*seg,-.079-.181*seg),smile=.143*seg)
 if style=='静坐':
  arg.update(seat=1.,blink=1.,bend=.08+.019*cyc,nod=.164+.027*cyc,breath=1.57)
 if style in ('递土','接土'):
  s=-1 if k=='Y' else 1;sd='L' if s==1 else 'R'
  p=earthArm(a,s);w=smooth(.134,.649,u)
  if k=='Y':p[9]-=.39*smooth(.702,.934,u)
  arg.update(seat=1.,bend=(.201 if s<0 else .085)*w,nod=.144+.138*w,gesture={sd:blendpose(seatArm(a,s),p,w)},look=(-s*.098,-.145),turn=-s*.125*w)
 return basePose(k,**arg)
def planclip(k,names,style,n):
 m=np.array([[b[nm] for nm in names] for b in (clip(k,style,f,n) for f in range(n+1))])
 if style in ['行走','待机','静坐','示意','倾听']:
  # blend the tiny nonperiodic follow-through of hair and respiration continuously into the loop
  L=8 if style=='行走' else 16
  from scipy.spatial.transform import Rotation as R
  for f in range(n-L+1,n+1):
   t=smooth(n-L,n,f)
   p=m[f,:,:3,:3];s=np.linalg.norm(p[:,:,0],axis=1)
   delta=R.from_matrix(np.linalg.inv(m[n,:,:3,:3])@m[0,:,:3,:3]).as_rotvec()
   m[f,:,:3,:3]=p@R.from_rotvec(delta*t).as_matrix()
   m[f,:,:3,3]+=t*(m[0,:,:3,3]-m[n,:,:3,3])
  m[-1]=m[0]
 return m
def create():
 s,collections,U=init_scene('02  造型试镜','travel','reel')
 shoot(s,U,np.array(frames[:-1]),[who[k] for k in SEQ])
 _,m=curves('reel')
 allnames=json.loads(s['关节名称'])
 catalog_id('凡人形态');catalog_id('人物表演')
 doc=['世界之树下    /    角色资产库  3.4','主场景为 32 秒镜头试拍。其余场景为正面全身待机，角色模型和动作已标为资产。','米制，面朝 −Y。24 fps。循环动作首尾重复一帧，行走为原地步态。','实体模式只预览形体和基础色。贴图已打包。成片的发丝、辉光和调色见外部渲染工具。','']
 for j,k in enumerate(SEQ):
  log('Clips',k)
  src,origin=collections[k];sc=bpy.data.scenes.new('%02d   '%(10+j)+who[k]);configure(sc,144)
  bpy.context.window.scene=sc
  col=collec(who[k]+' · 凡人形态',sc)
  rig=origin.copy();rig.name=who[k]+' · 主骨架';rig.animation_data_clear()
  col.objects.link(rig);rig.show_in_front=False;rig.hide_render=False;rig.hide_viewport=False
  for o in src.objects:
   if o.type!='MESH':continue
   a=o.copy();a.name=who[k]+' · '+o.name.split(' / ')[-1]
   a.parent=rig;a.animation_data_clear()
   a.hide_render=False;a.hide_viewport=False
   for mod in a.modifiers:
    if mod.type=='ARMATURE':mod.object=rig
   col.objects.link(a)
  listing=[('待机',144),('行走',28),('倾听',111),('示意',120),('对白',144)]
  if k in 'YS':listing.extend([('静坐',144),('递土' if k=='Y' else '接土',96)])
  names=[x for x in allnames if x.startswith(k+'.')];ind=[allnames.index(x) for x in names]
  desc=who[k]+'   /   %d 根骨骼，%d 组网格，%d 段动作。'%(len(names),sum(1 for o in col.objects if o.type=='MESH'),len(listing)+1)
  mark(col,k,'凡人形态',who[k],desc,['全身','绑定'])
  doc+=[desc]
  if k=='S':
   doc.append('隐藏“萨尔 · 仪式兜帽”可露出发辫，切换时同步关闭视口和渲染可见性。')
   doc.append('两种造型共享同一套骨骼和动作。牙弓、内颊及舌面与上下颌联动。合并到新场景时请使用“追加”。')
  cat='人物表演/'+who[k];catalog_id(cat)
  for style,n in listing+[('试镜',frames[j+1]-frames[j])]:
   if style=='试镜':data=m[frames[j]:frames[j+1],ind]
   else:data=planclip(k,names,style,n)
   loop=style in ['待机','行走','倾听','示意','静坐']
   act=bake(rig,k,names,data,style,loop)
   if style=='待机':idle=act
   kind='循环' if loop else '单次'
   mark(act,k,cat,style,who[k]+' · '+style+'，%d 帧，%s。'%(len(data),kind),[kind])
   doc.append('   '+style+'   %3d 帧   '%len(data)+kind)
  attach(rig,idle)
  stage=collec('灯光与机位 '+k,sc);D=bpy.data.cameras.new('正面 '+k);cam=obj('全身 '+k,D,stage)
  D.lens=48;D.clip_start=.01;sc.camera=cam
  h=A[k].H+(.457 if k in 'YA' else .192)
  cam.location=(0,-2.62*h,h*.5);cam.rotation_euler=(np.pi*.5,0,0)
  constant_light(stage,'主光 '+k,[-.44,-.824,.84],(.992,.79,.583),3.15)
  constant_light(stage,'逆光 '+k,[.26,.63,.31],(.999,.819,.545),2.27)
  rig.hide_set(False);bpy.context.view_layer.objects.active=rig
  sc.frame_set(1);doc.append('')
 bpy.data.texts.new('请先阅读 · 角色库').write('\n'.join(doc))
 save_cats();save(s,'library34.blend',398)
if __name__=='__main__':create()
