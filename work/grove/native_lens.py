"""Cycles-only light rig, woven materials and a dimensional grove for the isolated S stages."""
from pathlib import Path
import bpy,sys,math,random,os,numpy as np
from mathutils import Vector,Matrix
from math import pi,sin,cos,exp
def floor_mesh(scene,col):
    rng=random.Random(1526)
    z=-.074 if scene.name.startswith('04') else .006
    verts=[];faces=[];c=[]
    X=155;Y=135
    for j in range(Y+1):
        y=-3.3+14.85*(j/Y)**1.4
        for i in range(X+1):
            x=17.*(i/X-.5)
            r=math.hypot(x,y)
            m=min(max((r-.645)*.91,0.),1.)
            h0=.132*cos(.953*y+2.1*x)+.076*sin(x*3.74-y*2.6)+.052*cos(x*6.+y*.777)
            h=m*(h0+rng.uniform(-.015,.017))
            k=len(verts)
            verts.append((x,y,z+h))
            d=rng.uniform(.56,1.03)*(.782+.34*m)
            moss=max(0.,min(1.,.64+.26*sin(x*4.+y*1.77)+.32*cos(x*7.-y*1.821)+.41*h0)) * m
            c.append((d*(.051+.025*moss),d*(.033+.064*moss),d*(.026+.021*moss),1.))
            if i and j: faces.append((k-X-2,k-X-1,k,k-1))
    m=bpy.data.meshes.new('林地 · 苔藓')
    m.from_pydata(verts,[],faces);m.update()
    m.color_attributes.new('石色','FLOAT_COLOR','POINT').data.foreach_set('color',np.asarray(c,dtype='f').ravel())
    m.color_attributes.active_color_index=0
    mat=bpy.data.materials.new('林地 · 砂砾与土壤')
    mat.use_nodes=True;nt=mat.node_tree
    def node(kind,x,y):
        a=nt.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
    link=nt.links.new;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    vertex=node('VertexColor',-1101,461);vertex.layer_name='石色'
    coord=node('TexCoord',-1538,112)
    noise=node('TexNoise',-1162,145);noise.inputs['Scale'].default_value=21.;noise.inputs['Detail'].default_value=5.73
    noise.inputs['Roughness'].default_value=.781;link(coord.outputs['Object'],noise.inputs['Vector'])
    f=node('Math',-884,141);f.operation='MULTIPLY_ADD';f.inputs[1].default_value=3.24;f.inputs[2].default_value=-.843
    f.use_clamp=True;link(noise.outputs['Fac'],f.inputs[0])
    v=node('VectorMath',-621,413);v.operation='SCALE';link(vertex.outputs[0],v.inputs[0]);link(f.outputs[0],v.inputs['Scale'])
    link(v.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.999;bs.inputs['Specular IOR Level'].default_value=.167
    bump=node('Bump',-524,-57);bump.inputs['Strength'].default_value=.91;bump.inputs['Distance'].default_value=.043
    link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs['Normal'],bs.inputs['Normal'])
    # Distance haze and soft bounce at the bases of distant trees.
    a=node('CameraData',-1040,-330)
    remap=node('MapRange',-805,-429);remap.clamp=True
    remap.inputs[1].default_value=6.62;remap.inputs[2].default_value=15.72
    remap.inputs[3].default_value=.088;remap.inputs[4].default_value=1.19
    link(a.outputs['View Distance'],remap.inputs[0])
    bs.inputs['Emission Color'].default_value=(.025,.041,.048,1.)
    link(remap.outputs['Result'],bs.inputs['Emission Strength'])
    o=bpy.data.objects.new('林地 · 站位',m);m.materials.append(mat);col.objects.link(o);o.hide_select=True
    return o

