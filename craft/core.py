"""Construction tools. Geometry is authored in stage coordinates, then rebased
on named pivots. All units are relative to the 4.52-unit cobbled plinth."""
from math import *
import os,sys,random,time,math
from pathlib import Path
from types import SimpleNamespace
import bpy as b
from mathutils import Vector as V, Matrix as M, Euler, Quaternion
import numpy as np
from mathutils.geometry import tessellate_polygon
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
b.context.preferences.filepaths.save_version=0
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
ZERO=V((0,0,0))
quality=os.getenv('QUALITY','preview')
draft=quality=='preview'
lite=quality=='lite'
high=quality=='final'
def steps(n,low=4):
 return max(low,round(n*(.48 if lite else .67 if draft else 1)))
def angles(n,close=False):return [tau*i/n for i in range(n+int(close))]
def clamp(x,a=0,z=1):return min(z,max(a,x))
def mix(a,b,t):return (1-t)*a+t*b
def blend(t):
 t=clamp(t);return t*t*(3-2*t)
def gauss(t):return exp(-t*t)
def basis(x,y,z):return M((x,y,z)).transposed()
def rot(a,b,c):return Euler((a,b,c),'XYZ').to_matrix()
def unit(x):return V(x).normalized()
def side(a):return X*cos(a)+Y*sin(a)
def sq(x,k):return copysign(abs(x)**k,x)
def perc(i,n):return i/(n-1)
def bez(p,t):
 v=list(p)
 while len(v)>1:v=[mix(a,c,t) for a,c in zip(v,v[1:])]
 return v[0]
def spline(p,t,closed=False):
 # Catmull-Rom interpolating curve
 n=len(p);i0=t*(n if closed else n-1);i=int(floor(i0));r=i0-i
 a,c,d,e=[p[j%n if closed else min(n-1,max(j,0))] for j in (i-1,i,i+1,i+2)]
 return c+((d-a)+((a*2-c*5+d*4-e)+(c*3-a-d*3+e)*r)*r)*(.5*r)
def sample(pts,n,closed=False):
 pts=[V(p) for p in pts]
 return [spline(pts,j/n,closed) for j in range(n+int(not closed))]
def spaced(ps,n,closed=False):
 ps=list(map(V,ps))
 if closed:ps=ps+[ps[0]]
 ar=np.array([list(p) for p in ps])
 lens=np.r_[0,np.linalg.norm(np.diff(ar,axis=0),axis=1).cumsum()]
 u=np.linspace(0,lens[-1],n+int(not closed),endpoint=not closed)
 return [V(v) for v in np.stack([np.interp(u,lens,a) for a in ar.T],1)]
def section(w,hint=Y):
 w=unit(w)
 u=hint.cross(w)
 if u.length<1e-5:u=(Z if abs(w.z)<.8 else Y).cross(w)
 u.normalize();return u,w.cross(u),w

collections={}; roots={}; anchors={}; store={}
GROUP=None; PARENT=None
def collection(key,name,parent=None,color=None):
 global GROUP
 col=b.data.collections.new(name)
 (collections[parent] if parent else sc.collection).children.link(col)
 if color:col.color_tag='COLOR_%02d'%color
 collections[key]=col;GROUP=col
 return col
def activate(key,control=None):
 global GROUP,PARENT
 GROUP=collections[key];PARENT=roots[control or key]
def parent_obj(o,parent,center):
 if parent is not None:
  o.parent=parent;o.location=V(center)-anchors[parent.name]
 else:o.location=center
 return o
def control(key,name,center,parent=None,kind='PLAIN_AXES',size=.23,role=None):
 global PARENT
 o=b.data.objects.new(name,None)
 GROUP.objects.link(o)
 parent_obj(o,roots.get(parent),center)
 o.empty_display_type=kind;o.empty_display_size=size;o.show_in_front=True
 o['control']=key
 if role:o['用途']=role
 anchors[o.name]=V(center);roots[key]=o;PARENT=o
 return o
def part(key,title,center,parent=None,color=None,kind='PLAIN_AXES',size=.23,role=None):
 collection(key,title,parent,color)
 return control(key,'CTRL · '+title,center,parent,kind,size,role)
