"""Pack a viewer LOD, preserving each native pivot and every material split.
Position attributes use Blender precision (float32), including fine wirework.
"""
import sys,os,tempfile
import json, gzip,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
from build import make, b, layout
from check import set_variant,refresh,controls
def arr(src,attr,n,typ):
 v=np.empty((len(src),n),typ)
 src.foreach_get(attr,v.ravel())
 return v
def extract(o,d,results,axis):
 co=arr(d.vertices,'co',3,np.float32)
 trans=o.matrix_world.copy();trans.translation-=axis.matrix_world.translation
 co=co@np.array(trans.to_3x3(),np.float32).T+np.array(trans.translation,np.float32)
 assert np.max(np.abs(co))<7.999
 d.calc_loop_triangles()
 corners=arr(d.loop_triangles,'loops',3,np.int32)
 mats=arr(d.loop_triangles,'material_index',1,np.int32).ravel()
 ids=arr(d.loops,'vertex_index',1,np.int32).ravel()
 normals=arr(d.corner_normals,'vector',3,np.float32)
 n=np.clip(np.rint(normals*32767),-32767,32767).astype('<i2')
 # vertex index plus the split corner normal retains crisp faceted edges.
 sig=np.empty((len(ids),5),dtype='<u2')
 sig[:,:2]=ids.view('<u2').reshape(-1,2);sig[:,2:]=n.view('<u2')
 sig=sig.view('V10').ravel()
 color=d.color_attributes.get('Pigment')
 if color:
  assert color.domain=='POINT'
  colors=arr(color.data,'color',4,np.float32)[:,:3]
 for slot in np.unique(mats):
  mat=d.materials[slot]
  key=axis['control'],mat.name,bool(color)
  ix=corners[mats==slot].reshape(-1)
  _,first,tri=np.unique(sig[ix],return_index=True,return_inverse=True)
  chosen=ix[first];verts=ids[chosen]
  p=co[verts].astype('<f4');q=n[chosen]
  col=np.clip(np.rint(colors[verts]*255),0,255).astype(np.uint8) if color else None
  results[key].append((p,q,col,tri.reshape(-1).astype(np.uint32)))
def pack(dest):
 if os.getenv('MASTER'):
  b.ops.wm.open_mainfile(filepath=str(Path(os.environ['MASTER']).resolve()))
 else:
  make()
  # A reload lets Blender compile the visibility drivers exactly as it will
  # in the shipped master. Never bake the hidden tail into the other one.
  with tempfile.TemporaryDirectory() as folder:
   path=str(Path(folder)/"web.blend")
   b.ops.wm.save_as_mainfile(filepath=path,compress=False)
   b.ops.wm.open_mainfile(filepath=path)
 sc=b.context.scene;roots=controls();refresh()
 info={'format':2,'nodes':[],'groups':[],'views':{},'triangles':0,'vertices':0}
 for key,o in roots.items():
  if key=='studio':continue
  info['nodes'].append({'id':key,'title':o.name[7:],'parent':o.parent['control'] if o.parent else None,'offset':list(o.location)})
 for key,opt in layout.optics.items():
  w,h,cx,cy,scale,e,a=layout.studies[key]
  info['views'][key]=[a,e]
 results=defaultdict(list)
 for rounded in [False,True]:
  set_variant(roots,rounded);dg=b.context.evaluated_depsgraph_get()
  for ob in sc.objects:
   if ob.type!='MESH' or not ob.parent or ob.parent.get('control')=='studio' or ob.hide_viewport:continue
   if rounded!=(ob.parent['control']=='round'):continue
   evaluated=ob.evaluated_get(dg)
   extract(evaluated,evaluated.data,results,ob.parent)
 set_variant(roots,False)
 data=bytearray()
 def add(v):
  data.extend(bytes((-len(data))%4))
  off=len(data);data.extend(v.tobytes())
  return off
 for (group,matname,hascolor),arrays in results.items():
  mat=b.data.materials[matname]
  p=np.vstack([a[0] for a in arrays]);q=np.vstack([a[1] for a in arrays])
  offs=0;indices=[]
  for pos,_,_,indx in arrays:
   indices.append(indx+offs);offs+=len(pos)
  ind=np.concatenate(indices).astype('<u2' if len(p)<65536 else '<u4')
  assert np.max(ind)<len(p)
  # Store every bit of each position, transposing the bytes for compression.
  # No position quantisation at tiny face caps or jewellery details.
  codes=np.ascontiguousarray(p.astype('<f4')).view('<u4').reshape(-1,3)
  packed=np.bitwise_xor(codes,np.vstack([np.zeros((1,3),dtype=np.uint32),codes[:-1]]))
  packed=np.ascontiguousarray(packed.view('u1').reshape(-1,12).T)
  prop={'node':group,'name':matname,'count':len(p),'nindex':len(ind),'p':add(packed),'n':add(q),'i':add(ind),
   'color':list(mat.diffuse_color),'metalness':mat.metallic,'roughness':mat.roughness}
  if hascolor:prop['c']=add(np.vstack([a[2] for a in arrays]))
  info['triangles']+=len(ind)//3;info['vertices']+=len(p)
  info['groups'].append(prop)
 manifest=json.dumps(info,ensure_ascii=False,separators=(',',':')).encode('utf-8')
 manifest+=b' '*(-len(manifest)%4)
 content=struct.pack('<I',len(manifest))+manifest+data
 target=Path(dest).resolve()
 with open(target,'wb') as stream:
  stream.write(gzip.compress(content,compresslevel=6,mtime=0))
 print('Viewer',len(results),'groups',info['triangles'],'tris',target.stat().st_size,'bytes',flush=True)
if __name__=='__main__':pack(sys.argv[1])
