from screenplay import *
rows,cues=build()
def payload(p,w):
 im=Image.open(p)
 if im.width>w:im=im.resize((w,int(w*9/16)),Image.Resampling.LANCZOS)
 b=io.BytesIO();im.save(b,quality=89,optimize=True,format='JPEG')
 return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
for j,row in enumerate(rows):
 row['src']=payload('prev/episode%03d.jpg'%j,240)
models=[]
for j,(name,kind,detail) in enumerate([('诺兹多姆','青铜龙王','扁长的吻部与低压的眉骨连成一道斜线。后掠长角根部有三道金环，颌须延伸到颈前。'),('提克','青铜龙','弯角较浅，眼睛呈淡绿色。耳下的小坠饰和短颌刺能从侧面辨认。'),('兹里昂','青铜龙','左侧断角，背棘较短。这里展示站姿，资产库内另有伏地动作。'),('焰帆','红龙试作','深红旋角、琥珀色颊鳍和绯红翼膜。焰帆是后续红龙造型的试作，本集没有红龙出场。')]):
 models.append(dict(a=j*10,b=(j+1)*10,id=j+1,frame=j*240+1,last=(j+1)*240,kind=kind,desc=detail,name=name,src=payload('prev/cast/%04d.jpg'%(240*j+24),240)))
h=Path('review.html').read_text().replace('REVIEW_DATA',json.dumps(dict(shots=rows,cues=cues,models=models),ensure_ascii=False)).replace('POSTER_DATA',payload('prev/poster.jpg',1280))
(root/'分镜审片.html').write_text(h)