def mesh(name,vs,faces,mat,smooth=True,bevel=0,center=None,rev=False):
 if center is None:
  ar=np.asarray(vs,dtype=np.float32)
  center=V((ar.min(axis=0)+ar.max(axis=0))*.5)
 else: center=V(center);ar=np.asarray(vs,dtype=np.float32)
 ar-=np.array(center,dtype=np.float32)
 d=b.data.meshes.new(name)
 if rev:faces=[tuple(reversed(f)) for f in faces]
 d.from_pydata(ar.tolist(),[],faces);d.update()
 if mat is not None:d.materials.append(mat)
 if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
 o=b.data.objects.new(name,d);GROUP.objects.link(o)
 parent_obj(o,PARENT,center)
 if bevel:
  mod=o.modifiers.new('圆角 · Bevel','BEVEL');mod.width=bevel;mod.segments=steps(4,2);mod.harden_normals=True
 return o
def skin_faces(l,n,wrap=True,seal=False,cap=False):
 f=[]
 for j in range(n if seal else n-1):
  row=j*l;nxt=((j+1)%n)*l
  f.extend((row+i,row+(i+1)%l,nxt+(i+1)%l,nxt+i) for i in range(l-int(not wrap)))
 if cap:
  f+=[tuple(range(l-1,-1,-1)),tuple(range(l*(n-1),l*n))]
 return f
def disk(vs,faces,start,n,reverse,colors=None):
 # Replace a high-valence end pole with a regular quad disk. Rings in
 # square parameter space map by arclength to the existing boundary.
 assert n%4==0
 degree=n//4
 vindex={}
 for k in range(degree):
  for side,coordinate in enumerate([(k,0),(degree,k),(degree-k,degree),(0,degree-k)]):
   vindex[coordinate]=start+degree*side+k
 rim=vs[start:start+n]
 centre=sum(rim,V((0.,0.,0.)))/n
 if colors is not None:
  cr=np.asarray(colors[start:start+n]);centroid=np.mean(cr,axis=0)
 for j in range(1,degree):
  for i in range(1,degree):
   x=2*i/degree-1;y=2*j/degree-1;r=max(abs(x),abs(y))
   if r<1e-7:t=0.
   elif -y>=abs(x):t=.125*(x/r+1)
   elif x>=abs(y):t=.25+.125*(y/r+1)
   elif y>=abs(x):t=.5+.125*(1-x/r)
   else:t=.75+.125*(1-y/r)
   vindex[i,j]=len(vs)
   vs.append(mix(centre,spline(rim,t,True),r))
   if colors is not None:colors.append(mix(centroid,spline(cr,t,True),r))
 for j in range(degree):
  for i in range(degree):
   q=(vindex[i,j],vindex[i+1,j],vindex[i+1,j+1],vindex[i,j+1])
   faces.append(q[::-1] if reverse else q)
def grid(name,rows,mat,wrap=True,seal=False,cap=False,smooth=True,bevel=0,rev=False,center=None,quadcaps=False):
 n=len(rows);l=len(rows[0])
 vs=[v for row in rows for v in row];f=skin_faces(l,n,wrap,seal,cap and not quadcaps)
 if quadcaps:
  disk(vs,f,0,l,True);disk(vs,f,l*(n-1),l,False)
 return mesh(name,vs,f,mat,smooth,bevel,center,rev)
def solid(o,width,offset=-1):
 a=o.modifiers.new('实体厚度','SOLIDIFY');a.thickness=width;a.offset=offset;a.use_rim=True
 return o
def sub(o,level=1):
 a=o.modifiers.new('细分曲面','SUBSURF');a.levels=level;a.render_levels=level
 return o
def color_attr(obj,colors):
 ar=np.asarray(colors,dtype=np.float32)
 if ar.shape[1]==3:ar=np.concatenate([ar,np.ones((ar.shape[0],1),np.float32)],axis=1)
 a=obj.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',ar.flatten());return a
def assign(o,m,idx):
 d=o.data
 if m.name not in d.materials:d.materials.append(m)
 i=d.materials.find(m.name)
 for n in idx:d.polygons[n].material_index=i
