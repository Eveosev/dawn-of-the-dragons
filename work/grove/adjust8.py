from pathlib import Path as P
p=P('shaman.py');s=p.read_text()
s=s.replace('Y-=bell(z,-56.', '''# Soft tissue gathers around the base of the paired canines.
 Y-=3.922*bell(a,24.1,4.29)*bell(z,-75.93,6.64)*front
 Y-=1.744*bell(a,15.92,3.41)*bell(z,-75.,4.34)*front
 Y-=bell(z,-56.''')
s=s.replace("Y+=orb*.576","""Y+=orb*.576
 corner=step(7.,17.,a)*step(54.,42.,a)*step(-54.,-85.,y)
 fold=-7.3+.0126*(a-29.)**2
 Y-=1.173*bell(z,fold,2.254)*corner
 Y+=.801*bell(z,fold-2.39,.847)*corner
 Y-=.774*bell(z,fold-4.12,2.142)*corner
 Y+=.69*bell(z,fold-6.27,1.031)*corner""")
s=s.replace('24.4*s,-103.37,-73.97','24.4*s,-101.21,-74.84').replace('15.81*s,-106.84,-73.96','15.81*s,-104.97,-74.13')
s=s.replace('r[:,None]*(1.+.0043','r[:,None]*(1.+.0024').replace('2.94,-8.76','2.94,-9.532').replace('3.29,-10.8','3.29,-11.636').replace('2.6,-10.3','2.6,-11.71')
s=s.replace("g.grid(P,col,27,flip=True)","""g.grid(P,col,27,flip=True)
  # Crease at the insertion into the lower lip. It follows the moving jaw.
  ax=14 if radius[0]>3 else 9
  ring=T[ax]+(P[ax]-T[ax])*.969
  g.tube(np.vstack([ring,ring[0]]),r[ax]*.125,'635a37',20,n=7)""")
p.write_text(s)
p=P('people.py');s=p.read_text().replace('[10.3,11.4,13.3,15.7,18,20.4,21.6,20.9,20.7]','[10.3,11.1,12.4,14.87,16.8,17.24,17.02,16.5,15.67]').replace("'S':4.074","'S':4.496")
p.write_text(s)
p=P('earthward.py');s=p.read_text().replace('colour=rgb(a.skin)*(tone0-tan)[...,None]','''# broad muscle groups, small varicosities and old scars
 inner=np.sin(45*v+5*t+1.83*np.sin(t*23.+v*11.))*.33+np.sin(17*v-21*t)*.5+.15*np.cos(25*v-34*t)
 scar=bell(t,.213+.18*s*dx-.137*ds,.014)*step(.04,.76,front)*outer
 pigment=.036*inner+scar*.097+.053*bic-.091*bell(t,.36-.154*outer,.19)*front
 colour=rgb(a.skin)*(tone0-tan+pigment)[...,None]''')
p.write_text(s)

