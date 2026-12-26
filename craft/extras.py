"""Additional stills of real scene objects. Nothing here changes the saved files."""
import bpy as b
import math
import numpy as np
from mathutils import Matrix as M,Vector as V
from check import refresh,set_variant,root
def extents(ctrl):
 refresh()
 pts=[]
 for o in ctrl.children_recursive:
  if o.type!='MESH' or o.hide_render:continue
  d=o.data
  p=np.empty((len(d.vertices),3),np.float32)
  d.vertices.foreach_get('co',p.ravel())
  pts.append(p@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation))
 p=np.concatenate(pts)
 return p.min(0),p.max(0)
def lighting(sc,dist):
 for ob in sc.objects:
  if ob.type!='LIGHT':continue
  if '后侧' in ob.name or '柔光箱' in ob.name:
   p=V((0,0,2.7));ob.location=p+(ob.location-p)*dist
   ob.data.size*=dist;ob.data.energy*=dist**2
  if '剑锋' in ob.name:ob.location.x-=3.55
  if '冰晶' in ob.name:ob.location.x+=3.5
def compose(sc,ct,key,camera):
 if key=='Assembly':
  lighting(sc,1.614)
  plan=[('blade',-.302,.129,.06),('figure',0,.172,.882),('shield',0,1.445,.054),('fx',0,.073,.762)]
  gap=.452;parts={}
  cursor=0
  for name,tilt,angle,z in plan:
   o=ct[name];o.rotation_euler=(0,tilt,angle)
   lo,hi=extents(o)
   o.location+=V((cursor-lo[0],-float((hi[1]+lo[1])*.5),z-lo[2]))
   parts[name]=(cursor,cursor+hi[0]-lo[0])
   cursor+=hi[0]-lo[0]+gap
  width=cursor-gap
  for name,*_ in plan:ct[name].location.x-=width/2
  ct['base'].location.x=sum(parts['figure'])/2-width/2+.287
  camera(sc,(0,0,3.49),width+1.7,8.98,0,.13)
  return 1792,round(1792*8.98/(width+1.7))
 if key=='Pommels':
  # Put two linked copies of the handle in the same lighting.
  for col in sc.collection.children:
   if col.get('control') not in ('blade','studio'):col.hide_render=True
  sword=ct['blade'];sword.rotation_euler=(0,-.3,0)
  refresh()
  pos=ct['diamond'].matrix_world.translation
  sword.location+=V((-.465,0,1.348))-pos;refresh()
  set_variant(ct,True)
  for o in list(sword.children_recursive):
   if o.type!='MESH' or o.hide_render:continue
   clone=b.data.objects.new('B · '+o.name,o.data)
   sc.collection.objects.link(clone)
   clone.matrix_world=o.matrix_world.copy();clone.location.x+=.93
   for m in o.modifiers:
    if m.type=='BEVEL':
     mod=clone.modifiers.new('Bevel','BEVEL');mod.width=m.width;mod.segments=m.segments
  set_variant(ct,False)
  camera(sc,(0,0,1.475),1.896,1.365,-.028,.072)
  return 1190,857
 if key=='Portrait':
  camera(sc,(-.468,-.23,2.777),2.848,2.702,-.203,.111)
  return 1134,1076
 if key=='Crown':
  camera(sc,(-.573,-.34,3.061),3.18,3.06,-.546,.868)
  return 1047,1008
 if key=='Wrist':
  camera(sc,(-1.42,-.523,1.558),1.277,1.595,-.304,.218)
  return 950,1187
 if key=='Shield':
  for col in sc.collection.children:
   if col.get('control') not in ('shield','studio'):col.hide_render=True
  camera(sc,(1.34,-.238,1.816),4.44,4.35,-1.42,.226)
  return 1190,1166
 raise ValueError(key)
