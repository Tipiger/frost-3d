"""Carved paired hair plates and swept locks. Striations are geometry."""
from layout import *
from core import *
import palette as P
def scalp(x,y,z):
 # Unit hemisphere normal to paired, centre-parted locks
 seam=gauss(x/.054)
 flank=(1-gauss(x/.103))
 ripple=sin(59*y-3.8*x*x+.31*sin(13*y+x*x*4))
 groove=gauss((ripple-.96)/.195)
 d=(.008*sin(59*y-3.8*x*x+.66)+.013*(1-groove*1.32))*flank
 r=(1+d)
 return F(x*1.188*r,y*1.096*r+.084,.177+z*(.962+d)-.043*seam*(1-.78*abs(y))+.015*flank)
def cap():
 rows=[];n=steps(338);m=steps(132)
 for j in range(m+1):
  row=[]
  for a in angles(n):
   q=blend((sin(a)+.845)/.723)
   e=1.386+.768*q+.038*cos(5*a)
   t=.002+(e-.002)*(j/m)
   x=sin(t)*cos(a);y=sin(t)*sin(a);z=cos(t)
   row.append(scalp(x,y,z))
  rows.append(row)
 rows.append([F(.703*cos(a),.676*sin(a),.226) for a in angles(n)])
 return grid('发顶 · 分缝雕刻',rows,P.hair,cap=True,rev=True)
def ribbon(name,path,widths,heights,hint,phase=0,roll=0,m=None,n=60,l=44):
 # Principal axis is tangent to path. Soft ridges follow the curve including tips.
 rows=[]
 ps=sample(path,steps(l));mm=len(ps);last=None
 for j,p in enumerate(ps):
  u=j/(mm-1)
  t=unit(ps[min(mm-1,j+1)]-ps[max(j-1,0)])
  f=hint(u) if callable(hint) else hint
  right=unit(f.cross(t))
  # Parallel transport prevents abrupt frame flips where a lock curls back.
  if last is not None:
   transport=unit(last-t*t.dot(last))
   if transport.dot(right)<0:right=-right
   right=unit(mix(transport,right,.287))
  last=right;normal=t.cross(right)
  a=roll*sin(u*pi*.7)
  w=max(.0011,spline(widths,u))
  h=max(.0011,spline(heights,u))
  side=cos(a)*right+sin(a)*normal
  out=t.cross(side)
  row=[]
  for v in angles(steps(n,20)):
   # A hand-cut fluted profile, not round spaghetti strands
   dx=cos(v);dy=sin(v)
   rib=cos(12*v+.85*sin(3*v+phase)+.49*sin(5*u+phase))
   fine=.0085*cos(22*v+phase-1.4*u)
   c=(1+fine+.013*rib-.047*(.5-.5*rib)**7)
   ridge=.073*(1-dx**2)*sin(3*v+phase)
   row.append(p+side*w*dx*c+out*h*(dy*c+ridge))
  rows.append(row)
 return grid(name,rows,m or P.hair,cap=True)
