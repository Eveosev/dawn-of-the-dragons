from pathlib import Path
p='shaman.py'
r=Path('shamanV1.py').read_text()
r=r.replace('12.64*np.tanh(a/14.)','7.632*np.tanh(a/15.2)').replace('3.14*baseN','1.941*baseN').replace('step(-68,-79,z)','step(-59,-80,z)').replace('4.17+15.41*low','2.662+5.11*low').replace('3.619','1.58').replace('y)*4.32','y)*2.15').replace('Y+=3.128*hid','Y+=2.91*hid').replace('4.391*step','2.137*step').replace('+=orb*2.13','+=orb*.576').replace('8.146+3.85','6.85+2.83').replace('1.36*arch2','.71*arch2')
r=r.replace('-.4','-.4').replace('4.91*snout','2.037*snout').replace('9.837*mand','8.106*mand').replace("step(-68.,-102.,y)","step(-68.,-102.,y)").replace('2.644*bell(z,-73.,11.)','1.031*bell(z,-73.,11.)')
r=r.replace('s,-108.,-77.63','s,-106.,-75.15').replace('s,-114.1,-75.7','s,-111.16,-74.16')
r=r.replace('points*V(s,1,1)','points*V(.786*s,.823,.847)').replace('u*V([[0.,3.,','u*V([[0.,3.,').replace('-.046,10.7','-.046,13.76').replace('e4d5b6','f9e1bd').replace("rgb('906042')","rgb('b79161')")
r=r.replace('rgb(\'6b6357\')*.9',"rgb('47443f')*.74")
r=r.replace('152.+48.*f**2','142.+40.*f**2').replace('157.+38.*f**2','147.+36.*f**2').replace('x*.93,-162.','x*.93,-153.').replace('x*.653,-168.','x*.653,-159.').replace('x*.224,-166.','x*.224,-164.')
i=r.index(' # dark sideburns');j=r.index(' # flatten',i)
r=r[:i]+''' # Stubble follows the lower arc of the jaw. Short dark strands at the temples.
 for sign in [-1,1]:
  for j in range(410):
   z=rng.uniform(-58.,13.)
   x=rng.uniform(54.3,69.6)+min(0.,.152*(z+48.))
   x0=sign*x
   y=float(face(x0,z))
   b=a.deform([x0,y-.67,z])
   if y>-33.:continue
   r=rng.uniform(.29,1.14)
   P=b+V([[0.,1.5,.26],[1.01,-.29,-1.91],[2.27,-1.275,-6.32],[2.18,-1.531,-12.69],[1.976,-1.91,-21.43]])*V([sign,1.,1.])*r
   P[1:]+=rng.normal(0.,.593,(4,3))
   g.tube(a.point(P),a.mm*V([.067,.324,.31,.213,.035]),haircol()*.749,22,n=4,q=6)
''' + r[j:]
Path(p).write_text(r)
p='tuneS.py'
r=Path('tuneS1.py').read_text().replace("'S':5.18","'S':3.784").replace('274 if k==','202 if k==').replace(".675,1.094,1.112",".714,1.025,1.067").replace('626c43 91d3ff','657048 75b7ea')
i=r.index("Path(p).write_text(t)")
r=r[:i]+'''t=t.replace("-.345*blink)))","-.345*blink),s=1.-.932*smooth(.58,.994,blink) if a.orc else 1.))")
t=t.replace(".534)*bl","(.687 if a.orc else .534))*bl")
t=t.replace("-.76*bl,-.22*bl","-1.24*bl,-.821*bl")
t=t.replace("Q[:,0]+=s*(uu-.05)*.00165","Q[:,0]+=s*(uu-.05)*.00165\\n   if k=='S':Q[:,1]+=.00173;Q[:,2]-=.00041")
''' +r[i:]
Path(p).write_text(r)