def swatches(o):
    # Store a subtly textured diffuse approximation for the Solid viewport.
    me=o.data
    ns=len(me.vertices)
    if '表面类型' not in me.attributes or '色层' not in me.color_attributes:return
    ty=np.empty(ns,'i');me.attributes['表面类型'].data.foreach_get('value',ty)
    if not np.any(np.isin(ty,[21,47,48])):return
    p=np.empty((ns,3),'f');me.attributes['附加坐标'].data.foreach_get('vector',p.ravel())
    a=np.empty((ns,4),'f');me.color_attributes['色层'].data.foreach_get('color',a.ravel())
    hit=ty==21
    if np.any(hit):
        q=p[hit];r=np.linalg.norm(q[:,[0,2]],axis=1)
        iris=a[hit,:3]
        iris[:,:]=[.051,.117,.228]
        iris[r<.241]=[.002,.003,.005];iris[(r>.458)&(r<=.522)]=[.009,.021,.054];iris[r>.522]=[.087,.066,.056]
        iris*=(.84-.465*q[:,2:3])
        iris[(q[:,0]+.15)**2+(q[:,2]-.146)**2<.005]=[.426,.492,.568]
        a[hit,:3]=iris
    hit=ty==47
    if np.any(hit):
        q=p[hit]
        u0=np.abs((q[:,:2]*1.031)%1.-.5)*[.982,-.982]+[.004,.496]
        u1=np.abs((q[:,:2]*.641)%1.-.5)*[.92,-1.49]+[.511,.919]
        def lum(id,uv):
            if id not in colors:
                img=texture(id);w,h=img.size
                arr=np.empty(w*h*4,'f');img.pixels.foreach_get(arr)
                arr=arr.reshape(h,w,4)[:,:,:3]
                colors[id]=(np.maximum(arr,0.)**2.2)@np.array([.2126,.7152,.0722],'f')
            g=colors[id];y,x=g.shape
            return g[(uv[:,1]*y).astype('i')%y,(uv[:,0]*x).astype('i')%x]
        shade=.56+1.61*lum('cloth',u0)+1.77*lum('robes2',u1)
        a[hit,:3]*=(shade*(.804+.432*q[:,2]))[:,None]
    me.color_attributes['色层'].data.foreach_set('color',a.ravel())
colors={}

