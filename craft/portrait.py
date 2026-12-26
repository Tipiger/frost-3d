"""Sculpted head. One continuous skin from nape through the lip into the mouth."""
from core import *
from layout import H,F,HR
import palette as P
RX,RZ,RD=1.061,.888,.928
EYE_Z=-.163
MX,MZ=.006,-.501
def shape(x,z):
 # Slightly wider cheek plane, narrow temples and a low squared chin.
 return abs(x/(RX*(1-.035*z)))**2.39+abs(z/(RZ if z<0 else .972))**2.39
def depth(x,z):
 a=abs(x)
 base=-RD*max(.0,1-shape(x,z))**.44
 b=(max(0,1-shape(x,z)))**.38
 chin=.066*gauss((z+.71)/.176)*gauss(x/.59)
 cheek=.076*gauss((a-.598)/.32)*gauss((z+.44)/.21)
 socket=.039*gauss((a-.531)/.357)*gauss((z+.128)/.34)
 nose=.057*gauss(x/.127)*gauss((z+.17)/.149)
 bridge=.113*gauss(x/.147)*gauss((z+.019)/.084)
 fold=.073*gauss((a-.052+.204*z)/.022)*gauss((z+.016)/.067)
 tension=.044*gauss((z-.49*a+.029)/.04)*gauss((a-.19)/.135)
 return base-b*(chin+cheek+nose+bridge+tension-fold-socket)
def pigment(x,z):
 a=abs(x)
 col=np.array(P.rgb('ffd1c3'));blush=np.array(P.rgb('f27f80'));crease=np.array(P.rgb('af4547'))
 redness=.69*gauss((a-.68)/.34)*gauss((z+.482)/.225)+.39*gauss((z+.089)/.19)*gauss(x/.233)+.27*gauss((z+.46)/.43)
 col=mix(col,blush,min(.93,redness))
 groove=.77*gauss((a-.052+.204*z)/.025)*gauss((z+.008)/.071)
 shade=.33*gauss((a-.49)/.352)*gauss((z-.102)/.18)
 return mix(col,crease,min(.86,groove+shade))
def surf(x,z,t=0):return F(x,depth(x,z)-t,z)
mouth_pts=[(.257,-.539),(.212,-.43),(.127,-.325),(.042,-.298),(-.05,-.315),(-.142,-.376),(-.211,-.467),(-.262,-.575),(-.266,-.653),(-.231,-.68),(-.138,-.649),(-.044,-.633),(.061,-.637),(.156,-.652),(.221,-.671),(.269,-.643)]
def skull():
 n=4*round(steps(272,103)/4);m=steps(86,39)
 outline=spaced(sample(mouth_pts,256,True),n,True)
 # Each column follows one radial ray from the oral cavity to the equator.
 cols=[];colours=[];nm=0
 for a,z in outline:
  x0,z0=a-MX,z-MZ
  lo,hi=1,14
  for k in range(23):
   r=.5*(lo+hi)
   if shape(MX+r*x0,MZ+r*z0)>1:hi=r
   else:lo=r
  x1,z1=MX+lo*x0,MZ+lo*z0
  C=[];T=[]
  for r,d,c in [
   (.007,.328,'310d13'),(.246,.33,'330d12'),(.543,.307,'3a0f16'),(.746,.253,'420f17'),(.855,.171,'51141b'),
   (.919,.084,'702029'),(.948,.023,'8e3c42'),(.969,-.015,'b5575d'),(1,-.044,'ed8e89'),(1.055,-.065,'ffa79f'),(1.097,-.049,'ffb5ad')]:
   x=MX+x0*r;v=MZ+z0*r
   C.append(F(x,depth(x,v)+d,v));T.append(P.rgb(c))
  nm=len(C)
  u=MX+x0*1.097;w=MZ+z0*1.097
  for j in range(1,m+1):
   f=j/m
   t=sin(f*pi/2)**1.33
   x=mix(u,x1,t);v=mix(w,z1,t)
   yp=depth(x,v)-.048*gauss((t*((x1-u)**2+(z1-w)**2)**.5)/.034)
   C.append(F(x,yp if j<m else 0,v))
   T.append(pigment(x,v))
  for j in range(1,m+1):
   t=(pi*.5-.009)*j/m
   C.append(F(x1*cos(t),.918*sin(t),z1*cos(t)))
   T.append(mix(T[nm+m-1],np.array(P.rgb('ffbba7')),blend(t*2.53)))
  cols.append(C);colours.append(T)
 rows=list(zip(*cols));vs=[v for r in rows for v in r];f=skin_faces(n,len(rows))
 colors=[v for row in zip(*colours) for v in row]
 start=len(f);disk(vs,f,0,n,True,colors);inner_end=len(f)
 disk(vs,f,n*(len(rows)-1),n,False,colors)
 head=mesh('面雕 · 颊 / 眉弓 / 唇 / 口腔',vs,f,P.face,center=H,rev=True)
 color_attr(head,colors)
 assign(head,P.oral,list(range(7*n))+list(range(start,inner_end)))
 sub(head,1 if high else 0)
