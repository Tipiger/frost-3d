"""Botanical crown, linked chains and a wind-swept lace veil."""
from core import *
from layout import *
from filigree import chain,medal
from mathutils.bvhtree import BVHTree
import palette as P
def hair_shell(source="hair"):
 # Ray test the actual swept locks rather than assuming a spherical head.
 b.context.view_layer.update()
 vs=[];fs=[]
 for o in collections[source].objects:
  if o.type!='MESH' or (source=="veil" and not o.name.startswith("薄纱")):continue
  n=len(vs)
  fs.extend(tuple(n+i for i in f.vertices) for f in o.data.polygons)
  vs.extend(HR.transposed()@(o.matrix_world@v.co-H) for v in o.data.vertices)
 return BVHTree.FromPolygons(vs,fs)
def setup():
 global shell,base_r
 shell=hair_shell()
 r=[]
 for a in angles(208):
  n=V((sin(a),-cos(a),0))
  p=n*1.84+Z*level(a)
  pt=shell.ray_cast(p,-n)[0]
  r.append(max(1.058+.038*abs(sin(a)),pt.dot(n) if pt else 0))
 for j in range(4):
  r=[(r[(i-2)%208]+r[i-1]*2+4*r[i]+2*r[(i+1)%208]+r[(i+2)%208])*.1 for i in range(208)]
 base_r=r
def level(a):
 return .589+.104*cos(a)+.018*sin(2*a)-.019*sin(3*a)
def radius(a):return spline(base_r,(a%tau)/tau,True)
def hoop(a,t=0):
 r=radius(a)+t
 return F(sin(a)*r,-cos(a)*r,level(a))
def circlet():
 # The chain over the part is fitted twice, smoothing out individual grooves.
 pts=[]
 for t in angles(216):
  y=-.882*cos(t)+.117
  x=.604*sin(t)-.181-.213*(y-.067)-.221*gauss((y-.152)/.445)*blend(sin(t)*3)
  p=shell.ray_cast(V((x,y,1.655)),-Z)[0]
  pts.append(V((x,y,(p.z if p else .686)+.04)))
 for i in range(6):pts=[(pts[j-1]+2*pts[j]+pts[(j+1)%len(pts)])/4 for j in range(len(pts))]
 chain('发顶 · 连环银链',lambda t:H+HR@spline(pts,t,True),72,HR@Z,.0107,True,.523)
 # Low lateral swags including two coin-and-tassel pendants.
 pivots=[-.094,.992,2.216,3.269,4.321,5.371,tau-.094]
 for j,(first,last) in enumerate(zip(pivots,pivots[1:])):
  sag=[.179,.389,.337,.31,.508,.204][j]
  def path(t):
   a=mix(first,last,t);u=V((sin(a),-cos(a),0))
   z=level(a)-sag*(4*t*(1-t))-.049
   base=radius(a);hit=shell.ray_cast(u*1.81+Z*z,-u)[0]
   on_surface=(hit.dot(u) if hit else base)
   r=max(base+.064,on_surface+.057)
   if sin(a+pi*.5)<.38:
    cp=drape.ray_cast(u*2.57+Z*z,-u)[0]
    if cp and cp.dot(u)>.5:r=max(r,cp.dot(u)+.119)
   if j in (1,2,3):r+=.051*(1-blend(min(t,1-t)*7))
   if j==4:r+=.246*gauss((a-4.734)/.322)
   return H+HR@(u*r+Z*z)
  coords=[path(i/24) for i in range(25)]
  for _ in range(3):
   coords=[coords[0]]+[(coords[i-1]+2*coords[i]+coords[i+1])*.25 for i in range(1,24)]+[coords[-1]]
  chain('垂链 · %02d'%(j+1),lambda t:spline(coords,t),[20,25,19,21,23,19][j],Z,.0114,False,.552)
  at=[.396,.438,.507,.451,.747,.525][j]
  a=mix(first,last,at)
  normal=HR@unit((sin(a),-cos(a),.18))
  left=unit(Z.cross(normal))
  p=spline(coords,at)
  ring('坠环',p-Z*.031,left*.027,Z*.052,.0092,P.silver,22)
  r=[.081,.106,.087,.086,.111,.094][j]
  clearance=.128 if j in [2,3] else .018
  # A soldered oval bail turns the plane of the jump ring 90 degrees.
  pin=p-Z*(.061+.935*r)+normal*clearance
  end=pin+unit(normal.cross(left))*(r*.891)
  top=p-Z*.058
  span=end-top
  ring('银币 · 吊耳 %02d'%j,(end+top)*.5,span*.576,unit(left.cross(span))*.023,.0081,P.brite,28)
  medal('冠饰 · 银币 %02d'%j,pin,normal,r,drop=j in (1,4))
