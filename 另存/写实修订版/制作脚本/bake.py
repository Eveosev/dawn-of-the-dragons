"""Run with Blender 5.3. Saves an editable, audio-packed, native copy, never the input."""
import bpy, numpy as np, json, sys, time
from pathlib import Path
k=int(sys.argv[sys.argv.index('--')+1])
here=Path(__file__).resolve().parent
out=here.parent/('第'+'一二'[k-1]+'集')
root=here.parents[2];tmp=root/'临时/修订'/str(k)
s=next(s for s in bpy.data.scenes if s.name.startswith('0'+str(k)))
bpy.context.window.scene=s
bpy.context.preferences.filepaths.save_version=0
names=json.loads(s['关节名称'])
if k==2:
 sys.path.insert(0,str(here))
 import extras
 extras.add_cords(s,tmp,names)
n=len(names)
def read(tag):
 a=np.memmap(tmp/(tag+'.anim'),'f','r',offset=16,shape=(7200,88+16*n))
 return a[:,:88].reshape(-1,22,4),a[:,88:].reshape(7200,n,4,4).transpose(0,1,3,2)
U0,M0=read('original' if k==1 else 'source');U,M=read('tuned')
seq=np.arange(1,len(U)+1,dtype=np.float32)
def report(*args): print('revision',*args,flush=True)
def fetch(dat,key='value',dim=1,dtype='i'):
 q=np.empty(len(dat)*dim,dtype=dtype);dat.foreach_get(key,q)
 return q if dim==1 else q.reshape(-1,dim)
def setvec(data,key,value,dtype='f'):
 data.foreach_set(key,np.ascontiguousarray(value,dtype=dtype).ravel())
def quat(R):
 # Stable for rotations close to pi. Select the largest diagonal component for each frame.
 r=R[:,:3,:3]
 q=np.empty((len(r),4),float)
 a,b,c=r[:,0,0],r[:,1,1],r[:,2,2]
 t=np.stack([1+a+b+c,1+a-b-c,1-a+b-c,1-a-b+c],1)
 q0,q1,q2,q3=(r[:,2,1]-r[:,1,2],r[:,0,2]-r[:,2,0],r[:,1,0]-r[:,0,1],r[:,0,1]+r[:,1,0])
 q4,q5=r[:,0,2]+r[:,2,0],r[:,1,2]+r[:,2,1]
 for i,v in enumerate([(t[:,0],q0,q1,q2),(q0,t[:,1],q3,q4),(q1,q3,t[:,2],q5),(q2,q4,q5,t[:,3])]):
  m=t.argmax(1)==i;q[m]=np.stack(v,1)[m]
 q/=np.maximum(1e-10,np.linalg.norm(q,axis=1,keepdims=True))
 q[1:]*=np.cumprod(np.where(np.sum(q[1:]*q[:-1],1)<0.,-1.,1.))[:,None]
 return q
def fcurves(o):
 ad=o.animation_data;return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def setup(o):
 f=fcurves(o);return f,{(x.data_path,x.array_index):x for x in f}
def put(pair,key,idx,vals,select=None,step=False):
 f,base=pair
 val=np.asarray(vals,'f')
 assert val.shape==seq.shape and np.isfinite(val).all(),key
 c=base.get((key,idx))
 if c is None:
  c=f.new(data_path=key,index=idx)
  base[(key,idx)]=c
 if select is None:select=slice(None)
 if np.ptp(val)<1.e-8:select=[0,-1]
 vec=np.stack([seq[select],val[select]],1)
 pts=c.keyframe_points
 if len(pts)!=len(vec):
  pts.clear();pts.add(len(vec))
 setvec(pts,'co',vec)
 setvec(pts,'interpolation',np.full(len(vec),0 if step else 1),'i')
 c.update()
def never_lerp(mask):
 return np.flatnonzero(np.r_[True,mask[1:]!=mask[:-1]])
