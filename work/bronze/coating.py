"""Independent look development for Blender's native material preview. Does not alter scene geometry."""
import bpy,sys,math
from pathlib import Path
import numpy as np
from mathutils import Vector
def ingredient():
 tree=bpy.data.node_groups.new('龙族  /  片鳞、角质与包浆 02','ShaderNodeTree')
 def new(kind,label,x,y,w=154):
  m=tree.nodes.new('ShaderNode'+kind);m.label=label;m.location=(x,y);m.width=w;return m
 def connect(s,inp):
  if isinstance(s,(float,int,tuple,list)):inp.default_value=s
  else:tree.links.new(s,inp)
 def ramp(v,colors,pos,x,y,name,interp='EASE'):
  n=new('ValToRGB',name,x,y,244);connect(v,n.inputs[0]);r=n.color_ramp;r.interpolation=interp
  for j,(t,c) in enumerate(zip(pos,colors)):
   k=r.elements[j] if j<2 else r.elements.new(t)
   k.position=t
   k.color=((c,c,c,1.) if isinstance(c,(float,int)) else (*c,1.))
  return n.outputs[0]
 def mathop(name,mode,args,x,y):
  n=new('Math',name,x,y);n.operation=mode
  for j,a in enumerate(args):connect(a,n.inputs[j])
  return n.outputs[0]
 def mapping(src,name,mode,v,x,y):
  n=new('VectorMath',name,x,y);n.operation=mode
  connect(src,n.inputs[0]);connect(v,n.inputs[1]);return n.outputs[0]
 def mix(a,b,fac,x,y,title,mode='MIX'):
  n=new('MixRGB',title,x,y);n.blend_type=mode
  for j,s in enumerate([fac,a,b]):connect(s,n.inputs[j])
  return n.outputs[0]
 def value(attr,key,x,y):
  a=new('Attribute',attr,x,y);a.attribute_name=attr
  return a.outputs[key]
 def noise(p,freq,depth,x,y,title):
  n=new('TexNoise',title,x,y,170)
  connect(p,n.inputs['Vector'])
  for k,v in [('Scale',freq),('Detail',depth),('Roughness',.658)]:n.inputs[k].default_value=v
  return n.outputs['Fac']
 def col(name,x,y):
  n=new('VertexColor',name,x,y);n.layer_name=name
  return n.outputs[0]
 p=value('鳞片坐标','Vector',-1790,80)
 kind=value('表面类型','Fac',-1780,960)
 t=mathop('表面编号归一化','MULTIPLY',[kind,.1],-1550,934)
 boundaries=[0.,.051,.151,.251,.351,.451,.551,.651,.751]
 metal=ramp(t,[.065,.089,.19,.784,.089,.023,.1,.074,.114],boundaries,-1270,1300,'金属度  /  铜环与氧化层','CONSTANT')
 matte=ramp(t,[.571,.519,.446,.274,.428,.61,.355,.183,.471],boundaries,-1270,976,'粗糙度  /  鳞、甲、环、角、膜','CONSTANT')
 amount=ramp(t,[.17,.973,.76,.19,.113,.326,.05,0.,.08],boundaries,-1270,634,'起伏权重  /  排除眼睛','CONSTANT')
 scales=mapping(p,'沿生长方向拉长','MULTIPLY',(1.,1.32,1.58),-1540,36)
 cell=new('TexVoronoi','片鳞之间的细缝',-1260,-73,179)
 cell.feature='DISTANCE_TO_EDGE';cell.voronoi_dimensions='3D';cell.inputs['Scale'].default_value=10.81
 cell.inputs['Randomness'].default_value=.721
 connect(scales,cell.inputs['Vector'])
 edge=ramp(cell.outputs[0],[.011,.11,.716,.957,1.],[.001,.027,.086,.16,.38],-962,-42,'角质叠边')
 mottle=noise(p,3.81,3,-1260,332,'积色分布')
 pores=noise(scales,36.6,3.32,-1250,-432,'角质微孔')
 ox=ramp(mottle,[(1.31,1.106,.83),(1.08,1.017,.976),(.63,.849,1.031)],[.235,.512,.735],-982,328,'铜褐色到青灰色')
 weather=mathop('打散反光','MULTIPLY_ADD',[pores,.264,-.125],-791,872)
 rough=mathop('局部粗糙度','ADD',[matte,weather],-391,874)
 weight=mathop('鳞甲高度','MULTIPLY',[edge,amount],-591,16)
 tiny=mathop('细小凹坑','MULTIPLY_ADD',[pores,.445,weight],-370,-167)
 bn=new('Bump','鳞脊与细纹',-118,-92)
 connect(tiny,bn.inputs['Height']);bn.inputs['Strength'].default_value=.583;bn.inputs['Distance'].default_value=.0143
 loc=mathop('边缘着色','MULTIPLY_ADD',[edge,.38,.713],-535,334)
 base=col('色层',-972,596)
 pigment=mix(base,ox,.798,-325,578,'铜锈','MULTIPLY')
 final=mix(pigment,loc,amount,-109,534,'鳞根积色','MULTIPLY')
 # Curved slit, dark limbal rim and iris pigments in local eye coordinates.
 iseye=mathop('眼球','COMPARE',[kind,7.,.15],-365,-489)
 coord=value('附加坐标','Vector',-1764,-840)
 vec=new('SeparateXYZ','角膜坐标',-1540,-842);connect(coord,vec.inputs[0])
 ey=mathop('瞳孔宽度','ABSOLUTE',[vec.outputs['Y']],-1320,-786)
 ez=mathop('纵向衰减','MULTIPLY',[vec.outputs['Z'],vec.outputs['Z']],-1320,-1052)
 y1=mathop('竖瞳','MULTIPLY',[ey,8.61],-1098,-746)
 z1=mathop('上下收尖','MULTIPLY',[ez,2.59],-1098,-984)
 r1=mathop('虹膜半径','MULTIPLY_ADD',[ey,ey,ez],-1098,-1242)
 k=mathop('瞳孔边界','ADD',[y1,z1],-878,-774)
 pupil=ramp(k,[.006,.008,1.39,.907],[.0,.934/5.,1.135/5.,1.59/5.],-417,-761,'透光虹膜')
 norm=mathop('边界宽度','MULTIPLY',[k,.2],-668,-757)
 connect(norm,pupil.node.inputs[0])
 rim=ramp(r1,[1.23,1.,.314,.025],[0.,.115,.357,.56],-713,-1140,'虹膜外缘')
 q=mathop('虹膜明暗','MULTIPLY',[rim,pupil],-83,-837)
 iris=mix(col('原色',-364,-1080),q,1.,154,-843,'眼底色','MULTIPLY')
 glow=col('辉光',-78,-366)
 eyeMix=mix(final,iris,iseye,423,552,'眼底')
 lightMix=mix(glow,iris,iseye,429,-256,'辉光遮罩')
 out=tree.nodes.new('NodeGroupOutput');out.location=(806,483)
 for title,typ,res in [('漫反射','Color',eyeMix),('金属度','Float',metal),('粗糙度','Float',rough),('法线','Vector',bn.outputs['Normal']),('辉光','Color',lightMix)]:
  tree.interface.new_socket(name=title,in_out='OUTPUT',socket_type='NodeSocket'+typ)
  connect(res,out.inputs[title])
 return tree
