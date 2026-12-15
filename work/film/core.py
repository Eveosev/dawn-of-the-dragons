import sys,math,os,re,struct,json,time, pathlib
from pathlib import Path
import bpy,numpy as np
from mathutils import Matrix,Vector
from scipy.spatial.transform import Rotation
from craft import tf,V,mx,X,Y,Z,triad
from dragon_body import legs,shoulder,elbow,wrist,tips
from beasts import eyes,jaw_origin
from lens import S,cuts
from functools import lru_cache
scene_dir=Path('../../outputs/巨龙的黎明·第一集').resolve()
clock=time.time()
def log(*a):print('%8.2fs'%(time.time()-clock),*a,flush=True)
def read(group,move):
 meta=json.loads(Path(group+'.json').read_text())
 with open(group+'.mesh','rb') as f:
  n,m,k,j=struct.unpack('4I',f.read(16))
  f.read(16*j)
  v=np.fromfile(f,np.float32,n*16).reshape(n,16)
  polys=np.fromfile(f,np.int32,m*3).reshape(-1,3)
 nf,b,c,z=np.fromfile(move+'.anim','i',count=4)
 assert k==b==len(meta['bones'])
 a=np.memmap(move+'.anim','f','r',offset=16,shape=(nf,c+b*16))
 return meta,v,polys,a[:,:88].reshape(nf,22,4),a[:,88:].reshape(nf,b,4,4).transpose(0,1,3,2)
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
  tol*=.037 if exact else .72
  if np.ptp(data[ok],axis=0).max()<min(.0000005,tol*.18):continue
  idx=reducekeys(data,ok,tol,forced=_macro if exact else None)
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
 s.cycles.samples=24;s.cycles.use_denoising=True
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
def make_material(name,actor=False):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree;n=nt.nodes;links=nt.links.new
 def add(kind,label,x,y):
  m=n.new('ShaderNode'+kind);m.label=label;m.location=(x,y);return m
 bs=n.get('Principled BSDF');bs.location=(130,220)
 n.get('Material Output').location=(530,210)
 c=add('VertexColor','手绘色层',-570,380);c.layer_name='色层'
 e=add('VertexColor','眼睛和法阵',-570,162);e.layer_name='辉光'
 links(c.outputs[0],bs.inputs['Base Color'])
 links(e.outputs[0],bs.inputs['Emission Color'])
 bs.inputs['Emission Strength'].default_value=1.62
 bs.inputs['Roughness'].default_value=.416 if actor else .668
 bs.inputs['Metallic'].default_value=.16 if actor else .11
 if actor:
  geo=add('Attribute','造型空间',-980,-116);geo.attribute_name='鳞片坐标'
  v=add('TexVoronoi','鳞片边缘',-737,-129);v.feature='DISTANCE_TO_EDGE';v.voronoi_dimensions='3D';v.inputs['Scale'].default_value=14.
  links(geo.outputs['Vector'],v.inputs['Vector'])
  b=add('Bump','细小鳞甲',-295,-82);b.inputs['Strength'].default_value=.37;b.inputs['Distance'].default_value=.032
  links(v.outputs[0],b.inputs['Height']);links(b.outputs[0],bs.inputs['Normal'])
 return mat
def attrib(m,name,kind,data,prop='vector'):
 a=m.attributes.new(name,kind,'POINT')
 a.data.foreach_set(prop,np.ascontiguousarray(data,dtype=np.int32 if kind=='INT' else np.float32).ravel())
 return a
def mesh(name,vt,f,coords,mat):
 m=bpy.data.meshes.new(name)
 n=len(vt);m.vertices.add(n);m.vertices.foreach_set('co',np.ascontiguousarray(coords,'f').ravel())
 m.loops.add(3*len(f));m.loops.foreach_set('vertex_index',np.ascontiguousarray(f,'i').ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,3*len(f),3,dtype='i'))
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 m.update(calc_edges=True)
 kind=vt[:,7].astype('i')
 attrib(m,'表面类型','INT',kind,'value')
 attrib(m,'关节索引','INT',vt[:,3],'value')
 attrib(m,'固有法线','FLOAT_VECTOR',vt[:,4:7])
 attrib(m,'附加坐标','FLOAT_VECTOR',vt[:,12:15])
 attrib(m,'鳞片坐标','FLOAT_VECTOR',vt[:,:3])
 rgb=np.maximum(0,vt[:,8:11])**2.2;shade=rgb.copy()
 eye=kind==7
 if eye.any():
  q=vt[eye,12:15]
  # Narrow pupil and shadowed cornea for viewport playback
  shade[eye]*=np.where((q[:,0]>.23)&(abs(q[:,1])>.118),1.52,.031)[:,None]
 glow=np.zeros_like(shade)
 for i,k in [(6,1.29),(7,.965),(12,2.7),(14,5.31),(17,1.632),(19,.939)]:glow[kind==i]=shade[kind==i]*k
 for label,value in [('原色',rgb),('色层',shade),('辉光',glow)]:
  ca=m.color_attributes.new(name=label,type='FLOAT_COLOR',domain='POINT')
  ca.data.foreach_set('color',np.column_stack([value,np.ones(n,'f')]).astype('f').ravel())
 m.color_attributes.active_color_index=1
 m.color_attributes.render_color_index=1
 m.materials.append(mat)
 m.update()
 return m