def background(scene,rig,delta=0):
    rng=random.Random(612342)
    rand=rng.uniform
    ref=Vector((.317,.951,.114)).normalized()
    verts=[];faces=[];col=[]
    def vec(p):return Vector((float(p[0]),float(p[1]),float(p[2])))
    def sky(p,level=0.,shade=1.,cover=0.):
        # Angular light through the distant treeline is carried into the depth haze.
        x,y,z=p
        y1=4.+y
        x=x/y1;z=(z-1.545)/y1
        hot=math.exp(-((x-.307)/.163)**2-((z-.149)/.159)**2)
        amber=math.exp(-((x-.297)/.215)**2-((z-.153)/.281)**2)
        blue=math.exp(-((x+.169)/.176)**2-((z-.169)/.294)**2)
        floor=math.exp(-((z+.193)/.079)**2)
        k=min(1.,max(0.,(z+.152)*3.58))
        h=level
        hue=(.020+.029*k+.029*blue+.092*amber+.017*floor,.034+.031*k+.055*blue+.067*amber+.021*floor,.044+.036*k+.088*blue+.039*amber+.020*floor)
        shine=(.68,.381,.146)
        a=(.347+.61*h+cover)*shade
        return tuple(float(a*q+sun*(h+.21)**2*hot*shade+.012*h) for sun,q in zip(shine,hue))
    def pt(p,c):
        k=len(verts)
        verts.append(tuple(p));col.append((*c,1.))
        return k
    def bark(a,b,rx,ry,hue,grain=1.,n=7):
        axis=(b-a).normalized()
        tangent=axis.cross(Vector((0.,1.,0.))).normalized()
        second=axis.cross(tangent)
        i=len(verts)
        for j in range(n):
            t=2*pi*j/n;d=tangent*cos(t)+second*sin(t)
            side=1.+rand(-.14,.14)
            light=grain*rand(.89,1.065)*(.704+.361*max(0.,d.x)+.147*d.z)
            A=a+rx*side*d;B=b+ry*side*d
            pt(A,sky(A,hue,light));pt(B,sky(B,hue,light))
        for j in range(n):
            a0=i+j*2;b0=i+(j+1)%n*2;faces.append((a0,b0,b0+1,a0+1))
    def leaf(a,l,hue):
        heading=rand(-pi,pi);u=Vector((cos(heading),rand(-.5,.5),sin(heading)))
        v=Vector((u.z,rand(-.2,.2),-u.x))
        pts=(a-u*l*.626,a+v*l*.348,a+u*l*.752,a-v*l*.289)
        bright=rand(.52,1.061)
        faces.append(tuple(pt(x,sky(x,hue,bright)) for x in pts))
    def limb(p,axis,rad,height,depth):
        axis=axis.normalized();q=p+axis*height
        bend=q+Vector((rand(-.44,.44),rand(-.5,.6),rand(-.08,.284)))*height*.34
        bark(p,bend,rad,rad*.58,level,grain,5)
        if depth:
            for j in range(2):
                d=axis+Vector((rand(-.84,.84),rand(-.46,.46),rand(-.641,.59)))
                limb(bend,d,rad*rand(.44,.63),height*rand(.5,.86),depth-1)
        else:
            for j in range(rng.randint(9,24)):
                a=bend+Vector((rand(-.48,.47),rand(-.31,.31),rand(-.24,.29)))*height
                leaf(a,rand(.052,.187)*max(.7,height*.77),level)
    # A curved, vertex-lit horizon behind the three dimensional forest.
    k=0;X=112;Z=64
    for iz in range(Z+1):
        for ix in range(X+1):
            xp=(ix/X-.5)*1.72;zp=(iz/Z-.5)*.92
            p=Vector((xp*26.,22.-abs(xp)*2.,zp*26.+1.545))
            pt(p,sky(p,1.,rand(.97,1.03)))
            if ix and iz:faces.append((k-X-2,k-X-1,k,k-1))
            k+=1
    for i in range(122):
        y=rand(3.7,19.8);x=rand(-.7,.72)*(y+4)
        level=(y/20.)**1.7
        r=rand(.072,.391)
        if i<4:
            x=[-2.44,2.919,-.875,1.197][i];y=[2.32,2.791,3.897,7.1][i];r=[.58,.54,.371,.179][i];level=.034
        grain=rand(.84,1.17)
        a=Vector((x,y,-4.));sx=rand(-.081,.083);sy=rand(-.077,.052)
        for j in range(8):
            z=-4.+(j+1)*1.6
            b=a+Vector((rand(-.079,.084)+sx*1.6,rand(-.04,.09)+sy*1.6,1.6))
            bark(a,b,r,r*.937,level,grain,8)
            if 1.2<z<6.8 and rng.random()<.81:
                v=Vector((rand(-1.,1.),rand(-.54,.54),rand(.2,1.2)))
                limb(b,v,r*rand(.172,.425),rand(.651,2.08),2)
            a=b;r*=.937
    # Broad leaves against late afternoon sun. A patch of gold is kept to the side of the head.
    rng1=rng.getstate()
    for pos,h,side in [((2.71,6.71,3.898),1.256,-1),((2.489,5.443,2.08),.99,1),((-1.764,4.163,2.341),.872,-1),((-2.743,6.68,3.512),1.24,1),((-1.179,5.079,.49),.724,1),((1.753,4.851,.874),1.385,-1)]:
        base=Vector(pos);p=base
        level=rand(.17,.73)
        for i in range(7):
            q=base+Vector((side*h*i/6.,rand(-.16,.16),.128*sin(6.2*i/8.)+.06*i))
            if i:bark(p,q,.015,.01,level,.817,5)
            for k in range(5):
                l=rand(.082,.203)
                d=Vector((rand(-.74,.74),rand(-.39,.38),rand(-.72,.88)))
                leaf(q+d*l*1.13,l,level)
                t=rand(.42,1.)
                e=.683 if pos[0]>0 else .223
                for wi in range(len(col)-4,len(col)):
                    rr,gg,bb,_=col[wi]
                    col[wi]=(rr*.726+e*t*.127,gg*.867+e*t*.186,bb*.681+e*t*.056,1.)
            p=q
    rng.setstate(rng1)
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
            if k<2:continue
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
        z=-.169
        if i<9:
            x,y=[(-1.247,1.58),(-1.734,1.96),(1.757,2.136),(1.159,2.619),(-2.471,3.43),(.966,5.79),(2.33,3.63),(1.5,4.4),(-1.973,2.461)][i]
        size=rand(.331,.834)
        for j in range(rng.randint(3,8)):
            fern(Vector((x,y,z)),rand(-pi,pi),size*rand(.73,1.26),rand(.366,1.328))
    rng.setstate(state)

    # Fine dust catches the high side light. All motes have a real distance to focus.
    for i in range(356):
        z=rand(-2.1,6.51);y=rand(2.2,13.)
        x=rand(-.61,.623)*(y+4.)
        if i<38:x=rand(.169,.553)*(y+4.);z=rand(.71,3.89)
        p=Vector((x,y,z));r=rand(.0011,.018)
        e=rand(.22,2.64)*(.9+float(i<38))*max(.08,(z+3.)/6.)
        faces.append(tuple(pt((p.x+r*cos(a*pi/5),p.y,p.z+r*sin(a*pi/5)),(e,e*.732,e*.381)) for a in range(10)))
    mesh=bpy.data.meshes.new('林间 · 纵深与叶影')
    mesh.from_pydata(verts,[],faces);mesh.update()
    at=mesh.color_attributes.new('天光','FLOAT_COLOR','POINT')
    at.data.foreach_set('color',np.asarray(col,dtype='f').ravel())
    mesh.color_attributes.active_color_index=0
    mat=bpy.data.materials.new('远林 · 林间逆光')
    mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission');a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='天光'
    o=nt.nodes.new('ShaderNodeOutputMaterial')
    a.location=(-310,0);e.location=(0,0);o.location=(240,0)
    a.location=(-561,184)
    coords=nt.nodes.new('ShaderNodeTexCoord');coords.location=(-1323,-57)
    length=nt.nodes.new('ShaderNodeVectorMath');length.operation='MULTIPLY'
    length.inputs[1].default_value=(1.,.976,.163);length.location=(-1144,-43)
    grain=nt.nodes.new('ShaderNodeTexNoise');grain.location=(-947,-36)
    grain.inputs['Scale'].default_value=4.6;grain.inputs['Detail'].default_value=7.1;grain.inputs['Roughness'].default_value=.671
    nt.links.new(coords.outputs['Object'],length.inputs[0])
    nt.links.new(length.outputs[0],grain.inputs['Vector'])
    fac=nt.nodes.new('ShaderNodeMath');fac.operation='MULTIPLY_ADD';fac.location=(-674,-118)
    fac.inputs[1].default_value=2.462;fac.inputs[2].default_value=-.13
    nt.links.new(grain.outputs['Fac'],fac.inputs[0])
    relief=nt.nodes.new('ShaderNodeVectorMath');relief.operation='SCALE';relief.location=(-351,0)
    nt.links.new(fac.outputs[0],relief.inputs['Scale']);nt.links.new(a.outputs[0],relief.inputs[0])
    nt.links.new(relief.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],o.inputs['Surface'])
    mesh.materials.append(mat)
    col=bpy.data.collections.new('摄影棚 · 世界之树下')
    obj=bpy.data.objects.new('远林 · 枝叶与浮尘',mesh)
    col.objects.link(obj)
    obj.visible_shadow=False;obj.visible_diffuse=False;obj.visible_glossy=False
    obj.visible_volume_scatter=False;obj.visible_transmission=False
    obj.hide_select=True
    if hasattr(mat,'cycles') and hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    collection=next(x for x in scene.collection.children if x.name.startswith('灯光与机位'))
    instance=bpy.data.objects.new('林间 · 景深背景',None);instance.instance_type='COLLECTION';instance.instance_collection=col
    collection.objects.link(instance);instance.hide_select=True
    instance['随镜头绕行']=True
    instance.rotation_euler.z=math.atan2(scene.camera.location.x,-scene.camera.location.y)
    floor_mesh(scene,col)
    bpy.context.view_layer.update()
    instance.hide_set(True)
    if scene.name.startswith('14'):
        scene.camera.data.dof.focus_distance=-scene.camera.location.y-.194
    
    print('Native grove',len(verts),len(faces),flush=True)
