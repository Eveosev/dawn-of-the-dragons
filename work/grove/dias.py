"""Pedestal of slate and warm hammered copper. Turntable prop only."""
import numpy as np,bpy,json
from math import cos,sin,pi,exp
def make(s,rig):
 root=rig.data.bones['S.root']['关节索引'];N=288
 V=[];F=[];C=[];T=[];B=[]
 bronze=(.598,.342,.136)
 red=(.362,.139,.053)
 old=(.798,.614,.319)
 patina=(.226,.139,.068)
 stone=(.213,.239,.234)
 def col(c,m,x,y):
  if m==35:return c
  shade=1.-.48*exp(-((abs(x)-.186)/.135)**2-((y+.081)/.238)**2)
  return tuple(v*shade for v in c)
 def vertex(r,t,z,n,m,c):
  x,y=r*cos(t),r*sin(t)
  V.append((x,y,z));T.append(m);B.append(n);C.append(col(c,m,x,y))
  return len(V)-1
 def hoop(r,z,R,Z,m,c):
  # Traverse the profile radially outward, then down the rim.
  d=R-r;dz=Z-z;l=max(1.e-7,(d*d+dz*dz)**.5)
  start=len(V)
  for j in range(N):
   t=j*2*pi/N;n=(-dz*cos(t)/l,-dz*sin(t)/l,d/l)
   vertex(r,t,z,n,m,c);vertex(R,t,Z,n,m,c)
  for j in range(N):
   a=start+(j*2);b=start+(j+1)%N*2
   F.extend([(a,a+1,b+1),(a,b+1,b)])
 def face(x,y,z,c):
  for a,b in zip(np.linspace(x,y,32),np.linspace(x,y,32)[1:]):
   hoop(a,z,b,z,36,c)
 face(.000001,.431,.008,stone)
 strip=[(.431,.008),(.44,.009,35,bronze),(.447,.009,35,old),
 (.453,.006,35,patina),(.462,.008,35,bronze),
 (.558,.008,36,(.151,.171,.158)),(.565,.008,35,old),
 (.572,.008,35,bronze),(.579,.011,35,patina),(.586,.011,35,bronze),
 (.593,.009,35,old),(.601,.003,35,bronze),(.603,-.008,35,red),
 (.598,-.012,35,patina),(.598,-.034,36,stone),(.603,-.037,35,bronze),(.603,-.044,35,old),
 (.605,-.049,35,patina),(.616,-.057,36,stone),(.618,-.066,36,stone),(.613,-.069,35,bronze),
 (.601,-.075,35,patina),(.000001,-.075,36,stone)]
 for a,b in zip(strip,strip[1:]):hoop(*a[:2],*b)
 for i in range(48):
  th=i*pi/24
  for layer,r0,r1,var,c in [(0,.474,.549,.06,bronze),(1,.482,.541,.045,patina),(2,.491,.532,.028,old if not i%4 else red)]:
   pts=[]
   for r,t in [(.511,th-var),(r1,th),(.511,th+var),(r0,th)]:
    pts.append(vertex(r,t,.0086+layer*.00058,(0.,0.,1.),35,c))
   a,b,d,e=pts;F.extend([(a,b,d),(a,d,e)])
 mesh=bpy.data.meshes.new('玄石与铜 · 展台')
 v=np.asarray(V,'f');f=np.asarray(F,'i')
 mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel())
 mesh.loops.add(f.size);mesh.loops.foreach_set('vertex_index',f.ravel())
 mesh.polygons.add(len(f));mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
 mesh.update(calc_edges=True)
 def attr(name,k,y,key='vector'):
  mesh.attributes.new(name,k,'POINT').data.foreach_set(key,np.ascontiguousarray(y,dtype='i' if key=='value' else 'f').ravel())
 def pigment(name,value):
  mesh.color_attributes.new(name,'FLOAT_COLOR','POINT').data.foreach_set('color',np.ascontiguousarray(value,dtype='f').ravel())
 attr('表面类型','INT',T,'value');attr('固有法线','FLOAT_VECTOR',B)
 attr('附加坐标','FLOAT_VECTOR',v)
 pigment('编号集',np.tile([root,0.,0.,0.],(len(v),1)))
 pigment('权重集',np.tile([1.,0.,0.,0.],(len(v),1)))
 for label in ('原色','色层'):pigment(label,np.column_stack([np.asarray(C)**2.2,np.ones(len(C))]))
 mesh.color_attributes.render_color_index=3;mesh.color_attributes.active_color_index=3
 for m,metallic in [('展台 · 红铜',.781),('展台 · 玄石',.067)]:
  mat=bpy.data.materials.new(m);mat.use_nodes=True;nt=mat.node_tree
  bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=metallic;bs.inputs['Roughness'].default_value=.38
  col=nt.nodes.new('ShaderNodeVertexColor');col.layer_name='色层';col.location=(-430,240);nt.links.new(col.outputs[0],bs.inputs['Base Color'])
  mesh.materials.append(mat)
 mesh.polygons.foreach_set('material_index',(np.asarray(T)[f[:,0]]==36).astype('i'));mesh.update()
 o=bpy.data.objects.new('造型室 · 玄石台',mesh)
 s.collection.objects.link(o)
 o.parent=rig;o['编号']=128;o['镜头掩码']=16;o['渲染参数']=0
 g=json.loads(s['镜头层']);g.append(o.name);s['镜头层']=json.dumps(g,ensure_ascii=False)
 print('Turntable',root,len(v),len(f),flush=True)
