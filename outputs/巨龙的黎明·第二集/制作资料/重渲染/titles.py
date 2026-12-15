"""Typeset the Chinese title panels and optional burned subtitles at native UHD size."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from pathlib import Path
import numpy as np,json,struct,math,sys
W,H=3840,2160;fps=24
song='/System/Library/Fonts/Supplemental/Songti.ttc'
hei='/System/Library/Fonts/STHeiti Medium.ttc'
gold='#edcc8f';ivory='#f8edd2';bronze='#b28547'
def font(size,weight=1):
 return ImageFont.truetype(hei if weight<0 else song,size,index=max(0,weight))
def field(w,h):return Image.new('RGBA',(w,h),(0,0,0,0))
def tracked(draw,x,y,txt,size,fill,track=0,weight=1,anchor='m',stroke=0,outline=(0,0,0,210)):
 f=font(size,weight)
 tw=draw.textlength(txt,f)+track*(len(txt)-1)
 cur=x-(.5*tw if anchor=='m' else tw if anchor=='r' else 0.)
 for ch in txt:
  draw.text((round(cur),y),ch,font=f,fill=fill,stroke_width=stroke,stroke_fill=outline,anchor='lm')
  cur+=draw.textlength(ch,font=f)+track
def text_pic(title,pix,track,w,ink=ivory,shadow=7):
 f=font(pix,w);length=math.ceil(f.getlength(title)+track*(len(title)-1))+166
 im=field(length,pix+112);d=ImageDraw.Draw(im)
 tracked(d,length/2,im.height//2,title,pix,ink,track,w,stroke=4 if w==-1 else 2,outline=(6,9,13,224))
 return shade(im,shadow)
def shade(im,r=7):
 mask=im.getchannel('A').filter(ImageFilter.GaussianBlur(r))
 sh=Image.new('RGBA',im.size,(2,4,8,0));sh.putalpha(mask)
 out=field(*im.size)
 out.alpha_composite(sh,(0,5));out.alpha_composite(sh,(0,6));out.alpha_composite(im)
 return out
def etched(text,pix,spread,weight=0):
 f=font(pix,weight);w=round(f.getlength(text)+(len(text)-1)*spread)+170;h=round(1.7*pix)+96
 mask=Image.new('L',(w,h))
 tracked(ImageDraw.Draw(mask),w*.5,h*.5-6,text,pix,255,spread,weight)
 y0,y1=mask.getbbox()[1::2]
 a=np.clip((np.arange(h)-y0)/(y1-y0),0,1)
 tone=[[255,235,171],[255,251,216],[245,220,144],[187,130,63],[248,212,143],[220,175,109]]
 c=np.stack([np.interp(a,[0,.18,.462,.549,.91,1],col) for col in zip(*tone)],1)
 rng=np.random.default_rng(981);texture=rng.normal(0,4,(h,w))
 q=np.asarray(mask.filter(ImageFilter.GaussianBlur(3.5))).astype('f')/255.
 relief=(np.roll(q,4,axis=0)+np.roll(q,3,axis=1)-np.roll(q,-3,axis=0)-np.roll(q,-3,axis=1))*(-54)
 rgb=c[:,None,:]+(texture+relief)[:,:,None]
 body=Image.fromarray(np.clip(rgb,0,255).astype('uint8'));body.putalpha(mask)
 im=field(w,h)
 for dy,c,m in [(11,'#0c0808',mask.filter(ImageFilter.GaussianBlur(19))),(11,'#331d0c',mask.filter(ImageFilter.MaxFilter(9))),(4,'#92522a',mask.filter(ImageFilter.MaxFilter(7))),(-2,'#fff6cf',mask.filter(ImageFilter.MaxFilter(5)))]:
  layer=Image.new('RGBA',(w,h),c);layer.putalpha(m);im.alpha_composite(layer,(0,dy))
 im.alpha_composite(body)
 return shade(im,18)
def rule(w=1240):
 h=144;im=field(w,h);d=ImageDraw.Draw(im);x=w//2;y=h//2
 for z in [-1,1]:
  def line(arr,c,wid=3):d.line([(x+z*a,y+b) for a,b in arr],fill=c,width=wid,joint='curve')
  line([(63,0),(w*.47,0)],bronze,3)
  line([(93,-2),(w*.315,-2)],gold,2)
  line([(151,0),(171,-9),(189,0),(171,9),(151,0)],gold)
  line([(211,0),(242,8),(w*.423,0)],bronze,2)
  line([(0,-59),(41,0),(0,59)],gold,4)
  line([(0,-29),(20,-29),(0,0),(20,29),(0,29)],gold,4)
  d.arc((x-44,y-44,x+44,y+44),24 if z==1 else 204,153 if z==1 else 333,gold,2)
 d.polygon([(x,y-10),(x+7,y-24),(x-7,y-24)],gold)
 d.polygon([(x,y+16),(x+8,y+25),(x-8,y+25)],gold)
 return shade(im,5)
def banner(name,kind=''):
 im=field(1240,302);d=ImageDraw.Draw(im)
 for j in range(4):
  x=44+j*10;d.line([(x,52+j*9),(x,238-j*9)],fill=gold if j==1 else bronze,width=6 if j==1 else 2)
 tracked(d,119,102,name,92,ivory,18,0,'l',2)
 tracked(d,122,212,kind,48,gold,11,1,'l',2)
 return shade(im,11)
def dimmer(opacity,gradient=False,h=H):
 im=Image.new('RGBA',(W,h),(3,10,17,0))
 y=np.arange(h)/h
 if gradient:val=np.clip(y,0,1)**1.68
 else:val=.91-.115*np.cos(y*np.pi*2.)
 im.putalpha(Image.fromarray((np.clip(val*opacity,0,1)*255.).astype('uint8').reshape(h,1)).resize((W,h)))
 return im
class File:
 def __init__(self,name):
  self.f=open(name,'wb');self.f.write(bytes(4));self.n=0
 def panel(self,a,b,img,x=W//2,y=H//2,fade=(.7,.7)):
  x=int(round(x-img.width/2));y=int(round(y-img.height/2))
  assert 0<=x and 0<=y and x+img.width<=W and y+img.height<=H,(x,y,img.size)
  self.f.write(struct.pack('8i',round(a*fps),round(b*fps),round(fade[0]*fps),round(fade[1]*fps),x,y,*img.size))
  self.f.write(img.tobytes());self.n+=1
 def close(self):
  self.f.seek(0);self.f.write(struct.pack('I',self.n));self.f.close()
def episode(subs=True):
 f=File('titles.bin' if subs else 'clean.bin');add=f.panel
 add(11.208,20.38,dimmer(.477),fade=(.818,1.471))
 add(11.598,19.971,etched('巨龙的黎明',330,82),y=917,fade=(1.45,1.01))
 add(12.022,19.824,rule(1466),y=1232,fade=(1.82,.95))
 add(12.741,19.564,text_pic('第二集    世界之树下',96,32,1,gold,11),y=1395,fade=(1.26,.976))
 add(21.091,26.868,banner('海加尔山','诺达希尔   ·   塞纳里奥避难所'),808,409,fade=(1.04,.821))
 add(164.223,169.48,banner('翌日清晨','世界之树下   ·   林间营地'),808,381,fade=(.873,.968))
 add(290.884,299.901,dimmer(.677),fade=(.62,.95))
 add(291.021,295.324,text_pic('改编自《巨龙的黎明》楔子〈龙王的职责〉',81,5,1,ivory,11),y=826)
 add(291.021,295.324,text_pic('楔子原作   Matt Burns',78,9,6,gold,11),y=982)
 add(291.084,295.324,rule(984),y=1147)
 add(291.167,295.324,text_pic('三维动画   Blender      中文合成配音   Qwen3-TTS',58,4,6,ivory,9),y=1313)
 add(291.257,295.324,text_pic('非官方动画',44,22,1,gold,7),y=1450)
 add(295.324,299.68,text_pic('下  集',71,18,1,gold,11),y=861,fade=(.551,.77))
 add(295.324,299.68,rule(931),y=1010,fade=(.551,.77))
 add(295.324,299.68,etched('大地的声音',152,39),y=1225,fade=(.551,.77))
 if subs:
  for a,b,speaker,line,voiceEnd in json.load(open('allcues.json')):
   im=text_pic(line,84,4,-1,'#fff7e7',7)
   add(a,b,im,y=1950,fade=(.062,.103))
 f.close()
def cast():
 f=File('cards.bin');add=f.panel
 names=[('诺兹多姆','青铜龙王'),('阿莱克丝塔萨','红龙女王'),('伊瑟拉','绿龙女王'),('卡雷苟斯','蓝龙王'),('萨尔','大地之环的萨满')]
 for j,(n,typ) in enumerate(names):
  a=[0,6,12,20,26][j]+.41;b=a+4.76
  add(a,b,banner(n,typ),807,1813,fade=(.657,.72))
 f.close()
if __name__=='__main__':
 if 'cast' in sys.argv:cast()
 elif 'clean' in sys.argv:episode(False)
 else:episode();cast()
