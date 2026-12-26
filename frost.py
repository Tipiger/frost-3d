"""Build the editable edition in a separate folder, using a Python with bpy."""
import subprocess,sys,os,argparse
from pathlib import Path
CODE=Path(__file__).resolve().parent/'craft'
def launch(script,*args,**variables):
 subprocess.run([sys.executable,str(CODE/script),*map(str,args)],check=True,env={**os.environ,**variables})
def main():
 parser=argparse.ArgumentParser(description='霜誓 04 · 总装与分件')
 parser.add_argument('folder',type=Path,nargs='?',default=Path('rebuild'))
 parser.add_argument('--render',action='store_true')
 parser.add_argument('--render-only',action='store_true')
 parser.add_argument('--threads',type=int,default=8)
 args=parser.parse_args()
 dest=args.folder.resolve();master=dest/'Frost.blend'
 if not args.render_only:
  if master.exists() or (dest/'Parts').exists():parser.error('输出位置已有工程，请另选空目录。')
  launch('pack.py',dest,QUALITY='final',ONLY='',RENDER='',PACK_ONLY='')
 if args.render or args.render_only:
  if not master.exists():parser.error('找不到要渲染的总装。')
  for size,ns,keys in [('1.64','80',['Hero','Front']),('1.52','68',['Side','Top','Back','Clay']),('1.48','62',['Assembly','Pommels','Portrait'])]:
   launch('plates.py',*keys,PROJECT=str(master),OUTPUT=str(dest),SCALE=size,SAMPLES=ns,WORKERS=str(max(1,args.threads)))
if __name__=='__main__':main()
