"""Build the single-file browser edition from a completed Blender render set."""
import argparse,sys,os,subprocess,tempfile
from pathlib import Path
from frost import launch
def main():
 p=argparse.ArgumentParser()
 p.add_argument('folder',nargs='?',default='rebuild',type=Path)
 p.add_argument('--modules',type=Path,required=True,help='isolated node_modules containing three and esbuild')
 p.add_argument('--threads',type=int,default=4)
 a=p.parse_args();folder=a.folder.resolve()
 if not (folder/'Frost.blend').exists():p.error('未找到 Frost.blend')
 with tempfile.TemporaryDirectory() as loc:
  tmp=Path(loc);work=str(max(1,a.threads))
  for tag,src,n in [('LQ','',24),('HQ',str(folder/'Frost.blend'),40)]:
   file=tmp/(tag+'.bin.gz')
   launch('payload.py',file,QUALITY='lite',MASTER=src,ONLY='',RENDER='')
   launch('ambient.py',file,tmp/(tag+'.gz'),RAYS=str(n),WORKERS=work)
  launch('viewer.py',folder,tmp/'LQ.gz',tmp/'HQ.gz',folder/'Frost.html',a.modules.resolve(),PARTIAL='')
if __name__=='__main__':main()
