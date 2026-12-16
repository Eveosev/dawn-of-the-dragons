"""Blender animation and geometry exporter for the Apple Silicon player.
Usage: Blender -b <file.blend> --python-exit-code 1 -P export.py -- master 02
The file is read only. The only files written are master.mesh and master.anim.
"""
import os,sys,time,json,re,struct,math,pathlib
from pathlib import Path
import bpy
import numpy as np
t0=time.monotonic()
def log(*a): print(round(time.monotonic()-t0,3),*a,flush=True)
def invert(X):return np.linalg.inv(X)
def fetch(data,key,dim=1,dtype=np.float32):
 v=np.empty(len(data)*dim,dtype)
 data.foreach_get(key,v)
 return v.reshape(-1,dim) if dim>1 else v
def read_mesh(o,off,names):
 m=o.data;n=len(m.vertices)
 if len(m.loops)!=3*len(m.polygons):raise RuntimeError('Mesh needs triangles: '+o.name)
 v=np.zeros((n,24),np.float32)
 v[:,:3]=fetch(m.vertices,'co',3)
 v[:,4:7]=fetch(m.attributes['固有法线'].data,'vector',3)
 v[:,7]=fetch(m.attributes['表面类型'].data,'value',1,np.int32)
 v[:,8:11]=np.maximum(0,fetch(m.color_attributes['原色'].data,'color',4)[:,:3])**(1./2.2)
 v[:,12:15]=fetch(m.attributes['附加坐标'].data,'vector',3)
 v[:,16:20]=fetch(m.color_attributes['编号集'].data,'color',4)
 v[:,20:24]=fetch(m.color_attributes['权重集'].data,'color',4)
 v[:,3]=v[:,16]
 if '发向' in m.attributes:
  v[:,[11,15,3]]=fetch(m.attributes['发向'].data,'vector',3)
 if '静景编号' in o:
  w=np.array(o.matrix_world)
  v[:,:3]=v[:,:3]@w[:3,:3].T+w[:3,3]
  norm=v[:,4:7]@np.linalg.inv(w[:3,:3])
  v[:,4:7]=norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),.000001)
 if '导出权重' in o and o['导出权重']:
  # Optional exact lookup from edited native groups; this is slower than the bind reference.
  iy={g.index:names.index(g.name) for g in o.vertex_groups if g.name in names}
  for i,p in enumerate(m.vertices):
   group=sorted(((g.weight,iy[g.group]) for g in p.groups if g.group in iy and g.weight>1e-8),reverse=True)[:4]
   if not group:continue
   v[i,16:]=0;total=sum(w for w,k in group)
   for j,(w,k) in enumerate(group):v[i,16+j]=k;v[i,20+j]=w/total
   v[i,3]=v[i,16]
 if not np.isfinite(v).all() or np.abs(v[:,20:].sum(1)-1.).max()>.0001:raise ValueError(o.name+' weights or coordinates')
 if v[:,16:20].max()>=len(names):raise ValueError(o.name+' joint out of bounds')
 faces=fetch(m.loops,'vertex_index',1,np.int32).reshape(-1,3)+off
 return v,faces
