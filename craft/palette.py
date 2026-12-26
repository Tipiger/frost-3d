from core import *
def rgb(hex):
 return tuple((x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in bytes.fromhex(hex))
def material(name,color,rough=.48,metal=0,transmission=0,opacity=1,decal=False,**params):
 m=b.data.materials.new(name);m.use_nodes=True
 t=m.node_tree;p=t.nodes.get('Principled BSDF')
 m.diffuse_color=(*rgb(color),opacity);m.metallic=metal;m.roughness=rough
 i=p.inputs;i['Base Color'].default_value=(*rgb(color),1)
 i['Metallic'].default_value=metal;i['Roughness'].default_value=rough
 i['Transmission Weight'].default_value=transmission;i['Alpha'].default_value=opacity
 for k,v in params.items():i[k.replace('_',' ')].default_value=v
 if decal:
  q=t.nodes.new('ShaderNodeVertexColor');q.layer_name='Pigment';q.location=-470,460
  t.links.new(q.outputs[0],i['Base Color'])
 return m
def var(m,freq,depth,contrast,roughvar=.12,grain=5,strength=.4):
 t=m.node_tree;i=t.nodes.get('Principled BSDF').inputs
 def make(kind,x,y):
  q=t.nodes.new('ShaderNode'+kind);q.location=(x,y);return q
 def link(z,target):t.links.new(z,target)
 def noise(a,x,y):
  q=make('TexNoise',x,y);q.inputs['Scale'].default_value=a;q.inputs['Detail'].default_value=grain;q.inputs['Roughness'].default_value=.68;link(co,q.inputs[0]);return q.outputs[0]
 co=make('TexCoord',-1140,320).outputs['Object']
 f=noise(freq,-930,510)
 g=noise(freq*7.5,-930,100)
 if contrast:
  r=make('ValToRGB',-613,520).color_ramp
  for e,v,k in zip(r.elements,[.285,.731],[1-contrast,1+contrast]):
   e.position=v;e.color=tuple(c*k for c in m.diffuse_color[:3])+(1,)
  ramp=next(q for q in t.nodes if q.type=='VALTORGB')
  link(f,ramp.inputs[0]);link(ramp.outputs[0],i['Base Color'])
 if roughvar:
  mp=make('MapRange',-322,178)
  for j,x in enumerate([.295,.736,m.roughness-roughvar,m.roughness+roughvar]):mp.inputs[j+1].default_value=x
  link(f,mp.inputs[0]);link(mp.outputs[0],i['Roughness'])
 if depth:
  def bump(q,s,x,y,c):
   n=make('Bump',x,y);n.inputs['Strength'].default_value=c;n.inputs['Distance'].default_value=s
   link(q,n.inputs['Height']);return n
  broad=bump(f,depth,-622,-110,strength)
  small=bump(g,depth*.137,-330,-174,strength*.76)
  link(broad.outputs[0],small.inputs['Normal']);link(small.outputs[0],i['Normal'])
 return m
def alloy(name,col,rough=.36,depth=.013,freq=8,contrast=.32):
 return var(material(name,col,rough,.88),freq,depth,contrast,.143,6,.58)
skin=material('01  暖瓷 · Porcelain','ffbcb0',.476,Subsurface_Weight=.059,Subsurface_Scale=.076)
face=material('01  桃釉 · Face','ffc1b6',.476,decal=True,Subsurface_Weight=.085,Subsurface_Scale=.072)
lip=material('01  唇缘 · Lip','f9928c',.46)
oral=material('01  口腔 · Cavity','601d1a',.68,decal=True)
tongue=material('01  舌 · Tongue','ec8888',.445,Subsurface_Weight=.073,Subsurface_Scale=.035)
tooth=material('01  乳牙 · Ivory','ffefe3',.35,Subsurface_Weight=.062,Subsurface_Scale=.035)
brow=material('01  眉 · Brows','5a2924',.5)
white=material('01  眼白 · Eye','fff9f1',.354)
black=material('01  墨瞳 · Pupils','040405',.33,Specular_IOR_Level=.086,Coat_Weight=.045,Coat_Roughness=.214)
palm=material('01  指尖 · Fingertips','ffbeb5',.461,Subsurface_Weight=.082,Subsurface_Scale=.046)
hair=var(material('02  雪发 · Silver locks','e6e6e4',.4,Sheen_Weight=.14),29,.0019,.036,.07)
hairshade=material('02  发根 · Undercut','c2c2c0',.52)
dress=var(material('03  象牙缎 · Satin','f0e9d8',.40,Sheen_Weight=.24),104,.0028,.022,.033)
bodice=var(material('03  棉织 · Bodice','e3d9c6',.53,Sheen_Weight=.19),85,.004,.045,.05)
petticoat=var(material('03  衬裙 · Underskirt','dccdb4',.54,Sheen_Weight=.18),36,.006,.06)
lace=material('03  象牙绣 · Cotton','fff6e4',.521,Sheen_Weight=.185)
pearl=material('03  珍珠 · Pearl','f7ecd6',.264,.106,Coat_Weight=.32)
thread=material('03  头纱线 · Thread','fff9ee',.51,opacity=.876,Sheen_Weight=.26)
veil=material('03  薄纱 · Tulle','fffdf9',.65,opacity=.287,Sheen_Weight=.13)
def woven(m):
 t=m.node_tree;p=t.nodes.get('Principled BSDF')
 coord=t.nodes.new('ShaderNodeTexCoord');coord.location=(-1370,215)
 scale=t.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(2.21,1,1);scale.location=-1190,255;t.links.new(coord.outputs['UV'],scale.inputs[0])
 vals=[]
 for sign in [-1,1]:
  d=t.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=(.83,sign*.67,0);d.location=-988,sign*214
  t.links.new(scale.outputs[0],d.inputs[0]);q=d.outputs[1]
  for k,op,v in [(0,'MULTIPLY',882),(1,'SINE',0),(2,'ABSOLUTE',0)]:
   node=t.nodes.new('ShaderNodeMath');node.operation=op;node.location=-787+k*163,sign*214;t.links.new(q,node.inputs[0]);node.inputs[1].default_value=v;q=node.outputs[0]
  vals.append(q)
 mx=t.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';mx.location=(-310,0)
 for j,v in enumerate(vals):t.links.new(v,mx.inputs[j])
 ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-280,420)
 for a,k,z in zip(ramp.color_ramp.elements,[.943,.995],[.059,.813]):
  a.position=k;a.color=(z,z,z,1)
 t.links.new(mx.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs['Alpha'])
