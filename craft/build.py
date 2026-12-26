"""Run with bpy 4.5 in a clean process. Standard library, bpy, numpy."""
import sys,os
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from core import *
import layout,scene
import palette as P
st=time.perf_counter()
plan=['portrait','costume','locks','headpiece','blade','rampart','rime','plinth']
def make():
 layout.init()
 for mod in plan:
  if Path(BASE/mod).with_suffix('.py').exists() and (not os.getenv('ONLY') or mod in os.getenv('ONLY').split(',')):
   __import__(mod).create()
   print('Constructed',mod,round(time.perf_counter()-st,2),flush=True)
 scene.studio()
 for o in b.context.selected_objects:o.select_set(False)
 roots['figure'].select_set(True);b.context.view_layer.objects.active=roots['figure']
 for screen in b.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.region_3d.view_perspective='CAMERA'
    v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True
    v.overlay.show_overlays=False;v.region_3d.view_camera_zoom=6
 b.context.view_layer.update()
 print('Stats',sc.statistics(b.context.view_layer),flush=True)
if __name__=='__main__':
 make()
 if os.getenv('SAVE'):b.ops.wm.save_as_mainfile(filepath=str(Path(os.getenv('SAVE')).resolve()),compress=True)
 if os.getenv('RENDER'):
  for view in os.getenv('RENDER').split(','):
   scene.render(view,float(os.getenv('SCALE','.55')),int(os.getenv('SAMPLES','6')))