def animation(s,base,limit=0):
 bpy.context.window.scene=s
 names=json.loads(s['关节名称']);groups=json.loads(s['镜头层']);count=len(names)
 fx=bpy.data.objects[s['合成器']]
 attrs={int(k):v for k,v in json.loads(s['通道表']).items()}
 cam=s.camera;sun=bpy.data.objects[s['太阳']]
 meshes=sorted([o for o in s.objects if o.type=='MESH' and '编号' in o],key=lambda o:o['编号'])
 assert len(meshes)==len(groups)
 default=np.broadcast_to(np.eye(4),(count,4,4)).copy()
 initial=default.copy()
 rigs=[]
 for o in s.objects:
  if o.type!='ARMATURE' or '角色' not in o:continue
  o.hide_set(False)
  js=np.array([x.bone['关节索引'] for x in o.pose.bones],dtype=np.int32)
  rest=np.array([np.asarray(x.bone.matrix_local) for x in o.pose.bones])
  inv=invert(rest)
  tmp=np.empty(len(js)*16,np.float32)
  rigs.append((o,js,inv,tmp))
 vertices=[];faces=[];ranges=[];nv=0;ntri=0
 for k,o in enumerate(meshes):
  v,polys=read_mesh(o,nv,names)
  ranges.append([o['镜头掩码'],ntri*3,len(polys)*3,int(o['渲染参数'])])
  nv+=len(v);ntri+=len(polys);vertices.append(v);faces.append(polys)
 log('Blender geometry',nv,ntri,count)
 with open(base+'.mesh','wb') as fo:
  fo.write(struct.pack('4I',nv,ntri,count,len(ranges)))
  np.asarray(ranges,np.uint32).tofile(fo)
  for a in vertices+faces:a.tofile(fo)
 del vertices,faces
 # Geometry is already bound. Defer skinning to the renderer while Blender evaluates all poses.
 for o in meshes:
  for mod in o.modifiers:
   if mod.type=='ARMATURE':mod.show_viewport=False
 s.render.use_sequencer=False
 start=s.frame_start;nf=s.frame_end-start+1
 if limit:nf=min(nf,limit)
 U=np.zeros((22,4),np.float32)
 with open(base+'.anim','wb') as f:
  f.write(struct.pack('4I',nf,count,88,0))
  for i in range(nf):
   s.frame_set(i+start)
   if not i:log('Writing',s.name,nf,'frames')
   for k,prop in attrs.items():U[k]=list(fx[prop])
   mask=0
   for o in meshes:
    if not o.hide_render:mask |= int(o['镜头掩码'])
   U[0,3]=mask
   C=np.asarray(cam.matrix_world)
   U[3]=[*C[:3,3],cam.data.sensor_width*9./32./cam.data.lens]
   U[4]=[*C[:3,0],cam.data.dof.focus_distance];U[5,:3]=C[:3,1];U[6,:3]=-C[:3,2]
   ray=np.asarray(sun.matrix_world)[:3,2]
   ray=ray/np.linalg.norm(ray);U[7]=[*ray,sun.data.energy]
   side=np.cross(ray,[0.,0.,1.])
   side/=max(.00001,np.linalg.norm(side))
   U[9,:3]=side;U[10,:3]=np.cross(side,ray)
   m=default.copy()
   for rig,idx,inv,tmp in rigs:
    rig.pose.bones.foreach_get('matrix',tmp)
    m[idx]=np.asarray(rig.matrix_world)@tmp.reshape(-1,4,4).transpose(0,2,1)@inv
   if not np.isfinite(m).all() or not np.isfinite(U).all():raise ValueError(i+1)
   f.write(U.tobytes());f.write(m.transpose(0,2,1).astype(np.float32).tobytes())
   if i%480==479:log('frames',i+1)
 log('end of animation',base)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
 if args and args[0].endswith('.blend'):
  bpy.ops.wm.open_mainfile(filepath=str(Path(args.pop(0)).resolve()),load_ui=False)
 base=args[0] if args else 'master'
 prefix=args[1] if len(args)>1 else '02'
 s=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
 if base=='trial':
  seq=s.sequence_editor
  if not seq:raise ValueError('单句试演中没有录音')
  sounds=[i for i in seq.strips if i.type=='SOUND' and not i.mute]
  if len(sounds)!=1:raise ValueError('请选择一条未静音的录音')
  t=sounds[0]
  if not t.sound.packed_file:raise ValueError('请先把录音打包进 Blender 文件')
  Path('trial.wav').write_bytes(t.sound.packed_file.data)
  Path('trial.offset').write_text(str(int(t.frame_start-s.frame_start)))
 animation(s,base,int(args[2]) if len(args)>2 else 0)