def paint(m,component):
 m.use_nodes=True
 t=m.node_tree;t.nodes.clear()
 g=t.nodes.new('ShaderNodeGroup');g.node_tree=component;g.location=(-520,389);g.width=278
 g.label='成年龙族  /  微表面'
 bs=t.nodes.new('ShaderNodeBsdfPrincipled');bs.location=(-85,395)
 bs.inputs['Emission Strength'].default_value=1.179
 bs.inputs['Specular IOR Level'].default_value=.32
 for name,field in [('漫反射','Base Color'),('金属度','Metallic'),('粗糙度','Roughness'),('法线','Normal'),('辉光','Emission Color')]:
  t.links.new(g.outputs[name],bs.inputs[field])
 diff=t.nodes.new('ShaderNodeBsdfDiffuse');diff.location=(-78,687)
 diff.label='口腔软组织'
 diff.inputs['Color'].default_value=(.146,.028,.031,1.);diff.inputs['Roughness'].default_value=.52
 attribute=t.nodes.new('ShaderNodeAttribute');attribute.attribute_name='口腔遮罩'
 attribute.location=(-92,965)
 mix=t.nodes.new('ShaderNodeMixShader');mix.location=(298,641)
 t.links.new(attribute.outputs['Fac'],mix.inputs[0]);t.links.new(bs.outputs[0],mix.inputs[1]);t.links.new(diff.outputs[0],mix.inputs[2])
 out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(568,649)
 t.links.new(mix.outputs[0],out.inputs['Surface'])
