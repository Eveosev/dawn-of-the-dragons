from pathlib import Path
p=Path('coating.py')
s=p.read_text()
s=s.replace("out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(360,380)\n t.links.new(bs.outputs['BSDF'],out.inputs['Surface'])",'''diff=t.nodes.new('ShaderNodeBsdfDiffuse');diff.location=(-78,687)
 diff.label='口腔软组织'
 diff.inputs['Color'].default_value=(.146,.028,.031,1.);diff.inputs['Roughness'].default_value=.52
 attribute=t.nodes.new('ShaderNodeAttribute');attribute.attribute_name='口腔遮罩'
 attribute.location=(-92,965)
 mix=t.nodes.new('ShaderNodeMixShader');mix.location=(298,641)
 t.links.new(attribute.outputs['Fac'],mix.inputs[0]);t.links.new(bs.outputs[0],mix.inputs[1]);t.links.new(diff.outputs[0],mix.inputs[2])
 out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(568,649)
 t.links.new(mix.outputs[0],out.inputs['Surface'])''')
s=s.replace(' if lib:\n  for s in bpy.data.scenes:', ''' for obj in bpy.data.objects:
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
  for s in bpy.data.scenes:''')
s=s.replace("'studio-coat.blend'","'studio-coat2.blend'")
p.write_text(s)
