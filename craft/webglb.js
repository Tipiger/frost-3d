// Export the visible web mesh hierarchy, with one Z-up to Y-up root.
// All data is local. No network and no model or texture services are used.
export function makeGLB(root,materials) {
 const asset={asset:{version:'2.0',generator:'Frost 04 | local proof'},scene:0,scenes:[{name:'Frost',nodes:[0]}],
   nodes:[],meshes:[],materials:[],buffers:[],bufferViews:[],accessors:[]};
 const chunks=[];let total=0;
 function add(arr,type,ct,target,extra={}){
  const idx=asset.bufferViews.length;
  asset.bufferViews.push({buffer:0,byteLength:arr.byteLength,byteOffset:total,target});
  const alignment=(-arr.byteLength)&3;
  chunks.push(arr,new Uint8Array(alignment));total+=arr.byteLength+alignment;
  asset.accessors.push({bufferView:idx,componentType:ct,count:arr.length/(type==='VEC3'?3:type==='VEC4'?4:1),type,...extra});
  return asset.accessors.length-1;
 }
 const map=new Map();
 function material(m){
  if(map.has(m))return map.get(m);
  const i=asset.materials.length;map.set(m,i);
  const spec={name:m.name,doubleSided:m.side===2,pbrMetallicRoughness:{
    baseColorFactor:[...m.color.toArray(),m.opacity],roughnessFactor:m.roughness,metallicFactor:m.metalness}};
  if(m.opacity<1)spec.alphaMode='BLEND';
  asset.materials.push(spec);return i;
 }
 function child(o){
  const idx=asset.nodes.length;
  const node={name:o.name,translation:o.position.toArray(),rotation:o.quaternion.toArray(),scale:o.scale.toArray()};
  if(o===root)node.rotation=[-Math.SQRT1_2,0,0,Math.SQRT1_2];
  if(o.userData.part)node.extras={control:o.userData.part};
  asset.nodes.push(node);
  if(o.isMesh){
   const g=o.geometry,bounds=g.boundingBox;
   const pos=add(g.attributes.position.array,'VEC3',5126,34962,{min:bounds.min.toArray(),max:bounds.max.toArray()});
   const normal=g.attributes.normal.array,fn=new Float32Array(normal.length);
   for(let j=0;j<normal.length;j+=3){
    let l=Math.hypot(normal[j],normal[j+1],normal[j+2]);
    if(l<.1){fn[j+2]=1;continue}
    fn[j]=normal[j]/l;fn[j+1]=normal[j+1]/l;fn[j+2]=normal[j+2]/l;
   }
   const attributes={POSITION:pos,NORMAL:add(fn,'VEC3',5126,34962)};
   if(g.attributes.color){
    const src=g.attributes.color.array,rgba=new Uint8Array(g.attributes.color.count*4);
    for(let j=0,k=0;j<src.length;j+=3,k+=4){rgba[k]=src[j];rgba[k+1]=src[j+1];rgba[k+2]=src[j+2];rgba[k+3]=255}
    attributes.COLOR_0=add(rgba,'VEC4',5121,34962,{normalized:true});
   }
   const id=g.index.array;
   const prim={attributes,indices:add(id,'SCALAR',id.BYTES_PER_ELEMENT===2?5123:5125,34963),material:material(materials.get(o).color)};
   node.mesh=asset.meshes.length;
   asset.meshes.push({name:o.name,primitives:[prim]});
  }
  const list=o.children.filter(c=>c.visible).map(child);
  if(list.length)node.children=list;
  return idx;
 }
 child(root);
 if(!asset.meshes.length)throw new Error('Nothing visible');
 asset.buffers.push({byteLength:total});
 const json=new TextEncoder().encode(JSON.stringify(asset)),space=new Uint8Array((-json.length)&3).fill(32);
 const len=json.length+space.length;
 const header=new Uint32Array([0x46546c67,2,28+len+total,len,0x4e4f534a]);
 const binhead=new Uint32Array([total,0x004e4942]);
 return new Blob([header,json,space,binhead,...chunks],{type:'model/gltf-binary'});
}
