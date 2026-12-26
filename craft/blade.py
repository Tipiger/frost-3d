"""Giant sword. Both ends share one fitting; edge station lines form real nicks."""
from core import *
from layout import *
import palette as P
# Longitudinal axis D; transverse U; face normal B. Front is -B.
def blade():
 # Width of the recessed groove, shoulder and bevel change near the chisel point.
 keys=[(-.42,.003),(-.41,.017),(-.233,.122),(-.21,.128),(-.19,.12),(-.148,.063),(-.13,.054),(0,.050),
       (.13,.054),(.148,.063),(.19,.12),(.21,.128),(.233,.122),(.41,.017),(.42,.003)]
 n=len(keys)
 cuts=[(3.137,-1,.176,.064),(3.197,-1,.101,.092),(3.98,1,.086,-.043),
       (4.394,-1,.114,-.115),(5.34,-1,.069,.041),(5.083,1,.102,-.069),(5.123,1,.049,.023)]
 rows=[]
 stations=[(.274,None),(.349,None)]
 for cut in sorted(cuts):
  z,d,w,v=cut
  stations.extend([(z+offset,(d,h)) for offset,h in [(-.012,0),(-.003,.014),(.001,.023),(.006,.004),(.011,0)]])
 stations.extend([(L-.725,None),(L-.695,None),(L-.015,None),(L,None)])
 for t,notch in stations:
  row=[]
  for side_ in [1,-1]:
   for u,v in (keys if side_==-1 else keys[::-1]):
    k=abs(u);x=u;y=side_*v
    if notch and u*notch[0]>.36:
     x-=notch[0]*notch[1];y*=1-notch[1]*18
    height=t
    if t>=L-.725:
     # Recess ends before the bevel, with a separate triangular shoulder.
     if t<L-.1:
      height+=.212*max(0,1-k/.211)
      if t>L-.71:
       y=side_*(.122 if k<=.21 else v)
     else:
      x*=.013 if t<L-.009 else .002
      y*=.067 if t<L-.009 else .006
    row.append(S(height,x,y))
  rows.append(row)
 obj=grid('剑身 · 中槽与双斜刃',rows,P.steel,cap=True,smooth=False,center=S(.274))
 assign(obj,P.iron,[j*(2*n)+k for j in range(len(rows)-3) for k in range(2*n) if 4<=k%n<=9])
 assign(obj,P.bevelmat,[j*(2*n)+k for j in range(len(rows)-1) for k in range(2*n) if k%n in (0,2,11,13,14)])
 obj['用途']='穿过角色头部。根部在护手内，尖端闭合'
 obj['剑尖']=list(TIP);obj['截面顶点']=2*n
 # Shallow, split score lines taper to a hairline on the steel; no diffuse decal.
 for face in [-1,1]:
  batch=Batch('断痕 · '+('正' if face<0 else '反'),P.blackout)
  bright=Batch('痕缘 · '+('正' if face<0 else '反'),P.bevelmat)
  for z,d,w,dz in cuts:
   ar=[]
   for f in [0,.18,.467,.59,.79,1]:
    x=.4-w*f;h=.017+.105*(.41-x)/.177
    ar.append(S(z+dz*f+.006*sin(11*f),x*d,(h+.0012)*face))
   batch.line(ar,[.0068,.005,.0037,.0021,.0013,.00028],6,B)
   bright.line([i+D*.003 for i in ar],[.003,.0028,.0019,.0014,.0009,.00023],5,B)
  batch.finish();bright.finish()
def socket():
 # Octagonal guard plate with carved diamonds and a beaded frame.
 key=[(-.493,-.081),(-.461,-.123),(.461,-.123),(.493,-.081),(.493,.065),(.461,.123),(-.461,.123),(-.493,.065)]
 G=S(.304)
 slab('护手 · 横挡',key,G,U,D,-B,.14,P.gun,.021)
 for side_ in [-1,1]:
  surf=G+B*side_*.14
  slab('护手 · 嵌片',[(x*.933,y*.88) for x,y in key],surf,U,D,-B,.007,P.iron,.004)
  for i in range(-2,3):
   p=surf+U*i*.179+side_*B*.008
   slab('护手 · 刻印',[(0,.079),(-.078,0),(0,-.079),(.078,0)],p,U,D,-B,.005,P.gun,.004)
   wire1=Batch('护手 · 折线刻纹',P.silver)
   wire1.line([p+u*U+v*D+side_*B*.005 for u,v in [(0,.084),(-.082,0),(0,-.084),(.082,0)]],.006,6,B,True)
   for d in (-1,1):wire1.line([p+side_*B*.006+d*D*.052,p+side_*B*.006+U*.042,p+side_*B*.006-U*.042],.004,5,B,True)
   wire1.finish()
  for d in [-1,1]:
   tube('护手 · 边线',[surf+side_*B*.008+d*.097*D+U*x for x in [-.403,.403]],.008,P.iron,10)
  slab('护手 · 侧箍',[(-.119,-.089),(.119,-.089),(.119,.087),(-.119,.087)],G+side_*U*.491,B,D,U,.012,P.iron,.008)
 lathe('护手 · 颈环',A,D,[(.154,.106),(.169,.129),(.19,.129),(.2,.105)],P.iron,44,ref=Y)
