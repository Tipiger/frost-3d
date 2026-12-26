"""Compute independent crease lighting per movable group for the web LOD."""
import numpy as np
import gzip,sys,json,struct,ctypes as c,subprocess,os,tempfile
from pathlib import Path
def bake(src,dest):
 raw=gzip.decompress(Path(src).read_bytes())
 end=4+struct.unpack('<I',raw[:4])[0];meta=json.loads(raw[4:end])
 raw=raw[end:];data=bytearray(raw)
 groups={}
 for g in meta['groups']:
  if g['node'] in ('veil','fx','diamond','round'):continue
  groups.setdefault(g['node'],[]).append(g)
 with tempfile.TemporaryDirectory() as folder:
  lib=Path(folder)/'bake.dylib'
  flags=[]
  if sys.platform=='darwin':
   sdk=subprocess.check_output(['xcrun','--sdk','macosx','--show-sdk-path'],text=True).strip()
   flags=['-isysroot',sdk,'-isystem',sdk+'/usr/include/c++/v1']
  subprocess.run([os.environ.get('CXX','clang++'),*flags,'-std=c++17','-O3','-ffast-math','-fPIC','-shared','-pthread',str(Path(__file__).with_suffix('.cpp')),'-o',str(lib)],check=True)
  fn=c.CDLL(str(lib)).bake
  fn.argtypes=[c.c_int,c.c_void_p,c.c_void_p,c.c_int,c.c_void_p,c.c_int,c.c_float,c.c_int,c.c_void_p]
  fn.restype=None
  for key,gs in groups.items():
   pos=[];normal=[];indices=[];count=0
   for g in gs:
    a=np.frombuffer(raw,'u1',count=g['count']*12,offset=g['p']).reshape(12,-1).T.copy().view('<u4')
    pos.append(np.bitwise_xor.accumulate(a,axis=0).view('<f4').reshape(-1))
    normal.append(np.frombuffer(raw,'<i2',count=g['count']*3,offset=g['n']).astype('f')/32767)
    indices.append(np.frombuffer(raw,'<u2' if g['count']<65536 else '<u4',count=g['nindex'],offset=g['i']).astype('<i4')+count)
    count+=g['count']
   p,n,i=[np.concatenate(x) for x in (pos,normal,indices)]
   io=np.zeros(count,np.uint8)
   dist={'base':.409,'blade':.17,'flower':.187,'shield':.415}.get(key,.338)
   fn(count,p.ctypes.data,n.ctypes.data,len(i)//3,i.ctypes.data,int(os.environ.get('RAYS','32')),dist,int(os.environ.get('WORKERS','4')),io.ctypes.data)
   for j in range(2):
    # Denoise along the triangle edges, preserving normal splits.
    a=i.reshape(-1,3);b=np.roll(a,1,axis=1).ravel()
    vals=np.bincount(i,weights=io[b],minlength=count)/np.maximum(1,np.bincount(i,minlength=count))
    io=np.rint(.75*io+.25*vals).astype(np.uint8)
   start=0
   for g in gs:
    data.extend(bytes((-len(data))%4));g['ao']=len(data)
    data.extend(io[start:start+g['count']].tobytes());start+=g['count']
   print(key,count,'ao',round(io.mean(),1),flush=True)
 header=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
 header+=b' '*(-len(header)%4)
 Path(dest).write_bytes(gzip.compress(struct.pack('<I',len(header))+header+data,compresslevel=6,mtime=0))
if __name__=='__main__':bake(sys.argv[1],sys.argv[2])
