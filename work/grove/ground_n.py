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