actor_codes='NTZDR'
@lru_cache(5)
def standard_bind(code):
 from movement import pose
 return pose(code,0.,(0.,0.,0.),1.,0.,headpos=(2.732,0.,5.209),headR=(.119,.0,.0),jaw=.022,op=.81,glance=-.164,fold=0.,beat=0.,tip=0.,wave=0,pitch=0,breath=0.,curl=.254)

def seat(bone):
 code,name=bone.split('.',1)
 p=V(.0,.0,.0);tail=Z*.3;parent=code+'.root'
 def rod(a,b,d):
  return V(a),V(b),None if d is None else code+'.'+d
 if name=='root':return rod(p,Z*.738,None)
 if code not in actor_codes:
  if 'scout' in name and not name.endswith('root'):parent=bone[:-1]+'root'
  return p,tail,parent
 if name=='chest':return rod([-.812,0,2.376],[.954,0,2.581],'root')
 if name.startswith('neck') or name.startswith('tail'):
  n=name[:-1] if name[-2].isalpha() else name[:-2];j=int(name[len(n):])
  step=3.56/17. if n=='neck' else 7.72/25.
  return rod(X*j*step,X*(j+1)*step,n+str(j-1) if j else 'chest')
 if name=='skull':return rod([-.601,0,.06],[1.155,0,.156],'neck17')
 if name=='jaw':return rod(jaw_origin,[1.183,0,-.417],'skull')
 if name[:-1] in ('eye','up','dn','brow'):
  E,R=eyes(-1 if name.endswith('R') else 1)
  E=E+R@Z*{'eye':0,'up':.103,'dn':-.101,'brow':.197}[name[:-1]]
  return rod(E,E+R@X*(.268 if 'eye' in name else .166),'skull')
 j=int(name[-1]);sgn=1 if name[-2]=='L' else -1;sign=V(1,sgn,1)
 dad='chest' if not j else name[:-1]+str(j-1)
 if name.startswith('wing'):
  P=[shoulder,elbow,wrist]
  return rod(P[min(j,2)]*sign,(P[j+1] if j<2 else tips[j-2])*sign,dad if j<2 else name[:-1]+'1')
 P=legs[name[:-2]]*sign
 return rod(P[j],P[j+1] if j!=3 else P[3]+X*.58,dad)
def webassign(name):
 label,t=name.split('web')
 row,f=map(int,t.split('_'))
 return [(label+str(2+row),1-f/11.),(label+str(3+row),f/11.)]
def invSE(M):
 A=M[...,:3,:3]
 B=np.swapaxes(A,-2,-1)/(np.sum(A[...,0]**2,axis=-1)[...,None,None]+1e-20)
 mat=np.zeros_like(M)
 mat[...,:3,:3]=B;mat[...,3,3]=1.
 mat[...,:3,3:4]=-(B@M[...,:3,3:4])
 return mat
def bone_class(n):
 typ=n.split('.')[1]
 if typ.startswith('tail'):return '尾'
 if typ.startswith('neck'):return '颈'
 if typ.startswith('wing'):return '翼'
 if typ.startswith('fore') or typ.startswith('hind'):return '四肢'
 if typ.startswith(('eye','up','dn','jaw','brow','skull')):return '头和表情'
 return '躯干及总控'
