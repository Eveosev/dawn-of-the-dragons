from council_play import *
def deck(t,x):
 b=positions(t)
 w=x*.791+.209*smooth(.0,1.,x)
 def r(a,h):return lerp(a,h,w)
 def frame(ang,d,q,rise=.0,f=30.,tilt=0.,cast='YNAK',portrait='',expo=1.,fill=1.,blur=10.51,foc=None,more=True,rim=1.):
  spell=106.42<=t<140.916
  page=84.18<t<95.817
  q=V(q)
  loc=q+rz(ang)@V(0,-d,rise)
  right=rz(ang)@X;direction=unit(q-loc)
  if t>93.6:cast=cast.replace('N','')
  mask=person(cast)|HALL|HOUR
  if spell and more:mask|=SPELL
  if page and more:mask|=LEAVES
  sc=q
  extent=max(.446,min(d*.873,6.67))
  light=magic(t)
  flash=.448*bell(t,130.667,.134)
  sun=(.534,.671,.476)
  u=camera(loc,q,f,focus=foc,roll=tilt,sc=sc,extent=extent,sun=sun,power=3.797,exposure=expo*.971,mask=mask,t=t,fog=.135,mode=6,blur=blur)
  u[20]=[26.,.855 if not spell else .527,.0 if portrait else .94,rim]
  u[1,3]=611 if not spell else 1368.
  u[13]=[light,.0,hold(t,114.274,123.875,130.438,132.348),.0]
  u[14]=[*levitate(t),1.]
  u[19,1]=flash
  if portrait:
   sign=1 if portrait in ('A','N') else -1
   face=headPos(A[portrait],b,[0,-82,-3])
   u[6,3]*=dict(A=.823,N=1.,K=1.058,Y=.96)[portrait]
   u[7,3]*=dict(A=.435,N=1.,K=1.,Y=.824)[portrait]
   u[11]=[*(face+right*sign*.391-direction*.593+Z*.462),dict(A=.734,N=1.019,K=1.11,Y=.856)[portrait]*fill]
   u[12]=[*(face-right*sign*.354-direction*.352+Z*.133),-.261*fill]
  else:
   u[11]=[-.457,-.513,1.836,1.946*fill]
   u[12]=[1.357,-.936,1.379,-.931*fill]
  return u,b
 def close(k,ang,d,h=-.084,pan=.08,rise=.0,f=29.5,tilt=.0,expo=1.,fill=1.,blur=14.2,cast=None,more=False,still=.112):
  rt=rz(ang)@X
  base=headPos(A[k],b,[0,-52,-45])
  point=headPos(A[k],b,[10 if k in 'AN' else -10,-91,-1])
  # retain a little independence from the performer's movement
  restloc=tf(b[k+'.root'],A[k].point([0,-52,-45]))
  aim=mix(base,restloc,still)+Z*(h+.045)+rt*pan
  return frame(ang,d,aim,rise,f,tilt,cast or k,k,expo,fill,blur,point,more)
 return b,r,frame,close
def audition(t,what):
 b,r,frame,close=deck(t,0.)
 if what=='base':return frame(.0,4.67,[.0,.521,1.397],.487,31.,blur=8.47)
 if what=='arch':return frame(-.135,4.569,[.0,1.02,1.567],1.783,46.,blur=4.7)
 if what=='clock':return frame(.327,.395,hourcenter+Z*.201,.037,28.,cast='',blur=7.)
 if what=='H':return frame(.122,1.045,hourcenter+Z*.229,.091,30.9,blur=9.)
 if what=='orbit':return frame(-.081,1.821,anchor,.133,30.45,cast='K',blur=12.43)
 if what=='page':return close('Y',-2.026,1.817,-.13,-.138,.054,more=True)
 if what=='Y':return close('Y',-1.147,1.273,-.089,-.119,-.046)
 if what=='A':return close('A',1.39,1.423,-.094,.137,.044)
 if what=='N':return close('N',-.173,1.135,-.052,.078,.039)
 if what=='K':return close('K',-.34,1.313,-.114,-.125,.03)
 if what=='bridge':
  p=tf(b['N.root'],[0,0,1.21]);return frame(-.066,3.235,p,.12,31.,cast='N',blur=6.)
