"""Blender animation and geometry exporter for the Apple Silicon player.
Usage: Blender -b <file.blend> --python-exit-code 1 -P export.py -- master 01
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
def read_mesh(o,off,bone_ids):
 g=o.data
 n=len(g.vertices)
 if len(g.loops)!=3*len(g.polygons):
  raise RuntimeError('Topology changed. Please triangulate mesh polygons first.')
 v=np.zeros((n,16),np.float32)
 v[:,3]=fetch(g.attributes['关节索引'].data,'value',1,np.int32)
 ids=v[:,3].astype('i')
 p=fetch(g.vertices,'co',3)
 t=invert(bone_ids)
 v[:,:3]=np.einsum('nij,nj->ni',t[ids,:3,:3],p)+t[ids,:3,3]
 v[:,4:7]=fetch(g.attributes['固有法线'].data,'vector',3)
 v[:,7]=fetch(g.attributes['表面类型'].data,'value',1,np.int32)
 c=fetch(g.color_attributes['原色'].data,'color',4)
 v[:,8:11]=np.clip(c[:,:3],0,5.)**(1./2.2)
 v[:,12:15]=fetch(g.attributes['附加坐标'].data,'vector',3)
 faces=fetch(g.loops,'vertex_index',1,np.int32).reshape(-1,3)+off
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
  bind=np.array([np.array(x.bone['原点变换']).reshape(4,4) for x in o.pose.bones])
  initial[js]=bind
  rest=np.array([np.asarray(x.bone.matrix_local) for x in o.pose.bones])
  inv=invert(rest)@bind
  tmp=np.empty(len(js)*16,np.float32)
  rigs.append((o,js,inv,tmp))
 ws=[];l=[];r=[];w=[]
 for j,nm in enumerate(names):
  if 'web' not in nm:continue
  pre,nums=nm.split('web');a,b=map(int,nums.split('_'))
  ws.append(j);l.append(names.index(pre+str(2+a)));r.append(names.index(pre+str(3+a)));w.append(b/11.)
 ws,l,r=map(np.asarray,(ws,l,r));w=np.array(w)[:,None,None]
 initial[ws]=initial[l]*(1.-w)+initial[r]*w
 vertices=[];faces=[];ranges=[];nv=0;ntri=0
 for k,o in enumerate(meshes):
  v,polys=read_mesh(o,nv,initial)
  ranges.append([o['镜头掩码'],ntri*3,len(polys)*3,0])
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
   mask=sum(int(o['镜头掩码']) for o in meshes if not o.hide_render)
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
   m[ws]=m[l]*(1.-w)+m[r]*w
   if not np.isfinite(m).all() or not np.isfinite(U).all():raise ValueError(i+1)
   f.write(U.tobytes());f.write(m.transpose(0,2,1).astype(np.float32).tobytes())
   if i%480==479:log('frames',i+1)
 log('end of animation',base)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
 if args and args[0].endswith('.blend'):
  bpy.ops.wm.open_mainfile(filepath=str(Path(args.pop(0)).resolve()),load_ui=False)
 base=args[0] if args else 'master'
 prefix=args[1] if len(args)>1 else '01'
 s=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
 animation(s,base,int(args[2]) if len(args)>2 else 0)
