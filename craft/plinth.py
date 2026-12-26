"""Irregular limestone paving clipped to a circular plinth with real seams."""
from core import *
from stone import grain,val
import palette as P
def poly_cut(poly,s,n):
 result=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da=(a-s).dot(n);db=(b-s).dot(n)
  if da<=0:result.append(a)
  if (da>0)!=(db>0):result.append(mix(a,b,da/(da-db)))
 return result
def tile(j,poly,seed,ma):
 # Use rings inset from a polygon, not a stack of cylinders. Match the
 # elevation of the central cobbles under the feet and the heel of the shield.
 mid=sum(poly,V((0,0)))/len(poly)
 mid=mid*.347+seed*.653
 edge=[]
 for a,c in zip(poly,poly[1:]+poly[:1]):
  n=ceil((a-c).length*steps(42,13))
  for i in range(n):edge.append(mix(a,c,i/n))
 boundary=np.array(edge);n=len(boundary)
 delta=boundary-np.array(mid)
 radial=np.sqrt((delta**2).sum(axis=1))
 trim=.008+.003*np.sin(boundary[:,0]*14)
 levels=np.array([(.138,-.254),(.079,-.251),(.043,-.244),(.018,-.224),(.001,-.196),(.0,-.152),(.001,-.115),(.002,-.092),(.005,-.063),(.014,-.042),(.026,-.023),(.044,-.011),(.061,-.0065),(.084,-.003)])
 # Keep even the short corners in convex order.
 t=np.minimum(levels[:,0,None]/.458,.67)+trim[None,:]/radial
 tail=np.linspace(0,1,steps(17)+1)[1:,None]
 t=np.r_[t,t[-1]+tail*(.993-t[-1])]
 z=np.r_[levels[:,1],np.zeros(len(tail))][:,None]
 vx,vy=(np.array(mid)+delta[None,:,:]*(1-t[:,:,None])).transpose(2,0,1)
 oldx=vx.copy();oldy=vy.copy()
 edgefactor=np.clip((.354-t)*3.91,0,1)
 # Coherent offsets give the two opposing sides of each crack matching contours.
 l=grain(vx*4.01,vy*4.05,z*3.2+6,3)
 q=grain(vx*4.23+17.8,vy*4.16+6,z*3.14+22,3)
 w=grain(vx*8.2,vy*8.2,z*9+j*2.1,3)
 f=grain(vx*6,vy*6,z*4.7+15,3)
 chip=np.maximum(.0,np.abs(f)-.389)**1.36
 cut=(.011+.026*chip)*edgefactor
 vx+=(.022*l+.008*q)-cut*delta[:,0]/radial
 vy+=(.026*q-.006*l)-cut*delta[:,1]/radial
 # The top is weathered but the two bearing patches stay nearly level.
 flat=np.zeros_like(oldx)
 for x0,y0,xw,yw in [(-1.213,-.063,.312,.54),(.589,-.017,.45,.319),(1.489,-.393,.44,.692)]:
  flat=np.maximum(flat,np.exp(-((oldx-x0)/xw)**4-((oldy-y0)/yw)**4))
 vz=z+(.009*w+.007*l+.004*q+.004*sin(j*2.336))*(1-flat*.885)*np.clip((z+.259)*7.8,0,1)
 vz-=.038*edgefactor*chip*np.clip((z+.114)*8.8,0,1)
 vz=np.clip(vz,-.254,.029)
 ar=np.stack([vx,vy,vz],axis=-1)
 # Put explicit fans on the horizontal faces. A large concave n-gon on
 # the underside can generate zero-area triangles where the paving is flat.
 faces=skin_faces(n,len(t))
 end=(len(t)-1)*n;middle=len(t)*n
 for k in range(n):
  faces+=[(middle,(k+1)%n,k),(middle+1,end+k,end+(k+1)%n)]
 vertices=np.concatenate([ar.reshape(-1,3),np.mean(ar[[0,-1]],axis=1)],axis=0)
 o=mesh('地砖 · %02d'%(j+1),vertices,faces,ma,True)
 for i in range(n*3,n*11):
  if i%7 in [1,2,4] or chip[i//n,i%n]>.315:
   o.data.polygons[i].use_smooth=False
 return o
def create():
 activate('base')
 # Fifteen rim stones. Large split slabs and a small wedge fill the interior.
 seeds=[V(p) for p in [(-1.165,-.042),(-.331,.146),(.646,-.183),(1.373,-.332),
    (-1.006,.819),(.107,1.049),(.988,.674),(-1.02,-.857),(-.211,-1.063),(.641,-1.038)]]
 rng=random.Random(317)
 for i in range(15):
  a=i*tau/15+.082+rng.uniform(-.095,.082);r=rng.uniform(1.848,2.05)
  seeds.append(V((r*cos(a),r*sin(a))))
 boundary=[V((cos(a)*2.269,sin(a)*2.269)) for a in angles(89)]
 for j,p in enumerate(seeds):
  poly=boundary[:]
  for s in seeds:
   if p==s:continue
   poly=poly_cut(poly,(s+p)*.5,s-p)
  tile(j,poly,p,rng.choice(P.rocks[:5]))
 lathe('地台 · 内芯',V((0,0,0)),Z,[(-.257,2.109),(-.247,2.168),(-.148,2.174),(-.126,2.141)],P.rocks[6],124)
