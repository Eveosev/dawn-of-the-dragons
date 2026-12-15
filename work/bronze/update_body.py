p='dragon_body.py'
s=open('firstpass/'+p).read()
s=s.replace('.495+.477*(1.-t)**2+.036*np.cos(t*6.5)','.474+.734*(1.-t)**1.611+.028*np.cos(t*6.5)').replace("(.414+.274*f) if king else .4","(.58+.336*f) if king else .467").replace("A=.125 if neck","A=.144 if neck").replace("or neck or i>n-6","or i>n-6").replace('light if i%3==0 else mid,2,n=10,q=8,shade=True','bone,4,n=12,q=12,shade=True')
a=s.index('  for j in range(10 if neck');b=s.index('def torso',a)
s=s[:a]+'''  # broad overlapping throat scutes and narrow lateral upturned spines
  if neck:
   ang=np.linspace(-pi*.5-1.046,-pi*.5+1.046,19)
   lines=[];tones=[]
   for offset,mag,sh in [(-.223,.924,.44),(-.202,1.042,.671),(-.057,1.079,.91),(.065,1.078,1.04),(.164,1.027,.86),(.212,.881,.39)]:
    q=(1.+.12*abs(np.sin(ang))**3)*w*mag
    lines.append(np.stack([xx+.164*np.cos(ang)**2+offset+0*ang,np.cos(ang)*q,np.sin(ang)*q*1.15],1))
    tones.append(tone(under,sh)*(.696+.344*abs(np.sin(ang)))[:,None])
   g.grid(V(lines),V(tones),1,False)
   if i%2==1:
    for s in (-1,1):
     a=V(xx,s*w*.645,w*.78)
     g.tube([a,a+V(-.142,s*.131,.139),a+V(-.335,s*.247,.393),a+V(-.443,s*.248,.568)],[.124,.129,.071,.002],bone,4,n=11,q=11,shade=True)
     g.plate([xx,s*w*.811,-w*.526],[-.497,s*.093,-.12],V(0,s,-.53),.29*w,.115,mid if i<5 else sc,1)
   if i%3==0 and i<12:
    a=V(xx,0,-w*1.311)
    g.tube([a,a+V(-.046,0,-.162),a+V(-.21,0,-.427),a+V(-.419,0,-.741)],[.121,.119,.081,.002],bone,4,n=9,q=9)
  else:
   for s in (-1,1):
    if i%2==0:
     a=V(xx,s*w*.86,.27*w)
     g.tube([a,a+V(.187,s*.163,.075),a+V(.558,s*.246,.245)],[.084,.074,.002],bone,4,n=7)
   if i>=n-5:
    for s in (-1,1):
     g.plate([xx,s*w,0],[.49,s*(.23-(i-(n-5))*.024),.03],[0,0,1],.13,.06,bone,4)
''' +s[b:]
s=s.replace('1.016,3.502,1.059','1.199,3.56,.88').replace('1.093,3.537,1.088','1.202,3.639,.91').replace('1.531,.873,3.33,1.377','1.531,1.062,3.453,1.144').replace('1.816,.596,3.177,1.822','1.816,.815,3.277,1.523').replace('for j in range(16):','for j in range(8,16):').replace('g.plate(p,[-.558,.048*cos(a),.035*sin(a)],n,.255,.141','g.plate(p,[-.534,.048*cos(a),.035*sin(a)],n,.279,.106').replace('light if i%3==0 else mid,2,n=10,q=7','bone,4,n=12,q=9')
s=s.replace('[.794,.463,.964]','[.914,.628,1.124]').replace('for j in range(5):\n   a=V(1.226','for j in range(3):\n   a=V(1.226').replace('s*1.127,2.842-.213*j','s*1.351,2.842-.227*j').replace('V(-.976,s*.12,.18)','V(-1.004,s*.164,.18)').replace('.377,.26,mid if j<2 else sc,2,detail=1','.27,.164,sc,1,detail=0')
a=s.index("  if id=='Z':");b=s.index('legs={',a)
s=s[:a]+'''  if id=='Z' and s==1:
   for j in range(3):
    P=V([[1.337,s*1.384,2.986],[1.134,s*1.443,2.792],[1.048,s*1.429,2.598],[.877,s*1.421,2.521],[.74,s*1.441,2.222]])+V(-j*.197,s*.012*sin(j),-.118*j)
    g.tube(P,[.002,.046,.078,.063,.002],'4a271d',0,n=9)
    g.tube(P+V(0,.021*s,0),[.003,.028,.051,.028,.001],'ffb236',14,n=9)
''' +s[b:]
s=s.replace('.457 if front else .615','.568 if front else .692').replace('.322 if j==1 else .212','.383 if j==1 else .274').replace('for i in range(5):','for i in range(3):').replace('r*.327,mid if (k==1 or i==0) else sc,2','r*.154,sc,1').replace('(.56,.66,.85)','(.54,.63,.72,.87)').replace('.33-.016*t,.046 if t==.66 else .024','.346-.03*t,.073 if t<.8 else .041')
s=s.replace('[.415,.376,.208]','[.446,.404,.227]').replace('[.121,.151,.132,.088]','[.161,.173,.156,.137]').replace('a+V(.22,.163*f,-.004)','a+V(.22,.189*f,-.004)').replace('c+V(.21,.037*f,-.095)],[.097,.078,.002]','c+V(.322,.053*f,-.112)],[.158,.121,.002]')
s=s.replace('(.268)', '(.313)').replace('(sh,el,.268),(el,wr,.202)','(sh,el,.334),(el,wr,.244)').replace('b+V(.468,s*.105,.569)','b+V(.589,s*.163,.796)').replace('45,.0','45,.0')
open(p,'w').write(s)