def lighting(s):
    # Camera-relative key, faint cool eyelight and warm lateral sunlight.
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
    col=next(x for x in s.collection.children if x.name.startswith('灯光与机位'))
    def softbox(name,watts,rgb,p,size,aim=(0.,-.01,1.66),sy=None):
        data=bpy.data.lights.new(name,'AREA');data.energy=watts*({'柔光幕 · 林口':.31,'反光板 · 蓝天':.358,'眼神光 · 拨叶':.277,'阳光 · 发丝与轮廓':.461,'天窗 · 背光':.387,'反光板 · 泥土':.274,'眼中反光 · 天窗':1.,'落日 · 林地':1.}[name]);data.color=rgb
        data.size=size;data.shape='DISK' if sy is None else 'RECTANGLE'
        if sy is not None:data.size_y=sy
        q=bpy.data.objects.new(name,data);col.objects.link(q);q.location=p
        q.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        return q
    softbox('柔光幕 · 林口',344.,(1.,.874,.692),(-2.72,-2.28,3.74),2.022,sy=2.742)
    softbox('反光板 · 蓝天',108.,(.52,.744,1.),(1.641,-2.91,2.54),2.436)
    softbox('眼神光 · 拨叶',29.,(1.,.866,.721),(-.36,-2.225,2.181),.53,(0.,-.105,1.934),.281)
    softbox('阳光 · 发丝与轮廓',474.,(1.,.658,.344),(1.573,1.796,3.418),1.198,sy=1.762)
    softbox('天窗 · 背光',216.,(.612,.769,1.),(-1.69,1.07,3.19),2.338)
    softbox('反光板 · 泥土',44.,(.933,.653,.487),(-.54,-2.044,.63),2.676,(0.,0.,.991))
    q=softbox('落日 · 林地',44.,(1.,.788,.501),(2.477,.819,2.156),1.72,(0.,1.124,0.),1.124)
    q=softbox('眼中反光 · 天窗',1.71,(.839,.918,1.),(-.382,-1.717,2.259),.110,(0.,-.105,1.941),.125)
    q.data.energy=2.61;q.data.diffuse_factor=.04
    for sign in (-1,1):
        q=softbox('眼中反光 · 天窗',4.34,(.759,.86,1.),(sign*1.355,-1.152,2.328),.186,(0.,-.119,1.962),.137)
        q.data.diffuse_factor=.0
        q.data.energy=2.91 if sign<0 else 1.547
        q.name='眼中反光 · '+('左' if sign<0 else '右')
    w=s.world.copy();s.world=w;w.name='造型室 · 林下反光'
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.246,.306,.436,1);bg.inputs[1].default_value=.265
    turn=math.atan2(s.camera.location.x,-s.camera.location.y)
    rot=Matrix.Rotation(turn,4,'Z')
    for o in col.objects:
        if o.type=='LIGHT' and o.data.type=='AREA':
            o.location=rot@o.location
            o.rotation_euler=(rot.to_3x3()@o.rotation_euler.to_matrix()).to_euler()
            o['随镜头绕行']=True
    s.camera.data.dof.use_dof=True
    s.camera.data.dof.aperture_fstop=2.41
    s.camera.data.dof.aperture_blades=9
    s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.preview_samples=12;s.cycles.use_denoising=True
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=2
    s.cycles.adaptive_threshold=.012
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.use_sequencer=False;s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
    s.view_settings.exposure=-.163
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s['造型室预览']='Cycles 原生布光。林木与摄影棚只用于本场景，正片由配套程序计算。'
    note=bpy.data.texts.new('萨尔 · 林中的布光')
    note.write('按 F12 渲染相机画面。为方便操作，默认视口只显示人物和基础颜色。\\n'.replace('\\n','\n'))
    note.write('在「灯光与机位」集合中，重新打开「林间 · 景深背景」的眼睛图标可以预览树木和地面。\n')
    note.write('面积灯和树林由 Cycles 使用。两盏太阳保留给随片的重渲染程序。\n')
    note.write('银幕版的材质、光影与字幕以制作资料中的重渲染工具为准。\n')

