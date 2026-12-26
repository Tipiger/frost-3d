"""Layered dress, scalloped flounces, relief embroidery, hands and feet."""
from core import *
from layout import *
from sculpt import fist,foot
from filigree import chain,medal
import palette as P
cx,cy=-.342,-.031
def body(a,t):
 q=side(a)
 r=spline([.324,.52,.512,.517,.445,.45,.474],t)
 rip=(.014*cos(13*a+t*.91)+.008*sin(22*a-1.7*t))*(.57+.43*cos(8*t))
 z=2.285-.951*t
 return V((cx+.044*t+(r+rip)*q.x,cy-.09*(1-t)+(.84*r+rip)*q.y,z-.029*cos(a)))
def fold(a,t):
 # Secondary folded channels open out of primary skirt pleats.
 u=a+pi*.5
 return (.064*sin(6*u+.68+.84*t)+.047*cos(9*u-1.336+.83*t)+.018*sin(14*u-1.04*t)+.038*sin(3*u+2.6*t))*(.145+.855*t**.88)
def hem(a):
 u=a+pi*.5
 return .064*cos(5*u-2.317)+.031*sin(8*u+.15)+.035*cos(3*u-1.73)
def satin(a,t):
 u=a+pi*.5
 bias=fold(a,t)
 v=a-.069*t+.054*sin(2*a+.34)*sin(pi*t)
 r=.404+.634*t**1.389+bias*t-.025*gauss((t-.917)/.082)
 r+=.174*t**.91*sin(pi*t)*sin(4*u+.47*t+.035)**2+.041*t**1.33*sin(12*u-.619*t)+.036*sin(7*u-1.2*t)*sin(pi*t)
 z=1.474-.678*t+hem(a)*t**2+.023*sin(12*u+1.5*t)*t*t-.036*sin(pi*t)
 # Compress the gathers under the peplum, and drape them over the slip.
 r-=.038*gauss((z-1.176)/.134)
 r+=.049*gauss((z-.796)/.116)
 return V((cx+.031-.072*t+cos(v)*r,cy+.05*t+r*.818*sin(v),z))
def skirt(a,t):
 u=a+pi*.5
 v=a-.069*t
 r=.354+.646*t**1.624+.38*fold(a,t)+.021*sin(20*u+.51*t)*(t**2.3)
 z=1.482-.911*t+hem(a)*t*.76+.022*cos(14*u)*t+.022*cos(20*u+.376)*t**6
 return V((cx+.031-.072*t+cos(v)*r,cy+.036*t+r*.818*sin(v),z))
def peplum(a,t):
 u=a+pi*.5
 v=a-.054*t
 opening=.118*exp(-((atan2(sin(u-.044),cos(u-.044))/.259)**2))
 r=.436+.315*t**1.462+(.041*sin(9*u+.46*t)+.018*sin(17*u))*t
 z=1.75-.551*t+(.048*cos(6*u-.2)+.011*sin(9*u)+.014*sin(19*u+.14))*t+.013*cos(25*u+.43)*t**5+opening*t
 return V((cx+.044+r*cos(v),cy+.848*r*sin(v),z))
def fabric(name,fn,mat,h,n,width):
 rows=[[fn(a,j/h) for a in angles(n)] for j in range(h+1)]
 o=grid(name,rows,mat,rev=True)
 solid(o,width);return o
def piping(name,fn,w,m,t=1):
 tube(name,[fn(a,t) for a in angles(steps(397,208))],w,m,n=11,hint=Z,closed=True)
def scrolls(name,fn,count,radius,depth,base,spread,thread):
 # The lace follows the actual flounce in parameter space.
 work=Batch(name,P.lace)
 def point(a,t):
  n=unit((fn(a+.001,t)-fn(a-.001,t)).cross(fn(a,t-.001)-fn(a,t+.001)))
  return fn(a,t)+n*depth
 for j in range(count):
  a=2*pi*j/count;da=tau/count
  work.line([point(a+da*.427*cos(v),base+spread*sin(v)) for v in angles(steps(26,12))],thread,8,loop=True,hint=side(a))
  for sign in [-1,1]:
   loop=[]
   for h in range(steps(26,13)+1):
    t=h/steps(26,13);z=pi*(.123+2.098*t)
    x=(.182+.333*(1-.82*t)*cos(z))*sign
    y=.895*sin(z)*(1.1-.743*t)-.218
    loop.append(point(a+x*da,base+y*spread))
   work.line(loop,thread*.875,7,side(a))
  daisy=[point(a+da*radius*(.774+.226*cos(5*g))*cos(g),base+spread*(.606+.177*cos(5*g))*sin(g)) for g in angles(steps(36,18))]
  work.line(daisy,.917*thread,7,side(a),True)
 if not lite:
  for d in [-1,1]:
   vs=[point(a,base+spread*(.92*d+.529*sin(a*count))) for a in angles(steps(count*21))]
   work.line(vs,thread*.705,7,Z,True)
 return work.finish()
