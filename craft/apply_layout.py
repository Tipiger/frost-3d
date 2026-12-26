"""Apply a Frost 04 browser layout to a copy of the high-resolution master.

Standalone example
    python craft/apply_layout.py Frost-layout.json Frost-adjusted.blend
Blender's Text Editor can also open this file and run it on an open Frost 04
project. Select the downloaded JSON in the file chooser and Save As afterwards.
"""
from math import isfinite
import json,sys
from pathlib import Path
import bpy as b
from mathutils import Quaternion,Vector
KEYS='figure head face hair flower veil torso swordarm guardarm legs blade shield fx base'.split()
def vector(a,n,limit):
 if not isinstance(a,list) or len(a)!=n or any(type(q) not in (int,float) or not isfinite(q) or abs(q)>limit for q in a):raise ValueError('布局参数无效')
 return tuple(a)
def quaternion(xyzw):
 x,y,z,w=vector(xyzw,4,1.0001)
 q=Quaternion((w,x,y,z))
 if abs(q.magnitude-1)>.002:raise ValueError('旋转参数无效')
 q.normalize();return q
def parse(file):
 src=Path(file)
 if src.stat().st_size>256000:raise ValueError('请使用本页导出的布局 JSON')
 data=json.loads(src.read_text(encoding='utf8'))
 if data.get('format')!='Frost-04' or data['state']['tip'] not in ['round','diamond']:raise ValueError('该文件并非霜誓第四版布局')
 actions={}
 for k in KEYS:
  op=data['transforms'][k]
  pos=vector(op['position'],3,120)
  q=quaternion(op['rotationXYZW'])
  scale=vector([op['scale']],1,10)[0]
  if not .01<=scale<=10 or type(op['visible']) is not bool:raise ValueError('比例或显隐参数无效')
  actions[k]=pos,q,scale,op['visible']
 camera=None
 if data.get('camera'):
  cc=data['camera'];pos=vector(cc['position'],3,10000);q=quaternion(cc['rotationXYZW'])
  zoom,aspect=vector([cc['zoom'],cc['aspect']],2,200)
  if zoom<=0 or not .05<=aspect<=20:raise ValueError('相机参数无效')
  camera=pos,q,zoom,aspect
 return actions,data['state']['tip']=='round',camera
def apply(spec):
 actions,cap,camera=spec
 sc=b.context.scene
 ctrls={o.get('control'):o for o in sc.objects if o.get('control')}
 if not all(k in ctrls for k in KEYS):raise ValueError('请先打开 Frost.blend 第四版总装')
 for key,(pos,q,s,visible) in actions.items():
  o=ctrls[key]
  o.location=pos;o.rotation_mode='XYZ';o.rotation_euler=q.to_euler('XYZ');o.scale=(s,)*3
  for col in o.users_collection:
   if col.get('control')==key:col.hide_viewport=not visible;col.hide_render=not visible
 blade=ctrls['blade'];blade['Round']=cap;blade.update_tag()
 if camera:
  p,q,z,a=camera
  o=sc.objects.get('CAM · Web')
  if not o:
   data=b.data.cameras.new('Web');o=b.data.objects.new('CAM · Web',data)
   sc.camera.users_collection[0].objects.link(o)
  o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=q
  o.data.type='ORTHO';o.data.ortho_scale=2*max(1,a)/z;o.data.clip_start=.005;o.data.clip_end=10000
  o.data.passepartout_alpha=1
  sc.camera=o
  sc.render.resolution_x=round(2200*min(1,a));sc.render.resolution_y=round(2200*min(1,1/a));sc.render.resolution_percentage=100
  o['尺寸']=[sc.render.resolution_x,sc.render.resolution_y]
  for screen in b.data.screens:
   for area in screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.camera=o
 sc.render.filepath='//Frost-adjusted.png'
 b.context.view_layer.update()
def standalone(args):
 if len(args) not in (2,3):raise SystemExit('python craft/apply_layout.py <layout.json> <new.blend> [Frost.blend]')
 src=Path(args[2]) if len(args)==3 else Path(__file__).resolve().parent.parent/'Frost.blend'
 target=Path(args[1]).resolve()
 if target.exists() or target.suffix!='.blend':raise SystemExit('请选择新的 .blend 文件名，以保留原工程。')
 spec=parse(args[0]);b.ops.wm.open_mainfile(filepath=str(src.resolve()))
 apply(spec);b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
 print(target)
def blender_ui():
 from bpy_extras.io_utils import ImportHelper
 class FROST_OT_apply_layout(b.types.Operator,ImportHelper):
  bl_idname='frost.read_layout'
  bl_label='载入霜誓布局'
  bl_options={'REGISTER','UNDO'}
  filename_ext='.json'
  filter_glob:b.props.StringProperty(default='*.json',options={'HIDDEN'})
  def execute(self,context):
   try:apply(parse(self.filepath))
   except (ValueError,KeyError,TypeError,OSError) as e:self.report({'ERROR'},str(e));return {'CANCELLED'}
   self.report({'INFO'},'布局已载入。请另存工程以保留原版。');return {'FINISHED'}
 old=getattr(b.types,'FROST_OT_apply_layout',None)
 if old:b.utils.unregister_class(old)
 b.utils.register_class(FROST_OT_apply_layout)
 b.ops.frost.read_layout('INVOKE_DEFAULT')
if __name__=='__main__':
 if b.app.background:standalone(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
 else:blender_ui()
