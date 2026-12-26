"""Continuous editable anatomy using surface nets over smoothly joined fields."""
from core import *
import palette as P
class Sculpt:
 def __init__(self,lo,hi,unit):
  dx=unit*(1 if high else 1.55 if draft else 2.2)
  self.voxel=dx
  self.axes=[np.arange(a,z+dx,dx,dtype=np.float32) for a,z in zip(lo,hi)]
  self.xyz=np.ix_(*self.axes)
  self.val=np.full([len(a) for a in self.axes],100,np.float32)
 def fuse(self,box,vals,smooth):
  orig=self.val[box]
  if smooth>0:
   h=np.maximum(smooth-np.abs(vals-orig),0)
   self.val[box]=np.minimum(orig,vals)-.25/smooth*h*h
  else:self.val[box]=np.minimum(orig,vals)
 def region(self,lo,hi):
  sel=tuple(slice(max(0,np.searchsorted(a,x)-1),np.searchsorted(a,z)+1) for a,x,z in zip(self.axes,lo,hi))
  return sel,np.ix_(*[ax[j] for ax,j in zip(self.axes,sel)])
 def ell(self,center,r,smooth,orientation=None):
  center=V(center);v=np.asarray(center);h=np.array(orientation if orientation is not None else M.Identity(3))
  ext=np.abs(h)@np.asarray(r)+smooth+2*self.voxel
  idx,ar=self.region(v-ext,v+ext)
  coords=[u-c for u,c in zip(ar,v)]
  out=np.zeros(self.val[idx].shape,np.float32)
  for j in range(3):
   out+=(sum(x*wt for x,wt in zip(coords,h[:,j]))/r[j])**2
  self.fuse(idx,(np.sqrt(out)-1)*min(r),smooth)
 def trail(self,ps,rs,smooth):
  ps=list(map(V,ps))
  rad=np.array(rs);ar=np.array(ps);off=max(rs)+smooth+self.voxel*2
  ix,xyz=self.region(ar.min(axis=0)-off,ar.max(axis=0)+off)
  values=np.full(self.val[ix].shape,100,np.float32)
  for k,(p,q) in enumerate(zip(ps,ps[1:])):
   v=q-p
   t=np.clip(sum((c-u)*d for c,u,d in zip(xyz,p,v))/max(v.length_squared,1e-7),0,1)
   f=np.sqrt(sum((c-u-t*d)**2 for c,u,d in zip(xyz,p,v)))-rs[k]*(1-t)-rs[k+1]*t
   np.minimum(f,values,out=values)
  self.fuse(ix,values,smooth)
 def surface(self,name,mat,transform,floor=None):
  val=self.val;neg=val<0
  assert all(not np.take(neg,[0,-1],axis=j).any() for j in range(3)),name+' crosses field limits'
  # Remove checkerboard ambiguities on shared voxel faces, preserving
  # the four-finger grooves and preventing non-manifold edges.
  for _ in range(12):
   edited=0
   for k in range(3):
    face=np.moveaxis(neg,k,0);field=np.moveaxis(val,k,0)
    a,c=face[:,:-1,:-1],face[:,1:,1:]
    d,e=face[:,1:,:-1],face[:,:-1,1:]
    bad=np.stack(np.nonzero((a==c)&(d==e)&(a!=d)),axis=-1)
    for j,u,v in bad:
     region=field[j,u:u+2,v:v+2]
     p,q=np.unravel_index(np.abs(region).argmin(),(2,2))
     region[p,q]=self.voxel*(.09 if region[p,q]<0 else -.09)
     edited+=1
    if len(bad):neg=val<0
   if not edited:break
  # Each edge crossing contributes one point to its four incident voxels.
  qs=[];pc=[]
  for k in range(3):
   current=[slice(None)]*3;current[k]=slice(None,-1)
   starts=np.column_stack(np.nonzero(np.diff(neg,axis=k)))
   normals=np.eye(3,dtype=int)
   a=starts;b=a+normals[k]
   u=val[tuple(a.T)];v=val[tuple(b.T)]
   crossings=a+normals[k]*(u/(u-v))[:,None]
   du=normals[(k+1)%3];dv=normals[(k+2)%3]
   quad=np.stack([a-du-dv,a-dv,a,a-du],axis=1)
   quad[u>=0]=quad[u>=0,::-1]
   qs.append(np.ravel_multi_index(quad.reshape(-1,3).T,neg.shape))
   pc.append(np.repeat(crossings,4,axis=0))
  ids,indices,cnt=np.unique(np.concatenate(qs),return_inverse=True,return_counts=True)
  vals=np.concatenate(pc)
  p=np.stack([np.bincount(indices,weights=vals[:,k])/cnt for k in range(3)],axis=1)
  p=np.array([a[0] for a in self.axes])+p*self.voxel
  f=indices.reshape(-1,4)
  # Low-pass the grid only at the sub-pore scale.
  js=np.roll(f,1,axis=1).reshape(-1)
  for step in [.48,.43,.35,-.16]:
   target=np.stack([np.bincount(indices,weights=p[js,k])/cnt for k in range(3)],axis=1)
   p+=(target-p)*step
  if floor is not None:p[:,2]=np.maximum(p[:,2],floor)
  verts=[transform(V(q)) for q in p]
  return mesh(name,verts,f.tolist(),mat)
