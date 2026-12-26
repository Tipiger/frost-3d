import bpy as b, math,random,os,sys
from math import *
from mathutils import Vector as V,Matrix as M, Euler
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
random.seed(13)
R=random.uniform
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
def group(n):
 global C
 C=b.data.collections.new(n);s.collection.children.link(C)
def mat(n,c,rough=.42,metal=0,bump=0,trans=0,alpha=1):
 m=b.data.materials.new(n);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF');i=p.inputs
 rgb=tuple((j/255)**2.2 for j in bytes.fromhex(c))+(1,)
 m.diffuse_color=rgb;i['Base Color'].default_value=rgb;i['Metallic'].default_value=metal;i['Roughness'].default_value=rough;i['Transmission Weight'].default_value=trans;i['Alpha'].default_value=alpha
 if bump:
  a=t.nodes.new('ShaderNodeTexNoise');a.location=(-600,0);a.inputs['Scale'].default_value=8;a.inputs['Detail'].default_value=5
  d=t.nodes.new('ShaderNodeBump');d.location=(-300,0);d.inputs['Strength'].default_value= .68;d.inputs['Distance'].default_value=bump
  t.links.new(a.outputs[0],d.inputs['Height']);t.links.new(d.outputs[0],i['Normal'])
 return m
skin=mat('Peach','ffb9ae');pink=mat('Blush','f78280');lip=mat('Lip','f59691');dark=mat('Merlot','400e1a');tongue=mat('Rose','dc6165');brow=mat('Umber','562328');white=mat('Porcelain','fff9f2');black=mat('Obsidian','090709',.28);hair=mat('Pearl','f2f0ec',.39);shine=mat('Silk','fff8ee');dress=mat('Champagne','e8dfcf',.48,0,.006);lace=mat('Embroidery','fff3dc');veil=mat('Tulle','fffaf5',.6,0,0,0,.31)
silver=mat('Antique','726d60',.3,.83,.012);steel=mat('Honed','949695',.43,.88,.018);iron=mat('Forged','3c3e3e',.5,.8,.025);leather=mat('Grip','2c2021',.53,0,.01)
rocks=[mat('Basalt',n,.58,.16,.21) for n in ['51534f','61635e','494b49','656660']]
blue=[mat('Cornflower',n) for n in ['3342aa','4e60bd','89cdf9','303a94']];leaf=mat('Laurel','425843')
ice=[mat('Glacier',c,.12,.025,0,.87) for c in ['cfeeff','d4f2ff','d9ddfc']]
# World-scale mottling and relief on stone and hammered steel
def weather(m,scale,depth,contrast):
 t=m.node_tree; bs=t.nodes.get('Principled BSDF')
 def node(kind,x,y):
  a=t.nodes.new('ShaderNode'+kind);a.location=x,y;return a
 def wire(a,i,b,j):t.links.new(a.outputs[i],b.inputs[j])
 xyz=node('TexCoord',-1270,310)
 f=node('TexNoise',-1020,310);f.inputs['Scale'].default_value=scale;f.inputs['Detail'].default_value=6;f.inputs['Roughness'].default_value=.67
 wire(xyz,'Object',f,0)
 ramp=node('ValToRGB',-720,360)
 for e,v,k in zip(ramp.color_ramp.elements,[.32,.67],[1-contrast,1+contrast]):
  e.position=v;e.color=tuple(c*k for c in m.diffuse_color[:3])+(1,)
 wire(f,0,ramp,0);wire(ramp,0,bs,'Base Color')
 b1=node('Bump',-335,355);b1.inputs['Strength'].default_value=.55;b1.inputs['Distance'].default_value=depth
 wire(f,0,b1,'Height')
 small=t.nodes.get('Bump');small.inputs['Distance'].default_value=depth*.27
 wire(b1,0,small,'Normal')
for m in rocks:weather(m,5.6,.096,.46)
for m in (steel,iron):weather(m,10.2,.014,.248)
for m in ice:
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['IOR'].default_value=1.314
 bs.inputs['Coat Weight'].default_value=.37
 bs.inputs['Coat Roughness'].default_value=.09
 bs.inputs['Emission Color'].default_value=(.27,.55,.91,1)
 bs.inputs['Emission Strength'].default_value=.046