def rig_mesh(col,code,name,v,tri,names,motion,ok,frame,mat,idx):
 isactor=code in actor_codes
 active=[ix for ix,n in enumerate(names) if n.startswith(code+'.') and 'web' not in n]
 bind=motion[frame].astype(np.float64)
 # All membrane rays share the extended rest pose.
 if isactor:
  for i,n in enumerate(names):
   if n.startswith(code+'.'):bind[i]=standard_bind(code)[code+'.chest' if n.startswith(code+'.wing') else n]
 vertices=v[:,3].astype('i')
 local=v[:,:3]
 rest=np.einsum('nij,nj->ni',bind[vertices,:3,:3],local)+bind[vertices,:3,3]
 geo=mesh(name,v,tri,rest,mat)
 artist=obj(name,geo,col)
 artist['编号']=idx
 if len(active)==1 and not isactor:
  visibility(artist,ok)
  return artist
 arm=bpy.data.armatures.new(name+'  /  骨骼')
 rig=obj('骨架  /  '+name,arm,col)
 arm.display_type='STICK';rig.show_in_front=True
 rig['角色']=code
 rig['骨架版本']='龙族 1.0'
 rig['坐标规范']='Z 向上，X 向前，Y 向左，单位米。'
 rig['起始姿态']=frame+1
 rig['动画说明']='局部骨骼动画。移动 root 可整组调整，胸廓带动颈、翼和前后肢，头部带动双眼、眉脊、眼睑与下颌。' if isactor else '分层变换动画。'
 bpy.context.view_layer.objects.active=rig;rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 eb=arm.edit_bones
 parents={}
 for i in active:
  nm=names[i];x,y,dad=seat(nm);h=tf(bind[i],x);t=tf(bind[i],y)
  if not isactor:
   subset=rest[vertices==i]
   if len(subset):h=subset.mean(axis=0);t=h+Z*.48
   else:t=h+Z*.84
  if np.linalg.norm(t-h)<.009:t=h+Z*.14
  b=eb.new(nm);b.head=h;b.tail=t
  if dad is not None and dad in eb:
   b.parent=eb[dad];b.use_connect=False;parents[i]=names.index(dad)
  elif dad is not None:raise ValueError((nm,dad))
 bpy.ops.object.mode_set(mode='OBJECT')
 rig.select_set(False)
 cats={}
 for i in active:
  nm=names[i];B=arm.bones[nm]
  B['关节索引']=i
  B['原点变换']=bind[i].ravel().tolist()
  kind=bone_class(nm) if isactor else '场景骨骼'
  if kind not in cats:cats[kind]=arm.collections.new(kind)
  cats[kind].assign(B)
  B.color.palette='THEME0'+str(1+(list(cats).index(kind)+1)%8)
  vg=artist.vertex_groups.new(name=nm)
 # Imported rows each have one rigid bone, except web rows, which are linearly skinned.
 for i in np.unique(vertices):
  ids=np.flatnonzero(vertices==i).tolist();nm=names[i]
  for label,weight in (webassign(nm) if 'web' in nm else [(nm,1.)]):
   if weight>1e-6:artist.vertex_groups[label].add(ids,weight,'REPLACE')
 mod=artist.modifiers.new(name='线性蒙皮',type='ARMATURE')
 mod.object=rig;mod.use_vertex_groups=True;mod.use_deform_preserve_volume=False
 artist.parent=rig
 visibility(artist,ok)
 a=action(rig,'表演  /  '+name)
 count=0;invBind=invSE(bind)
 for i in active:
  nm=names[i];B=np.asarray(arm.bones[nm].matrix_local)
  mat=motion[:,i].astype(np.float64)@invBind[i]
  if i in parents:
   par=parents[i];mat=(bind[par]@invSE(motion[:,par].astype(np.float64)))@mat
  base=np.linalg.inv(B)@mat@B
  sc=np.linalg.norm(base[:,:3,0],axis=1)
  rot=base[:,:3,:3]/sc[:,None,None]
  if np.max(np.abs(rot[ok].transpose(0,2,1)@rot[ok]-np.eye(3)))>.0001:
   log('projecting',nm,np.max(np.abs(rot[ok].transpose(0,2,1)@rot[ok]-np.eye(3))))
  # Hold the nearest active transform on either side of a cut, so rigs never fly past the camera.
  q=quat(rot);loc=base[:,:3,3]
  exact=('neck' in nm or 'skull' in nm or 'jaw' in nm or 'eye' in nm or 'up' in nm or 'dn' in nm or (isactor and ('.root' in nm or '.chest' in nm)))
  animate(a,rig,nm,loc,q,sc,ok,exact)
  count+=1
 nkeys=sum(len(f.keyframe_points) for f in a.fcurves)
 log('   ',code,count,'joints',len(a.fcurves),'tracks',nkeys,'keys')
 assign(rig,a)
 rig.hide_set(True)
 return artist
def assemble(s,meta,v,faces,U,M,still=False):
 global _macro
 _macro=np.flatnonzero(U[:,4,3]<3.75)
 mats=[make_material(s.name+'  /  环境'),make_material(s.name+'  /  鳞甲与翼膜',True)]
 names=meta['bones']
 listing=meta['groups']
 s['关节名称']=json.dumps(names,ensure_ascii=False)
 s['镜头层']=json.dumps(listing,ensure_ascii=False)
 for i,(name,mask,start,tri) in enumerate(listing):
  stop,triend=listing[i+1][-2:] if i+1<len(listing) else (len(v),len(faces))
  code=names[int(v[start,3])].split('.')[0]
  ok=(U[:,0,3].astype('i') & mask)>0
  ref=int(np.flatnonzero(ok)[0]) if still else {'N':1536,'Z':1536,'T':1536,'D':4500,'仪':262,'法':3238,'门':3696,'群':3701,'末':4483}.get(code,0)
  log('mesh',i,name,stop-start,triend-tri)
  col=collec('%02d   '%(i+1)+name,s)
  item=rig_mesh(col,code,name,v[start:stop],faces[tri:triend]-start,names,M,ok,ref,mats[int(code in actor_codes)],i)
  item['镜头掩码']=int(mask)
  item['代号']=code
