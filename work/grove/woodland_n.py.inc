    # A loose layer of fern fronds bridges the trunks and ground at the back of the stage.
    state=rng.getstate()
    rng.seed(207812)
    def thread(p,q,r,warm,hue,light):
        i=len(verts)
        nor=(q-p).cross(Vector((0.,-1.,0.))).normalized()*r
        for a in [p-nor,p+nor,q+nor*.76,q-nor*.76]:
            pt(a,tuple(xx*light for xx in sky(a,hue,.783)))
        faces.append((i,i+1,i+2,i+3))
    def fern(start,yaw,height,f):
        u=Vector((cos(yaw),sin(yaw),0.))
        side=Vector((-sin(yaw),cos(yaw),0.))
        up=Vector((0.,0.,1.))
        angle=rand(.325,1.322);bend=rand(-.43,.4)
        def center(t):return start+height*(u*t*cos(angle)+side*bend*t*t*.568+up*(t*sin(angle)*1.41+t*(.8-t)*.843))
        p=center(0.)
        sun=.36+.64*math.exp(-((p.x-2.)/3.728)**2)
        ambient=rand(.31,.86)
        for k in range(1,13):
            t=k/12.;c=center(t)
            thread(p,c,height*.00441*(1.-t*.719),.631,.381,.632)
            p=c
            if k<3:continue
            leaflen=height*(.038+.176*(sin(t*pi)**.872))
            dep=.16+.61*(start.y/12.)
            for mid in (-1,1):
                tangent=(side*mid*.784+u*.539+up*(.354+rand(-.082,.145))).normalized()
                breadth=tangent.cross(u*.371+up*(.75-.56*t)).normalized()
                midpt=c+tangent*leaflen*.48+up*(.016*height)*mid
                tip=c+tangent*leaflen+up*rand(-.043,.039)*height
                i=len(verts)
                d=ambient*sun*rand(.72,1.238)*(.342+.786*t)*(.13+.87*max(.0,min(p.z+.36,1.)))
                a=f*d
                width=leaflen*rand(.094,.193)
                for tippt,g in [(c,.353),(midpt-breadth*width,.621),(tip,1.073),(midpt+breadth*width,.894),(midpt+up*.006,1.018)]:
                    bb=sky(tippt,dep,.587)
                    pt(tippt,(bb[0]*.432+a*g*.071,bb[1]*.688+a*g*.105,bb[2]*.362+a*g*.041))
                faces.extend([(i,i+1,i+4),(i+1,i+2,i+4),(i+2,i+3,i+4),(i+3,i,i+4)])
    for i in range(87):
        y=rand(.832,8.97);x=rand(-.39,.4)*(y+5.)
        if abs(x)<.681 and y<2.9:x+=.896 if x>0 else -.896
        z=-.097
        if i<9:
            x,y=[(-1.247,1.58),(-1.734,1.96),(1.757,2.136),(1.159,2.619),(-2.471,3.43),(.966,5.79),(2.33,3.63),(1.5,4.4),(-1.973,2.461)][i]
        size=rand(.331,.834)
        for j in range(rng.randint(3,8)):
            fern(Vector((x,y,z)),rand(-pi,pi),size*rand(.73,1.26),rand(.366,1.328))
    rng.setstate(state)