def texture(key):
    img=next((i for i in bpy.data.images if i.name==key+'.png'),None)
    if not img:
        img=bpy.data.images.load(str(Path('geo/'+key+'.png').resolve()))
    if not img.packed_file: img.pack()
    img.filepath='//贴图/'+img.name
    return img

def surf(m,i):
    m.name='萨尔  /  '+({47:'金棕织毯',48:'红木念珠',21:'蓝眼',27:'獠牙',31:'面容',20:'皮肤'}.get(i,m.name.split('·')[-1].split('.')[0].strip()))
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    data=bs.inputs
    base=data['Base Color'].links[0].from_socket
    slot={}
    def node(t,col,title=''):
        q=nt.nodes.new('ShaderNode'+t);q.label=title
        q.location=(-380-245*col,-679-456*slot.get(col,0))
        slot[col]=slot.get(col,0)+1;return q
    def plug(x,s):
        if hasattr(x,'node'):nt.links.new(x,s)
        else:s.default_value=x
    def setp(key,x):
        if key in data:plug(x,data[key])
    def vec(op,a,b=None,c=None,col=0,title=''):
        q=node('VectorMath',col,title);q.operation=op;plug(a,q.inputs[0])
        if b is not None:plug(b,q.inputs['Scale'] if op=='SCALE' else q.inputs[1])
        if c is not None:plug(c,q.inputs[2])
        return q.outputs['Value' if op=='LENGTH' else 'Vector']
    def mathf(op,a,b,c=None,col=0,title=''):
        q=node('Math',col,title);q.operation=op;plug(a,q.inputs[0]);plug(b,q.inputs[1])
        if c is not None:plug(c,q.inputs[2])
        return q.outputs[0]
    def addmul(a,b,c,col,title=''):
        return mathf('MULTIPLY_ADD',a,b,c,col=col,title=title)
    def split(x,k,col=8):
        q=node('SeparateXYZ',col,'分量');plug(x,q.inputs[0]);return q.outputs[k]
    def noise(coords,scale,det=3.,rough=.56,col=5,title='颗粒'):
        q=node('TexNoise',col,title);q.noise_dimensions='3D'
        plug(coords,q.inputs['Vector']);plug(scale,q.inputs['Scale'])
        plug(det,q.inputs['Detail']);plug(rough,q.inputs['Roughness']);return q.outputs[0]
    def ramp(a,stops,col,title):
        r=node('ValToRGB',col,title)
        r.width=207
        el=r.color_ramp.elements;el.remove(el[1])
        for k,(x,rgb) in enumerate(stops):
            e=el.new(x) if k else el[0];e.position=x;e.color=(*rgb,1)
        plug(a,r.inputs[0]);return r.outputs[0]
    def bump(a,strength,distance,col=0):
        q=node('Bump',col,'表面微起伏')
        plug(a,q.inputs['Height']);q.inputs['Strength'].default_value=strength;q.inputs['Distance'].default_value=distance
        if data['Normal'].is_linked:plug(data['Normal'].links[0].from_socket,q.inputs['Normal'])
        setp('Normal',q.outputs['Normal'])
    def attribute(col):
        a=node('Attribute',col,'纹路坐标');a.attribute_name='附加坐标';return a.outputs['Vector']
    def model(col):return node('TexCoord',col,'物体坐标').outputs['Generated']
    def tint(a,f,col=0):return vec('SCALE',a,f,col=col,title='色泽')
    def fabric(coords,key,factor,mul,off):
        a=vec('SCALE',coords,factor,col=11)
        a=vec('FRACTION',a,col=10)
        a=vec('SUBTRACT',a,(.5,.5,0.),col=9)
        a=vec('ABSOLUTE',a,col=8,title='镜像连续接缝')
        a=vec('MULTIPLY_ADD',a,mul,off,7,'织物纹理区')
        q=node('TexImage',6,'织纹');q.image=texture(key);q.extension='EXTEND';q.width=190
        plug(a,q.inputs['Vector'])
        g=node('RGBToBW',5,'明暗')
        plug(q.outputs[0],g.inputs[0]);return g.outputs[0]
    def finish(rough,spec):
        setp('Roughness',rough);setp('Specular IOR Level',spec)
    if i==47:
        # Both parts of the fabric use the same bind coordinates as our 4K player.
        q=attribute(12)
        x=fabric(q,'cloth',1.031,(.982,-.982,0.),(.004,.496,0.))
        y=fabric(q,'robes2',.641,(.92,-1.49,0.),(.511,.919,0.))
        z=split(q,'Z',7)
        wool=noise(model(7),434.,3.,.53,6,'绒毛')
        v=addmul(y,2.43,addmul(x,2.41,addmul(wool,.32,.283,5),4),3,'细织纹')
        f=mathf('MULTIPLY',v,addmul(z,.473,.769,4),col=2)
        h=addmul(y,.56,addmul(x,.58,addmul(wool,.204,.0,4),3),2,'浮织')
        setp('Base Color',tint(base,f,1));bump(h,.76,.00128)
        finish(.89,.116);setp('Sheen Weight',.089);setp('Sheen Roughness',.671)
        setp('Sheen Tint',(.43,.286,.184,1.))
    elif i==21:
        q=vec('NORMALIZE',attribute(11),col=10)
        ray=vec('MULTIPLY',q,(1.,0.,1.),col=9)
        r=vec('LENGTH',ray,col=8)
        axis=vec('NORMALIZE',ray,col=8)
        stria=noise(vec('ADD',axis,vec('SCALE',ray,.418,col=8),col=7),6.93,1.11,.527,6,'放射纹')
        dist=addmul(stria,.035,mathf('SUBTRACT',r,.0175,col=6),5)
        iris=ramp(dist,[(0.,(.001,.003,.005)),(.227,(.0018,.0032,.005)),(.248,(.043,.052,.059)),(.269,(.056,.117,.155)),(.327,(.048,.107,.171)),(.391,(.027,.081,.144)),(.493,(.003,.012,.02)),(.521,(.004,.008,.012)),(.542,(.089,.077,.062)),(.68,(.076,.061,.049)),(.94,(.029,.013,.009))],4,'瞳孔、蓝虹膜与巩膜')
        alt=split(q,'Z',8)
        weight=addmul(alt,-.9,.76,4,'眼睑下方暗部')
        t=mathf('MULTIPLY',weight,mathf('MAXIMUM',addmul(stria,2.731,-.412,5),.318,col=4),col=3)
        rgb=tint(iris,t,2)
        setp('Base Color',rgb)
        # A window and its small skylight reflected in the cornea. Compute in camera space
        # so the light rig and grove turn with the trial camera, even at oblique angles.
        geo=node('NewGeometry',14,'表面几何')
        down=vec('SCALE',geo.outputs['Incoming'],-1.,col=13)
        refl=vec('REFLECT',down,geo.outputs['Normal'],col=12,title='角膜反射')
        cam=node('VectorTransform',11,'转到镜头空间')
        cam.vector_type='VECTOR';cam.convert_from='WORLD';cam.convert_to='CAMERA'
        plug(refl,cam.inputs[0])
        def aperture(position,scale,brightness,col):
            d=vec('SUBTRACT',cam.outputs[0],Vector((position[0],position[1],-position[2])).normalized(),col=10)
            d=vec('MULTIPLY',d,scale,col=9)
            x=vec('LENGTH',d,col=8)
            x=mathf('POWER',x,2.71,col=7)
            x=mathf('MULTIPLY',x,-1.,col=6)
            x=mathf('EXPONENT',x,1.,col=5)
            return vec('SCALE',brightness,x,col=col)
        gleam=aperture((-.790,-.211,.575),(15.7,14.4,14.7),(.718,.819,.935),4)
        glint=aperture((-.655,-.107,.747),(22.1,17.,20.8),(.421,.381,.297),4)
        win=vec('ADD',gleam,glint,col=3)
        mild=aperture((-.128,-.178,.976),(11.3,14.6,13.1),(.598,.717,.872),3)
        win=vec('ADD',win,mild,col=2)
        rgb=vec('MULTIPLY_ADD',rgb,(.075,.075,.075),win,col=1)
        setp('Emission Color',rgb);setp('Emission Strength',1.)
        finish(.114,.28);setp('IOR',1.372)
        setp('Coat Weight',.266);setp('Coat IOR',1.374);setp('Coat Roughness',.068)
    elif i in (20,31):
        q=model(6)
        broad=noise(q,36.9 if i==20 else 26.,5.,.671,5,'皮下色斑')
        pore=noise(q,428. if i==20 else 386.,3.,.6,5,'毛孔')
        chroma=addmul(broad,1.96 if i==20 else 1.27,addmul(pore,.483,.132 if i==20 else .624,4),3,'肤色变化')
        base=vec('MULTIPLY',base,(.925,.839,.751) if i==31 else (.842,.864,.813),col=2)
        setp('Base Color',tint(base,chroma,1));bump(pore,.621,.00063 if i==20 else .00032)
        finish(addmul(broad,-.29,.787,2),.189)
        setp('Subsurface Weight',.028);setp('Subsurface Scale',.00306)
    elif i in (22,32,44):
        q=model(5)
        f=noise(q,149.,2.,.6,4,'发丝明暗')
        base=vec('MULTIPLY_ADD',base,(1.514,1.334,1.199),(.004,.003,.0024),2)
        setp('Base Color',tint(base,addmul(f,1.378,.527,2),1))
        finish(.515,.278);setp('Anisotropic IOR Level',.559)
        setp('Sheen Weight',.094);setp('Sheen Tint',(.215,.167,.144,1.))
    elif i in (23,24,27,42,48,3,35,43,25,29):
        q=model(7)
        if i==48:
            g=attribute(8)
            t=vec('MULTIPLY',g,(1.65,1.65,13.3),col=7)
            broad=noise(t,3.,4.,.612,6,'木纹')
        else:broad=noise(q,47.,4.,.597,6,'色差')
        fine=noise(q,384.,3.,.512,5,'细纹')
        v=addmul(broad,1.263,addmul(fine,.437,.239,4),3)
        base=vec('MULTIPLY',base,({27:(1.343,1.245,1.091),48:(1.156,.932,.871),42:(1.05,1.034,1.024)}.get(i,(1.,1.,1.))),col=2)
        setp('Base Color',tint(base,v,1))
        finish(addmul(fine,.36,{27:.339,48:.391,24:.496,42:.632,3:.216,35:.205,43:.296}.get(i,.543),2),.355 if i in (3,35,43,48) else .205)
        bump(fine,.451,{27:.00008,48:.000226,24:.000389,42:.000564,3:.000074,35:.000057,43:.000051}.get(i,.00033))