woven(veil)
silver=alloy('04  黑银 · Oxidized silver','777970',.32,.0068,15,.36)
brite=alloy('04  银边 · Filigree','c8c1b0',.29,.003,26,.186)
coin=alloy('04  古币 · Pewter','948c78',.407,.0061,18)
blues=[material('04  花瓣 · '+str(j+1),n,.413,Subsurface_Weight=.039,Subsurface_Scale=.039,Sheen_Weight=.138) for j,n in enumerate(['4355b5','6377d5','a9dbf7','344288','5a6acb','3341a1'])]
leaf=material('04  月桂 · Leaf','3b513b',.452)
leafhi=material('04  幼叶 · Leaf tips','617354',.49)
steel=alloy('05  斜刃 · Forged edge','71726e',.333,.021,6.83,.37)
bevelmat=alloy('05  磨面 · Apex','b8b7b0',.235,.008,12,.165)
iron=alloy('05  乌铁 · Fuller','383a38',.375,.015,9,.43)
gun=alloy('05  护手 · Guard','282a29',.361,.013,12,.414)
leather=var(material('05  卷皮 · Napa','271e19',.462,.047),38,.006,.173,.132)
edgehide=var(material('05  皮边 · Seam','171413',.46),33,.004,.141,.08)
blackout=material('05  缝隙 · Oxide','141410',.728)
rocks=[var(material('06  岩石 · '+str(j+1),n,.608,.048),4.35,.079,.54,.126,6,.69) for j,n in enumerate(['52524e','62635d','4e4f4d','64635d','585952','72706b','393b39'])]
shale=var(material('06  岩层 · Strata','414440',.535,.135),12.5,.046,.4,.146,6,.65)
glacier=[]
for j,col in enumerate(['cff0ff','d8e8ff','cfe4fa','e6ecff','c3e6fa']):
 m=material('07  冰晶 · '+str(j+1),col,.092,.023,.906,IOR=1.332,Coat_Weight=.38,Coat_Roughness=.066)
 m.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(.28,.49,.76,1)
 m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.062
 t=m.node_tree
 bs=t.nodes.get('Principled BSDF')
 transparent=t.nodes.new('ShaderNodeBsdfTransparent');transparent.location=(113,491)
 transparent.inputs[0].default_value=(.975,.992,1,1)
 mixnode=t.nodes.new('ShaderNodeMixShader');mixnode.location=(493,302)
 t.links.new(bs.outputs[0],mixnode.inputs[1]);t.links.new(transparent.outputs[0],mixnode.inputs[2])
 t.nodes.get('Material Output').location=(720,360)
 t.links.new(mixnode.outputs[0],t.nodes.get('Material Output').inputs[0])
 fw=t.nodes.new('ShaderNodeLayerWeight');fw.location=(-387,795)
 fw.inputs[0].default_value=.366
 ramp=t.nodes.new('ShaderNodeMapRange');ramp.location=(73,848)
 for k,val in enumerate([0,1,[.683,.514,.437,.297,.547][j],.047]):
  ramp.inputs[k+1].default_value=val
 t.links.new(fw.outputs['Facing'],ramp.inputs[0]);t.links.new(ramp.outputs[0],mixnode.inputs[0])
 glacier.append(m)
frost=material('07  冰心 · Impact','cee8ff',.201,.067,.465,IOR=1.334,Emission_Color=(.27,.51,.89,1),Emission_Strength=.24)
bg=material('08  展台 · Seamless','d9d7ce',.79)