black.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.116
for m in [dress,hair,lace]:
 m.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value=.19

def obj(n,data):
 o=b.data.objects.new(n,data);C.objects.link(o);return o
def mesh(n,v,f,m,smooth=True,bev=0):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.update();d.materials.append(m);o=obj(n,d)
 if smooth:d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
 if bev:
  q=o.modifiers.new('Edge','BEVEL');q.width=bev;q.segments=3;q.harden_normals=True
 return o
def grid(n,rows,m,loop=True,smooth=True,cap=False):
 l=len(rows[0]);f=[]
 for j in range(len(rows)-1):
  for i in range(l-int(not loop)):
   a=j*l+i;h=j*l+(i+1)%l;f.append((a,h,h+l,a+l))
 if cap:f.extend([tuple(reversed(range(l))),tuple(range((len(rows)-1)*l,len(rows)*l))])
 return mesh(n,sum(rows,[]),f,m,smooth)
def angles(k):return [tau*i/k for i in range(k)]
cache={}
def ball(p,r,m,rot=None,n=24):
 if (n,m) not in cache:
  o=grid(m.name,[[(cos(a)*cos(h),sin(a)*cos(h),sin(h)) for a in angles(n)] for h in [-pi/2+pi*j/(n//2) for j in range(n//2+1)]],m);cache[n,m]=o.data
 else:o=obj(m.name,cache[n,m])
 o.location=p;o.scale=(r,r,r) if type(r) in (float,int) else r
 if rot is not None:o.rotation_euler=rot.to_euler() if hasattr(rot,'to_euler') else rot
 return o
def axis(w,ref=Y):
 w=V(w).normalized();u=ref.cross(w).normalized()
 if u.length<.1:u=X
 return u,w.cross(u),w
def frame(*vs):return M(vs).transposed()
def tube(ps,r,m,k=10,flat=1,ref=Y,smooth=True,ridge=0):
 ps=list(map(V,ps));rows=[]
 for j,p in enumerate(ps):
  u,v,w=axis(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)],ref)
  rad=r[j] if isinstance(r,list) else r
  rows.append([p+rad*(u*cos(a)+v*flat*sin(a))*(1+ridge*cos(10*a)) for a in angles(k)])
 return grid(m.name,rows,m,True,smooth,True)
def strand(ps,rs,m,k=12,**kw):
 P=list(map(V,ps));r=list(rs)
 for it in range(2):
  P=[P[0]]+[a.lerp(c,t) for a,c in zip(P,P[1:]) for t in (.25,.75)]+[P[-1]]
  r=[r[0]]+[(1-t)*a+t*c for a,c in zip(r,r[1:]) for t in (.25,.75)]+[r[-1]]
 return tube(P,r,m,k,**kw)
def ring(p,u,v,r,m,k=32):
 return tube([V(p)+u*cos(a)+v*sin(a) for a in angles(k)+[tau]],r,m,8,ref=u.cross(v))
def chain(path,num):
 for j in range(num):
  t=j/num;w=(path(t+.001)-path(t)).normalized();u,v,_=axis(w)
  ring(path(t),w*.053,(u if j%2 else v)*.032,.0105,silver,12)
group('01 · Expression')
H=V((-.34,-.17,3.364))
def F(x,y,z):return H+V((x-.182*z,y,z+.182*x))
ball(H,(1.101,.948,.963),skin,(0,-.182,0),64)
for d in [-1,1]:
 rot=(0,-.182,d*.41)
 ball(F(d*.509,-.821,-.062),(.431,.173,.414),white,rot,48)
 ball(F(d*.48,-.903,-.059),(.311,.15,.316),black,rot,48)
 
 strand([F(d*x,y,z) for x,y,z in [(.068,-1.041,.212),(.12,-1.055,.122),(.20,-1.061,.182),(.49,-1.025,.435)]],[.007,.026,.022,.001],brow)
 ball(F(d*.055,-.95,.077),(.009,.006,.023),pink,(0,d*.45,0))
def mouth(a,t=1):
 x=.269*t*cos(a)*(1-.19*sin(a));z=-.434+.189*t*sin(a)+.06*t*(1-2*cos(a)**2)
 return F(x,-1.010-.27*z-.0+.24*x*x,z)
grid('Snarl',[[mouth(a,t) for a in angles(64)] for t in [.001,.3,.6,1]],dark,True)
tube([mouth(a) for a in angles(64)+[tau]],.023,lip)
ball(F(0,-.874,-.527),(.126,.029,.04),tongue,(-.28,.12,0))
for d in [-1,1]:
 for x,z,r in [(.056,-.219,.036),(.146,-.274,.035),(.049,-.545,.038),(.144,-.548,.042)]:
  ball(F(x*d,-1.029-.27*z,z),(r,.026,r*1.19),white)
group('02 · Ivory')
for d in [-1,1]:
 p=V((-.28+d*.855,-.055*d,.371))
 tube([p,p+Z*.27-X*d*.103,p+Z*.88-X*d*.389],[.131,.158,.238],skin,32)
 ball(p-Y*.095+X*.049*d,(.17,.289,.113),skin,(0,0,d*.46))
 for j in range(5):ball(p+V(((j-2)*.059+.139*d,-.302+.016*d*(j-2),-.039)),.059-.004*d*(j-2),skin)
ball((-.3,0,2.008),(.556,.452,.654),dress)
for j in range(3):
 def skirt(a,t,j=j):
  r=[.41,.464,.453][j]+t*[.569,.539,.202][j]+(.078*sin(7*a+j*.24+.85*t)+.039*sin(14*a+1.6*t))*t**1.37+([.024,.144,.099][j])*sin(pi*t)
  return V((-.3+r*cos(a),r*.89*sin(a),[1.87,1.87,2.22][j]-t*[.952,.725,.574][j]+t*(.081*sin(5*a+.6)+.024*cos(12*a)+.021*sin(24*a))))
 grid('Flounce',[[skirt(a,i/24) for a in angles(192)] for i in range(25)],lace if j==0 else (shine if j==1 else dress))
 tube([skirt(a,1) for a in angles(240)+[tau]],.022,lace,ref=Z)
 for a in angles(56 if j==0 else (0 if j==1 else 38)):
  u=V((-sin(a),cos(a)*.83,0));v=(skirt(a,.8)-skirt(a,1)).normalized()
  ring(skirt(a,1)+v*.043+Z*.018,u*(.061 if j==0 else .051),v*.08,.012,lace,14)
sword_hand=V((-1.298,-.593,1.96))
for d in [-1,1]:
 p=V((-.3+d*.37,0,2.17));h=sword_hand if d<0 else V((.861,-.346,2.277))
 w=(h-p).normalized();u,v,_=axis(w)
 strand([p,p.lerp(h,.5)-Z*.14,h-w*.18],[.22,.196,.244],dress,32,ridge=.07)
 ring(h-w*.195,u*.235,v*.235,.028,lace)
 ball(h,.171,skin)
 for j in range(4):ball(h-Y*.104+Z*(j-1.5)*.072,(.127,.093,.051),skin)
 ball(h+X*(-d*.114)+Z*.047,(.077,.097,.104),skin)
def necklace(a):
 return V((-.3+.548*cos(a),.521*sin(a),2.334+.296*sin(a)))
tube([necklace(a) for a in angles(80)+[tau]],.014,silver,7,ref=Z)
for a in angles(46):ball(necklace(a),.036,silver,None,12)
for a in angles(36):ball((-.3+.515*cos(a),.475*sin(a),2.377+.227*sin(a)),.042,lace,None,12)
ring(V((-.3,-.602,2.036)),X*.081,Z*.087,.013,silver)
for a in angles(8):ball((-.3+.041*cos(a),-.603,2.036+.041*sin(a)),.014,silver,n=10)
ball((-.3,-.56,2.036),(.095,.045,.11),silver)
for j in (0,2):
 for a in angles(66 if j==0 else 48):
  u=V((-sin(a),cos(a)*.89,0));v=(skirt(a,.8)-skirt(a,1)).normalized()
  c=skirt(a,.903,j)+V((cos(a),sin(a),.45))*.029
  ring(c,u*.045,v*.048,.009,lace,10)
  ball(c,.019,lace,n=10)
for d in [-1,1]:
 for j in range(4):
  a=-pi/2+d*(.17+j*.23)
  strand([V((-.3+.544*cos(a+.16*sin(t*7)),.43*sin(a+.16*sin(t*7)),1.879+t*.383)) for t in [i/12 for i in range(13)]],[.012]*13,lace,7)
for d in [-1,1]:
 for j in range(5):
  a=-pi/2+d*(.112+j*.222)
  u=V((-sin(a),cos(a),0))
  v=V((0,0,1));p=V((-.3+.571*cos(a),.464*sin(a),1.886+.017*cos(j*2)))
  ring(p,u*.058,v*.065,.011,lace,16)
  for h in angles(5):
   ball(p+(u*cos(h)+v*sin(h))*.034,.016,lace,n=10)
# Embossed winding stitches in the bodice and the hem
for band in [0,2]:
 for k in range(2):
  path=[]
  for j in range(961):
   a=tau*j/960
   t=.804+.064*cos((30 if band==0 else 22)*a+pi*k)
   path.append(skirt(a,t,band)+.014*V((cos(a),sin(a),.59)))
  tube(path,.011,lace,7,ref=Z)
group('03 · Locks')
ball(H+V((0,.125,.343)),(1.164,1.01,.922),hair,n=48)
for j in range(23):
 a=-.396+j*(pi+.792)/22;u=V((cos(a),sin(a),0));l=R(.691,1.087)
 strand([H+Z*.965,H+.94*u+Z*.71,H+1.064*u,H+u*1.042+V((-.1,.16,-.52)),H+u*1.09+V((-.537,.332,-l)),H+u+V((-.788,.456,-l+.131))],[.102,.231,.209,.175,.119,.002],hair,40,flat=.81,ridge=.076)
for d in [-1,1]:
 for j in range(4):
  strand([F(0,-.32,1.006),F(.16*d,-.78,.794),F(d*(.28+.137*j),-.86,.503+.08*j),F(d*(.66+.11*j),-.797,.52),F(d*1.03,-.471,.03)],[.125,.207,.172,.108,.004],hair,32,ridge=.036)
 strand([F(.9*d,-.58,.46),F(d*1.057,-.68,.05),F(d*.955,-.754,-.334),F(d*1.124,-.727,-.64),F(d*.923,-.732,-.762)],[.163,.15,.136,.092,.006],hair,40,ridge=.056)
# Raised fine ridges that follow the parting
for side in (-1,1):
 for i in range(17):
  y=-.71+.096*i
  r=sqrt(1-(y/1.01)**2)
  ps=[H+V((side*1.165*r*sin(a),.125+y+.037*sin(a*3),.343+.923*r*cos(a))) for a in [.043+1.17*j/16 for j in range(17)]]
  tube(ps,[.003+.021*sin(pi*j/16) for j in range(17)],hair,9)
for d in [-1,1]:
 for j in range(2):
  strand([F(d*.04,-.856,.727),F(d*.203,-1.012,.501),F(d*.42,-1.033,.404+.098*j),F(d*.717,-.946,.378+.058*j),F(d*.835,-.807,.296)],[.045,.094,.095,.065,.002],hair,32,ridge=.048)
group('04 · Garland')
def crown(a):return F(1.273*cos(a),1.185*sin(a),.621+.047*sin(a*3))
for j,a in enumerate(angles(33)):
 p=crown(a);u=V((-sin(a),cos(a),0));w=V((cos(a),sin(a),.48)).normalized();v=w.cross(u)
 m=blue[[0,1,3,2,0,1][j%6]];r=R(.153,.227)
 for d in [-1,1]:ball(p+u*.105+v*.123*d-w*.05,(.055,.034,.133),leaf,(v*d+u*.7).to_track_quat('Z','Y'),12)
 for h in angles(5):
  t=u*cos(h+j)+v*sin(h+j)
  ball(p+t*r*.598+w*.032,(.076,.048,r*.675),m,(t+.64*w).to_track_quat('Z','Y'),16)
 for h in angles(5):ball(p+w*.081+.028*(u*cos(h)+v*sin(h)),.019,blue[2],n=10)
for j in range(6):
 a=(j+.5)*tau/6
 def path(t):
  h=a+t*tau/6;return F(1.354*cos(h),1.227*sin(h)+.123*max(sin(h),0),.627-.233*sin(t*pi))
 chain(path,20);p=path(.5)-Z*.044
 ball(p,(.08,.021,.08),silver,(0,0,a+pi/6+pi/2))
 for d in ([-1,0,1] if sin(a+.52)>-.72 else []):ball(p-Z*.101+V((-sin(a+.52),cos(a+.52),0))*.038*d,(.014,.014,.036),silver)
chain(lambda t:F(.62*sin(t*tau),.915*cos(t*tau),1.168-.262*cos(t*tau)**2),68)
group('05 · Wind')
def cloth(a,t):
 r=1.066+1.012*t**1.11+.222*cos(a*15+.8*t)*(.138+.936*t)
 return H+V((r*cos(a)-.81*t,r*sin(a)+.424*t+.057,.582-2.838*t+.224*t*sin(5*a)+.14*t*cos(11*a)))
grid('Veil',[[cloth(a,i/42) for a in [pi*j/160 for j in range(161)]] for i in range(43)],veil,False)
for t in [.957,.976,1]:tube([cloth(pi*j/200,t) for j in range(201)],.008,lace,ref=Z)
for j in range(86):
 a=pi*(j+.5)/86
 tube([cloth(a+.017*cos(h),.993+.018*sin(h)) for h in angles(16)+[tau]],.009,lace,7)
# Fine woven veil and scalloped embroidery
for i in range(87):
 a=i*pi/87
 tube([cloth(a+.014*sin(h),.967+.014*cos(h)) for h in angles(12)+[tau]],.006,lace,6)
t=veil.node_tree;bs=t.nodes.get('Principled BSDF')
a=t.nodes.new('ShaderNodeTexVoronoi');a.feature='DISTANCE_TO_EDGE';a.inputs['Scale'].default_value=164;a.inputs['Randomness'].default_value=.09;a.location=(-650,0)
r=t.nodes.new('ShaderNodeValToRGB');r.location=(-385,0)
for elem,val,col in zip(r.color_ramp.elements,[.024,.139],[.81,.155]):
 elem.position=val;elem.color=(col,col,col,1)
t.links.new(a.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],bs.inputs['Alpha'])
group('06 · Black iron')
def slab(n,points,p,u,v,w,r,m,bev=.01):
 k=len(points)
 return mesh(n,[p+x*u+y*v+t*w*r for t in [-1,1] for x,y in points],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,False,bev)
# Intentional clipping gag: the blade enters by the left jaw and exits the crown.
A=sword_hand
exit_point=V((-.067,.289,4.51))
D=(exit_point-A).normalized()
U,B,_=axis(D)
tip=(7.98-A.z)/D.z
blade=tip-.31
def S(t):return A+D*t
tube([S(-1.273),S(.31)],.099,leather,24)
for j in range(12):ring(S(-1.21+.13*j),U*.099,B*.099,.015,iron)
tube([S(-1.53),S(-1.31),S(-1.19)],[.02,.213,.109],steel,4,smooth=False)
slab('Guard',[(-.49,-.12),(.49,-.12),(.49,.104),(0,.173),(-.49,.104)],S(.21),U,D,-B,.162,iron,.035)
for d in [-1,1]:
 for j in [-1,0,1]:ring(S(.21)+j*.282*U+B*d*.164,U*.119,D*.081,.013,steel,4)
# Hollow-ground blade with a continuous bevel up to the point
profile=[(-.433,.009),(-.238,.112),(-.205,.086),(-.164,.054),(0,.051),(.164,.054),(.205,.086),(.238,.112),(.433,.009)]
outline=profile+[(x,-z) for x,z in profile[::-1]]
def section(w,t):
 return [S(t)+U*x*w+B*z*w for x,z in outline[::-1]]
edge=grid('Edge',[section(1,.31),section(1,tip-.714),section(.001,tip)],steel,True,False,True)
edge.data.materials.append(iron)
for poly in edge.data.polygons:
 if poly.index%9 in (2,3,4,5):poly.material_index=1
mod=edge.modifiers.new('Honed','BEVEL');mod.width=.008;mod.segments=2
# Fine nicks on both edges, along the existing blade
for j,(z,side,leng) in enumerate([(3.04,-1,.17),(3.071,-1,.091),(3.73,1,.11),(4.119,-1,.079),(4.93,-1,.166),(5.544,1,.112),(5.97,-1,.076)]):
 for face in (-1,1):
  point=S(z)+side*.419*U+face*.016*B
  tube([point,point-side*U*leng*.36+(.02+.016*(j%2))*D+face*B*leng*.184,point-side*U*leng+face*B*leng*.529+D*(.087 if j%2 else .053)],[.009,.005,.0002],iron,6)

group('07 · Rampart')
N=V((.893,-.45,0)).normalized();T=Z.cross(N);O=V((1.561,-.186,2.074))
def stones(o,u,v,w,rs,nums,height):
 for j,k in enumerate(nums):
  for i in range(k):
   a=tau*i/k+j*.4;l=tau/k
   pt=[(r*cos(a+t*l),r*sin(a+t*l)) for r,t in [(rs[j],.01),(rs[j+1],.01),(rs[j+1],.5),(rs[j+1],.99),(rs[j],.99),(rs[j],.5)]]
   if w==Z:
    pt=[(x+.047*sin(17*y+3*x),y+.05*cos(13*x+4*y)) if x*x+y*y<4 else (x,y) for x,y in pt]
   slab('Ashlar',pt,o,u,v,w,height+R(-.012,.012),random.choice(rocks),.043)
slab('Shield',[(1.31*cos(a),1.797*sin(a)) for a in angles(32)],O,T,Z,N,.147,rocks[2],.049)
stones(O,T*.74,Z,N,[1.45,1.786],[19],.18)
ring(O+N*.154,T*1.01,Z*1.381,.043,iron,60)
tube([O+N*i+Z*z-T*.417 for i,z in [(-.14,.49),(-.576,.49),(-.576,-.117),(-.14,-.117)]],.064,iron)
# Recessed shield cracks and mounts
rng=random.Random(178)
for a in angles(9):
 pts=[]
 for j in range(8):
  r=1.65-.117*j
  t=a+.044*rng.uniform(-1,1)+j*.025
  pts.append(O-N*.147+T*.726*cos(t)*r+Z*sin(t)*r)
 tube(pts,[.021*(1-j/8) for j in range(8)],iron,6,ref=N)
for z in [.49,-.117]:
 h=O-N*.169-T*.417+Z*z
 slab('Bracket',[(-.159,-.1),(.159,-.1),(.159,.1),(-.159,.1)],h,T,Z,N,.033,iron,.021)
 for d in [-1,1]:ball(h+T*.111*d-N*.044,.031,steel)
group('08 · Rime')
for j,(k,l) in enumerate([(23,1.12),(19,1.56),(15,2.046)]):
 for a in angles(k):
  a+=.2*j;u=T*cos(a)*.849+Z*sin(a);v=-T*sin(a)+Z*cos(a);h=l*R(.917,1.166) if sin(a)>0 else l*R(.733,.901)
  ps=[O+N*(.29+.986*cos(t*(1.16+.492*j+.149*cos(7*a)))-.012*j)+h*u*sin(t*1.54)+v*(.195+.125*abs(cos(a)))*t*t for t in [i/10 for i in range(11)]]
  tube(ps,[.047,.071,.092,.118,.122,.116,.097,.069,.044,.023,.001],random.choice(ice[:2] if j!=2 else ice),7,ref=v,smooth=(j==2))
ball(O+.93*N,(.268,.452,.497),ice[1],(0,0,-.42))
for j in range(13):
 a=tau*(j+.37)/13
 u=T*cos(a)*.775+Z*sin(a)
 v=-T*sin(a)+Z*cos(a)
 tube([O+N*(1.288*cos(t*1.915)+.105)+(2.17 if sin(a)>0 else 1.77)*u*sin(t*1.55)-v*.19*t for t in [i/9 for i in range(10)]],[.029,.054,.091,.123,.103,.084,.072,.05,.027,.001],ice[1],5,ref=v,smooth=False)
# Crystal facets split out of the curved outer shell
for j in range(21):
 a=tau*(j+.54)/21
 u=T*cos(a)*.79+Z*sin(a)
 v=-T*sin(a)*.79+Z*cos(a)
 h=(2.34 if sin(a)>0 else 1.84)*rng.uniform(.81,1.02)
 r=rng.uniform(.069,.114)
 def shard(t):
  return O+N*(.043+1.256*cos(t*1.836))+u*(h*sin(t*1.409))+v*t*t*.37
 ps=[shard(t) for t in [.07,.19,.3,.379,.55,.68,.84,1]]
 tube(ps,[.012,r*.674,r*.912,r,r*.72,r*.46,r*.33,.002],ice[j%3],5,ref=v,smooth=False)
 tube([ps[2],ps[3]+v*.044,ps[4]+v*.093,ps[5]+v*.169+N*.092],[r*.51,r*.63,r*.51,.001],ice[1],4,ref=v,smooth=False)
group('09 · Flagstones')
stones(Z*.148,X,Y,Z,[.021,.72,1.494,2.221],[5,10,16],.14)
tube([Z*.017,Z*.232],2.167,rocks[2],96)
# Worn masonry edges
tex=b.data.textures.new('Weathering',type='CLOUDS');tex.noise_scale=.129;tex.noise_depth=2
for o in list(s.objects):
 if o.name.startswith(('Ashlar','Shield')):
  mod=o.modifiers.new('Subdivide','SUBSURF');mod.subdivision_type='SIMPLE';mod.levels=2;mod.render_levels=3
  mod=o.modifiers.new('Chips','DISPLACE');mod.texture=tex;mod.strength=.082;mod.texture_coords='GLOBAL'

group('10 · Studio')
bg=mat('Linen','e1ddd4',.82)
mesh('Sweep',[(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[(0,1,2,3)],bg)
s.world=b.data.worlds.new('North');s.world.color=(.36,.38,.4)
def light(p,power,size,col):
 l=b.data.lights.new('Softbox','AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=col;o=obj('Softbox',l);o.location=p;o.rotation_euler=(Z*3-V(p)).to_track_quat('-Z','Y').to_euler()
light((-4,-5,8),890,3.8,(1,.91,.84));light((4,-3,5),290,4,(.83,.89,1));light((-2,4,9),1380,3,(1,.95,.86))
cam=b.data.cameras.new('Portrait');s.camera=obj('Hero',cam);cam.type='ORTHO';cam.ortho_scale=9.05
def view(a,h):
 d=V((sin(a)*cos(h),-cos(a)*cos(h),sin(h)));s.camera.location=V((-.118,0,4.085))+d*20;s.camera.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
view(-.012,.117)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.max_bounces=6
s.render.resolution_x=960;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.view_settings.look='AgX - Medium High Contrast'
b.context.preferences.filepaths.save_version=0
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='MATERIAL'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Frost.blend'),compress=True)
def render(n,res,samples):
 s.render.resolution_percentage=res;s.cycles.samples=samples;s.render.filepath=os.path.abspath(n+'.png');b.ops.render.render(write_still=True)
if 'spin' in sys.argv:
 os.makedirs('spin',exist_ok=True)
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
 s.render.resolution_x=896;s.render.resolution_y=896
 cam.ortho_scale=9.83
 for i in range(36):
  view(i*tau/36+-.012,.117);s.camera.location+=V((.042,.318,0))
  s.render.resolution_percentage=72;s.cycles.samples=7;s.render.filepath=os.path.abspath('spin/%02d.jpg'%i);b.ops.render.render(write_still=True)
elif 'final' in sys.argv:
 render('Frost',112,36)
 cam.ortho_scale=9.75;view(3.163,.153);render('Back',88,20)
 cam.ortho_scale=10.35;view(.275,.935);render('Top',88,20)
 cam.ortho_scale=9.48;view(-.715,.143);render('Side',88,20)
else:
 render('test',63,10)
 cam.ortho_scale=9.75;view(3.163,.153);render('rear',49,5)
 cam.ortho_scale=9.48;view(-.715,.143);render('toptest',49,6)
