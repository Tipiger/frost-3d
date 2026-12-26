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
skin=mat('Peach','ffb8a8');pink=mat('Blush','f78280');lip=mat('Lip','d97369');dark=mat('Merlot','400e1a');tongue=mat('Rose','dc6165');brow=mat('Umber','562328');white=mat('Porcelain','fff9f2');black=mat('Obsidian','100e18',.28);hair=mat('Pearl','eee8de',.39);shine=mat('Silk','fff8ee');dress=mat('Champagne','e6d4b8',.48,0,.006);lace=mat('Embroidery','fff2d8');veil=mat('Tulle','fffaf5',.6,0,0,0,.31)
silver=mat('Antique','776f61',.3,.83,.012);steel=mat('Honed','898c91',.43,.88,.018);iron=mat('Forged','444750',.5,.8,.025);leather=mat('Grip','2c2021',.53,0,.01)
rocks=[mat('Basalt',n,.58,.16,.21) for n in ['575758','66645f','505053','706e67']]
blue=[mat('Cornflower',n) for n in ['4554c0','667de6','98dafa','303a94']];leaf=mat('Laurel','425843')
ice=[mat('Glacier',c,.16,.025,0,.81) for c in ['aadefc','bbeaff','c5d4ff']]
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
H=V((-.313,-.157,3.385))
def F(x,y,z):return H+V((x-.138*z,y,z+.138*x))
ball(H,(1.09,.94,1.02),skin,(0,-.138,0),64)
for d in [-1,1]:
 rot=(0,-.138,d*.41)
 ball(F(d*.51,-.814,-.11),(.411,.177,.407),white,rot,48)
 ball(F(d*.49,-.889,-.102),(.304,.158,.308),black,rot,48)
 
 strand([F(d*x,y,z) for x,y,z in [(.06,-1.017,.201),(.13,-1.036,.136),(.22,-1.027,.211),(.46,-.999,.401)]],[.011,.032,.022,.002],brow)
 ball(F(d*.055,-.95,.077),(.009,.006,.023),pink,(0,d*.45,0))
def mouth(a,t=1):
 x=.232*t*cos(a);z=-.435+.203*t*sin(a)+.036*t*(1-2*cos(a)**2)
 return F(x,-1.010-.27*z-.0+.24*x*x,z)
grid('Snarl',[[mouth(a,t) for a in angles(64)] for t in [.001,.3,.6,1]],dark,True)
tube([mouth(a) for a in angles(64)+[tau]],.023,lip)
ball(F(0,-.887,-.524),(.129,.035,.051),tongue,(-.28,.12,0))
for d in [-1,1]:
 for x,z,r in [(.052,-.218,.032),(.139,-.266,.028),(.046,-.561,.031),(.146,-.566,.036)]:
  ball(F(x*d,-1.029-.27*z,z),(r,.029,r*1.09),white)
group('02 · Ivory')
for d in [-1,1]:
 p=V((-.28+d*.86,0,.371))
 tube([p,p+Z*.27-X*d*.12,p+Z*.88-X*d*.47],[.13,.15,.228],skin,32)
 ball(p-Y*.095+X*.049*d,(.17,.289,.113),skin,(0,0,d*.46))
 for j in range(5):ball(p+V(((j-2)*.059+.139*d,-.302+.016*d*(j-2),-.039)),.059-.004*d*(j-2),skin)
ball((-.3,0,2.008),(.534,.425,.676),dress)
for j in range(3):
 def skirt(a,t):
  r=[.43,.45,.41][j]+t*[.59,.455,.23][j]+(.082*sin(8*a+j+.5*t)+.018*sin(15*a))*t
  return V((-.3+r*cos(a),r*.89*sin(a),[1.87,1.87,2.22][j]-t*[.91,.696,.55][j]+t*(.058*sin(6*a)+.033*cos(13*a))))
 grid('Flounce',[[skirt(a,i/24) for a in angles(192)] for i in range(25)],lace if j==0 else dress)
 tube([skirt(a,1) for a in angles(240)+[tau]],.022,lace,ref=Z)
 for a in angles(56 if j==0 else 38):
  u=V((-sin(a),cos(a)*.83,0));v=(skirt(a,.8)-skirt(a,1)).normalized()
  ring(skirt(a,1)+v*.043+Z*.018,u*(.061 if j==0 else .051),v*.08,.012,lace,14)
sword_hand=V((-1.298,-.593,1.96))
for d in [-1,1]:
 p=V((-.3+d*.37,0,2.17));h=sword_hand if d<0 else V((.925,-.204,2.34))
 w=(h-p).normalized();u,v,_=axis(w)
 strand([p,p.lerp(h,.5)-Z*.14,h-w*.18],[.22,.196,.244],dress,32,ridge=.07)
 ring(h-w*.195,u*.235,v*.235,.028,lace)
 ball(h,.171,skin)
 for j in range(4):ball(h-Y*.104+Z*(j-1.5)*.072,(.127,.093,.051),skin)
 ball(h+X*(-d*.114)+Z*.047,(.077,.097,.104),skin)