def flower(idx,p,w,r,col,reg):
 u,v,w=section(w,Z)
 m=P.blues[col]
 petals=Batch('花朵 · %02d'%idx,m)
 # Five individually cupped lobes. A little bilateral crease runs down each one.
 phase=reg.uniform(-pi,pi);k=5
 short=col==2
 for j in range(k):
  a=tau*j/k+phase+reg.uniform(-.06,.06)
  t=u*cos(a)+v*sin(a);s=w.cross(t)
  roll=reg.uniform(-.16,.17)
  reach=reg.uniform(.91,1.098)
  bent=reg.uniform(.127,.362)+(.217 if short else 0)
  rows=[]
  for h in range(steps(22,10)+1):
   y=.001+.998*h/steps(22,10)
   q=.061+.942*y
   spread=.387*(sin(pi*y)**.573)*(.711+.596*y)
   ay=.078*y+bent*blend((y-.239)/.73)+.083*sin(y*pi)+.057*cos(5.882*y)
   row=[]
   for g in angles(steps(28,12)):
    x=cos(g);z=sin(g)
    height=ay+y*.045+.142*y*x*x+roll*x*sin(y*pi)
    height+=(.107*z-.053*gauss(x/.326)*max(z,0))*sin(pi*y)**.39
    height-=.087*y**4*gauss(x/.343)
    height+=.022*cos(11*x+.7*y)*sin(pi*y)**.5*(.45+.55*z)
    length=q*(reach-.079*x*x)-.041*gauss(x/.332)*y**4
    row.append(p+r*(t*length+s*x*spread+w*height))
   rows.append(row)
  petals.add(rows)
 petals.finish(center=p)
 dots=[]
 for j in range(6):
  a=j*tau/5
  h=0 if j==5 else .176
  dot=p+r*(h*(cos(a)*u+sin(a)*v)+(.215 if j!=5 else .273)*w)
  dots.append(ball('蕊',dot,(r*.106,r*.106,r*.156),m,basis(u,v,w),n=16))
 consolidate('花蕊 · %02d'%idx,dots,p)
def wreath():
 knots=[]
 for i,a in enumerate(angles(264)):
  knots.append(hoop(a,.013))
 tube('花环 · 花托',knots,.063,P.leaf,14,hint=HR@Z,closed=True)
 rng=random.Random(1456)
 leaves=Batch('萼叶 · 折面',P.leaf)
 nerves=Batch('萼叶 · 叶脉',P.leafhi)
 order=[2,4,0,5,2,0,1,2,0,3,5,1,2,4,0,1,5,2,4,0,3,2,5,0,4,1,2,5,3,4]
 for j,col in enumerate(order):
  a=tau*(j-.263)/len(order)+rng.uniform(-.018,.018)
  u=HR@V((cos(a),sin(a),0));w=HR@unit((sin(a),-cos(a),.487+.123*sin(j)))
  v=w.cross(u)
  p=hoop(a,.094)+v*rng.uniform(-.041,.052)
  for d in [-1,1]:
   q=p-u*.093-w*.027;f=unit(-u*.78+d*v*rng.uniform(.625,1.73)+w*.163)
   right=unit(w.cross(f));top=f.cross(right)
   length=rng.uniform(.193,.283);r=rng.uniform(.052,.093)
   rows=[];ridge=[]
   for h in range(13):
    t=.002+.996*h/12
    b0=q+length*(t*f+top*.316*t*(1-t));sw=sin(t*pi)**.781
    rows.append([b0+right*(r*sw*cos(th))+top*sw*(.013*sin(th)+.022*(1-abs(cos(th)))) for th in angles(steps(18,8))])
    ridge.append(b0+top*sw*.034)
   leaves.add(rows)
   nerves.line(ridge,[.0015+.003*sin(pi*j/12) for j in range(13)],6,w)
  sz=rng.uniform(.178,.219)*(.778 if col==2 else .996)
  flower(j,p,unit(w+rng.uniform(-.24,.29)*u+v*rng.uniform(-.22,.31)),sz,col,rng)
  if j in [0,1,3,6,9,11,13,15,17,18,21,23,25,26,27,28,29]:
   flower(50+j,p+.102*u+v*(-.102 if j%2 else .102)+.024*w,unit(w+u*.616-v*.19),.093,col if col!=2 else 0,rng)
 leaves.finish();nerves.finish()
def create():
 activate('flower')
 global drape
 setup()
 activate('veil');veil()
 drape=hair_shell('veil')
 activate('flower');circlet();wreath()
