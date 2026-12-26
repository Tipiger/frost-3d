"""Generate one fully offline HTML file. No JavaScript runtime is needed to open it."""
from pathlib import Path
import sys,base64,subprocess,os,shutil,tempfile,json
CODE=Path(__file__).resolve().parent
GALLERY=[
 ('Hero','主视图','棱锥剑尾 · 大剑由下颌贯入，从花冠内侧的发顶穿出。'),
 ('Frost','正面','棱锥剑尾 · 眼眉、口腔、裙摆和盾面冰棱。'),
 ('Top','俯视','发顶分缝、链环、斜穿的剑刃与石板地台。'),
 ('Side','侧面','圆帽剑尾 · 持剑手、握把与石盾内侧。'),
 ('Back','背面','花冠垂链、风中的发束与头纱滚边。'),
 ('Assembly','分件图','大剑、人物、地台、石盾、冰晶分别摆放。'),
 ('Pommels','剑尾对照','左侧棱锥，右侧圆帽。两者共用剑柄接口。'),
 ('Portrait','面雕近景','脸、嘴唇和口腔连成一体。眼白、瞳孔、牙齿和眉毛可分开编辑。'),
 ('Clay','白模','统一表面材质，保留头纱透光和眼、口的明暗区别。')]
def pack(source,payload,full,output,modules):
 source,payload,output,modules=map(lambda p:Path(p).resolve(),[source,payload,output,modules])
 executable=modules/'.bin'/'esbuild';lic=(modules/'three'/'LICENSE').read_text()
 opts=[str(executable),str(CODE/'viewer.js'),'--bundle','--format=iife','--target=es2020','--minify','--legal-comments=none','--charset=utf8']
 with tempfile.TemporaryDirectory() as folder:
  js=Path(folder)/'app.js'
  subprocess.run(opts+['--outfile='+str(js)],check=True,env={**os.environ,'NODE_PATH':str(modules)})
  body=js.read_text().replace('</script','<\\/script')
  gallery=[]
  for key,title,desc in GALLERY:
   inp=source/(key+'.png')
   if not inp.exists():
    if os.getenv('PARTIAL'):continue
    raise FileNotFoundError(inp)
   target=Path(folder)/(key+'.jpg')
   if shutil.which('sips'):
    subprocess.run(['sips','-s','format','jpeg','-s','formatOptions','92',str(inp),'--out',str(target)],check=True,stdout=subprocess.DEVNULL)
   else:
    from PIL import Image
    Image.open(inp).convert('RGB').save(target,quality=92)
   data='data:image/jpeg;base64,'+base64.b64encode(target.read_bytes()).decode()
   gallery.append(dict(id=key,label=title,note=desc,data=data))
  assert gallery
  template=(CODE/'studio.html').read_text()
  template=template.replace('@@APP@@','/*!\n'+lic+'\n*/\n'+body)
  template=template.replace('@@GALLERY@@',json.dumps(gallery,ensure_ascii=False,separators=(',',':')))
  template=template.replace('@@MODEL@@',base64.b64encode(payload.read_bytes()).decode())
  template=template.replace('@@HIGH@@',base64.b64encode(Path(full).read_bytes()).decode())
  output.write_text(template)
  print(output,len(gallery),'plates',len(template),'chars')
if __name__=='__main__':pack(*sys.argv[1:])
