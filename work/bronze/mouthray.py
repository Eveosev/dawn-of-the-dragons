import bpy, numpy as np,sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;cam=s.camera
rig=next(o for o in s.objects if o.type=='ARMATURE')
def jaw(i):
 s.frame_set(i);return abs(rig.pose.bones['T.jaw'].rotation_quaternion.angle)
j=max(range(1,s.frame_end+1),key=jaw)
s.frame_set(j)
v=cam.data.view_frame(scene=s)
g=bpy.context.evaluated_depsgraph_get()
print('frame',j)
for x,y in [(551,320),(562,325),(570,330),(571,335),(583,340),(591,345),(598,350),(610,360),(620,366),(633,375),(645,385)]:
 dx=x/921;dy=1.-y/518
 ray=Vector((min(v1.x for v1 in v)*(1.-dx)+max(v1.x for v1 in v)*dx,min(v1.y for v1 in v)*(1.-dy)+max(v1.y for v1 in v)*dy,v[0].z))
 yes,hit,n,tri,body,m=s.ray_cast(g,cam.matrix_world.translation,cam.matrix_world.to_quaternion()@ray)
 if not yes: print(x,y,'BG');continue
 a=body.data.attributes
 k=body.data.polygons[tri].vertices[0]
 info=[a['表面类型'].data[k].value,np.asarray(a['鳞片坐标'].data[k].vector).round(3),np.asarray(a['固有法线'].data[k].vector).round(3),np.asarray(a['色层'].data[k].color).round(4)]
 print(x,y,tri,k,*info)