def raw(s,t):
 # The anchor is sewn beneath the flower ring. Broad bias folds are
 # carried into the fine waves of the embroidered selvedge.
 a=pi-.069-(pi-.491)*s
 p=a+pi/2
 u=V((cos(a),sin(a),0))
 root=hoop(p,.014)-.069*Z
 f=sin(pi*s);l=cos(pi*s)
 q=(7.67*s+.072*t+.034*sin(10*s+2.23*t))*tau
 ripple=cos(q)+.322*cos(2*q+.648)+.114*sin(3*q-.36)
 # Wide bias-cut train. The outer corner lifts and curls, then the
 # lace drops below the flying hair and recedes into the wind.
 xend=spline([-3.095,-2.956,-2.604,-1.984,-1.437,-.843,-.434,-.126,.091],s)
 yend=spline([1.072,1.821,2.648,3.306,3.881,3.823,3.193,2.087,1.383],s)
 zend=spline([1.019,.55,.476,.625,.764,.852,.839,.836,.896],s)
 zend+=.05*cos(8*pi*s+.103)
 target=V((xend,yend,zend))
 beta=HR@u
 handle1=root-Z*.926+beta*.366+Y*.288-X*.239+Z*(.086*sin(a))
 handle2=target+Z*(.571+.166*f)-Y*(.422+.551*f)+X*(.593+.211*l)
 center=bez([root,handle1,handle2,target],t)
 out=unit(V((-l,.97*f+.249,.12*t)))
 mag=(.029+.063*sin(t*pi*.74)+.058*t)*blend(t*5.24)
 center+=mag*ripple*out+.066*t**1.66*sin(q-.671)*Z
 center+=out*(.168*gauss((s-.107)/.154)*gauss((t-.551)/.202))
 return center
def fit():
 # A sampled clearance map prevents the veil from cutting into curls.
 global correction
 correction=np.zeros((73,161))
 for j in range(65):
  for i in range(161):
   p=HR.transposed()@(raw(i/160,j/72)-H)
   d=unit((p.x,p.y,0))
   q=shell.ray_cast(d*2.77+Z*p.z,-d)[0]
   if q:correction[j,i]=max(0.,(q-p).dot(d)+.055)
 # Dilate the clearance buffer on both sides of a lock tip. Without
 # this a narrow notch between two rays can clip a curl during smoothing.
 for _ in range(3):
  padded=np.pad(correction,1,mode="edge")
  dilation=np.maximum.reduce([padded[1+y:74+y,1+x:162+x] for x in [-1,0,1] for y in [-1,0,1]])
  correction=np.maximum(correction,dilation-.028)
 for _ in range(8):
  padded=np.pad(correction,1,mode='edge')
  out=sum(padded[1+y:74+y,1+x:162+x] for x in [-1,0,1] for y in [-1,0,1])/9
  correction=np.maximum(correction*.996,out)
 for _ in range(2):
  padded=np.pad(correction,1,mode='edge')
  correction=sum(padded[1+y:74+y,1+x:162+x] for x in [-1,0,1] for y in [-1,0,1])/9
def cloth(s,t):
 p=raw(s,t)
 if t>.941:return p
 i=min(159,int(s*160));j=int(t*72);a=s*160-i;v=t*72-j
 r=mix(mix(correction[j,i],correction[j,i+1],a),mix(correction[j+1,i],correction[j+1,i+1],a),v)
 local=HR.transposed()@(p-H)
 return p+(HR@unit((local.x,local.y,0)))*r
def veil():
 fit()
 n=steps(382,172);m=steps(116,46)
 rows=[[cloth(j/n,i/m) for j in range(n+1)] for i in range(m+1)]
 o=grid('薄纱 · 偏裁与褶浪',rows,P.veil,wrap=False)
 d=o.data
 uv=d.uv_layers.new(name='纱线经纬')
 coords=np.array([(j/n,i/m) for i in range(m+1) for j in range(n+1)],np.float32)
 indices=np.empty(len(d.loops),dtype=np.int32);d.loops.foreach_get('vertex_index',indices)
 uv.data.foreach_set('uv',coords[indices].flatten())
 # Stitched border follows the cloth exactly; the drop scallops hang below.
 trim=Batch('头纱 · 双滚边',P.thread)
 for r in [.943,.961,.999]:
  trim.line([cloth(j/n,r) for j in range(n+1)],.0076 if r!=.961 else .005,9,None)
 for s in (0,1):
  trim.line([cloth(s,j/m) for j in range(m+1)],.009,9,None)
 trim.finish()
 b=Batch('头纱 · 镂空钩花',P.thread)
 # Correct motif spacing for the gathered length of the hem.
 domain=np.linspace(0,1,501)
 edge=[cloth(s,.987) for s in domain]
 cumul=np.array([0]+[(q-p).length for p,q in zip(edge,edge[1:])]).cumsum()
 count=round(cumul[-1]/.223)
 def sc(t):return float(np.interp(t,cumul/cumul[-1],domain))
 def knot(s,t):return cloth(sc(clamp(s/count)),t)
 for j in range(count):
  for offset in [-1,1]:
   pts=[knot(j+.5+.337*cos(g),.973+offset*.018*cos(g)+.018*sin(g)) for g in angles(steps(23,11))]
   b.line(pts,.0058,7,Z,True)
  b.line([knot(j+i/20,.985+.026*sin(pi*i/20)) for i in range(21)],.0084,8,Z)
  for x in [-.201,0,.201]:
   b.line([knot(j+.5+x+.089*cos(g),1.003+.012*sin(g)-.022*abs(x)) for g in angles(steps(14,8))],.006,7,Z,True)
  if not lite:
   for k in range(3):
    a=j+(k+.5)/3
    b.line([knot(a+.136*cos(g),.951+.007*sin(g)) for g in angles(steps(14,9))],.0043,6,Z,True)
 b.finish()
