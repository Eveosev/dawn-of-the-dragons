from pathlib import Path
x=Path('sampletest');x.mkdir(exist_ok=True)
for f in ('制作资料','角色资产库'):(x/f).mkdir(exist_ok=True)
for src,sub in [('../第一集旧版','01 独归者.mp4'),('../第一集旧版','制作资料/独归者 · 1080p 审片版.mp4'),('../第一集旧版','角色资产库/造型室 · 四龙.mp4'),('../stageB','角色资产库/角色设定'),('../stageB','制作资料/单句对白'),('../stageB','制作资料/第12镜 · 造型前后.jpg'),('../stageB','龙族造型对照.jpg')]:
 dest=x/sub
 if not dest.exists():dest.symlink_to((Path(src)/sub).resolve())
exec(Path('make_review.py').read_text().replace("'prev/","'../film/prev/").replace("root/'分镜审片.html'","x/'分镜审片.html'"))