def cameras():
 cam=s.camera;f=setup(cam);d=setup(cam.data)
 for i in range(3):put(f,'location',i,U[:,3,i])
 mat=U[:,4:7,:3].copy().astype('d');mat[:,2]*=-1
 q=quat(mat.transpose(0,2,1))
 for i in range(4):put(f,'rotation_quaternion',i,q[:,i])
 lens=cam.data.sensor_width*9./32./U[:,3,3]
 put(d,'lens',0,lens);put(d,'dof.focus_distance',0,U[:,4,3])
 # Native preview uses the same focus marks. Metal renders its own aperture after the shadow pass.
 fnum=(540./U[:,3,3])*(lens*.001)/(2.*np.maximum(.001,U[:,4,3]*U[:,5,3]))
 cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
 put(d,'dof.aperture_fstop',0,np.clip(fnum,.55,24.))
 fx=bpy.data.objects[s['合成器']];f=setup(fx)
 for row,prop in json.loads(s['通道表']).items():
  j=int(row)
  for i in range(4):
   if j in [5,6,9,10] and i<3:continue
   if np.any(U[:,j,i]!=U0[:,j,i]):put(f,'["'+prop+'"]',i,U[:,j,i],step=j==1 and i in [1,3])
 for o in s.objects:
  if o.type!='MESH' or '编号' not in o:continue
  mask=int(o['镜头掩码']);hidden=(U[:,0,3].astype('i')&mask)==0
  if np.array_equal(hidden,(U0[:,0,3].astype('i')&mask)==0):continue
  f=setup(o)
  for a in ['hide_render','hide_viewport']:put(f,a,0,hidden.astype('f'),never_lerp(hidden),step=True)
 report('Camera, focus, FX and visibility')
def bone_id(b):return b['关节索引']
def deformation(b):
 a=M[:,bone_id(b)].astype('d')
 if k==1:a=a@np.linalg.inv(np.array(b['原点变换']).reshape(4,4))
 return a
def modified():
 active=np.zeros((7200,n),bool)
 for j in range(0,7200,120):active[j:j+120]=np.any(M0[j:j+120]!=M[j:j+120],axis=(2,3))
 return active
def pose():
 active=modified()
 for o in s.objects:
  if o.type!='ARMATURE' or '角色' not in o:continue
  count=0;f=setup(o)
  for b in o.data.bones:
   m=active[:,bone_id(b)].copy()
   if b.parent:m|=active[:,bone_id(b.parent)]
   if not m.any():continue
   B=np.asarray(b.matrix_local)
   W=deformation(b)
   if b.parent:W=np.linalg.inv(deformation(b.parent))@W
   if b.parent is None and not np.allclose(np.asarray(o.matrix_world),np.eye(4),atol=1.e-6):
    W=np.linalg.inv(np.asarray(o.matrix_world))@W
   local=np.linalg.inv(B)@W@B
   loc=local[:,:3,3];scale=np.linalg.norm(local[:,:3,:3],axis=1)
   q=quat(local[:,:3,:3]/np.maximum(1.e-10,scale[:,None,:]))
   p=o.pose.bones[b.name];assert p.rotation_mode=='QUATERNION',b.name
   stem=p.path_from_id()+'.'
   # Original keys in the untouched ranges plus one frame of overlap at each splice.
   select=m.copy();select[1:]|=m[:-1];select[:-1]|=m[1:];select[0]=select[-1]=True
   for path,val in [('location',loc),('rotation_quaternion',q),('scale',scale)]:
    prop=stem+path
    for i in range(val.shape[1]):
     x=f[1].get((prop,i))
     if x is not None:
      t=fetch(x.keyframe_points,'co',2,'f')[:,0]
      select[np.clip(np.rint(t).astype('i')-1,0,len(m)-1)]=True
   # The source sparsely keys the wrists in offscreen cutaways. Reconstruct those intervals
   # densely too, to avoid a newly added boundary changing the normalized quaternion arc.
   if k==2:
    if b.name.startswith('Y.') and b.name.endswith('.R'):
     select[4478:4572]=True;select[5599:5746]=True
    if b.name.startswith('S.') and b.name.endswith('.L'):select[5288:5460]=True
    if b.name.startswith('S.lid.'):select[4720:4816]=True
   idx=np.flatnonzero(select)
   for path,val in [('location',loc),('rotation_quaternion',q),('scale',scale)]:
    for i in range(val.shape[1]):put(f,stem+path,i,val[:,i],idx)
   count+=1
  if count:report(o.name,count,'animated joints')