for a in angles(32):ball((-.3+.531*cos(a),.446*sin(a),2.347+.25*sin(a)),.044,silver,None,12)
ball((-.3,-.46,2.09),(.095,.045,.11),silver)
for j in (0,2):
 for a in angles(66 if j==0 else 48):
  u=V((-sin(a),cos(a)*.89,0));v=(skirt(a,.8)-skirt(a,1)).normalized()
  c=skirt(a,.903)+V((cos(a),sin(a),.45))*.029
  ring(c,u*.045,v*.048,.009,lace,10)
  ball(c,.019,lace,n=10)
for d in [-1,1]:
 for j in range(4):
  a=-pi/2+d*(.17+j*.23)
  strand([V((-.3+.544*cos(a+.16*sin(t*7)),.43*sin(a+.16*sin(t*7)),1.879+t*.383)) for t in [i/12 for i in range(13)]],[.012]*13,lace,7)
group('03 · Locks')
ball(H+V((0,.125,.343)),(1.164,1.01,.894),hair,n=48)
for j in range(23):
 a=-.44+j*(pi+.88)/22;u=V((cos(a),sin(a),0));l=R(.64,1.067)
 strand([H+Z*.965,H+.94*u+Z*.71,H+1.064*u,H+u*1.079+V((-.1,.16,-.52)),H+u*1.09+V((-.314,.375,-l)),H+u+V((-.464,.56,-l+.17))],[.112,.255,.249,.218,.151,.004],hair,40,flat=.81,ridge=.046)
for d in [-1,1]:
 for j in range(4):
  strand([F(0,-.32,1.003),F(.16*d,-.78,.794),F(d*(.28+.137*j),-.86,.503+.08*j),F(d*(.66+.11*j),-.797,.52),F(d*1.03,-.471,.03)],[.125,.207,.172,.108,.004],hair,32,ridge=.036)
 strand([F(.9*d,-.58,.46),F(d*1.06,-.61,.05),F(d*.996,-.666,-.334),F(d*1.145,-.69,-.64),F(d*.989,-.694,-.835)],[.163,.15,.136,.092,.006],hair,40,ridge=.056)
group('04 · Garland')
def crown(a):return F(1.268*cos(a),1.16*sin(a),.683+.036*sin(a*3))
for j,a in enumerate(angles(33)):
 p=crown(a);u=V((-sin(a),cos(a),0));w=V((cos(a),sin(a),.48)).normalized();v=w.cross(u)
 m=blue[[0,1,3,2,0,1][j%6]];r=R(.137,.199)
 for d in [-1,1]:ball(p+u*.105+v*.123*d-w*.05,(.055,.034,.133),leaf,(v*d+u*.7).to_track_quat('Z','Y'),12)
 for h in angles(5):
  t=u*cos(h+j)+v*sin(h+j)
  ball(p+t*r*.598+w*.032,(.072,.046,r*.67),m,(t+.64*w).to_track_quat('Z','Y'),16)
 for h in angles(5):ball(p+w*.081+.028*(u*cos(h)+v*sin(h)),.019,blue[2],n=10)
for j in range(6):
 a=(j+.5)*tau/6
 def path(t):
  h=a+t*tau/6;return F(1.376*cos(h),1.224*sin(h),.661-.259*sin(t*pi))
 chain(path,20);p=path(.5)-Z*.044
 ball(p,(.089,.025,.089),silver,(0,0,a+pi/6+pi/2))
 for d in [-1,0,1]:ball(p-Z*.101+V((-sin(a+.52),cos(a+.52),0))*.038*d,(.014,.014,.036),silver)
chain(lambda t:F(.635*sin(t*tau),.88*cos(t*tau),1.109-.23*cos(t*tau)**2),68)
group('05 · Wind')
def cloth(a,t):
 r=1.24+.92*t**1.6+.195*cos(a*15+.8*t)*(.32+t)
 return H+V((r*cos(a)-.81*t,r*sin(a)+.236*t,.63-2.89*t+.224*t*sin(5*a)+.14*t*cos(11*a)))
grid('Veil',[[cloth(a,i/42) for a in [pi*j/160 for j in range(161)]] for i in range(43)],veil,False)
for t in [.957,.976,1]:tube([cloth(pi*j/200,t) for j in range(201)],.008,lace,ref=Z)
for j in range(86):
 a=pi*(j+.5)/86
 tube([cloth(a+.017*cos(h),.993+.018*sin(h)) for h in angles(16)+[tau]],.009,lace,7)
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
slab('Edge',[(-.433,0),(.433,0),(.433,blade-.68),(0,blade),(-.433,blade-.68)],S(.31),U,D,-B,.084,steel,.034)
for d in [-1,1]:
 slab('Fuller',[(-.237,0),(.237,0),(.237,blade-.80),(0,blade-.392),(-.237,blade-.80)],S(.31)+d*B*.082,U,D,-B,.026,iron,.02)
 for h in [-1,1]:tube([S(.4)+U*h*.237+B*d*.107,S(tip-.80)+U*h*.237+B*d*.107,S(tip-.392)+B*d*.107],.014,steel)