def eyes():
 for d,name in [(-1,'左'),(1,'右')]:
  # Sculpt concentric porcelain inlays; nearly black pupils sit only 2 mm proud.
  ctr=F(d*.498+.009,-.858,EYE_Z)
  basis_eye=HR@rot(.083,0,d*.425)
  n=4*round(steps(104,48)/4);origin=ctr
  def eye(scale,base,thick,shiftx,shiftz,rx,rz):
   rows=[]
   for r in [.003,.097,.2,.31,.43,.56,.69,.78,.87,.938,.97,.989,1,1.001,.994,.955,.7,.33,.004]:
    ring=[]
    for a in angles(n):
     x=rx*r*cos(a)+shiftx;z=rz*r*sin(a)+shiftz
     y=-base-thick*max(0,1-(x/.391)**2-(z/.374)**2)**.74
     if len(rows)>=13:
      y+=([.008,.016,.04,.089,.16,.18] if scale==1 else [.004,.009,.018,.026,.035,.044])[len(rows)-13]
     p=ctr+basis_eye@V((x,y,z))
     if scale==1:
      loc=HR.transposed()@(p-H)
      # Ease the optic into the curvature of the temple and cheek.
      s=depth(loc.x,loc.z)
      if len(rows)<13:
       loc.y=mix(loc.y,min(s-.012,loc.y+.094),blend((r-.52)/.501)*.64)
      else:
       loc.y=mix(loc.y,s+.037,blend((len(rows)-12)/2.83))
      p=H+HR@loc
     ring.append(p)
    rows.append(ring)
   return rows
  scl=grid('眼白 · '+name,eye(1,.034,.145,0,0,.381,.364),P.white,cap=True,center=origin,rev=True,quadcaps=True)
  pup=grid('瞳孔 · '+name,eye(0,.047,.147,-.023*d,.011,.285,.274),P.black,cap=True,center=origin,rev=True,quadcaps=True)
  sub(scl,1);sub(pup,1)
  # Brow tips cut into the compressed brow ridge, tails taper under bangs.
  keys=[(.069,.044,.003),(.112,.002,.019),(.166,.021,.021),(.303,.108,.018),(.455,.219,.012),(.54,.272,.002)]
  vs=[];rs=[]
  for x,z,r in sample(keys,steps(31)):
   y=depth(x*d,z)
   y=min(y,-.976+.165*(x-.235)**2+.178*blend((x-.25)/.31))
   vs.append(F(x*d,y-.023,z));rs.append(max(.0004,r))
  rows=tube_rows(vs,rs,steps(18,12),flat=.68,hint=HR@Y)
  for row in rows:
   for j,p in enumerate(row):
    loc=HR.transposed()@(p-H)
    f=blend((sin(tau*j/len(row))+.09)/1.09)
    loc.y=mix(loc.y,depth(loc.x,loc.z)+.015,f)
    row[j]=H+HR@loc
  br=grid('怒眉 · '+name,rows,P.brow,cap=True)
  sub(br,1)
def teeth():
 # Tapered crowns with filleted shoulders embedded in the inner lip.
 for d in [-1,1]:
  for x,z,w,h,tilt,top in [(.052,-.321,.038,.078,.12,True),(.144,-.368,.03,.067,.38,True),
      (.045,-.622,.048,.076,-.085,False),(.126,-.639,.046,.079,-.181,False),(.204,-.653,.036,.074,-.43,False)]:
   if top and d<0:z-=.024
   x*=d;tilt*=d
   y=depth(x,z)+(.014 if top else .022)
   rows=[]
   for k,s in [(-.323,.43),(-.215,.85),(-.08,1),(.22,.926),(.48,.754),(.618,.49),(.664,.18),(.67,.035)]:
    a=HR@rot(0,tilt,0)
    row=[F(x,y,z)+a@V((w*s*cos(th),w*.76*s*sin(th)+k*(.027 if top else -.049),h*k*(-1 if top else 1))) for th in angles(steps(20,10))]
    rows.append(row)
   tooth=grid('小尖牙 · '+('上' if top else '下'),rows,P.tooth,cap=True,rev=top)
   sub(tooth)
 ball('舌尖',F(.012,-.607,-.601),(.202,.123,.069),P.tongue,HR@rot(.07,.044,0),n=52)
def create():
 activate('face');skull();eyes();teeth()