if __name__=='__main__':
 play=[(39,'clock'),(42,'H'),(46,'base'),(48,'arch'),(44,'N'),(51,'N'),(54,'K'),(68,'A'),(76,'base'),(80.73,'bridge'),(86.,'page'),(90.,'page'),(99.,'A'),(107.,'K'),(110.33,'orbit'),(118,'base'),(122.,'orbit'),(124.,'A'),(128.,'K'),(130.66,'orbit'),(131.,'orbit'),(132.621,'orbit'),(141.53,'K'),(157.1,'Y')]
 reportframes('halls','assembly',[audition(*p) for p in play])
council_start=[
 (37.5,'沙落下','细小的金砂穿过石英瓶颈，远处欢声被隔绝。'),
 (40.75,'空位','从沙漏退到圆桌边。桌边只有四人。'),
 (43.208,'兹里昂','诺兹多姆抬眼，念出最后一位归来者的名字。'),
 (47.125,'手','他松开交叠的手，盯着自己的掌心。'),
 (49.375,'我的魔法','他垂下眼睛，手指慢慢弯曲。'),
 (52.25,'山顶','卡雷苟斯犹豫着摊手，向他求证。'),
 (56.708,'此时此地','越过卡雷的肩膀，能看见诺兹多姆微微点头。'),
 (60.208,'现在','他把手按回身前，视线偏向桌边。'),
 (62.625,'失踪者','他想起还有十一位未归。'),
 (66.833,'红龙的手','阿莱克丝塔萨伸手，唤他的名字。'),
 (69.75,'迟到','他努力朝她笑了一下。'),
 (74.042,'回身','他转过身，走向敞开的门。'),
 (76.958,'等候','他踏上木桥，背影慢慢远去。'),
 (80.167,'半句','伊瑟拉伸手，才说出半句。'),
 (83.583,'桥上','从她的肩上望去，桥上只剩一个遥远的背影。'),
 (85.708,'散页','在她的想象中，散落的纸页围绕她旋转。'),
 (89.917,'破碎的词句','她试图抓住不断散开的念头。'),
 (93.333,'低头','最后的书页消失。她垂下头。'),
 (96.75,'卡雷','阿莱克丝塔萨从木桥收回目光。'),
 (99.75,'深岩之洲','她看着卡雷，问起远征的结果。'),
 (103.25,'报告','卡雷缓缓摊开双手。'),
 (107.625,'两滴血','红色的液滴一前一后浮起。'),
 (110.875,'投影','他抬起双手，两只手掌之间迸出蓝光。'),
 (113.208,'奥术','层层法阵相继升起，围住血滴。'),
 (116.458,'岩石','他转向阿莱克丝塔萨，继续解释。'),
 (119.917,'抵抗','血滴开始剧烈颤动，从内部崩出细屑。'),
 (123.0,'挣扎','阿莱克丝塔萨靠近光源。'),
 (125.875,'蓄势','电弧撕裂正在旋转的血滴。'),
 (127.708,'再等一等','卡雷竖掌示意稍候。'),
 (129.958,'碎裂','白光一闪，碎片向外散开，法阵熄灭。'),
 (131.375,'复原','散开的碎屑重新汇集成两滴。'),
 (133.542,'没有用','阿莱克丝塔萨说完，垂下手。'),
 (135.583,'熄灯','卡雷双手落下，术式和血滴消失。'),
 (139.667,'办法','他握起右手，试着说出自己的判断。'),
 (143.958,'前所未有','他坚定地迎向同伴的目光。'),
 (147.625,'姐妹','沉默之后，阿莱克丝塔萨转向妹妹。'),
 (149.583,'看见','她缓缓伸手。'),
 (152.958,'没有梦','伊瑟拉短暂闭眼，避开姐姐的目光。'),
 (156.375,'坦白','她低下头，手从胸前落回腰间。'),
 (159.167,'休息','姐姐神情缓和了一点。'),
 (161.458,'散会','三人仍然留在灯光里。视点缓缓升高。')]
