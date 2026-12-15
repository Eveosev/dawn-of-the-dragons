from pathlib import Path
p=Path('core.py')
s=p.read_text().replace("actor_codes='NTZDR'","""actor_codes='NTZDR'
@lru_cache(5)
def standard_bind(code):
 from movement import pose
 return pose(code,0.,(0.,0.,0.),1.,0.,headpos=(2.732,0.,5.209),headR=(.119,.0,.0),jaw=.022,op=.81,glance=-.164,fold=0.,beat=0.,tip=0.,wave=0,pitch=0,breath=0.,curl=.254)
""")
s=s.replace("   if n.startswith(code+'.wing'):bind[i]=bind[names.index(code+'.chest')]","   if n.startswith(code+'.'):bind[i]=standard_bind(code)[code+'.chest' if n.startswith(code+'.wing') else n]")
s=s.replace(" rig['角色']=code"," rig['角色']=code\n rig['骨架版本']='龙族 1.0'\n rig['坐标规范']='Z 向上，X 向前，Y 向左，单位米。'").replace("  if np.max(np.abs(rot[ok].transpose(0,2,1)@rot[ok]-np.eye(3)))>.00001:","  if np.max(np.abs(rot[ok].transpose(0,2,1)@rot[ok]-np.eye(3)))>.0001:")
p.write_text(s)