def sleeves(d):
 h=A if d<0 else SH
 start=V((cx+.347*d,cy+.03,1.931))
 dest=h+(B*.335+U*.123-D*.108 if d<0 else -N*.205+T*.047)
 axis=unit(dest-start)
 u,v,w=section(axis,Z)
 mid=mix(start,dest,.512)+Y*(.179 if d<0 else -.019)-Z*(.137 if d<0 else .093)
 def path(t):
  return bez([start,mid,dest],t)
 def sleeve(a,t):
  rad=spline([.16,.234,.238,.204,.178,.217,.208],t)
  rad+=.016*sin(9*a-.891*t)+.015*sin(5*a+2*t)+.009*cos(13*a-1.2*t)+.027*cos(t*7*pi+.56*sin(5*a))*(1-t)**.47
  return path(t)+rad*(u*cos(a)+v*sin(a))
 o=grid('泡袖 · 聚褶',[[sleeve(a,t/steps(50)) for a in angles(steps(104))] for t in range(steps(50)+1)],P.bodice,cap=True)
 def cuff(a,t):
  r=.197-.039*t+.026*t*cos(13*a)+.02*sin(8*a+.218*t)
  return dest+w*(-.094+.144*t+.026*t*sin(12*a))+(u*cos(a)+v*sin(a))*r
 o=grid('袖口 · 荷叶边',[[cuff(a,j/10) for a in angles(steps(145))] for j in range(11)],P.dress)
 solid(o,.019)
 trim=Batch('袖缘 · 绳绣',P.lace)
 for t in [.343,.79,1]:trim.line([cuff(a,t) for a in angles(steps(160))],.011,8,w,True)
 for j in range(17):
  a=tau*j/17
  trim.line([cuff(a+.118*cos(g),.565+.307*sin(g))+(u*cos(a)+v*sin(a))*.012 for g in angles(steps(24))],.0085,7,u*cos(a)+v*sin(a),True)
 trim.finish()
 tube('腕关节',[dest-axis*.105,dest,mix(h,dest,.632),mix(h,dest,.278)],[.088,.106,.103,.093],P.skin,36,hint=Z)
 fist(d)
def necklace():
 # Two close loops, one strand of porcelain pearls and a chased centre medal.
 def little(t):
  a=tau*t
  return V((cx+.45*cos(a),cy-.122+.431*sin(a),2.184+.151*sin(a)))
 def large(t):
  a=t*tau;z=2.118+.277*sin(a);v=(2.285-z)/.951
  return body(a,v)+side(a)*.039+Y*.014
 chain('锁骨链 · 细环',large,53,width=.0099,closed=True,ratio=.632)
 balls=[]
 for j,p in enumerate(spaced([little(k/320) for k in range(320)],37,True)):
  balls.append(ball('小珍珠',p,.045 if j%2 else .041,P.pearl,n=19))
 consolidate('锁骨链 · 珍珠',balls)
 medal('胸章',large(.75)-Y*.021+Z*.029,V((.073,-1,.091)),.076)
def attire():
 activate('torso')
 fabric('上身 · 收腰',body,P.bodice,steps(68),steps(124),.018)
 ball('肩颈',V((cx,-.121,2.153)),(.346,.328,.258),P.skin,n=42)
 ball('束腰内衬',V((cx,.008,1.342)),(.401,.312,.404),P.petticoat,n=42)
 ball('下摆内衬',V((cx,.026,.962)),(.574,.425,.28),P.petticoat,n=42)
 fabric('衬裙 · 绣底',skirt,P.petticoat,steps(52),steps(288),.025)
 fabric('外裙 · 斜裁缎',satin,P.dress,steps(77),steps(228),.023)
 fabric('上衣 · 波浪下摆',peplum,P.bodice,steps(43),steps(269),.021)
 piping('外裙 · 暗卷边',satin,.015,P.dress)
 piping('衬裙 · 花边',skirt,.021,P.lace)
 piping('上衣 · 绣缘',peplum,.019,P.lace)
 scrolls('衬裙 · 卷草花边',skirt,38,.266,.011,.893,.088,.011)
 scrolls('束腰 · 卷草饰片',peplum,29,.296,.013,.781,.16,.011)
 scrolls('领口 · 刺绣',body,31,.242,.01,.51,.131,.0078)
 if not lite:
  vwork=Batch('连缀 · 叶纹',P.lace)
  for j in range(30):
   a=tau*j/30
   for k in [-1,1]:
    vwork.line([peplum(a+.054*sin(g)+.045*k*cos(g),.477+.121*cos(g))+side(a)*.009 for g in angles(steps(26,14))],.0088,7,side(a),True)
  vwork.finish()
 necklace()
def create():
 activate('legs');foot(-1);foot(1)
 attire()
 for d,key in [(-1,'swordarm'),(1,'guardarm')]:
  activate(key);sleeves(d)