def foot(d):
 # Local frame points forward along -Y. The big toe is medial.
 origin=V((-1.213,.135,.0) if d<0 else (.492,.086,0))
 footM=rot(0,0,.066 if d<0 else .942)
 def local(x,y,z):return footM.transposed()@V((x,y,z))
 f=Sculpt((-.924,-.782,-.13),(.978,.863,1.6),.0108)
 f.ell((0,.019,.095),(.142,.164,.128),.059)
 f.ell((0,-.109,.123),(.155,.205,.113),.071,rot(-.16,0,0))
 f.ell((.012*d,-.231,.076),(.188,.132,.087),.039)
 f.ell((-.006*d,-.022,.241),(.139,.145,.193),.078)
 for j in range(5):
  s=[.052,.046,.041,.039,.034][j]
  x=[-.137,-.05,.027,.098,.158][j]*d
  y=[-.423,-.414,-.404,-.388,-.352][j]
  f.ell((x,y+.046,.062-.0054*j),(s,.119-j*.007,s*1.285),.009,rot(.058,0,.11*d))
 # A slanted calf grows smoothly out of the heel.
 pts=[V((0,.032,.188)),local(-.086*d,0,.346),local(-.192*d,-.056,.51),local(-.356*d,-.089,.682),local(-.593*d,-.107,.89),local(-.693*d,-.115,1.018)]
 f.trail(sample(pts,13),[spline([.136,.154,.185,.19,.163,.123],k/13) for k in range(14)],.061)
 return f.surface(('展步足' if d>0 else '支撑足')+' · 胫 / 踝 / 趾',P.skin,lambda p:origin+footM@p,-.006)
def fist(d):
 from layout import A,SH,U,B,D,N,T,K
 # In the hand frame the shaft is Z. The knuckles run from
 # the inner palm around the handle. Thumb opposes the outer fingers.
 if d<0:
  origin=A;mat=basis(U,B,D)
 else:
  origin=SH;mat=basis(N,T,K)
 a=Sculpt((-.443,-.38,-.315),(.432,.389,.341),.0054)
 if d<0:
  a.ell((.013,.119,-.022),(.153,.101,.156),.055)
  a.ell((.096,.125,-.067),(.114,.119,.128),.042)
  for i in range(4):
   z=.112-.077*i
   r=.0458-i*.0013
   path=[(-.081,.132,z-.019),(-.125,.056,z-.024),(-.125,-.061,z-.02),(-.076,-.123,z-.01),(.061-i*.011,-.135,z+.012)]
   a.trail(sample(path,10),[r*(1.07-.119*j/10) for j in range(11)],.009)
  a.trail(sample([(.057,.133,-.059),(.142,.095,.013),(.166,.03,.056),(.153,-.059,.072),(.115,-.107,.048)],10),[.077-.022*j/10 for j in range(11)],.028)
 else:
  a.ell((-.107,.037,0),(.105,.122,.156),.046)
  a.ell((-.036,.119,-.001),(.098,.067,.145),.049)
  a.ell((-.148,.032,-.012),(.127,.109,.127),.042)
  for i in range(4):
   z=.115-.078*i
   r=.045-i*.001
   path=[(-.115,-.037,z),(-.082,-.102,z-.008),(.035,-.114,z-.008),(.092,-.06,z),(.106,.024,z+.008),(.08,.083,z+.001),(.015,.127,z-.008)]
   a.trail(sample(path,12),[r*(1.028-.105*j/12) for j in range(13)],.008)
  a.trail(sample([(-.145,-.011,.027),(-.144,-.071,.101),(-.114,-.119,.146),(-.071,-.128,.142),(-.042,-.133,.084)],9),[.063-j*.0018 for j in range(10)],.02)
 return a.surface('持剑手 · 拇指与四指' if d<0 else '架盾手 · 拇指与四指',P.palm,lambda p:origin+mat@p)