def handle():
 lathe('皮柄 · 内胆',A,D,[(-1.106,.081),(-1.053,.099),(.117,.099),(.158,.096)],P.edgehide,48)
 # Actual helical wrap with rounded overlapping edges.
 phase=.48;loops=10.6;steps_=steps(526,218);rows=[]
 for i in range(steps_+1):
  t=i/steps_;a=phase+t*loops*tau
  base=-1.048+1.143*t
  r=.103+.006*gauss((t-.122)/.1)+.003*sin(pi*t)
  ps=[]
  for z,fac in [(-.054,.954),(-.053,.992),(-.048,1.023),(-.037,1.035),(.026,1.003),(.048,1.013),(.053,.986),(.054,.948),(.048,.866),(-.052,.866)]:
   ps.append(S(base+z,r*fac*cos(a),r*fac*sin(a)))
  rows.append(ps)
 grid('皮柄 · 螺旋卷皮',rows,P.leather,cap=True,rev=True)
 lathe('皮柄 · 下箍',A,D,[(-1.121,.093),(-1.118,.122),(-1.099,.126),(-1.079,.126),(-1.064,.118),(-1.06,.101)],P.iron,54,ref=Y)
 ring('皮柄 · 磨亮边',S(-1.102),U*.126,B*.126,.0064,P.steel,52)
def finials():
 # A checkbox on the sword drives only the two pommel subassemblies.
 c=roots['blade'];c['Round']=False;c.id_properties_ui('Round').update(description='关闭为棱锥剑尾，开启为圆帽剑尾')
 c['剑尾切换']='自定义属性 Round。关闭＝棱锥，开启＝圆帽'
 pos=S(-1.111)
 part('diamond','02.A  棱锥剑尾',pos,'blade',2,size=.08)
 # Forged bipyramid rotated to show the centre ridge in front view.
 phase=.51*pi+.135;facets=[]
 for height,r in [(-1.502,.009),(-1.322,.247),(-1.282,.241),(-1.11,.113)]:
  vs=[]
  for a in angles(4):
   for diff in [-.033,.033]:
    vs.append(S(height,cos(phase+a+diff)*r,sin(phase+a+diff)*r))
  facets.append(vs)
 tip=grid('棱锥 · 锻铁',facets,P.iron,cap=True,smooth=False,center=pos)
 assign(tip,P.steel,[0,2,4,6,16,18,20,22,8,9,10,11,12,13,14,15])
 tip['轮廓']='八棱过渡 · 双截肩'
 part('round','02.B  圆帽剑尾',pos,'blade',2,size=.08)
 lathe('圆帽 · 束颈',A,D,[(-1.274,.156),(-1.258,.153),(-1.195,.13),(-1.141,.119),(-1.11,.117)],P.iron,56)
 lathe('圆帽 · 凸缘',A,D,[(-1.368,.01),(-1.363,.112),(-1.351,.157),(-1.333,.173),(-1.292,.172),(-1.277,.164),(-1.272,.146),(-1.269,.131)],P.steel,56)
 ring('圆帽 · 暗线',S(-1.279),U*.156,B*.156,.007,P.gun,44)
 for key in ('diamond','round'):
  for o in collections[key].objects:
   for prop in ['hide_render','hide_viewport']:
    dr=o.driver_add(prop).driver;dr.type='SCRIPTED';v=dr.variables.new();v.name='isround';v.type='SINGLE_PROP'
    v.targets[0].id=c;v.targets[0].data_path='["Round"]'
    dr.expression='isround' if key=='diamond' else '1-isround'
def create():
 activate('blade');blade();socket();handle();finials()
