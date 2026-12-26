/* FROST 04. Local Three.js proofing desk for the five independent subassemblies. */
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {makeGLB} from './webglb.js';
import {icons} from './symbols.js';
const $=id=>document.getElementById(id), all=q=>Array.from(document.querySelectorAll(q));
const svg=name=>'<svg aria-hidden="true" viewBox="0 0 24 24">'+icons[name]+'</svg>';
all('[data-symbol]').forEach(o=>o.outerHTML=svg(o.dataset.symbol));
const pics=JSON.parse($('pics').textContent);
$('loading').style.backgroundImage='url("'+pics[0].data+'")';
const parts=['figure','blade','shield','fx','base'];
const sub=['head','face','hair','flower','veil','torso','swordarm','guardarm','legs'];
const selectables=[...parts,...sub];
const labels={figure:'人物',head:'头部整体',face:'脸与表情',hair:'发束',flower:'花冠与垂饰',veil:'头纱',torso:'婚纱与首饰',swordarm:'持剑臂',guardarm:'持盾臂',legs:'腿与足',blade:'贯穿大剑',shield:'石盾',fx:'冰晶特效',base:'地台',round:'圆帽剑尾',diamond:'棱锥剑尾'};
const notes={blade:'以握点为转轴。剑刃贯穿头部是原设。',fx:'以盾面冲击点为中心，可独立调整。',shield:'以握把为转轴。手和冰晶不会跟随移动。',figure:'人物的子部件会随人物移动。剑、盾、冰晶和地台保留各自坐标。',head:'头部包含表情、发束、花冠与头纱。'};
const view=$('view'),panel=$('panel');
let statusTimer,photoIndex=0,photoMode=false,ready=false,more=false;
function toast(msg,ms=2800){clearTimeout(statusTimer);$('toast').textContent=msg;$('toast').hidden=false;statusTimer=setTimeout(()=>$('toast').hidden=true,ms)}
function button(id,fn){$(id).addEventListener('click',fn)}
function download(content,name){
 const a=document.createElement('a'),url=typeof content==='string'?content:URL.createObjectURL(content);
 a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
 if(typeof content!=='string')setTimeout(()=>URL.revokeObjectURL(url),5000);
}
function setPhoto(idx){
 photoIndex=(idx+pics.length)%pics.length;const p=pics[photoIndex];
 $('plate').src=p.data;$('plate').alt=p.label;$('photoTitle').textContent=p.label;$('photoNote').textContent=p.note;
 all('#galleryList button').forEach((btn,j)=>btn.classList.toggle('on',j===photoIndex));
}
pics.forEach((p,i)=>{
 const btn=document.createElement('button');btn.innerHTML='<img alt="" src="'+p.data+'"><span>'+p.label+'</span>';
 btn.onclick=()=>setPhoto(i);$('galleryList').append(btn);
});
function switchTab(gallery){
 if(!gallery&&!ready)return;
 photoMode=gallery;
 ['view','modelPanel','stageUI'].forEach(k=>$(k).hidden=gallery);
 ['gallery','galleryPanel'].forEach(k=>$(k).hidden=!gallery);
 $('loading').hidden=gallery||ready;$('modelTab').classList.toggle('on',!gallery);$('galleryTab').classList.toggle('on',gallery);
 $('undo').hidden=$('redo').hidden=$('import').hidden=$('saveGLB').hidden=$('saveJSON').hidden=gallery;
 $('panel').scrollTop=0;
 if(!gallery)resize();
}
button('prev',()=>setPhoto(photoIndex-1));button('next',()=>setPhoto(photoIndex+1));
button('modelTab',()=>switchTab(false));button('galleryTab',()=>switchTab(true));setPhoto(0);
function menu(show){$('exportMenu').hidden=!show;$('export').setAttribute('aria-expanded',String(show))}
button('export',()=>menu($('exportMenu').hidden));document.addEventListener('click',e=>{if(!e.target.closest('#export'))menu(false)});
let scene,cam,renderer,orbit,world,shade,sun,views,info,queued=false,spinning=false;
const nodes={},templates={},shapes=[],meshMat=new Map();
let quality='asset',loading=false,dragEnd=0;const proxy=new Map();
let picked='figure',mode='color',viewKey='Hero',state,history=[],redo=[],updating=false,moveStart;
const V=(...xyz)=>new T.Vector3(...xyz);
const basePose=()=>({t:[0,0,0],r:[0,0,0],s:100,show:true});
function pristine(){return {format:'Frost-04',tip:'diamond',solo:'',spread:0,items:Object.fromEntries(selectables.map(key=>[key,basePose()]))}}
state=pristine();
const encode=()=>JSON.stringify(state);
function commit(before){
 if(before===encode()||!before)return;
 history.push(before);if(history.length>75)history.shift();redo=[];buttons();
}
function edit(fn,frame=false){const before=encode();fn();commit(before);sync(frame)}
function buttons(){$('undo').disabled=!ready||!history.length;$('redo').disabled=!ready||!redo.length}
function step(undo){const from=undo?history:redo,to=undo?redo:history;if(!from.length)return;to.push(encode());state=JSON.parse(from.pop());sync(true)}
button('undo',()=>step(true));button('redo',()=>step(false));buttons();
function invalidate(){if(!queued&&renderer&&!photoMode){queued=true;requestAnimationFrame(render)}}
function render(){
 queued=false;if(!renderer||photoMode)return;
 // Keep untouched detailed geometry for export. A lighter copy can draw while orbiting.
 const fast=quality==='master'&&spinning;
 if(fast)for(const mesh of shapes)mesh.geometry=mesh.userData.proxy||mesh.geometry;
 try{renderer.render(scene,cam)}
 finally{if(fast)for(const mesh of shapes)mesh.geometry=mesh.userData.hq}
}
function resize(){
 if(!renderer||photoMode||!ready)return;
 let w=Math.max(5,view.clientWidth),h=Math.max(5,view.clientHeight);
 renderer.setSize(w,h,false);
 cam.left=-w/h;cam.right=w/h;cam.top=1;cam.bottom=-1;cam.updateProjectionMatrix();
 fit(false);invalidate();
}
function colorMat(g){
 const ink=new T.Color().fromArray(g.color);
 let alpha=g.color[3],rough=g.roughness,metal=g.metalness;
 const ice=g.node==='fx',tulle=g.name.includes('Tulle');
 if(ice){alpha=g.name.includes('Impact')?.82:.687;rough=.155;metal=.238;ink.lerp(new T.Color(0x7bb4ef),.41)}
 if(tulle)alpha=.27;
 if(g.name.includes('Thread'))alpha=.84;
 if(g.name.includes('Pupils')){rough=.285;metal=.042}
 const cfg={color:g.c!==undefined?0xffffff:ink,vertexColors:g.c!==undefined||g.ao!==undefined,metalness:metal,roughness:rough,
  transparent:alpha<.99,opacity:alpha,depthWrite:!tulle,side:tulle?T.DoubleSide:T.FrontSide,envMapIntensity:ice?1.3:g.name.includes('Pupils')?.17:.668};
 const m=new T.MeshStandardMaterial(cfg);m.name=g.name;
 return m
}
function init(data){
 scene=new T.Scene();world=new T.Group();world.name='霜誓 · Frost 04';scene.add(world);
 cam=new T.OrthographicCamera(-1,1,1,-1,.02,750);cam.up.set(0,0,1);cam.position.set(-5,-22,7);
 renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:false});
 renderer.setPixelRatio(Math.min(1.8,window.devicePixelRatio||1));
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.892;
 renderer.shadowMap.enabled=false;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
 renderer.domElement.setAttribute('aria-label','霜誓三维手办。拖动旋转、滚轮缩放、右键平移。');
 view.appendChild(renderer.domElement);
 orbit=new OrbitControls(cam,renderer.domElement);orbit.enableDamping=false;orbit.zoomToCursor=true;
 orbit.minZoom=.004;orbit.maxZoom=150;orbit.minPolarAngle=.004;orbit.maxPolarAngle=Math.PI-.004;
 orbit.screenSpacePanning=true;orbit.rotateSpeed=.73;orbit.zoomSpeed=1.17;
 orbit.addEventListener('change',invalidate);
 orbit.addEventListener('start',()=>{clearTimeout(dragEnd);spinning=true;moveStart=cam.position.clone().sub(orbit.target).normalize()});
 orbit.addEventListener('end',()=>{dragEnd=setTimeout(()=>{spinning=false;if(quality==='master')invalidate()},130);if(moveStart.dot(cam.position.clone().sub(orbit.target).normalize())<.9999){viewKey='';selectViewButton()}});
 renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();switchTab(true);toast('图形环境已暂停，已切换至高清渲染。',5000)});
 const pmrem=new T.PMREMGenerator(renderer);const room=new RoomEnvironment();
 scene.environment=pmrem.fromScene(room,.028,.1,60,{size:64}).texture;room.dispose();pmrem.dispose();
 const ambient=new T.HemisphereLight(0xf1f5ff,0xdddbe3,.66);ambient.position.set(0,0,8);scene.add(ambient);
 function light(p,color,power){
  const l=new T.DirectionalLight(color,power);l.position.set(...p);l.target.position.set(0,0,2.63);
  scene.add(l,l.target);return l
 }
 sun=light([-5.4,-6.8,11],0xffefe2,1.87);sun.castShadow=true;
 sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00012;sun.shadow.normalBias=.009;
 Object.assign(sun.shadow.camera,{top:6,left:-8,bottom:-6,right:8,near:.3,far:40});sun.shadow.camera.updateProjectionMatrix();
 light([4,-1,6.5],0xc0dcff,.64);light([1,6,9],0xfffcf2,1.43);
 const im=document.createElement('canvas');im.width=im.height=256;
 const ctx=im.getContext('2d'),grad=ctx.createRadialGradient(128,128,0,128,128,127);
 for(const [t,alpha] of [[0,.46],[.58,.41],[.666,.218],[.802,.043],[1,0]])grad.addColorStop(t,'rgba(27,32,37,'+alpha+')');
 ctx.fillStyle=grad;ctx.fillRect(0,0,256,256);
 shade=new T.Mesh(new T.PlaneGeometry(6.69,6.69),new T.MeshBasicMaterial({map:new T.CanvasTexture(im),opacity:.9,transparent:true,depthWrite:false,toneMapped:false}));
 scene.add(shade);
 install(data);
 ready=true;sync(false);setCamera('Hero');resize();
 new ResizeObserver(()=>{if(!photoMode)resize()}).observe(view);
 $('loading').hidden=true;$('msg').textContent='';$('saveJSON').disabled=false;
 $('modelPanel').inert=false;$('stageUI').inert=false;enablePick();buttons()
}
function install(data,id='asset'){
 const start=new DataView(data).getUint32(0,true),off=4+start;
 info=JSON.parse(new TextDecoder().decode(new Uint8Array(data,4,start)));views=info.views;
 if(info.format!==2)throw new Error('Unsupported geometry format');
 const obsolete=new Set();
 for(let o of shapes){if(id==='master')proxy.set(o.parent.userData.part+o.name,o.geometry);else o.geometry.dispose();Object.values(meshMat.get(o)).forEach(m=>obsolete.add(m))}
 if(id==='asset'){proxy.forEach(geo=>geo.dispose());proxy.clear()}
 obsolete.forEach(m=>m.dispose());meshMat.clear();shapes.length=0;world.clear();
 for(const obj of info.nodes){
  let n=new T.Group();n.name=obj.title;n.userData.part=obj.id;nodes[obj.id]=n;templates[obj.id]=obj;
  (obj.parent?nodes[obj.parent]:world).add(n);
 }
 const wire=new T.MeshBasicMaterial({color:0x526b7c,wireframe:true,opacity:.7,transparent:true});
 const matte=new T.MeshStandardMaterial({color:0xc2bcb2,roughness:.72,metalness:0,envMapIntensity:.59});
 const dark=new T.MeshStandardMaterial({color:0x76726e,roughness:.74,envMapIntensity:.48});
 for(const g of info.groups){
  const geo=new T.BufferGeometry(),packed=new Uint8Array(data,off+g.p,g.count*12);
  const restored=new Uint8Array(g.count*12);
  for(let channel=0;channel<12;channel++){
   let acc=0,k=channel*g.count;
   for(let j=channel;j<restored.length;j+=12)restored[j]=(acc^=packed[k++]);
  }
  geo.setAttribute('position',new T.BufferAttribute(new Float32Array(restored.buffer),3));
  geo.setAttribute('normal',new T.BufferAttribute(new Int16Array(data,off+g.n,g.count*3),3,true));
  if(g.ao!==undefined||g.c!==undefined){
   const pigment=g.c!==undefined?new Uint8Array(data,off+g.c,g.count*3):null;
   const ao=g.ao!==undefined?new Uint8Array(data,off+g.ao,g.count):null;
   const cs=new Uint8Array(g.count*3);
   for(let v=0;v<cs.length;v++){
    const accessibility=ao?.[Math.floor(v/3)]??255;
    cs[v]=Math.round((pigment?.[v]??255)*(.176+.824*accessibility/255))
   }
   geo.setAttribute('color',new T.BufferAttribute(cs,3,true));
  }
  const Index=g.count<65536?Uint16Array:Uint32Array;
  geo.setIndex(new T.BufferAttribute(new Index(data,off+g.i,g.nindex),1));
  geo.computeBoundingBox();geo.computeBoundingSphere();
  const mat=colorMat(g);let mesh=new T.Mesh(geo,mat);
  mesh.name=g.name;mesh.userData.hq=geo;
  if(id==='master')mesh.userData.proxy=proxy.get(g.node+g.name);
  mesh.castShadow=!g.name.includes('Tulle')&&g.node!=='fx';mesh.receiveShadow=true;
  mesh.renderOrder=g.node==='fx'?1:g.node==='veil'?2:0;
  let clay=g.name.includes('Tulle')?mat:/Pupils|Cavity|Brows/.test(g.name)?dark:matte;
  if(g.ao!==undefined&&g.c===undefined){clay=clay.clone();clay.vertexColors=true}
  meshMat.set(mesh,{color:mat,matte:clay,wire});shapes.push(mesh);nodes[g.node].add(mesh);
 }
 for(const m of shapes)m.material=meshMat.get(m)[mode];
}
const exploded={
 blade:[-5.001503,.016335,-.297326,0,-.302,.129],
 figure:[-1.196461,-1.055128,.888,0,0,.172],base:[-2.102832,0,0,0,0,0],
 shield:[1.187614,-.080623,.063,0,0,1.445],fx:[3.796171,.478303,.385885,0,0,.073]
};
function within(child,parent){
 for(let a=child;a;a=templates[a].parent)if(a===parent)return true;
 return false;
}
function pose(key){
 const v=state.items[key],f=state.spread/100,add=exploded[key]||[0,0,0,0,0,0];
 const t=v.t.map((x,j)=>x+add[j]*f);
 const r=v.r.map((x,j)=>x*Math.PI/180+add[j+3]*f);
 return {t,r,s:v.s/100}
}
function updateNodes(){
 for(const key of selectables){
  let n=nodes[key],p=pose(key),offset=templates[key].offset;
  n.visible=state.solo?within(state.solo,key)||(within(key,state.solo)&&state.items[key].show):state.items[key].show;
  n.position.set(...p.t.map((x,j)=>x+offset[j]));n.rotation.set(...p.r,'ZYX');n.scale.setScalar(p.s);
 }
 for(const k of ['diamond','round']){nodes[k].visible=state.tip===k;nodes[k].position.set(...templates[k].offset)}
 world.updateMatrixWorld(true);
 let tris=0;
 world.traverseVisible(o=>{if(o.isMesh)tris+=o.geometry.index.count/3});
 $('readout').textContent=tris.toLocaleString('en-US')+'  △';
 const status=state.solo?'单独查看 · '+labels[state.solo]:!tris?'所有部件已隐藏':state.spread>0?'分解 '+state.spread+'%':'';
 $('inlineStatus').textContent=status;$('inlineStatus').hidden=!status;
 $('saveGLB').disabled=!tris;
 shade.visible=mode!=='wire'&&nodes.base.visible&&!!tris;
 shade.position.copy(nodes.base.position);shade.position.z-=.26*nodes.base.scale.x;shade.scale.copy(nodes.base.scale);shade.quaternion.copy(nodes.base.quaternion);
 renderer.shadowMap.needsUpdate=true;
}
// Fit projected vertices instead of the eight corners of a bounding box.
// Sampling is restricted to camera changes, never the continuous orbit loop.
function fit(draw=true){
 if(!ready)return;
 const dir=cam.position.clone().sub(orbit.target).normalize();
 const x=cam.up.clone().cross(dir).normalize(),y=dir.clone().cross(x).normalize();
 let xl=Infinity,xh=-Infinity,yl=Infinity,yh=-Infinity,zl=Infinity,zh=-Infinity;
 const basis=new T.Matrix4().makeBasis(x,y,dir).transpose();
 world.updateMatrixWorld(true);
 world.traverseVisible(m=>{
  if(!m.isMesh)return;
  const v=m.geometry.attributes.position.array,a=new T.Matrix4().multiplyMatrices(basis,m.matrixWorld).elements;
  const stride=3*Math.max(1,Math.floor(v.length/36000));
  for(let i=0;i<v.length;i+=stride){
   const u=v[i],k=v[i+1],p=v[i+2],x0=a[0]*u+a[4]*k+a[8]*p+a[12],y0=a[1]*u+a[5]*k+a[9]*p+a[13],z0=a[2]*u+a[6]*k+a[10]*p+a[14];
   xl=Math.min(xl,x0);xh=Math.max(xh,x0);yl=Math.min(yl,y0);yh=Math.max(yh,y0);zl=Math.min(zl,z0);zh=Math.max(zh,z0)
  }
 });
 if(!Number.isFinite(xl)){invalidate();return}
 const ax=V().addScaledVector(x,(xl+xh)*.5).addScaledVector(y,(yl+yh)*.5).addScaledVector(dir,(zl+zh)*.5);
 orbit.target.copy(ax);cam.position.copy(ax).addScaledVector(dir,Math.max(43,zh-zl+3));
 const w=Math.max(10,view.clientWidth),h=Math.max(10,view.clientHeight),padY=Math.min(h*.308,146);
 cam.zoom=Math.min(2*(w-Math.min(50,.138*w))/h/Math.max(.1,xh-xl),2*(1-padY/h)/Math.max(.1,yh-yl));
 cam.updateProjectionMatrix();orbit.update();if(draw)invalidate();
}
function selectViewButton(){all('[data-view]').forEach(btn=>btn.classList.toggle('on',btn.dataset.view===viewKey))}
function setCamera(key,assembly=false){
 if(!ready)return;
 const [az,el]=assembly?[0,.13]:views[key];
 viewKey=assembly?'':key;
 cam.position.copy(orbit.target).addScaledVector(V(Math.sin(az)*Math.cos(el),-Math.cos(az)*Math.cos(el),Math.sin(el)),43);
 cam.up.set(0,0,1);orbit.update();fit();selectViewButton();
}
function surface(next){
 if(!ready)return;mode=next;
 for(const o of shapes)o.material=meshMat.get(o)[mode];
 all('[data-mode]').forEach(b=>b.classList.toggle('on',b.dataset.mode===mode));
 updateNodes();invalidate();
}
function lookAt(p,dir,size,wide=1){
  const w=view.clientWidth,h=view.clientHeight;
  orbit.target.copy(p);cam.position.copy(p).addScaledVector(dir.normalize(),43);
  cam.zoom=Math.max(.004,Math.min(150,2*Math.min((w-45)/h/wide,1-Math.min(h*.33,142)/h)/size));
  cam.updateProjectionMatrix();orbit.update();viewKey='';selectViewButton();invalidate();
}
function enablePick(){
 const cast=new T.Raycaster(),surface=renderer.domElement;
 let pointerStart=null;
 function hit(evt){
  const rect=surface.getBoundingClientRect();
  cast.setFromCamera({x:2*(evt.clientX-rect.left)/rect.width-1,y:1-2*(evt.clientY-rect.top)/rect.height},cam);
  const visible=[];world.traverseVisible(m=>{if(m.isMesh)visible.push(m)});
  return cast.intersectObjects(visible,false)[0];
 }
 surface.addEventListener('pointerdown',e=>{pointerStart=[e.clientX,e.clientY]});
 surface.addEventListener('pointerup',e=>{
  if(!pointerStart||e.button!==0||Math.hypot(e.clientX-pointerStart[0],e.clientY-pointerStart[1])>4)return;
  const res=hit(e);if(!res)return;
  let key=res.object.parent.userData.part;
  if(!more&&sub.includes(key))key='figure';
  if(key==='diamond'||key==='round')key='blade';
  picked=key;editor();paintList();
 });
 surface.addEventListener('dblclick',e=>{
  const res=hit(e);if(!res)return;
  const dir=cam.position.clone().sub(orbit.target);
  orbit.target.copy(res.point);cam.position.copy(res.point).add(dir);
  zoom(1.95);orbit.update();viewKey='';selectViewButton()
 })
}
button('tailCamera',()=>{
 if(!ready)return;
 if(state.solo&&state.solo!=='blade'||!state.items.blade.show){
  edit(()=>{state.solo='';state.items.blade.show=true})
 }
 picked='blade';editor();paintList();
 const o=nodes.blade,tip=nodes[state.tip],axis=V(.4613,.2607,.8481).applyQuaternion(o.quaternion);
 const c=tip.getWorldPosition(V()).addScaledVector(axis,.047*o.scale.x);
 lookAt(c,V(-.206,-1,.083).applyQuaternion(o.quaternion),1.172*o.scale.x,.842)
});
function zoom(f){if(!ready)return;cam.zoom=T.MathUtils.clamp(cam.zoom*f,.004,150);cam.updateProjectionMatrix();invalidate()}
button('larger',()=>zoom(1.25));button('smaller',()=>zoom(.8));
button('fit',()=>fit());
all('[data-mode]').forEach(btn=>btn.onclick=()=>surface(btn.dataset.mode));
all('[data-view]').forEach(btn=>btn.onclick=()=>setCamera(btn.dataset.view));
function spreadView(value){
 state.spread=value;state.solo='';
 sync(false);
 setCamera('Hero',!!value);
}
button('explode',()=>{if(!ready)return;const before=encode();spreadView(state.spread?0:100);commit(before)});
function range(id,fn){
 let before=null;
 $(id).oninput=()=>{if(!ready)return;if(before===null)before=encode();fn(Number($(id).value))};
 $(id).onchange=()=>{commit(before);before=null}
}
range('spread',spreadView);
function toggleSolo(key){
 if(!ready)return;
 picked=key;edit(()=>{state.solo=state.solo===key?'':key;if(state.solo)state.items[key].show=true},true)
}
function visible(key){
 if(!ready)return;
 edit(()=>{
  const obj=state.items[key];
  if(state.solo){const same=state.solo===key;state.solo='';obj.show=!same}
  else obj.show=!obj.show;
  if(obj.show)for(let p=templates[key].parent;p;p=templates[p].parent)state.items[p].show=true;
 },false)
}
function buildList(){
 const allkeys=more?['figure',...sub,...parts.slice(1)]:parts;
 $('parts').replaceChildren();
 for(const key of allkeys){
  const row=document.createElement('div');row.className='part'+(sub.includes(key)?' subpart':'');row.dataset.part=key;
  const label=document.createElement('button');label.className='label';
  label.innerHTML=(sub.includes(key)?'':svg(key))+labels[key];label.title='编辑'+labels[key]+' · 双击单独查看';
  label.onclick=()=>{picked=key;editor();paintList()};
  label.ondblclick=()=>toggleSolo(key);
  const solo=document.createElement('button');solo.className='solo';solo.title='单独查看'+labels[key];solo.setAttribute('aria-label',solo.title);solo.innerHTML=svg('solo');
  solo.onclick=()=>toggleSolo(key);
  const eye=document.createElement('button');eye.className='eye';eye.onclick=()=>visible(key);eye.title='显示或隐藏'+labels[key];eye.setAttribute('aria-label',eye.title);
  row.append(label,solo,eye);$('parts').appendChild(row);
 }
 $('toggleMore').textContent=more?'收起人物细件':'展开人物细件';
 paintList();
}
function paintList(){
 all('.part').forEach(row=>{
  const key=row.dataset.part;
  let show=state.items[key].show;
  if(ready)for(let k=key;k;k=templates[k].parent)show=show&&nodes[k].visible;
  row.classList.toggle('selected',picked===key);row.classList.toggle('dim',!show);
  row.querySelector('.label').setAttribute('aria-pressed',String(picked===key));
  const toggle=row.querySelector('.eye');toggle.innerHTML=svg(show?'eye':'off');toggle.setAttribute('aria-pressed',String(show));
  const solo=row.querySelector('.solo');solo.classList.toggle('on',state.solo===key);solo.setAttribute('aria-pressed',String(state.solo===key));
 })
}
function editor(){
 $('editTitle').textContent='调整 · '+labels[picked];
 let p=state.items[picked];
 all('[data-axis]').forEach(i=>{i.value=Number(p[i.dataset.field][+i.dataset.axis].toFixed(4))});
 $('scaleControl').value=p.s;$('scale').value=p.s;
 $('tipText').textContent=(notes[picked]||'参数相对于上一级部件。')+' 单击选件，双击放大。拖动旋转，滚轮缩放，右键平移。';
}
button('toggleMore',()=>{more=!more;if(!more&&sub.includes(picked)){picked='figure';editor()}buildList()});
button('showAll',()=>edit(()=>{state.solo='';selectables.forEach(k=>state.items[k].show=true)},true));
function reset(){
 picked='figure';edit(()=>state=pristine(),true);setCamera('Hero');panel.scrollTop=0
}
button('resetAll',reset);
button('resetPart',()=>edit(()=>state.items[picked]=basePose(),true));
function sync(frame){
 if(!ready)return;
 updateNodes();
 $('spread').value=state.spread;
 $('spreadValue').textContent='分解 '+state.spread+'%';
 $('explode').querySelector('span').textContent=state.spread?'合拢':'拆开';
 $('explode').classList.toggle('on',!!state.spread);
 all('[data-tip]').forEach(b=>b.classList.toggle('on',state.tip===b.dataset.tip));
 paintList();editor();buttons();if(frame)fit();invalidate();
}
all('[data-tip]').forEach(btn=>btn.onclick=()=>{
 if(!ready)return;
 const needFit=state.solo&&state.solo!=='blade';
 edit(()=>{state.tip=btn.dataset.tip;state.items.blade.show=true;if(needFit)state.solo=''},!!needFit);
});
for(const [id,field,step,max] of [['move','t',.01,99],['rotate','r',1,3600]]){
 ['X','Y','Z'].forEach((axis,j)=>{
  const label=document.createElement('label');label.textContent=axis;
  const i=document.createElement('input');i.type='number';i.step=step;i.min=-max;i.max=max;
  i.setAttribute('aria-label',(field==='t'?'位移':'旋转')+' '+axis);i.dataset.axis=j;i.dataset.field=field;
  i.onchange=()=>{const v=i.valueAsNumber;if(!Number.isFinite(v)){editor();return}
   edit(()=>state.items[picked][field][j]=T.MathUtils.clamp(v,-max,max))};
  label.append(i);$(id).append(label);
 });
}
range('scaleControl',value=>{state.items[picked].s=value;sync(false)});
$('scale').onchange=()=>edit(()=>state.items[picked].s=T.MathUtils.clamp(Number($('scale').value)||100,1,1000));
all('input[type=number]').forEach(i=>i.onkeydown=e=>{if(e.key==='Enter')i.blur()});
buildList();editor();
function layoutFile(){
 const transforms={};
 world.updateMatrixWorld(true);
 for(const key of selectables){
  const n=nodes[key];
  transforms[key]={position:n.position.toArray(),rotationXYZW:n.quaternion.toArray(),scale:n.scale.x,visible:n.visible}
 }
 const camera={position:cam.position.toArray(),rotationXYZW:cam.quaternion.toArray(),target:orbit.target.toArray(),
  zoom:cam.zoom,aspect:cam.right,view:viewKey};
 return {format:'Frost-04',state,transforms,camera,selection:picked}
}
function loadLayout(data){
 if(data.format!=='Frost-04'||data.state?.format!=='Frost-04')throw new Error('layout');
 const a=data.state;
 if(!['diamond','round'].includes(a.tip)||!['',...selectables].includes(a.solo)||!Number.isFinite(a.spread)||a.spread<0||a.spread>100)throw new Error('invalid');
 const out=pristine();out.tip=a.tip;out.solo=a.solo;out.spread=a.spread;
 for(let k of selectables){
  let p=a.items[k];if(!p||typeof p.show!=='boolean'||!Number.isFinite(p.s)||p.s<1||p.s>1000)throw new Error('invalid');
  for(let f of ['t','r'])if(!Array.isArray(p[f])||p[f].length!==3||p[f].some(x=>!Number.isFinite(x)||Math.abs(x)>(f==='t'?99:3600)))throw new Error('invalid');
  out.items[k]={t:p.t,r:p.r,s:p.s,show:p.show};
 }
 if(selectables.includes(data.selection))picked=data.selection;
 if(sub.includes(picked)&&!more){more=true;buildList()}
 edit(()=>state=out,true);switchTab(false);
 const c=data.camera;
 if(c&&[c.target,c.position].every(x=>Array.isArray(x)&&x.length===3&&x.every(n=>Number.isFinite(n)&&Math.abs(n)<10000))&&c.zoom>0&&c.zoom<=150&&c.aspect>0&&c.aspect<=20){
  orbit.target.fromArray(c.target);cam.position.fromArray(c.position);
  cam.zoom=c.zoom*Math.min(1,cam.right/c.aspect);cam.updateProjectionMatrix();orbit.update();
  viewKey=views[c.view]?c.view:'';selectViewButton();invalidate()
 }else setCamera('Hero',!!state.spread);
}
button('import',()=>$('file').click());
$('file').onchange=async e=>{
 const f=e.target.files[0];if(!f)return;
 try{if(f.size>256000)throw new Error('large');loadLayout(JSON.parse(await f.text()));toast('已载入布局')}
 catch{toast('请选择此版本导出的布局 JSON。')}
 finally{e.target.value=''}
};
button('saveJSON',()=>{if(ready)download(new Blob([JSON.stringify(layoutFile(),null,2)],{type:'application/json'}),'Frost-layout.json')});
button('saveGLB',()=>{
 if(!ready||loading)return;
 toast('正在打包可见部件…',8000);
 setTimeout(()=>{
  try{const blob=makeGLB(world,meshMat);download(blob,'Frost-'+(state.solo||'04')+'-'+state.tip+'-'+(quality==='master'?'HQ':'LQ')+'.glb');toast('已生成 GLB · '+(blob.size/1048576).toFixed(1)+' MB')}
  catch(e){console.error(e);toast('导出未完成，请确认有可见部件。')}
 },75)
});
button('savePNG',()=>{
 if(photoMode){
  const p=pics[photoIndex];download(p.data,'Frost-'+p.id+'.jpg');return
 }
 if(!ready)return;
 const canvas=document.createElement('canvas'),gl=renderer.domElement;
 canvas.width=gl.width;canvas.height=gl.height;
 const ctx=canvas.getContext('2d');
 const g=ctx.createRadialGradient(canvas.width/2,canvas.height*.43,0,canvas.width/2,canvas.height*.43,Math.max(canvas.width,canvas.height)*.72);
 g.addColorStop(0,'#faf9f6');g.addColorStop(1,'#dcdfde');ctx.fillStyle=g;ctx.fillRect(0,0,canvas.width,canvas.height);
 renderer.render(scene,cam);ctx.drawImage(gl,0,0);
 canvas.toBlob(blob=>{if(blob)download(blob,'Frost-view.png')})
});
document.addEventListener('keydown',e=>{
 if(e.target instanceof HTMLInputElement)return;
 if(e.key==='Escape'){menu(false);if(ready&&state.solo)edit(()=>state.solo='',true);return}
 if(!photoMode&&!ready)return;
 if(photoMode){
  if(e.key==='ArrowLeft'||e.key==='ArrowRight')setPhoto(photoIndex+(e.key==='ArrowLeft'?-1:1));return;
 }
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'){e.preventDefault();step(!e.shiftKey);return}
 if(e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.key.toLowerCase()==='f')fit();
 if(e.key==='+'||e.key==='=')zoom(1.25);
 if(e.key==='-')zoom(.8);
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
  const p=cam.position.clone().sub(orbit.target);
  cam.position.copy(orbit.target).add(p.applyAxisAngle(V(0,0,1),e.key==='ArrowLeft'?-.175:.175));
  orbit.update();viewKey='';selectViewButton();
 }
});
async function inflate(id){
 const el=$(id),s=atob(el.textContent.trim());
 const raw=new Uint8Array(s.length);
 for(let i=0;i<s.length;i++)raw[i]=s.charCodeAt(i);
 const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'));
 return await new Response(stream).arrayBuffer()
}
async function changeQuality(id){
 if(loading||!ready||quality===id)return;
 loading=true;all('[data-res]').forEach(btn=>btn.disabled=true);
 $('saveGLB').disabled=true;
 toast(id==='master'?'正在载入精雕网格…':'正在切换至流畅网格…',30000);
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 try{
  const data=await inflate(id);install(data,id);quality=id;
  sync(false);toast(quality==='master'?'已载入精雕网格':'已切换至流畅网格');
 }catch(e){console.error(e);toast('网格载入失败，请重新打开页面。')}
 finally{
  loading=false;all('[data-res]').forEach(btn=>{btn.disabled=false;btn.classList.toggle('on',quality===btn.dataset.res)});
 }
}
all('[data-res]').forEach(btn=>btn.onclick=()=>changeQuality(btn.dataset.res));
async function launch(){
 if(!('WebGL2RenderingContext' in window)||!('DecompressionStream' in window))throw new Error('WebGL 2 or GZip unavailable');
 const result=await inflate('asset');
 $('msg').textContent='正在准备三维视图';
 await new Promise(requestAnimationFrame);
 init(result);
}
launch().catch(e=>{
 console.error(e);ready=false;$('modelTab').disabled=true;switchTab(true);
 toast('当前环境无法载入实时三维。已打开离线渲染图，可用新版 Chrome 或 Safari 查看模型。',7400);
});
