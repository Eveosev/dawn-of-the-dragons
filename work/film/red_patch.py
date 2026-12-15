from pathlib import Path
p=Path('beasts.py')
s=p.read_text().replace("pal={","pal={\n 'R':('b63327','d54228','ed7037','ffe39b','401123','4b2530','eeac72','f6bc68','73ffbe','be3421'),")
s=s.replace(" big=id in 'ND';T=id=='T';"," red=id=='R';big=id in 'ND';T=id=='T';")
s=s.replace(" skin=1"," if red:ebony='402530';lip='6a1921';tusk='efc999'\n skin=1")
s=s.replace(" if T:L*=.722"," if T:L*=.722\n   if red:\n    if i in (0,2,3):continue\n    L*=.667")
s=s.replace("  P=a+O*S","""  if red:
   O=V([(0,0,0),(-.212,.302,.292),(-.55,.75,.75),(-1.284,1.012,1.453),(-2.038,.904,1.794),(-2.551,.564,1.977),(-2.737,.214,2.448)])
  P=a+O*S""")
s=s.replace("  ringpos=[1.76","""  if red:
   # Twin crests, a double row of paler, polished ridges and amber ear fans
   spline=CubicSpline(np.arange(7),P); rw=PchipInterpolator(np.arange(7),w)
   for jj in range(4):
    u=np.linspace(1.6+jj*.81,2.656+jj*.76,16)
    P1=np.array([spline(k)+triad(unit(spline(k,1)))@V(0,s*.14,.84)*rw(k) for k in u])
    g.tube(P1,.076*np.sin(np.linspace(.18,pi-.043,len(P1)))**.58,'d4a368',3,n=10)
   q=V([(-.277,.429,.743),(-.397,.425,.977),(-.67,.418,1.437),(-1.379,.43,1.961),(-1.61,.19,2.71)])*S
   g.tube(q,[.199,.246,.196,.118,.002],'51202b',4,n=19,q=84,rib=14)
   q=V([(.533,.261,.578),(.232,.405,.718),(-.172,.506,.923),(-1.037,.841,1.452),(-1.517,.936,1.482)])*S
   g.tube(q,[(.029,.018),(.107,.074),(.163,.154),(.154,.067),(.001,.001)],'c95834',2,n=21,q=27)
   for j in range(4):
    pos=V(-.117-.124*j,.868+.069*j,.287-.125*j)*S
    g.plate(pos,V(-.602,s*.196,.272-j*.096),V(.111,s,.109),.152,.104,'f1a451' if j==0 else 'ac2833',2)
   ends=V([[-1.701,1.384,1.237],[-2.061,1.552,.946],[-2.097,1.616,.497],[-1.946,1.564,-.008],[-1.74,1.421,-.481],[-1.308,1.216,-.713]])*S
   center=V(-.314,.731,.149)*S
   for j,tip in enumerate(ends):
    pull=V(-.032,.047*s,.211-j*.077)
    g.tube([center,lerp(center,tip,.59)+pull,tip,tip+V(-.153,s*.075,.207-j*.074)],[.127,.086,.04,.001],'712330',4,n=10,q=18)
    if j:
     arr=[];c=[]
     for a1 in np.linspace(0,1,11):
      wing=lerp(ends[j-1],tip,a1)
      u=np.linspace(0,1,12)[:,None]
      arr.append(center+(wing-center)*u*(1.-.18*sin(pi*a1))+4.*(pull+V(0.,s*.084*sin(pi*a1),.077*(1.-a1)))*u*(1-u))
      c.append(tone('e4522d',1)*(1.-u)+tone('ffc065',1)*u)
     g.grid(V(arr),V(c),5,False)
   g.ring((-.79,s*1.102,-.352),.201,.027,'edb552',3,rx(pi/2+.148*s),n=42,m=8)
   g.tube([(-.79,s*1.086,-.536),(-.79,s*1.064,-.747),(-.79,s*1.054,-.87)],[.012,.076,.002],'6ddbab',6,n=7)
  ringpos=[1.76""")
s=s.replace("if T else []","if T else [1.22,1.391,2.551] if red else []")
s=s.replace(" L=.861 if big"," L=.176 if red else .861 if big")
s=s.replace(" blade([a,a+V(.052,0,.231),a+V(.172,0,.283+L*.311),a+V(.296,0,.333+.66*L),a+V(.53,0,.287+.942*L)],[.28,.279,.193,.116,.001],ebony)",""" if red:
  blade([a,a+V(.0,0,.11),a+V(-.085,0,.231),a+V(-.302,0,.412)],[.226,.153,.119,.002],'92282a')
  for j in range(3):
   b=V(.913-j*.235,0,.455+j*.115)
   g.plate(b,V(-.422,0,.281),Z,.218,.153,'e9843d' if j!=1 else 'ffbd64',2)
 else:blade([a,a+V(.052,0,.231),a+V(.172,0,.283+L*.311),a+V(.296,0,.333+.66*L),a+V(.53,0,.287+.942*L)],[.28,.279,.193,.116,.001],ebony)""")
p.write_text(s)
p=Path('dragon_body.py')
p.write_text(p.read_text().replace("dict(N='诺兹多姆 · 日轮冠'","dict(R='红龙 · 焰帆',N='诺兹多姆 · 日轮冠'"))
