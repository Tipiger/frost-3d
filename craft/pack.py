"""Self-contained .blend assembly and independently openable component projects."""
import os,sys,json,math
from pathlib import Path
import bpy as b
from mathutils import Vector as V, Matrix as M
import numpy as np
from check import controls,refresh,root,check,PARTS
STEMS={'figure':'01-Figure','blade':'02-Sword','shield':'03-Shield','fx':'04-Ice','base':'05-Base'}
# azimuth / elevation / portrait or landscape image size
VIEWS={'figure':(-.19,.134,1600,1760),'blade':(-.122,.096,1280,2192),
       'shield':(-1.544,.184,1600,1700),'fx':(.092,.142,1550,1750),'base':(-.289,.731,1880,1430)}
def note(key='all'):
 t=b.data.texts.get('霜誓 · 操作说明') or b.data.texts.new('霜誓 · 操作说明')
 t.clear()
 t.write('霜誓   /   FROST     04\n\n')
 if key=='all':
  t.write('角色、剑、盾、冰晶和地台在五个同级集合中。选择带 CTRL 的同名空物体，用 G / R / S 整组操作。\n头、表情、花冠、发束、头纱、衣裙、双臂和腿足还有各自的子控制器。不同组件没有自动联动。\n剑与头部的贯穿是刻意保留的造型。\n\n')
 else:
  t.write('本文件单独保存 '+STEMS[key]+'。保留总装坐标与枢轴。追加时选同名编号的 Collection，无需追加 06 摄影与灯光。\n')
 if key in ('all','blade'):
  t.write('选中 CTRL · 02  贯穿大剑，在物体属性 → 自定义属性中勾选 Round 切换剑尾。\n关闭为棱锥，打开为圆帽。两种剑尾互斥显示。\n')
 t.write('\n比例以地台直径约 4.54 个场景单位为基准。没有实物尺寸依据。\n静态雕像，保留可修改网格与修改器。头纱是双面单层薄布，各零件未作打印布尔并集。\n')
 t.use_fake_user=True
def prep():
 sc=b.context.scene;sc.name='霜誓  ·  Frost 04'
 sc.frame_start=sc.frame_end=1
 sc.render.filepath='//Frost.png'
 sc.render.resolution_percentage=160
 sc.cycles.samples=96;sc.cycles.adaptive_threshold=.013
 sc['版本']='04   /   姿态与分件'
 sc['剑尾']='CTRL · 02  贯穿大剑 → 自定义属性 → Round'
 sc['说明']='组件各自独立。人物握点不绑定武器，头部与剑的相交为设计要求。'
 sc.unit_settings.system='NONE'
 for c in b.data.collections:
  for o in c.objects:
   if 'control' in o:c['control']=o['control'];break
 for o in b.data.objects:
  if o.type=='CAMERA':o.hide_select=False
 note()
 refresh()
def center_part(key):
 scene=b.context.scene
 ctrl=controls()[key]
 az,el,w,h=VIEWS[key]
 x=V((math.cos(az),math.sin(az),0));z=V((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)));y=z.cross(x)
 axes=M((x,y,z))
 dg=b.context.evaluated_depsgraph_get()
 lo=[];hi=[]
 for o in ctrl.children_recursive:
  if o.type!='MESH':continue
  d=o.evaluated_get(dg).data
  ar=np.empty((len(d.vertices),3),dtype=np.float32)
  d.vertices.foreach_get('co',ar.ravel())
  P=(ar@np.asarray(o.matrix_world.to_3x3()).T+np.asarray(o.matrix_world.translation))@np.asarray(axes).T
  lo.append(P.min(0));hi.append(P.max(0))
 lo=np.min(lo,axis=0);hi=np.max(hi,axis=0)
 cx,cy,cz=(lo+hi)*.5;W,H,_=hi-lo
 camera=scene.camera;data=camera.data
 data.type='ORTHO';data.ortho_scale=1.148*max(W/w,H/h)*max(w,h)
 data.shift_x=0;data.shift_y=0;camera.location=cx*x+cy*y+(cz+32)*z
 camera.rotation_euler=axes.transposed().to_euler();camera.name='CAM · '+STEMS[key]
 camera['尺寸']=[w,h]
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
 scene.render.filepath='//'+STEMS[key]+'.png'
 if key in ('blade','fx','figure'):
  floor=b.data.objects.get('无缝影棚');floor.location.z=.25
 for obj in b.context.selected_objects:obj.select_set(False)
 ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
 scene.name='霜誓  ·  '+STEMS[key]
 if key!='blade':del scene['剑尾']
 scene['说明']='保留总装坐标，仅包含本件与摄影棚。'
 note(key)
 for screen in b.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active;sp.camera=camera
    sp.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
    sp.region_3d.view_distance=max(W,H)*1.25
    sp.region_3d.view_location=cx*x+cy*y+cz*z
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=5
 refresh()
def split(main,key,target):
 b.ops.wm.open_mainfile(filepath=str(main))
 sc=b.context.scene
 for col in list(sc.collection.children):
  if col.get('control') not in [key,'studio']:
   sc.collection.children.unlink(col)
 for obj in list(sc.objects):
  if obj.type=='CAMERA' and obj!=sc.camera:b.data.objects.remove(obj,do_unlink=True)
 b.data.orphans_purge(do_recursive=True)
 refresh()
 center_part(key)
 b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
def deliver(folder):
 folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
 main=folder/'Frost.blend'
 if not os.getenv('PACK_ONLY'):
  from build import make
  make();prep()
  b.ops.wm.save_as_mainfile(filepath=str(main),compress=True)
 results={'main':check(main)}
 path=folder/'Parts';path.mkdir(exist_ok=True)
 for key in PARTS:
  dest=path/(STEMS[key]+'.blend')
  split(main,key,dest)
  report=check(dest,key)
  assert abs(report['bytes'])>1000
  assert report['meshes'][key]==results['main']['meshes'][key]
  assert report['pivots'][key]==results['main']['pivots'][key]
  results[key]=report
  print('Verified',key,report['meshes'],report['bytes'],flush=True)
 (folder/'report.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=='__main__':deliver(sys.argv[1] if len(sys.argv)>1 else 'deliver')
