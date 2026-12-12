import * as T from 'three';
import {hall} from './halls.mjs';

// Schematic relief. North up. Locations are for orientation, not surveyed coordinates.
export function atlas(scene,renderer){
 scene.background=new T.Color(0x142a30);
 const light=new T.DirectionalLight(0xffdfac,3.14);
 light.target.position.set(370,0,256);light.position.set(-145,484,460);
 light.shadow.mapSize.set(4096,4096);light.castShadow=true;
 Object.assign(light.shadow.camera,{left:-535,right:535,top:535,bottom:-535,near:1,far:1530});
 light.shadow.normalBias=.12;light.shadow.bias=-.00018;
 scene.add(light,light.target,new T.HemisphereLight(0xfff4da,0xa48c60,1.75));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
 const paper=new T.Mesh(new T.PlaneGeometry(2550,2200).rotateX(-Math.PI/2),new T.ShaderMaterial({
  vertexShader:`varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 p;
   void main(){
    vec2 q=p.xz+vec2(380.,270.);
    vec2 g=abs(fract(q/40.)-.5);
    float dots=fract(sin(dot(gl_FragCoord.xy,vec2(33.19,31.72)))*673.4);
    float v=1.-smoothstep(150.,720.,length(p.xz));
    gl_FragColor=vec4(vec3(.038,.09,.11)+v*vec3(.117,.196,.17)+dots*.017+.026*(1.-smoothstep(.0,.02,min(g.x,g.y))),1.);
   }`}));
 paper.position.set(380,-9,270);scene.add(paper);
 const bounds=[
 [[31,58],[498,29],[502,287],[327,298],[331,371],[52,389]],
 [[505,79],[710,58],[730,285],[505,287]],
 [[339,359],[426,351],[425,300],[591,288],[641,454],[508,472],[451,524],[379,529],[371,442],[336,442]]
 ];
 const lakes=[
 [[338,131],[389,114],[435,116],[460,133],[466,184],[461,242],[434,260],[352,263],[335,254],[333,202]],
 [[190,266],[211,256],[244,260],[249,295],[235,305],[193,303]],
 [[78,269],[114,268],[128,289],[130,367],[102,371],[88,354]],
 [[97,119],[121,118],[142,112],[136,143],[110,149]],
 [[165,92],[242,90],[248,116],[199,115]],
 [[195,179],[229,174],[259,184],[245,199],[206,199]],
 [[149,141],[176,126],[191,147],[179,166],[153,168]],
 [[285,253],[305,245],[310,309],[296,319],[287,304]],
 [[315,67],[376,52],[408,60],[399,84],[359,87],[326,82]],
 [[508,126],[541,119],[555,135],[561,198],[543,216],[517,211]],
 [[559,116],[628,103],[644,115],[640,155],[586,161],[566,151]],
 [[650,109],[687,102],[701,134],[679,171],[658,160]],
 [[530,240],[581,233],[633,229],[695,245],[689,266],[657,260],[617,252],[547,264],[520,263]],
 [[555,303],[584,303],[595,352],[570,366],[543,370],[546,346]],
 [[452,317],[490,302],[539,298],[532,324],[505,332],[474,326]],
 [[349,417],[382,405],[414,412],[408,427],[364,432]],
 [[426,426],[463,411],[484,419],[478,453],[448,504],[425,495],[430,457]],
 [[519,420],[537,410],[550,440],[526,456]]
 ];
 const rivers=[
 [[61,98],[183,87],[315,77],[454,64]],
 [[100,114],[87,153],[103,183],[93,219],[106,242],[133,249],[135,308],[159,338],[197,347],[263,332],[283,290],[274,244],[258,211],[277,171],[292,101]],
 [[121,152],[147,178],[189,175],[218,207],[276,213],[335,198]],
 [[147,174],[132,207],[149,232],[162,251],[167,291],[184,320],[234,331],[270,302],[267,257],[238,232],[198,237],[163,249]],
 [[145,230],[199,234],[256,223],[294,233],[327,246]],
 [[187,284],[162,270],[146,258],[128,275]],[[245,280],[270,273],[292,282]],
 [[214,260],[207,234],[180,205],[180,162]],[[215,304],[219,332],[236,354]],
 [[182,94],[194,116],[193,142],[216,172]],[[240,122],[252,170],[286,171]],
 [[313,86],[313,141],[319,197],[312,240],[322,275],[429,273],[480,262],[479,146],[468,102],[440,86],[393,102],[359,114]],
 [[525,106],[562,107],[646,91],[694,90],[706,224],[688,247]],
 [[549,131],[577,163],[568,207],[582,228],[614,228],[625,208],[622,176],[640,148]],
 [[639,149],[641,196],[675,223],[695,203],[674,173]],
 [[402,368],[429,389],[458,384],[471,352],[491,330],[538,347],[517,395],[546,430]],
 [[440,429],[447,399],[484,389],[515,404],[548,378],[605,376],[622,429],[559,445]],
 [[406,419],[416,454],[405,485],[431,507],[465,470]]
 ];
 const mask=document.createElement('canvas');mask.width=1520;mask.height=1120;
 const c=mask.getContext('2d',{willReadFrequently:true});c.scale(2,2);c.lineJoin='round';c.lineCap='round';
 function path(arr,closed=true){
   const points=arr.map(([x,z])=>new T.Vector3(x,0,z));
   const coords=closed&&bounds.includes(arr)?points:new T.CatmullRomCurve3(points,closed).getPoints(arr.length*6);
   c.beginPath();coords.forEach(({x,z})=>c.lineTo(x,z));if(closed)c.closePath();
   return coords.map(({x,z})=>new T.Vector2(x,-z));
 }
 function plate(outline,y,depth,color,bevel){
   const geo=new T.ExtrudeGeometry(new T.Shape(outline),{depth,bevelThickness:bevel,bevelSize:bevel,bevelSegments:1}).rotateX(-Math.PI/2);
   const obj=new T.Mesh(geo,new T.MeshLambertMaterial({color}));obj.position.y=y;obj.castShadow=obj.receiveShadow=true;scene.add(obj);
 }
 for(const b of bounds){
   const s=path(b);c.fillStyle='#fff';c.fill();
   plate(s,-7,6.3,0xb58b49,1.48);plate(s,.42,1.23,0xb7ad77,.63);
 }
 const blue=0x276469;
 for(const l of lakes){const s=path(l);c.fillStyle='black';c.fill();plate(s,2.28,.23,blue,0)}
 for(const r of rivers){
   const a=path(r,false);c.strokeStyle='black';c.lineWidth=4.9;c.stroke();
   const pts=a.map(({x,y})=>new T.Vector3(x,2.39,-y));
   const geo=new T.TubeGeometry(new T.CatmullRomCurve3(pts),pts.length,2.45,6,false);
   geo.scale(1,.117,1);geo.translate(0,2.13,0);
   scene.add(new T.Mesh(geo,new T.MeshLambertMaterial({color:blue})));
 }
 let seed=2212;
 const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 const block=new T.BoxGeometry(),stone=new T.MeshLambertMaterial({color:0xe6cd8f});
 const buildings=[[80,129],[105,173],[151,210],[163,145],[194,125],[229,152],[268,139],[281,180],[284,210],[120,220],[97,235],[138,161],[177,239],[224,230],[258,247],[267,297],[216,318],[217,338],[217,357],[180,313],[156,354],[274,354],[309,348],[305,207],[302,112],[358,99],[418,95],[454,72],[480,215],[319,258],[414,275],[531,94],[572,85],[613,82],[661,88],[599,185],[600,209],[662,197],[638,268],[546,227],[379,380],[425,369],[462,356],[495,370],[548,389],[589,397],[480,462],[554,463],[599,427],[463,395],[506,437],[398,462]];
 function compound(x,z,w=1){
   const base=new T.Mesh(block,stone);base.scale.set(24*w,.5,17*w);base.position.set(x,2.45,z);base.receiveShadow=true;scene.add(base);
   for(const j of [0,1,-1]){
    const m=j?hall(10,3.6,2.57,3,'hall',0x465450,false):hall(13,5,3.67,5,'hall',0x405759,false);
    m.position.set(x+j*9*w,2.7,z+(j?1:-4)*w);m.scale.setScalar(w);m.rotation.y=j*Math.PI/2;scene.add(m);
   }
 }
 buildings.forEach(([x,z])=>compound(x,z,.58+.56*random()));
 for(const [x,z,w] of [[400,189,1],[385,181,.38],[414,193,.4],[534,167,.63],[572,324,.43]]){
   const b=new T.Mesh(new T.CylinderGeometry(11*w,12*w,1.8,12),stone);b.position.set(x,2.72,z);scene.add(b);
   compound(x,z,w*.73);
 }
 const pixels=c.getImageData(0,0,1520,1120).data;
 const trees=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),new T.MeshLambertMaterial(),14200);
 const obj=new T.Object3D();let count=0;
 for(let i=0;i<23000&&count<trees.count;i++){
   const x=32+random()*694,z=33+random()*496;
   if(pixels[4*(Math.floor(x*2)+1520*Math.floor(z*2))]!==255||buildings.some(([u,v])=>Math.abs(x-u)<12&&Math.abs(z-v)<8))continue;
   const r=.68+random()*1.79;
   obj.position.set(x,2.6+r*.51,z);obj.scale.set(r,1.49*r,r);obj.rotation.y=random()*6.28;obj.updateMatrix();
   trees.setMatrixAt(count,obj.matrix);trees.setColorAt(count++,new T.Color([0x657240,0x425c45,0x748145,0x8c843e,0x415845,0x7a804a][i%6]));
 }
 trees.count=count;trees.castShadow=trees.receiveShadow=true;scene.add(trees);
 const tags=[];
 function tag(word,x,z,large){
   const el=document.createElement('canvas');el.width=620;el.height=220;
   const p=el.getContext('2d');
   p.fillStyle=large?'#872f1d':'#132e30';p.fillRect(24,24,572,172);
   p.strokeStyle='#ebcf8f';p.lineWidth=4;p.strokeRect(35,35,550,150);
   p.fillStyle='#fff0cf';p.textAlign='center';p.textBaseline='middle';
   p.font='bold 106px "Songti SC",serif';p.fillText([...word].join(' '),310,109);
   const map=new T.CanvasTexture(el);map.colorSpace=T.SRGBColorSpace;
   const sprite=new T.Sprite(new T.SpriteMaterial({map,depthTest:false,depthWrite:false,transparent:true}));
   sprite.position.set(x,11,z);const s=large?92:67;
   sprite.scale.set(s,s*220/620,1);sprite.renderOrder=9;tags.push(sprite);scene.add(sprite);
 }
 tag('圆明园',145,130,true);tag('长春园',614,148,true);tag('绮春园',510,404,true);
 tag('后湖',218,281,false);tag('福海',400,223,false);tag('海晏堂',596,79,false);
 return t=>tags.forEach((s,i)=>s.material.opacity=T.MathUtils.smoothstep(t,.52+i*.125,1.48+i*.125)*(1-T.MathUtils.smoothstep(t,6.24,6.92)));
}