def background(s):
 tree=s.world.node_tree
 def add(k,x,y):
  n=tree.nodes.new('ShaderNode'+k);n.location=(x,y);return n
 old=tree.nodes.get('Background');old.location=(-330,348);old.inputs[0].default_value=(.167,.236,.335,1);old.inputs[1].default_value=.615
 out=tree.nodes.get('World Output');out.location=(338,195)
 uv=add('TexCoord',-1457,-121)
 delta=add('VectorMath',-1260,-100);delta.operation='SUBTRACT';delta.inputs[1].default_value=(.548,.493,0.)
 norm=add('VectorMath',-1047,-100);norm.operation='MULTIPLY';norm.inputs[1].default_value=(1.51,.834,0.)
 dst=add('VectorMath',-827,-100);dst.operation='LENGTH'
 r=add('ValToRGB',-620,-90);r.label='冷灰摄影棚';r.color_ramp.interpolation='EASE'
 r.color_ramp.elements[0].color=(.124,.161,.21,1)
 r.color_ramp.elements[1].position=.837;r.color_ramp.elements[1].color=(.006,.012,.026,1.)
 bg=add('Background',-297,-90);l=add('LightPath',-354,822);mix=add('MixShader',35,216)
 for a,b in [(uv.outputs['Window'],delta.inputs[0]),(delta.outputs[0],norm.inputs[0]),(norm.outputs[0],dst.inputs[0]),(dst.outputs['Value'],r.inputs[0]),(r.outputs[0],bg.inputs[0]),(l.outputs[0],mix.inputs[0]),(old.outputs[0],mix.inputs[1]),(bg.outputs[0],mix.inputs[2]),(mix.outputs[0],out.inputs[0])]:
  tree.links.new(a,b)
def decorate(src,out,lib):
 bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()))
 component=ingredient()
 for m in bpy.data.materials:
  if '鳞甲' in m.name:print(m.name);paint(m,component)
 for obj in bpy.data.objects:
  if obj.type!='MESH' or not obj.parent or obj.parent.get('角色','') not in ['N','T','Z','D','R']:continue
  m=obj.data
  jaw=obj.parent.data.bones[obj.parent['角色']+'.jaw']['关节索引']
  def field(k,attr='vector',d=3):
   y=np.empty(len(m.vertices)*d,'f' if d>1 else 'i')
   m.attributes[k].data.foreach_get(attr,y)
   return y.reshape(-1,d) if d>1 else y
  ids=field('关节索引','value',1)
  p=field('鳞片坐标')
  kind=field('表面类型','value',1)
  face=field('固有法线')
  color=field('色层','color',4)
  # The horizontal membrane of the tongue should not return a broad white rim.
  mask=(ids==jaw)&(kind<=1)&(p[:,0]>-.643)&(p[:,0]<2.082)&(abs(p[:,1])<.397)&(p[:,2]>-.319)&(face[:,2]>.031)
  z=m.attributes.new(name='口腔遮罩',type='FLOAT',domain='POINT')
  z.data.foreach_set('value',mask.astype('f'))
  print('mouth',obj.name,int(mask.sum()))
 if lib:
  for s in bpy.data.scenes:
   background(s)
   for o in s.objects:
    if o.type!='LIGHT':continue
    if o.name.startswith('日照'):o.data.energy=4.004;o.data.angle=.204
    if o.name.startswith('背光'):o.data.energy=4.741;o.data.angle=.136
    if o.name.startswith('补光'):o.data.energy=1.977;o.data.angle=.517
 else:
  for s in bpy.data.scenes:
   s.view_settings.exposure=.545
   for li in s.objects:
    if li.name.startswith('冷光'):li.data.energy=2.78
    if li.name.startswith('轮廓'):li.data.energy=2.662
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()),relative_remap=False,compress=True)
if __name__=='__main__':
 if 'film' in sys.argv:decorate('../stageB/01 独归者.blend','film-coat.blend',False)
 else:decorate('../stageB/角色资产库/龙族角色.blend','studio-coat2.blend',True)