def back():
 # Fan the lower layers towards the same side as the flying veil.
 rng=random.Random(290)
 for layer,count in [(0,11),(1,16)]:
  for j in range(count):
   a=mix(-.406,pi+.365,j/(count-1))+.029*sin(6*j+.4)
   d=cos(a);e=sin(a)
   hi=.805+(.297 if layer else 0)
   lag=.23+.59*abs(e)
   l=rng.uniform(.88,1.255)+e*.155+.074*(not layer)
   flutter=rng.uniform(-.131,.15);curl=rng.uniform(.03,.22)
   def Vh(k,z,x=0,y=0):
    return F(k*d+x,.096+e*k*.856+y+((.406 if not layer else .216) if d<-.7 else 0)*blend((.32-z)/.5),z)
   # Reduce the roll toward the tips so both sides clear the shoulders.
   shape=[Vh(.742,.773),Vh(hi-.054,.465),Vh(hi,.051,-.041,.022),
     Vh(hi+.001,-.296,-.092,.116),Vh(hi+.022,-.667+.156*e,-.225+flutter*.42,.214),
     Vh(hi+.039,-l*.815,-.431+flutter,.348),
     Vh(hi-.053,-l,-.564+flutter,.544),
     Vh(hi-.19,-l+curl,-.722+flutter,.674+.062*sin(j))]
   if d>0 and e<.35:
    shape[-1]+=V((.477,.101,-.04));shape[-2]+=V((.289,.063,.016))
   if d<-.7:
    shape[-2]+=V((-.065,.19,.252));shape[-1]+=V((-.067,.115,.159))
    if j%3==0:shape[-1]+=V((.226,.128,-.193))
   if e>.5:shape[-1]+=V((.28*flutter,-.128,.012))
   phase=j*.935+layer
   trend=.053*cos(phase)
   for h,g in enumerate([0,.004,.024,.107,-.081,-.117,.071,.015]):
    shape[h]+=V(((g+trend*sin(h*pi/5))*max(.077,e),g*.21*sin(phase),.047*sin(h*.72+phase)*blend((h-3)/4)))
   if d<-.35:
    drop=.073+.156*(.5+.5*cos(j*2.741))
    shape[-3]+=V((-.081,.104,-.048))
    shape[-2]+=V((-.093,.108,-drop*.683))
    shape[-1]+=V((-.144,.119,-drop))
   if e>.34:
    shape[-2]+=V((-.087,.037,.091*cos(phase)))
    shape[-1]+=V((-.036+.119*sin(phase),-.057,.063*cos(phase)))
   relief=HR@unit((d,e,.07))
   width=(.202 if layer else .287)*rng.uniform(.81,1.082)
   w=[width*k for k in [.51,.922,1.073,.984,.954,.823,.463,.022]]
   h=[k*(1 if layer else 1.25) for k in [.059,.135,.157,.17,.149,.124,.072,.005]]
   ribbon(('外层发束' if layer else '内层发束')+' · %02d'%(j+1),shape,w,h,relief,phase=j*3.3,roll=rng.uniform(-.376,.376),m=P.hair if layer else P.hairshade,n=86 if layer else 46,l=64 if layer else 39)
def bangs():
 for d in [-1,1]:
  def headpath(points):return [F(x*d,y,z) for x,y,z in points]
  # Wide bangs peel away from the part into softer curled wisps
  for k in [2,1,0]:
   a=.108*k
   points=headpath([(.008,-.66,.906),(.074+a,-.881,.694+.028*k),(.164+a,-.98,.474+a*.96),(.364+a,-.981,.347+a),
                   (.641+a*.773,-.85,.303+a),(.799+a*.77,-.737,.252+a*.764),(.932+a*.693,-.607,.016+a*.26)])
   ribbon('侧分刘海',points,[.041,.164,.155,.125,.113,.071,.003],[.03,.126,.146,.107,.091,.057,.002],HR@unit((d*.36,-1,.07)),k+.4,roll=.12*d,n=82,l=54)
  points=headpath([(.786,-.598,.523),(.963,-.579,.287),(1.026,-.55,.04),(.997,-.602,-.198),(.969,-.654,-.362),
     (1.045,-.648,-.547),(1.011,-.633,-.708),(.938,-.638,-.792)])
  ribbon('卷鬓 · 贴颊',points,[.16,.176,.149,.134,.117,.088,.051,.004],[.147,.132,.122,.097,.104,.083,.047,.002],HR@unit((d*.53,-1,0)),d*.7,roll=d*.22,n=96,l=69)
  pts=headpath([(.921,-.316,.523),(1.13,-.337,.213),(1.132,-.376,-.107),(1.168,-.422,-.354),(1.27,-.391,-.544),(1.211,-.376,-.703)])
  ribbon('卷鬓 · 外翻',pts,[.107,.164,.126,.105,.057,.003],[.123,.146,.127,.118,.063,.002],HR@unit((d*.76,-1,.03)),d*.7,roll=d*.132,n=55,l=42)
def create():
 activate('hair');cap();back();bangs()
