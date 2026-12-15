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
for j,(name,kind,detail) in enumerate([('诺兹多姆','青铜龙王','高冠、三道金环和颌须。观察长角在抬头、收颌时的轮廓。'),('提克','青铜龙','双角向外弯，耳饰位于长耳尖下方。注意鼻角和下颌的比例。'),('兹里昂','青铜龙','左侧断角，背棘较短。这里展示站姿，资产库内另有伏地动作。'),('焰帆','红龙试作','双层冠角、扇形颊鳍和红金翼膜。本集没有红龙出场。')]):
 models.append(dict(a=j*10,b=(j+1)*10,id=j+1,frame=j*240+1,last=(j+1)*240,kind=kind,desc=detail,name=name,src=payload('prev/cast/%04d.jpg'%(240*j+24),240)))
h=Path('review.html').read_text().replace('REVIEW_DATA',json.dumps(dict(shots=rows,cues=cues,models=models),ensure_ascii=False)).replace('POSTER_DATA',payload('prev/poster.jpg',1280))
(root/'分镜审片.html').write_text(h)