def council(j,t,x):
 b,r,shot,c=deck(t,x)
 def A0(*v,**kw):return c('A',*v,**kw)
 def N(*v,**kw):return c('N',*v,**kw)
 def K(*v,**kw):return c('K',*v,**kw)
 def Y0(*v,**kw):return c('Y',*v,**kw)
 p=levitate(t);dial=hourcenter+Z*.212
 if j==0:return shot(r(.122,.359),r(.296,.472),dial-Z*.016,r(.023,.04),27.61,cast='',expo=.911,fill=.775,blur=9.)
 if j==1:
  f=mix(dial,headPos(A['N'],b),smooth(40.96,42.55,t))
  return shot(r(.079,-.147),r(2.023,3.761),mix(dial,V([.0,.24,1.407]),.063+.937*x),r(.252,.476),32.3,foc=f,blur=13.)
 if j==2:return N(r(-.298,-.159),r(1.242,1.009),r(-.087,-.046),.073,r(.031,-.013),f=28.01)
 if j==3:
  hand=handPos(A['N'],b,'L')
  return shot(r(.377,.549),r(.871,.691),hand+V([-.021,.006,.039]),r(.143,.257),29.21,cast='N',portrait='N',blur=10.74,foc=hand,expo=1.08,fill=1.216)
 if j==4:return N(r(.723,.496),r(1.264,.951),r(-.144,-.072),r(-.107,-.06),r(-.191,-.093),tilt=.01,blur=15.)
 if j==5:return K(r(-.553,-.776),r(1.739,1.426),r(-.143,-.089),r(-.195,-.129),r(-.133,-.016))
 if j==6:
  e=headPos(A['N'],b)
  return shot(1.062,r(1.897,1.635),e+rz(1.062)@X*.206-Z*.097,.012,27.1,cast='NK',portrait='N',blur=19.34,foc=e)
 if j==7:return shot(.106,r(3.153,2.883),[.154,.481,1.403],.154,29.83,cast="YNAK",blur=7.73,foc=[-.3,1.,1.611])
 if j==8:return N(r(-.439,-.574),r(1.414,1.102),r(-.119,-.049),.111,r(-.087,.011),blur=15.2)
 if j==9:return A0(r(1.693,1.888),r(1.848,1.396),r(-.162,-.097),.196,.031,f=30.637)
 if j==10:return N(r(-.033,-.17),r(1.143,1.271),-.081,-.132,r(.017,-.047),expo=.967)
 if j==11:return shot(r(-.531,-.364),r(3.1,3.767),[r(-.261,-.146),r(.975,1.284),1.381],r(.284,.369),32.126,blur=8.73,foc=[-.315,1.656,1.483])
 if j==12:
  q=tf(b['N.root'],[0,0,1.109])
  return shot(r(-.176,.056),r(2.063,3.431),q+Z*r(.311,.017),r(.252,.133),32.144,cast='N',portrait='N',blur=8.1,foc=q+Z*.231)
 if j==13:return Y0(r(-2.058,-2.181),r(1.885,1.147),r(-.123,-.074),r(-.214,-.128),r(-.079,.048),f=30.53,blur=12.1)
 if j==14:
  q=tf(b['N.root'],[.054,0,1.122])
  return shot(r(.093,.085), r(9.832,11.546),q,r(.627,.517),16.63,cast='YN',expo=.93,blur=17.7,foc=q+Z*.201,more=False)
 if j==15:return Y0(r(-1.271,-2.46),r(2.764,1.871),-.163,r(-.114,-.026),r(.322,-.212),tilt=r(-.064,.111),f=32.77,more=True,blur=9.71)
 if j==16:return Y0(r(-2.922,-2.037),r(1.447,1.122),r(-.091,-.057),r(.148,.054),r(-.067,.12),tilt=r(.074,-.051),f=29.379,more=True,blur=14.31)
 if j==17:return Y0(r(-1.179,-1.429),r(1.129,1.579),r(-.061,-.082),-.142,.107,more=True,blur=15.)
 if j==18:return shot(r(.123,.369),r(4.113,3.411),[.015,.097,1.47],r(.311,.019),31.87,blur=8.36,foc=[-.162,.33,1.483])
 if j==19:return A0(r(1.226,1.391),r(1.461,1.163),-.072,.129,-.057,fill=.944,expo=.952)
 if j==20:return K(r(-.431,-.371),r(1.34,1.748),r(-.081,-.202),-.149,r(-.027,.004),blur=12.32)
 if j==21:
  q=V([r(.341,.133),r(.565,.098),r(1.222,1.418)+.027*bell(t,109.247,.441)])
  f=mix(handPos(A['K'],b,'R'),p,smooth(107.883,109.737,t))
  return shot(r(-.317,.211),r(1.46,1.064),q,r(.169,-.046),31.717,cast='K',blur=10.24,foc=f,fill=.848)
 if j==22:return K(r(-.04,-.321),r(1.781,1.534),-.168,-.163,-.114,more=True,blur=13.36)
 if j==23:return shot(r(-.195,.137),r(4.226,3.152),[.058,.126,1.384],r(.841,.066),32.27,blur=8.,foc=p)
 if j==24:return K(r(-1.524,-1.389),r(1.356,1.167),-.104,r(.146,.118),.084,more=True,fill=.931,blur=12.89)
 if j==25:return shot(r(.927,1.713),r(1.651,1.261),p,r(.593,.081),31.538,cast='A',foc=p,expo=.913,blur=10.)
 if j==26:return A0(r(1.141,1.046),r(1.327,1.08),-.103,.094,r(-.044,-.104),more=True,fill=.756,blur=14.7)
 if j==27:return shot(r(-.462,-.72),r(1.244,1.004),p,r(.491,.681),31.736,tilt=.101,cast='AK',blur=9.3,expo=.939,fill=.653)
 if j==28:return K(r(-.093,-.031),r(1.442,1.12),r(-.117,-.093),r(-.17,-.086),r(-.071,-.043),f=29.216,more=False)
 if j==29:return shot(r(-.371,-.091),r(2.228,2.642)+.093*burst(t),anchor,r(.22,.518),31.86,tilt=.038*burst(t)*cos(35.*t),blur=8.)
 if j==30:return shot(r(.284,.111),r(1.544,.836),p,r(.167,.071),29.1,cast='K',blur=12.51)
 if j==31:return A0(r(1.164,1.376),r(1.237,1.563),-.144,.082,r(-.163,-.059),f=29.66,more=True)
 if j==32:
  q=V([r(.127,.46),r(.16,.648),r(1.447,1.513)])
  focus=mix(p,headPos(A['K'],b),smooth(136.178,138.136,t))
  return shot(r(-.303,.04),r(2.193,1.477),q,r(.046,-.107),30.04,cast='K',portrait='K',blur=13.916,foc=focus)
 if j==33:return K(r(-.279,-.482),r(1.573,1.214),-.127,-.145,r(-.043,-.097))
 if j==34:return K(r(-1.412,-1.324),r(1.16,.938),-.058,.094,r(-.064,.024),f=27.148,blur=16.8)
 if j==35:return shot(r(-.031,.211),r(3.968,3.789),[.0,.216,1.326],.548,32.65,blur=8.1)
 if j==36:return A0(r(.973,1.093),r(1.482,1.216),-.079,.15,r(-.091,.013),f=28.746,fill=.921)
 if j==37:return Y0(r(-.879,-1.018),r(1.287,1.044),-.069,-.113,r(.026,.064),f=29.384)
 if j==38:return Y0(r(-2.103,-2.331),r(1.411,1.194),-.071,r(.142,.104),r(-.018,.066),f=27.221,blur=15.887)
 if j==39:return A0(r(1.071,1.239),r(1.333,1.256),-.081,.117,.018,fill=.948)
 if j==40:
  u,b=shot(r(.28,.109),r(3.637,4.397),[.0,.331,1.219],r(1.59,2.853),37.53,blur=6.948)
  u[19,0]=1.-.66*smooth(163.49,164.,t)
  return u,b
 raise ValueError((j,t,x))
def rehearsal(name,frac=(.04,.527,.963)):
 out=[]
 for j,(a,_,_) in enumerate(council_start):
  z=council_start[j+1][0] if j+1<len(council_start) else 164.
  for x in frac:
   out.append(council(j,round((a+(z-a)*x)*24)/24.,x))
 reportframes(name,'assembly',out)
