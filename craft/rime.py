"""The impact is a removable stack of solid swept shards with asymmetric tips.
Triples are horizontal, vertical and depth offsets in the shield frame."""
from core import *
from layout import *
import palette as P
# Each point was matched in the two frontal views, then checked in silhouette
# from the overhead camera and from the handle side.
tips=[
 (-1.08,2.666,-.585,.135),(-1.59,2.362,-.381,.154),
 (-1.942,2.418,-.814,.179),(-2.106,1.984,-.435,.143),
 (-2.335,1.513,-.589,.161),(-2.174,.875,-.164,.124),
 (-2.114,.517,.081,.12),(-2.061,.316,-.074,.121),
 (-2.133,-.029,-.016,.136),(-2.243,-.521,-.213,.126),
 (-2.408,-.887,-.777,.182),(-2.281,-1.124,-.405,.123),
 (-1.842,-1.678,-.338,.142),(-1.395,-1.812,.013,.153),
 (-.938,-1.949,.093,.145),(-.527,-1.794,.117,.158),
 (-.067,-1.995,.04,.146),(.516,-1.677,.008,.159),
 (1.044,-1.698,-.006,.136),(1.453,-1.41,.02,.14),
 (1.746,-1.115,-.02,.119),(1.69,-.663,-.039,.126),
 (1.912,-.24,.037,.109),(1.737,.209,.11,.138),
 (1.793,.563,.074,.16),(1.486,.892,-.034,.131),
 (1.541,1.357,-.233,.127),(1.311,1.596,-.233,.14),
 (1.117,1.812,-.053,.14),(.724,1.968,-.209,.136),
 (.343,2.067,.08,.149),(-.189,2.365,.116,.127),(-.557,2.131,-.032,.153)]
def emit(p,u,v,d):return p+u*T+v*K+d*N
def ray(i,xyz,rng,layer):
 u,v,d,width=xyz
 axis=unit(T*u+K*v)
 across=unit(N.cross(axis))
 bias=rng.uniform(-.163,.163)
 curve=rng.uniform(1.674,2.235)
 start=rng.uniform(.998,1.192) if layer==0 else rng.uniform(1.112,1.244)
 if layer==2:start=rng.uniform(1.194,1.286)
 startpt=E+T*.157+K*.016
 end=E+u*T+v*K
 def spine(t):
  radial=t+.426*t*(1-t)+.065*t*(1-t)**2
  depth=start+(d-start)*(t**curve)
  return mix(startpt,end,radial)+N*depth+across*bias*sin(t*pi)
 rows=[];section=steps(26,12)
 if layer==2:section=steps(14,9)
 facets=[(0,1),(-.508,.702),(-.939,.314),(-1,-.168),(-.636,-.674),(-.16,-.794),(.524,-.691),(.983,-.254),(.872,.37),(.35,.687)]
 phase=rng.uniform(-1.31,1.31)
 turn=rng.uniform(-1.19,1.19)
 for j in range(section+1):
  t=.015+.9847*j/section
  p=spine(t)
  w=unit(spine(t+.001)-spine(t-.001))
  right=unit(across-w*w.dot(across))
  right=Quaternion(w,phase+turn*t)@right
  up=w.cross(right)
  rad=width*(.137+.935*(sin(pi*t)**.753))*(1-.247*t)
  if t>.858:rad*=((1-t)/.142)**.517
  if j==0:rad*=.117
  row=[]
  for k,(x,y) in enumerate(facets):
   scale=1+.163*sin(k*2.43+i*.64+t*4.52)
   if j%4==1 and (k+i)%4==2:scale*=.73
   off=.17*rad*sin(j*.8+k*2.178+phase)
   row.append(p+w*off+rad*scale*(x*right+y*up*.735))
  rows.append(row)
 name=['主冰棱','穿插冰晶','冲击碎晶'][layer]+' · %02d'%(i+1)
 mat=P.glacier[rng.choice([1,2,3] if layer==0 else [0,1,4,2])]
 o=grid(name,rows,mat,cap=True,smooth=True,center=rows[0][0])
 # Longitudinal ridges retain hard highlights while the tips go smooth.
 for poly in o.data.polygons:
  j,k=divmod(poly.index,len(facets))
  if (j<.66*section and ((k+i)%3==0 or (j*3+k+i)%11==0)) or layer==2:poly.use_smooth=False
 if layer<2:
  for edge in o.data.edges:
   a,b_=edge.vertices
   if a%10==b_%10 and a%10 in (0,2,5,7):edge.use_edge_sharp=True
 if layer==0 and i in [1,2,3,4,6,8,10,11,12,14,16,19,22,24,27,32]:
  # A broken-off secondary barb along the leading ridge.
  d0=rng.choice([1,-1]);at=rng.uniform(.361,.593)
  w=unit(spine(at+.01)-spine(at-.01))
  ps=[spine(at)+across*d0*.018,spine(at+.066)+across*d0*.091,spine(at+.17)+across*d0*.118,spine(at+.214)+across*d0*.17+N*.063]
  tube('分叉 · %02d'%i,ps,[.024,.066,.044,.001],P.glacier[3],5,hint=across,smooth=False,exact=True)