def scenic(o,data):
 old=o.data;v=data['v'];tri=data['f']
 g=bpy.data.meshes.new(old.name+' · 雪线与日晷修订')
 g.vertices.add(len(v));setvec(g.vertices,'co',v[:,:3])
 g.loops.add(tri.size);setvec(g.loops,'vertex_index',tri,'i')
 g.polygons.add(len(tri));setvec(g.polygons,'loop_start',np.arange(len(tri))*3,'i')
 setvec(g.polygons,'use_smooth',np.ones(len(tri),bool),bool);g.update(calc_edges=True)
 for mat in old.materials:g.materials.append(mat)
 def attr(label,kind,val,key='vector'):
  a=g.attributes.new(label,kind,'POINT');setvec(a.data,key,val,'i' if kind=='INT' else 'f')
 def col(label,val):
  a=g.color_attributes.new(name=label,type='FLOAT_COLOR',domain='POINT')
  if val.shape[1]==3:val=np.column_stack([val,np.ones(len(val),'f')])
  setvec(a.data,'color',val)
 typ=v[:,7].astype('i');rgb=np.maximum(v[:,8:11],0)**2.2
 attr('表面类型','INT',typ,'value');attr('固有法线','FLOAT_VECTOR',v[:,4:7]);attr('附加坐标','FLOAT_VECTOR',v[:,12:15])
 if k==1:
  attr('关节索引','INT',v[:,3],'value');attr('鳞片坐标','FLOAT_VECTOR',v[:,:3]);col('原色',rgb);col('色层',rgb)
  col('辉光',rgb*np.where(typ==6,1.29,.0)[:,None])
  g.color_attributes.active_color_index=1;g.color_attributes.render_color_index=1
 else:
  orig_id=old.color_attributes['编号集'].data[0].color[:]
  col('编号集',np.broadcast_to(orig_id,(len(v),4)));col('权重集',np.broadcast_to([1.,0.,0.,0.],(len(v),4)))
  col('原色',rgb);col('色层',rgb)
  g.color_attributes.active_color_index=3;g.color_attributes.render_color_index=3
  vid=fetch(old.loops,'vertex_index')[::3];ot=fetch(old.attributes['表面类型'].data)[vid]
  mi=fetch(old.polygons,'material_index');dest=np.zeros(len(tri),'i')
  for z in np.unique(typ):dest[typ[tri[:,0]]==z]=np.bincount(mi[ot==z]).argmax()
  setvec(g.polygons,'material_index',dest,'i')
 g.update();o.data=g
 if not old.users:bpy.data.meshes.remove(old)
 report(o.name,len(g.vertices),len(g.polygons),'triangles')
def geometry():
 meshes={o['编号']:o for o in s.objects if o.type=='MESH' and '编号' in o}
 for j in [0,1]:
  with np.load(tmp.parent/'1'/('set%d.npz'%j)) as data:scenic(meshes[j+(64 if k==2 else 0)],data)
 if k==2:
  for path in sorted(tmp.glob('edit*.npz')):
   j=int(path.stem[4:]);o=meshes[j];g=o.data
   with np.load(path) as d:
    if 'positions' in d:setvec(g.vertices,'co',d['positions'])
    if 'normals' in d:setvec(g.attributes['固有法线'].data,'vector',d['normals'])
    if 'kind' in d:setvec(g.attributes['表面类型'].data,'value',d['kind'],'i')
    if 'aux' in d:setvec(g.attributes['附加坐标'].data,'vector',d['aux'])
    if 'colors' in d:
     colors=np.maximum(0,d['colors'])**2.2
     for label in ['原色','色层']:
      if label in g.color_attributes:setvec(g.color_attributes[label].data,'color',np.column_stack([colors,np.ones(len(colors),'f')]))
    if 'joint' in d:
     extras.weights(o,d,names)
     setvec(g.color_attributes['编号集'].data,'color',d['joint']);setvec(g.color_attributes['权重集'].data,'color',d['weight'])
   g.update();report('mesh update',j)
cameras();pose();geometry()
s['写实修订']='原声、原剪辑、24 fps。以本目录制作资料内的 Metal 重渲染为准。'
s.frame_set(1450 if k==1 else 5577)
dst=out/Path(bpy.data.filepath).name
assert Path(bpy.data.filepath).resolve()!=dst.resolve()
assert dst.parent.resolve()==out.resolve()
if dst.exists():raise FileExistsError("已存在修订工程，请先另存备份。")
report('write',dst)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),copy=True,relative_remap=False,compress=True)
report('saved',dst.stat().st_size)
