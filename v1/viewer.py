from pathlib import Path
from base64 import b64encode
import json
frames=['data:image/jpeg;base64,'+b64encode(Path('spin/%02d.jpg'%i).read_bytes()).decode() for i in range(36)]
Path('Frost.html').write_text("""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>霜誓 · 旋转预览</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#13181f;color:#f5f7ff;font:14px system-ui;display:grid;place-items:center;min-height:100dvh}
main{width:min(92vw,60vh,540px);padding:16px 0}header,footer,nav{display:flex;align-items:center;justify-content:space-between}small,output{letter-spacing:2px;color:#b5c9e7;font:12px monospace}h1{font-size:21px;font-weight:500;letter-spacing:4px;margin:8px 0}img{width:100%;display:block;aspect-ratio:1/1;border-radius:14px;cursor:grab;touch-action:none;user-select:none}img:active{cursor:grabbing}input{width:100%;margin:18px 0;accent-color:#b3d6ff}button{border:1px solid #506071;background:#202b39;color:inherit;border-radius:9px;padding:8px 14px;cursor:pointer}button:hover{background:#324360}footer{margin-top:16px;color:#9eafc2;font-size:12px}
</style><main><header><h1>霜誓</h1><small>FROST &nbsp; / &nbsp; 01</small></header>
<img id="model" draggable=false alt="持巨剑与冰盾的白纱手办"><input id="slider" type=range min=0 max=35 value=0 aria-label="旋转视角">
<nav><button id="prev">←</button><button id="home">正面</button><button id="rear">背面</button><button id="next">→</button></nav>
<footer><span>左右拖动或按方向键旋转</span><output id="angle"></output></footer></main>
<script>const frames="""+json.dumps(frames)+""";
let current=0,x,start;
function go(n){current=(n%36+36)%36;model.src=frames[current];slider.value=current;angle.textContent=current*10+'° / 360°'}
slider.oninput=()=>go(+slider.value);prev.onclick=()=>go(current-1);next.onclick=()=>go(current+1);home.onclick=()=>go(0);rear.onclick=()=>go(18)
model.onpointerdown=e=>{model.setPointerCapture(e.pointerId);x=e.clientX;start=current}
model.onpointermove=e=>{if(model.hasPointerCapture(e.pointerId))go(start+Math.round((x-e.clientX)*30/model.clientWidth))}
window.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();go(current+(e.key==='ArrowLeft'?-1:1))}}
go(0)</script></html>""")