def crown():
 # Impact lens beneath the fan. Irregular grooves align with its ray directions.
 rings=[]
 n=steps(156,82)
 for j in range(steps(32)+1):
  t=j/steps(32);h=t*pi*.5
  row=[]
  for a in angles(n):
   r=1+.137*sin(21*a+t*1.1)+.062*cos(14*a)-.113*abs(cos(9*a-.861*t))
   u=r*cos(a)*.894*cos(h)+.159*t
   v=r*sin(a)*.899*cos(h)+.014*t
   d=-.114+1.371*sin(h)*(.958+.042*r)
   if j==steps(32):u=.159+.008*cos(a);v=.014+.008*sin(a);d=1.257
   row.append(point_on_fx(u,v,d))
  rings.append(row)
 grid('冰罩 · 折射穹顶',rings,P.glacier[0],cap=True,smooth=False)
 ball('冰罩 · 冲击核',E+N*.218,(.813,.876,.391),P.frost,basis(T,K,N),n=52)
def fragments():
 # Narrow, staggered pyramidal fractures bridge the continuous bell and
 # the larger blades. Each is an individually closed volume.
 rng=random.Random(46271)
 for band,(n,offset) in enumerate([(19,.0),(26,.34),(29,.668)]):
  pieces=Batch('折光细晶 · 第%d圈'%(band+1),P.glacier[(3,4,2)[band]])
  for j,a in enumerate(angles(n)):
   a+=rng.uniform(-.052,.052)+band*.47
   across=cos(a)*T+sin(a)*K
   v=N.cross(across)
   start=offset+rng.uniform(.017,.278)
   length=rng.uniform(.173,.413)
   width=rng.uniform(.038,.118)
   drift=rng.uniform(-.071,.065)
   def curve(t):
    dist=start+length*t
    return E+across*dist+N*(1.275-.468*dist**2+.035*sin(7*a+band))+T*.159+K*.014+drift*t*v
   rows=[]
   for k,t in enumerate([0,.28,.553,1]):
    h=unit(curve(t+.001)-curve(t-.001))
    turn=Quaternion(h,.26*sin(a*14)+.2*t)@v
    high=h.cross(turn)
    center=curve(t)+[.009,.056,.067,.098][k]*N
    r=width*[.21,.94,.82,.022][k]
    rows.append([center+r*(x*turn+y*high) for x,y in [(.97,-.28),(.14,.7),(-.826,.32),(-.63,-.63),(.45,-.53)]])
   pieces.add(rows)
  pieces.finish(smooth=False)
def create():
 activate('fx')
 rng=random.Random(7853)
 crown();fragments()
 for j,tip in enumerate(tips):ray(j,tip,rng,0)
 for layer,count in [(1,29),(2,26)]:
  for i,a in enumerate(angles(count)):
   a+=rng.uniform(-.052,.052)+.054
   r=rng.uniform(1.157,1.864) if layer==1 else rng.uniform(.59,1.342)
   u=r*cos(a)*1.084
   v=r*sin(a)*(1 if sin(a)>0 else .858)
   d=rng.uniform(.089,.549) if layer==1 else rng.uniform(.576,.935)
   w=rng.uniform(.129,.195) if layer==1 else rng.uniform(.082,.149)
   ray(i,(u,v,d,w),rng,layer)