def ball(name,center,r,mat,orientation=None,n=28,deform=None):
 # Pole fans avoid coincident degenerate quads at the poles.
 n=steps(n,8);p=max(4,n//2)
 if isinstance(r,(int,float)):r=(r,r,r)
 h=M.Identity(3) if orientation is None else orientation
 if not isinstance(h,M):h=rot(*h)
 center=V(center)
 def pt(x,y,z):
  m=V((r[0]*x,r[1]*y,r[2]*z))
  return center+h@(deform(m) if deform else m)
 vs=[]
 for i in range(1,p):
  t=pi*i/p;vs.extend(pt(sin(t)*cos(a),sin(t)*sin(a),-cos(t)) for a in angles(n))
 f=skin_faces(n,p-1)
 L=len(vs);vs.extend([pt(0,0,-1),pt(0,0,1)])
 for j in range(n):
  f.extend([(L,(j+1)%n,j),(L+1,L-n+j,L-n+(j+1)%n)])
 return mesh(name,vs,f,mat,center=center)
def tube_rows(ps,r,n,flat=1,hint=Y,closed=False,ridge=0,twist=0,phase=0):
 ps=list(map(V,ps));l=len(ps)
 if isinstance(r,(int,float)):r=[r]*l
 rows=[];last=None
 for j,p in enumerate(ps):
  t=j/(l-int(not closed))
  w=unit(ps[(j+1)%l if closed else min(l-1,j+1)]-ps[j-1 if closed else max(j-1,0)])
  if hint is None and last is not None:
   u=unit(last-w*w.dot(last));v=w.cross(u)
  else:u,v,_=section(w,(hint(t) if callable(hint) else hint) or Y)
  last=u
  rad=r(t) if callable(r) else r[j]
  ratio=flat(t) if callable(flat) else flat
  rows.append([p+rad*(cos(a+phase+t*twist)*u+sin(a+phase+t*twist)*ratio*v)*(1+ridge*cos(8*a)) for a in angles(n)])
 return rows
def tube(name,ps,r,mat,n=12,flat=1,hint=Y,closed=False,ridge=0,twist=0,smooth=True,phase=0,exact=False):
 rows=tube_rows(ps,r,n if exact else steps(n,5),flat,hint,closed,ridge,twist,phase)
 return grid(name,rows,mat,seal=closed,cap=not closed,smooth=smooth)
def wire(name,ps,r,mat,n=10,res=32,**kwargs):
 ps=sample(ps,steps(res,7))
 if type(r)==list:
  radii=r;r=[max(.00045,spline(radii,k/(len(ps)-1))) for k in range(len(ps))]
 return tube(name,ps,r,mat,n,**kwargs)
def ring(name,p,u,v,r,mat,n=48,sides=10):
 return tube(name,[V(p)+u*cos(a)+v*sin(a) for a in angles(steps(n,10))],r,mat,sides,hint=u.cross(v).normalized(),closed=True)
def lathe(name,p,axis,profile,mat,n=40,phase=0,ref=Y,smooth=True,bevel=0):
 u,v,w=section(axis,ref)
 return grid(name,[[V(p)+z*w+r*(cos(a+phase)*u+sin(a+phase)*v) for a in angles(steps(n,8))] for z,r in profile],mat,cap=True,smooth=smooth,bevel=bevel,center=p)
def slab(name,points,p,u,v,w,r,mat,bevel=.01):
 return grid(name,[[V(p)+x*u+y*v+r*w*t for x,y in points] for t in [-1,1]],mat,cap=True,smooth=False,bevel=bevel,center=p,rev=u.cross(v).dot(w)<0)
def consolidate(name,obs,center=None):
 # Batch same-material minute ornaments into a coherent, editable mesh.
 if not obs:return None
 mat=obs[0].data.materials[0];vs=[];fs=[];par=anchors[PARENT.name]
 for o in obs:
  assert o.parent==PARENT and o.data.materials[0]==mat and len(o.modifiers)==0
  d=o.data;off=len(vs);c=par+o.location
  vs.extend(c+v.co for v in d.vertices)
  fs.extend([tuple(i+off for i in f.vertices) for f in d.polygons])
  b.data.objects.remove(o,do_unlink=True)
  if not d.users:b.data.meshes.remove(d)
 return mesh(name,vs,fs,mat,center=center)
class Batch:
 """Combined wires in one editable object, used for lace, chains etc."""
 def __init__(self,name,mat):
  self.name=name;self.mat=mat;self.v=[];self.f=[]
 def add(self,rows,loop=False,cap=True,wrap=True,rev=False):
  base=len(self.v);n=len(rows);l=len(rows[0])
  self.v.extend(p for row in rows for p in row)
  self.f.extend(tuple(base+i for i in (reversed(f) if rev else f)) for f in skin_faces(l,n,wrap,loop,not loop and cap))
 def line(self,ps,r,n=8,hint=None,loop=False,flat=1):
  self.add(tube_rows(ps,r,steps(n,5),flat=flat,hint=hint,closed=loop),loop)
 def ellipse(self,p,u,v,r,n=24,sides=8):
  self.line([p+u*cos(a)+v*sin(a) for a in angles(steps(n,9))],r,sides,u.cross(v).normalized(),True)
 def finish(self,center=None,smooth=True):
  if not self.v:return None
  return mesh(self.name,self.v,self.f,self.mat,smooth,center=center)