def setup(s):
    active=bpy.context.window.scene
    bpy.context.window.scene=s
    rig=next(o for o in s.objects if o.type=='ARMATURE' and o.get('角色')=='S')
    mats={}
    for o in s.objects:
        if o.type!='MESH' or ('代号' in o and o['代号']!='S') or '编号' not in o:continue
        swatches(o)
        print('S mesh',o.name,o.data.users,flush=True)
        for j,m in enumerate(o.data.materials):
            if not m or not m.name[:2].isdigit():continue
            kind=int(m.name[:2])
            if kind not in mats:
                x=m.copy()
                surf(x,kind);mats[kind]=x
            o.data.materials[j]=mats[kind]
    print('Camera',s.camera.name,tuple(s.camera.location),s.camera.data.dof.focus_distance,'materials',list(mats),flush=True)
    lighting(s);background(s,rig)
    bpy.context.window.scene=active

if __name__=='__main__':
    f=Path(bpy.data.filepath).stem
    prefix={'talk50a':'03','slate':'04','library34':'14'}[f]
    s=next(x for x in bpy.data.scenes if x.name.startswith(prefix))
    setup(s)
    if '--' in sys.argv and '--save' in sys.argv:
        output=Path(sys.argv[sys.argv.index('--save')+1]).resolve()
        assert not output.exists()
        for item in bpy.data.images:
            if item.source=='FILE':
                assert item.packed_file
                item.filepath='//贴图/'+item.name
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(output),relative_remap=False,compress=True)

