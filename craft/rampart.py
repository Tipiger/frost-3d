"""Chipped megalith. Continuous bevels wrap between the two sculpted faces."""
from core import *
from layout import *
from stone import grain,val,sorted_dist
import palette as P
def slab_body():
 # Local X is across the shield, Y runs upright, Z faces the impact.
 rng=np.random.default_rng(5547)
 n=steps(464,128);m=steps(143,42)
 angles0=np.arange(n)*tau/n
 a=angles0+.00087*np.sin(angles0*17)
 u=np.cos(a);v=np.sin(a)
 # Softly squared outline with broad flats at the top and heel.
 power=2.93-.323*v+.272*np.cos(2*a+.587)
 k=(abs(u)**power+abs(v)**power)**(-1/power)
 u=u*k;v=v*k
 outer=1+.01*np.cos(11*a+.5)+.009*np.sin(5*a)+.007*np.sin(22*a+.23)
 for angle,d,width in [(.612,.026,.063),(1.096,.041,.019),(1.86,.047,.037),(2.436,.052,.024),(3.364,.029,.027),(4.083,.041,.057),(4.668,.016,.038),(5.638,.037,.039)]:
  outer-=d*np.exp(-((a-angle)/width)**2)
 ou=u*outer*1.623;ov=v*outer*1.84
 # Seat the shield on a short chipped foot without losing the slanted rim.
 ov-=.062*np.exp(-((a-4.712)/.441)**2)
 ov=np.maximum(ov,-1.837+.017*np.sin(a*49))
 sites=[(-1.22,.74),(-1.43,.28),(-1.582,-.479),(-.99,-1.57),(-.272,-1.88),(.745,-1.48),(1.286,-.993),(1.601,-.082),(1.489,.804),(.794,1.524),(.281,1.814),(-.36,1.747),(-1.016,1.462),(-.493,.871),(.28,.961),(.848,.331),(-.069,-.099),(-.522,-.71),(.425,-.875)]
 # Cross-section at the rim. Back ridges, round-over, chipped sides, then front rim.
 stations=[(.002+.94*t/m,-.179) for t in range(m+1)]
 cut1=len(stations)
 stations+=[(.959,-.177),(.972,-.169),(.983,-.158),(.991,-.139),(.999,-.123)]
 stations+=[(1,-.11+.22*i/steps(18)) for i in range(steps(18)+1)]
 stations+=[(.999,.123),(.991,.139),(.983,.158),(.972,.169),(.959,.177)]
 cut2=len(stations)
 stations+=[(.002+.94*t/m,.179) for t in reversed(range(m+1))]
 t=np.asarray(stations)
 r=t[:,0,None];z=t[:,1,None]
 x=ou*r;y=ov*r
 rock=grain(4.65*x,4.65*y,z*5+.489,4)
 wear=np.minimum(1,np.maximum(0,(r-.89)*9.4))
 p=x+.068*grain(3.07*x+6,3.07*y-2,z)
 q=y+.078*grain(3.07*x-17,3.07*y+32,z)
 c=sorted_dist(p,q,sites)
 fracture=(.069*np.exp(-c*39)+.033*np.exp(-c*14))*np.clip((r-.386)*2.74+.51,0,1)
 # Pocked back face and hairline strata in the centre. The dark cavity is real relief.
 cav=np.zeros_like(x)
 for _ in range(82):
  xx,yy=rng.uniform(-1.414,1.414),rng.uniform(-1.69,1.69)
  if (xx+.43)**2<.097 and abs(yy-.267)<.65:continue
  radius=rng.uniform(.014,.071)
  dist=(((x-xx+.012*rock)/radius)**2+((y-yy)/radius*.815)**2)
  cav+=rng.uniform(.009,.044)*np.exp(-dist*1.477)
 shape=np.sqrt((x-.14)**2+(y-.04)**2)
 strata=.008*np.sin(101*shape+7*grain(x*2.3,y*2.37,z*3)+np.sin(17*y))+.008*np.sin(33*shape+3*rock)
 rim=np.exp(-((r-.899)/.056)**2)
 rough=.017*rock+.013*grain(9*x,9*y,z*12)+.009*abs(rock)-fracture-cav
 relief=np.where(z<0,rough-.014+.012*val(x*.9,y*1.3),.465*rough+.031*rim+strata-.0256)
 relief*=np.minimum(1,r*34)
 z2=z*(1+.21*wear)+np.sign(z)*relief*np.clip((abs(z)-.046)*8,0,1)
 shear=(.024*rock+.021*grain(3.91*x,4.51*y,z*5+13)-.421*fracture)*wear
 x+=u*shear;y+=v*shear
 ar=O.to_tuple()+np.stack((x,y,z2),axis=2)@np.array([T,K,N])
 ar[:,:,2]-=ar[:,:,2].min()+.048
 # Slightly ease only the heel so the slab sits on the flagstones.
 ar[:,:,2]=np.maximum(ar[:,:,2],-.009)
 faces=skin_faces(n,len(t),cap=True)
 o=mesh('巨岩盾 · 破面与凿痕',ar.reshape(-1,3),faces,P.rocks[0],True,center=O)
 assign(o,P.rocks[1],range((cut1-2)*n,(cut2+3)*n))
 assign(o,P.shale,range((cut2+4)*n,len(faces)-2))
 # Pigment the deep fissures independently from lighting.
 mask=(fracture+cav)[:-1].reshape(-1)
 assign(o,P.rocks[6],np.where(mask>.047)[0].tolist())
 # Keep the chisel work angular at the silhouette.
 tris=1 if high else 2
 for j in range(cut1*n,cut2*n,tris):o.data.polygons[j].use_smooth=False
 return o
def handle():
 z0=.267
 for d in [-1,1]:
  z=z0+d*.361
  # Riveted plate, screw collars and a radiused handle.
  h=shield_xyz(gripU,z,-.204)
  shape=[(-.118,-.061),(-.094,-.102),(.099,-.102),(.131,-.061),(.131,.068),(.083,.101),(-.088,.101),(-.118,.068)]
  slab('安装板 · '+str(d),shape,h,T,K,N,.051,P.iron,.013)
  lathe('压座',h,-N,[(.034,.096),(.067,.089),(.079,.073),(.091,.069)],P.gun,40,ref=K)
  for i in [-1,1]:
   p=h+.087*T*i+.048*K*d-.052*N
   lathe('铆钉',p,-N,[(0,.022),(.012,.022),(.02,.013)],P.steel,16,ref=K)
 path=[]
 for q in [.169,.218,.282,.334]:
  path.append(shield_xyz(gripU,z0-.361,-q))
 for a in np.linspace(0,pi/2,12):
  path.append(shield_xyz(gripU,z0-.27-.091*cos(a),gripN+.091-.091*sin(a)))
 for a in np.linspace(0,pi/2,12):
  path.append(shield_xyz(gripU,z0+.27+.091*sin(a),gripN+.091-.091*cos(a)))
 for q in [.334,.269,.218,.169]:
  path.append(shield_xyz(gripU,z0+.361,-q))
 tube('盾把 · 折弯握杆',path,.0591,P.iron,28,hint=T)
 for d in [-1,1]:
  lathe('握柄 · 止环',SH,K*d,[(.218,.060),(.223,.066),(.244,.066),(.249,.061)],P.steel,32,ref=T)
def create():
 activate('shield');slab_body();handle()
