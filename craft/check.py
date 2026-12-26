"""Round-trip checks on the saved assembly, using the same API as Blender 4.5."""
import bpy as b
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter
import json,sys,numpy as np

PARTS=['figure','blade','shield','fx','base']
def refresh():
 b.context.view_layer.update()
def set_variant(controls,rounded,check=True):
 sword=controls['blade']
 sword['Round']=bool(rounded)
 sword.update_tag()
 refresh()
 if check:
  for key,target in [('diamond',bool(rounded)),('round',not rounded)]:
   for o in [controls[key]]+list(controls[key].children_recursive):
    assert o.hide_viewport==target and o.hide_render==target,(o.name,o.hide_viewport,o.hide_render,target)
    assert all(f.driver.is_valid for f in o.animation_data.drivers),o.name

def controls():
 return {ob.get('control'):ob for ob in b.context.scene.objects if ob.get('control')}
def root(ob):
 while ob.parent:ob=ob.parent
 return ob.get('control')
def check(filename,selected=None):
 path=Path(filename).resolve()
 b.ops.wm.open_mainfile(filepath=str(path),load_ui=True)
 refresh();scene=b.context.scene
 ctl=controls()
 parts=PARTS if selected is None else [selected]
 report={'file':path.name,'meshes':{},'pivots':{},'views':[], 'variants':[]}
 assert not any(im.source=='FILE' and not im.packed_file and im.filepath for im in b.data.images)
 assert len(b.data.libraries)==0
 assert scene.camera and scene.camera.data
 assert set(k for k in PARTS if k in ctl)==set(parts)
 report['views']=[o.name for o in scene.objects if o.type=='CAMERA']
 meshes=[o for o in scene.objects if o.type=='MESH' and not o.users_collection[0].name.startswith('06')]
 assert all(root(o) in parts for o in meshes)
 if 'blade' in ctl:
  assert not ctl['blade']['Round']
  for state in [False,True,False]:set_variant(ctl,state)
  report['variants']=['diamond','round']
 # Check all geometry is controlled by the right empty, including alternate parts.
 for part in parts:
  ctrl=ctl[part];assert ctrl.parent is None
  report['pivots'][part]=list(np.round(tuple(ctrl.location),5))
  report['meshes'][part]=len([o for o in meshes if root(o)==part])
  assert report['meshes'][part]>0
  for alt in ([False,True] if part=='blade' else [False]):
   if part=='blade':set_variant(ctl,alt)
   visible=[m for m in meshes if not m.hide_viewport]
   origin={o:o.matrix_world.copy() for o in visible}
   old=ctrl.matrix_basis.copy()
   Ctrl=ctrl.matrix_world.copy()
   ctrl.location+=V((.13,.29,.82));ctrl.rotation_euler.rotate_axis('Z',.63)
   ctrl.scale=(1.11,)*3
   refresh()
   tr=ctrl.matrix_world@Ctrl.inverted()
   for o in visible:
    expect=(tr@origin[o]) if root(o)==part else origin[o]
    assert np.max(np.abs(np.array(o.matrix_world)-np.array(expect)))<.00001,(part,o.name)
   ctrl.matrix_basis=old
   refresh()
  if part=='blade':set_variant(ctl,False)
 if 'figure' in ctl and 'blade' in ctl:
  face=next(o for o in meshes if o.name.startswith('面雕'))
  e=face.evaluated_get(b.context.evaluated_depsgraph_get())
  tree=BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[p.vertices[:] for p in e.data.polygons])
  a=ctl['blade'].location.copy()
  tip=V(next(o for o in meshes if o.name.startswith('剑身'))['剑尖'])
  p=tree.ray_cast(a,tip-a)[0];q=tree.ray_cast(tip,a-tip)[0]
  assert p and q and (q-p).length>1.5
  report['sword_in_head']={'entry':list(p),'exit':list(q),'length':(q-p).length}
 report['scene']=scene.statistics(b.context.view_layer)
 report['bytes']=path.stat().st_size
 return report
if __name__=='__main__':print(json.dumps(check(*sys.argv[1:]),ensure_ascii=False,indent=2))
