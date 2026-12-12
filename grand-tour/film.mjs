import {goldfish} from './src/goldfish.mjs';
import {fountains} from './src/water.mjs';
import * as T from 'three';
import {titles} from './src/titles.mjs';
import {weather} from './src/motion.mjs';
import {surface} from './src/surface.mjs';

// Optical zoom range, forward, lateral, framing and roll, normalized by focal distance.
const takes=[
 [1.059,1.142,.023,.027,.013,.011,0],
 [1.127,1.051,-.019,-.016,-.021,.006,0],
 [1.054,1.133,.019,.026,.015,-.013,0],
 [1.105,1.063,-.011,-.022,-.014,.009,-.016],
 [1.076,1.123,.034,.019,.013,.009,.012],
 [1.054,1.122,.019,-.024,-.017,.007,0],
 [1.126,1.044,-.021,.012,.012,.007,0],
 [1.056,1.117,.015,.009,.021,-.015,0],
];
export async function make(id,W) {
 const H=W*9/16;
 const route=await (await fetch('work/route.json')).json();
 const info=route.find(q=>q.id===id),{duration}=info;
 const [z0,z1,dolly,truck,pan,tilt,roll]=takes[({0:0,3:1,13:3,29:5,32:4,51:5,52:6,60:7,61:2,68:1})[id]??id%8];
 const cfg=await(await fetch('work/'+(id>=70?0:id)+'.json')).json();
 const camera=new T.PerspectiveCamera(2*Math.atan(10.125/cfg.lens)*180/Math.PI,16/9,.15,18000);
 const origin=new T.Vector3(...cfg.eye),aim=new T.Vector3(...cfg.aim);
 const distance=origin.distanceTo(aim);
 camera.up.set(0,0,1);camera.position.copy(origin);camera.lookAt(aim);camera.updateMatrixWorld();
 const axis=new T.Vector3().subVectors(aim,origin).normalize();
 const side=new T.Vector3().crossVectors(axis,camera.up).normalize();
 const renderer=new T.WebGLRenderer({powerPreference:'high-performance',preserveDrawingBuffer:true});
 renderer.setSize(W,H,false);renderer.autoClear=false;
 const scene=new T.Scene();
 const stage=await surface(scene,id,cfg,camera,distance);
 const update=await weather(scene,id,W,camera,distance);
 if(cfg.water>0)await fountains(scene,id,W,camera,stage);
 const pond=id===10?goldfish(renderer,stage):null;
 const caption=titles(info,renderer);
 function draw(t){
   const a=t/duration;
   const s=a-.11*Math.sin(a*Math.PI*2)/(Math.PI*2),q=s-.5;
   camera.position.copy(origin).addScaledVector(axis,dolly*q*distance).addScaledVector(side,truck*q*distance);
   camera.lookAt(aim);camera.rotateZ(roll*q);
   camera.zoom=z0+(z1-z0)*s;
   camera.setViewOffset(W,H,W*pan*q,H*tilt*q,W,H);
   if(id>=70){
      camera.zoom=1.095+.52*s;
      camera.setViewOffset(W,H,W*(id===70?.221:.142)*s,H*(id===70?-.096:.189)*s,W,H);
   }
   camera.updateMatrixWorld();
   stage.time.value=t;
   if(pond)pond(t);
   update(t);renderer.clear();renderer.render(scene,camera);
   caption(t,camera);
 }
 return {draw,duration,canvas:renderer.domElement};
}
