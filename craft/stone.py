"""Deterministic three-dimensional weathering. Vectorised lattice noise."""
import numpy as np
def val(x,y,z=0):
 x=np.asarray(x);y=np.asarray(y);z=np.asarray(z)
 ix=np.floor(x);iy=np.floor(y);iz=np.floor(z)
 fx=x-ix;fy=y-iy;fz=z-iz
 k=ix+57*iy+113*iz
 def h(q):
  a=43982.343092*np.sin(.766782*q+1.643)
  return (a-np.floor(a))*2-1
 def smooth(x):return x*x*(3-2*x)
 u=smooth(fx);v=smooth(fy);w=smooth(fz)
 def lerp(x,y,t):return x+t*(y-x)
 def layer(z):
  return lerp(lerp(h(z),h(z+1),u),lerp(h(z+57),h(z+58),u),v)
 return lerp(layer(k),layer(k+113),w)
def grain(x,y,z,level=3):
 out=val(x,y,z)
 if level>1:out=out+.52*val(2.22*x-5,2.24*y-17,2*z+3)
 if level>2:out=out+.28*val(5.11*x+7,5.14*y+13,4.12*z-44)
 if level>3:out=out+.139*val(9.77*x,9.81*y,10.368*z)
 return out
def sorted_dist(x,y,points):
 # Difference between the nearest two squared distances to a tessellation site.
 h=np.full(np.shape(x),1e9);g=np.full(np.shape(x),1e9)
 for u,v in points:
  d=(x-u)**2+(y-v)**2
  g=np.minimum(g,np.maximum(h,d))
  h=np.minimum(h,d)
 return np.sqrt(g)-np.sqrt(h)
