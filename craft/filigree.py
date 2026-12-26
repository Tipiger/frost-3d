"""Open-link chainwork, chased medallions and beads."""
from core import *
import palette as P
def chain(name,curve,links,down=Z,width=.0101,closed=False,ratio=.51):
 vals=spaced([curve(t/508) for t in range(508+int(not closed))],links,closed)
 work=Batch(name,P.silver);n=steps(22,10)
 for j in range(links):
  p=vals[j];q=vals[(j+1)%len(vals)]
  tang=unit(q-p)
  normal=down if not callable(down) else down(j/links)
  u=unit(tang.cross(normal));v=tang.cross(u)
  # Alternating link orientation reveals the negative spaces of a real chain.
  direction=Quaternion(tang,.334+pi*.5*(j%2))@u
  w=.5*(q-p).length+width*1.76
  center=.5*(p+q)
  work.line([center+tang*w*sq(cos(t),.817)+direction*(w*ratio)*sin(t) for t in angles(n)],width,8,tang.cross(direction),True)
 return work.finish()
def medal(name,c,normal,r=.088,drop=False):
 w=unit(normal);x=unit(Z.cross(w));y=w.cross(x)
 obj=lathe(name,c,w,[(-.2*r,.917*r),(-.149*r,r),(.10*r,r),(.156*r,.942*r),(.159*r,.84*r),(.102*r,.818*r),(.104*r,.05*r)],P.coin,52,ref=y)
 detail=Batch(name+' · 旋花压纹',P.brite)
 f=c+w*(.134*r)
 detail.ellipse(f,x*.755*r,y*.755*r,r*.044,36)
 detail.ellipse(f,x*.213*r,y*.213*r,r*.059,19)
 detail.line([f+x*(.429+.14*cos(7*a))*r*cos(a)+y*(.429+.14*cos(7*a))*r*sin(a) for a in angles(steps(88))],r*.038,7,w,True)
 for a in angles(16):
  p=c+w*(.174*r)+r*.892*(x*cos(a)+y*sin(a))
  detail.ellipse(p,x*.025*r,y*.025*r,.017*r,10,5)
 detail.finish()
 if drop:
  for i in [-1,0,1]:
   t=c+x*(.586*r*i)-Z*(.852*r)
   v=-Z+x*.125*i;v.normalize()
   ring('吊坠扣',t-Z*.148*r,x*.15*r,Z*.203*r,r*.052,P.silver,n=22)
   lathe('银泪',t+v*(.323*r),v,[(r*k,r*v_) for k,v_ in [(0,.027),(.11,.109),(.22,.085),(.38,.062),(.91-.148*abs(i),.171),(1.013-.148*abs(i),.159),(1.121-.148*abs(i),.034)]],P.coin,19,ref=w)
 return obj
