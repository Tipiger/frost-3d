"""Shared landmarks, contact frames, collection pivots, camera calibration."""
from core import *
LAND=V((-.322,0,0))
# +X points right in the hero shot, +Z is up, forward is -Y.
H=V((-.526,-.22,2.921))
HR=rot(-.048,-.216,.185)
def F(x,y,z):return H+HR@V((x,y,z))
A=V((-1.311,-.603,1.782))
TIP=V((1.559,1.019,7.058))
D=unit(TIP-A);L=(TIP-A).length
U,B,_=section(D,Y)
# blade is given a slight twist about its longitudinal axis
U=Quaternion(D,.154)@U;B=D.cross(U)
def S(t,x=0,y=0):return A+t*D+x*U+y*B
N=unit((.939,-.343,.082))
T=unit(Z.cross(N));K=N.cross(T)
O=V((1.342,-.245,1.862))
gripU=-.393
gripN=-.395
def shield_xyz(u,v,d=0):return O+u*T+v*K+d*N
SH=shield_xyz(gripU,.267,gripN)
E=shield_xyz(-.004,.481,.244)
def point_on_fx(u,v,d):return E+T*u+K*v+N*d
studies={
 'Front':(1037,1382,509,1236,161.65,.155,-.019),
 'Hero':(1020,1359,509,1217,158.1,.142,-.275),
 'Top':(1188,1188,594,852,143.25,.938,-.048),
 'Side':(1111,1364,551,1197,159.0,.128,-.716),
 'Back':(1002,1336,503,1197,156.3,.115,2.916),
}
# Calibrated inverse distance, roll and horizontal shift for each view
optics={'Top':(.02853,.02826,-.25633),'Hero':(.005,.006,.001),
 'Side':(.01005,.033,-.011),'Back':(.016,-.006,-.032),'Front':(.00234,-.006,.0015)}
def init():
 part('figure','01  人物',LAND,None,4,'CIRCLE',.6,'人物整体，剑、盾、冰晶不跟随')
 part('head','01.1  头部',H,'figure',4,'SPHERE',.23,'含五官、头发、花环和头纱')
 part('face','脸与表情',H,'head',4,size=.095)
 part('hair','发束与分缝',F(0,0,.67),'head',5,size=.132)
 part('flower','花冠与垂饰',F(0,0,.595),'head',5,size=.102)
 part('veil','头纱与滚边',F(0,.923,.552),'head',5,size=.161)
 part('torso','01.2  婚纱与首饰',LAND+Z*1.54,'figure',4,size=.179)
 part('swordarm','01.3  持剑臂',V((-.83,-.06,1.967)),'figure',4,size=.142)
 part('guardarm','01.4  持盾臂',V((.145,-.1,1.979)),'figure',4,size=.142)
 part('legs','01.5  腿与足',LAND+Z*1.07,'figure',4,size=.165)
 part('blade','02  贯穿大剑',A,None,2,'ARROWS',.387,'以握点为转轴。剑刃从下颌穿到头顶，保留此相交关系')
 part('shield','03  石盾',SH,None,3,'ARROWS',.343,'以握把中心旋转，含盾体和握把')
 part('fx','04  冰晶特效',E,None,6,'ARROWS',.295,'冲击中心为原点，独立于盾牌')
 part('base','05  地台',ZERO,None,8,'CIRCLE',2.265,'地台顶面中心')
 collection('studio','06  摄影与灯光',color=7)
 control('studio','STUDIO',ZERO,size=.105)
studies.update({'Face':(880,790,582,1552,424,.102,-.04),
 'Profile':(880,790,575,1552,424,.094,-.83),
 'Foot':(980,694,583,630,280,.126,-.08)})
studies.update({'Hilt':(650,800,1135,766,608,.163,-.204)})
studies.update({'TrueSide':(920,850,482,1612,419,.012,-1.374),'TrueRight':(920,850,444,1612,419,.014,1.789),'Detail':(832,656,369,1150,302,.174,-.337)})
studies['Grip']=(820,610,1277,1578,669,.119,-.194)
studies['Knuckle']=(742,623,-336,2078,810,.102,-.318)
studies['Toe']=(915,473,1664,269,1040,.39,-.034)
