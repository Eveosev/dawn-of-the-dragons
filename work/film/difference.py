import bpy,numpy as np,pathlib
p=pathlib.Path("cast-variation.blend").resolve()
assert not p.exists()
r=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE' and o.get('角色')=='N')
m=next(o for o in bpy.context.scene.objects if o.parent==r and o.type=='MESH').data
m.vertices[0].co.x+=.004
m.attributes['原色'].data[0].color[0]=.125
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
