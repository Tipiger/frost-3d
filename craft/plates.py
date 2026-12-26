"""Cycles studio photographs of the editable meshes. Always reopen the master."""
from pathlib import Path
from math import cos,sin,pi
import bpy as b
from mathutils import Vector as V,Matrix as M
import numpy as np,sys,os,time
from check import controls,root,refresh,set_variant
ASSEMBLY=Path(os.getenv('PROJECT','Frost.blend')).resolve()
OUTPUT=Path(os.getenv('OUTPUT',ASSEMBLY.parent)).resolve()
NS=int(os.getenv('SAMPLES','80'))
FACTOR=float(os.getenv('SCALE','1.63'))
def open_model():
 b.ops.wm.open_mainfile(filepath=str(ASSEMBLY),load_ui=True)
 scene=b.context.scene
 scene.render.threads_mode='FIXED';scene.render.threads=int(os.getenv('WORKERS','9'))
 scene.cycles.samples=NS;scene.cycles.max_bounces=14
 scene.cycles.adaptive_threshold=.0125
 scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True
 scene.render.resolution_percentage=100
 scene.render.image_settings.color_depth='8'
 scene.render.image_settings.file_format='PNG'
 scene.render.image_settings.color_mode='RGB'
 return scene
def camera(sc,center,wl,hw,az=0,el=.146):
 cam=sc.camera
 x=V((cos(az),sin(az),0));z=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 cam.rotation_euler=M((x,z.cross(x),z)).transposed().to_euler()
 cam.location=V(center)+z*30
 cam.data.type='ORTHO';cam.data.ortho_scale=max(wl,hw)
 cam.data.shift_x=cam.data.shift_y=0
 return cam
def standard(sc,key):
 cam=b.data.objects['CAM · '+key]
 sc.camera=cam
 w,h=cam['尺寸']
 return w,h
def clay(sc):
 # A warm neutral clay, with slightly darker inlays so the expression reads.
 mats={}
 def matte(name,rgb):
  m=b.data.materials.new(name);m.use_nodes=True
  p=m.node_tree.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.618
  p.inputs['Base Color'].default_value=(*rgb,1)
  return m
 warm=matte('陶土',(.53,.503,.47));pupil=matte('深泥',(.188,.177,.16));stone=matte('灰泥',(.306,.302,.296))
 for o in sc.objects:
  if o.type!='MESH' or '无缝' in o.name or o.name.startswith('薄纱'):continue
  for idx,slot in enumerate(o.data.materials):
   if slot is None:continue
   n=slot.name
   m=pupil if any(s in n for s in ['墨瞳','口腔','眉 ·']) else stone if root(o) in ['base','shield'] else warm
   o.data.materials[idx]=m
def shot(key):
 sc=open_model();ct=controls()
 name=key
 if key in ['Front','Hero','Side','Top','Back','Clay']:
  if key=='Side':set_variant(ct,True)
  if key=='Front':name='Frost'
  if key=='Clay':
   clay(sc);w,h=standard(sc,'Hero')
  else:w,h=standard(sc,key)
 else:
  from extras import compose
  w,h=compose(sc,ct,key,camera)
 sc.render.resolution_x=round(FACTOR*w);sc.render.resolution_y=round(FACTOR*h)
 sc.render.filepath=str(OUTPUT/(name+'.png'))
 print('Plate',name,sc.render.resolution_x,sc.render.resolution_y,flush=True)
 b.ops.render.render(write_still=True)
if __name__=='__main__':
 OUTPUT.mkdir(exist_ok=True,parents=True)
 for key in sys.argv[1:]:shot(key)
