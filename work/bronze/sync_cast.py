"""将角色库中的同拓扑造型同步到一份新工程。由 Blender 后台运行。"""
import argparse
import hashlib
from pathlib import Path
import sys
import bpy
import numpy as np
HERE=Path(__file__).resolve().parent
ROLES='NTZDR'
FIELDS={
    '原色':('color',4),'色层':('color',4),'辉光':('color',4),
    '固有法线':('vector',3),'鳞片坐标':('vector',3),'附加坐标':('vector',3),
    '表面类型':('value',1)
}
def get(a,prop,n=1,kind='f'):
    x=np.empty(len(a)*n,kind)
    a.foreach_get(prop,x)
    if not np.isfinite(x).all():raise ValueError('坐标或颜色中有无效数值')
    return x
def identity(rig,body):
    m=body.data
    if m.shape_keys is not None:raise ValueError('形态键需手动移植')
    if len(m.polygons)*3!=len(m.loops):raise ValueError('网格需要保持原三角面')
    topo=hashlib.sha256(get(m.loops,'vertex_index',kind='i')).hexdigest()
    bones={b.name:(b.parent.name if b.parent else '',np.asarray(b.matrix_local).copy()) for b in rig.data.bones}
    return topo,bones,[x.name for x in body.vertex_groups],len(m.vertices)
def verify(meta,r,b):
    topo,bones,vg,n=identity(r,b)
    if (meta[0],meta[2],meta[3])!=(topo,vg,n):
        raise ValueError('拓扑、顶点顺序或顶点组已改变，请手动重新绑定 '+b.name)
    ref=meta[1]
    if len(ref)!=90 or set(ref)!=set(bones):raise ValueError('骨架名称或数量不一致 '+r.name)
    for key,(parent,transform) in bones.items():
        if parent!=ref[key][0] or not np.allclose(transform,ref[key][1],rtol=0.,atol=1.e-5):
            raise ValueError('静置骨架不一致 '+key)
def read(r,b):
    m=b.data
    info=identity(r,b)
    values={k:get(m.attributes[k].data,a,n,'i' if a=='value' else 'f') for k,(a,n) in FIELDS.items()}
    return info,values,get(m.vertices,'co',3)
def actors(scene):
    for o in scene.objects:
        if o.type!='MESH' or not o.parent or o.parent.type!='ARMATURE':continue
        role=o.parent.get('角色')
        if role and role in ROLES:
            yield role,o.parent,o
def main():
    par=argparse.ArgumentParser(description='仅同步角色网格坐标和表面属性，不改动画和场面调度。')
    par.add_argument('--library',type=Path,default=HERE/'龙族角色.blend')
    par.add_argument('--project',type=Path,default=HERE.parent/'01 独归者.blend')
    par.add_argument('--roles',default=ROLES,help='例如 N 或 NT。默认 NTZDR')
    par.add_argument('--out',type=Path,help='另存的 .blend 文件名。省略时只做检查。')
    a=par.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    roles=set(a.roles.upper())
    if not roles or roles-set(ROLES):par.error('角色代号仅限 N T Z D R')
    lib,project=a.library.expanduser().resolve(),a.project.expanduser().resolve()
    if not lib.is_file() or not project.is_file() or lib==project:par.error('需要有效且不同的角色库和分集文件')
    if a.out:
        a.out=a.out.expanduser().resolve()
        if a.out.exists() or a.out.suffix.lower()!='.blend' or not a.out.parent.is_dir():par.error('请指定一个可用的新 .blend 文件路径')
    bpy.ops.wm.open_mainfile(filepath=str(lib),load_ui=False)
    skins={}
    for s in bpy.data.scenes:
        for code,rig,body in actors(s):
            if code not in roles:continue
            if code in skins:raise ValueError('角色库中存在重复的角色代号 '+code)
            skins[code]=read(rig,body)
    if roles-set(skins):raise ValueError('库内缺少 '+str(roles-set(skins)))
    bpy.ops.wm.open_mainfile(filepath=str(project),load_ui=True)
    targets=set()
    for s in bpy.data.scenes:
        for code,rig,body in actors(s):
            if code not in roles:continue
            info,values,coords=skins[code]
            verify(info,rig,body)
            targets.add(code)
            m=body.data
            delta=np.abs(get(m.vertices,'co',3)-coords).max()
            print('匹配',s.name,body.name,len(m.vertices),'顶点，最大坐标差',round(float(delta),7),flush=True)
            # The episode has scene-global joint indices. Never replace them with local library IDs.
            if a.out:
                m.vertices.foreach_set('co',coords)
                for name,(prop,n) in FIELDS.items():m.attributes[name].data.foreach_set(prop,values[name])
                m.update()
    if targets!=roles:raise ValueError('工程中缺少 '+str(roles-targets))
    if a.out:
        if a.out.exists():raise FileExistsError(a.out)
        bpy.context.preferences.filepaths.save_version=0
        result=bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True,relative_remap=True)
        if 'FINISHED' not in result:raise RuntimeError('保存失败')
        print('已另存',a.out)
    else:print('兼容性检查通过，未写入文件。')
if __name__=='__main__':
    main()
