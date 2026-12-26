from core import *
from layout import *
import palette as P
def camera(name,w,h,cx,cy,pixel,el,az):
 cam=b.data.cameras.new(name)
 o=b.data.objects.new('CAM · '+name,cam)
 collections['studio'].objects.link(o)
 u=V((cos(az),sin(az),0));g=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
 inv,roll,shift=optics.get(name,(0,0,0))
 up=g.cross(u)
 u,up=u*cos(roll)+up*sin(roll),up*cos(roll)-u*sin(roll)
 distance=1/inv if inv>1e-6 else 28
 o.location=g*distance+u*((w*(.5+shift)-cx)/pixel)+up*((cy-h*.5)/pixel)
 o.rotation_euler=basis(u,up,g).to_euler()
 cam.type='ORTHO';cam.ortho_scale=max(w,h)/pixel;cam.clip_end=2000
 if inv:
  cam.type='PERSP'
  cam.lens=cam.sensor_width*pixel*distance/max(w,h)
  cam.shift_x=-shift*w/max(w,h)
 cam.display_size=.25;cam.passepartout_alpha=1;o['尺寸']=[w,h]
 store[name]=o
 return o
def use_camera(name,factor=1):
 cam=store[name];sc.camera=cam
 w,h=cam['尺寸'];sc.render.resolution_x=round(w*factor);sc.render.resolution_y=round(h*factor)
 sc.render.resolution_percentage=100
def light(name,p,power,size,col,look=(0,0,2.98),height=None):
 l=b.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=col
 if height is not None:l.shape='RECTANGLE';l.size_y=height
 o=b.data.objects.new(name,l);collections['studio'].objects.link(o)
 o.location=p;o.rotation_euler=(V(look)-V(p)).to_track_quat('-Z','Y').to_euler()
 return o
def studio():
 activate('studio')
 mesh('无缝影棚',[(-1600,-1600,-.257),(1600,-1600,-.257),(1600,1600,-.257),(-1600,1600,-.257)],[(0,1,2,3)],P.bg,False)
 sc.world=b.data.worlds.new('Softbox');sc.world.color=(.32,.331,.356)
 light('柔光箱 · 主光',(-4.6,-4.9,8.45),726,4.31,(1,.92,.846))
 light('柔光箱 · 补光',(4,-3.69,5.71),204,3.52,(.776,.86,1))
 light('后侧轮廓',(-2,3.9,8.3),1077,3.742,(1,.961,.902))
 light('冰晶反光板',(5.77,.739,4.51),154,.731,(.757,.882,1),height=4.75)
 light('剑锋反光板',(-3.81,-1,6.512),121,1.01,(.92,.96,1),height=5)
 for n,v in studies.items():
  if n in optics or n in os.environ.get('RENDER','').split(',') or not high:camera(n,*v)
 b.context.view_layer.update()
 for o in collections['studio'].objects:
  if o.type in ('LIGHT','MESH'):o.hide_set(True)
  o.hide_select=True
 use_camera('Front')
 sc.render.engine='CYCLES';sc.cycles.use_denoising=True
 sc.cycles.samples=64;sc.cycles.max_bounces=14;sc.cycles.transparent_max_bounces=24
 sc.cycles.transmission_bounces=13
 sc.cycles.sample_clamp_indirect=4
 sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.022
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
 sc.render.use_file_extension=True
def render(name,factor=.57,ns=6,target=None):
 use_camera(name,factor);sc.cycles.samples=ns
 sc.render.filepath=str(Path(target or (name+'.png')).resolve())
 b.ops.render.render(write_still=True)