group('07 · Rampart')
N=V((.954,-.30,0)).normalized();T=Z.cross(N);O=V((1.61,-.072,2.08))
def stones(o,u,v,w,rs,nums,height):
 for j,k in enumerate(nums):
  for i in range(k):
   a=tau*i/k+j*.4;l=tau/k
   pt=[(r*cos(a+t*l),r*sin(a+t*l)) for r,t in [(rs[j],.01),(rs[j+1],.01),(rs[j+1],.5),(rs[j+1],.99),(rs[j],.99),(rs[j],.5)]]
   slab('Ashlar',pt,o,u,v,w,height+R(-.01,.01),random.choice(rocks),.034)
slab('Shield',[(1.31*cos(a),1.815*sin(a)) for a in angles(32)],O,T,Z,N,.147,rocks[2],.049)
stones(O,T*.74,Z,N,[1.45,1.786],[19],.18)
ring(O+N*.154,T*1.01,Z*1.381,.043,iron,60)
tube([O+N*i+Z*z-T*.354 for i,z in [(-.14,.56),(-.653,.56),(-.653,-.16),(-.14,-.16)]],.064,iron)
group('08 · Rime')
for j,(k,l) in enumerate([(23,1.12),(19,1.56),(15,1.894)]):
 for a in angles(k):
  a+=.2*j;u=T*cos(a)*.78+Z*sin(a);v=-T*sin(a)+Z*cos(a);h=l*R(.845,1.126)
  ps=[O+N*(.249+.98*cos(t*(1.15+.466*j))-.012*j)+h*u*sin(t*1.54)+v*.265*t*t for t in [i/10 for i in range(11)]]
  tube(ps,[.099,.138,.165,.174,.151,.139,.111,.081,.052,.028,.001],random.choice(ice[:2] if j!=2 else ice),6,ref=v,smooth=True)
ball(O+.93*N,(.31,.492,.58),ice[1],(0,0,-.42))
for j in range(13):
 a=tau*(j+.37)/13
 u=T*cos(a)*.89+Z*sin(a)
 v=-T*sin(a)+Z*cos(a)
 tube([O+N*(1.16*cos(t*1.74)+.12)+1.835*u*sin(t*1.55)-v*.19*t for t in [i/9 for i in range(10)]],[.029,.054,.091,.123,.103,.084,.072,.05,.027,.001],ice[1],5,ref=v,smooth=False)
group('09 · Flagstones')
stones(Z*.148,X,Y,Z,[.021,.72,1.494,2.221],[5,10,16],.14)
tube([Z*.017,Z*.232],2.167,rocks[2],96)
group('10 · Studio')
bg=mat('Linen','c9c5bd',.82)
mesh('Sweep',[(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[(0,1,2,3)],bg)
s.world=b.data.worlds.new('North');s.world.color=(.49,.51,.56)
def light(p,power,size,col):
 l=b.data.lights.new('Softbox','AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=col;o=obj('Softbox',l);o.location=p;o.rotation_euler=(Z*3-V(p)).to_track_quat('-Z','Y').to_euler()
light((-4,-5,8),770,4,(1,.91,.84));light((4,-3,5),410,4,(.83,.89,1));light((-2,4,9),1030,3,(1,.95,.86))
cam=b.data.cameras.new('Portrait');s.camera=obj('Hero',cam);cam.type='ORTHO';cam.ortho_scale=9.23
def view(a,h):
 d=V((sin(a)*cos(h),-cos(a)*cos(h),sin(h)));s.camera.location=V((-.118,0,4.085))+d*20;s.camera.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
view(-.049,.121)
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
 cam.ortho_scale=10.8
 for i in range(36):
  view(i*tau/36-.049,.146);s.camera.location+=V((.195,.93,0))
  s.render.resolution_percentage=68;s.cycles.samples=5;s.render.filepath=os.path.abspath('spin/%02d.jpg'%i);b.ops.render.render(write_still=True)
elif 'final' in sys.argv:
 render('Frost',100,32)
 cam.ortho_scale=9.75;view(3.075,.198);render('Back',80,16)
 cam.ortho_scale=11.48;view(.26,1.06);render('Top',80,16)
else:
 render('test',55,6)
 cam.ortho_scale=9.75;view(3.075,.198);render('rear',42,4)
 cam.ortho_scale=11.48;view(.26,1.06);render('toptest',42,4)
