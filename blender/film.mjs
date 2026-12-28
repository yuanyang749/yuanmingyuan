// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {titles} from './src/titles.mjs';
import {weather} from './src/motion.mjs';
import {surface} from './src/surface.mjs';

// Duration, optical zoom, dolly, truck, horizontal and vertical framing, roll.
const takes=[
 [7,1.057,1.101,.033,.032,.009,.010,0],
 [7,1.089,1.038,-.018,-.009,-.019,.004,0],
 [6,1.047,1.127,.014,.023,.021,-.009,0],
 [6,1.081,1.057,-.008,-.018,0,.001,-.019],
 [6,1.064,1.091,.039,.018,.009,.007,.012],
 [7,1.039,1.099,.011,-.007,-.014,.004,0],
 [7,1.097,1.033,-.017,.009,.009,.006,0],
 [9,1.041,1.111,.011,.008,.021,.005,0],
];
export async function make(id,W) {
 const H=W*9/16;
 const [duration,z0,z1,dolly,truck,pan,tilt,roll]=takes[id];
 const cfg=(await (await fetch('work/shots.json')).json())[id];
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
 const caption=titles(id,duration,renderer);
 function draw(t){
   const a=t/duration;
   const s=a-.11*Math.sin(a*Math.PI*2)/(Math.PI*2),q=s-.5;
   camera.position.copy(origin).addScaledVector(axis,dolly*q*distance).addScaledVector(side,truck*q*distance);
   camera.lookAt(aim);camera.rotateZ(roll*q);
   camera.zoom=z0+(z1-z0)*s;
   camera.setViewOffset(W,H,W*pan*q,H*tilt*q,W,H);
   camera.updateMatrixWorld();
   stage.time.value=t;
   update(t);renderer.clear();renderer.render(scene,camera);
   caption(t,camera);
 }
 return {draw,duration,canvas:renderer.domElement};
}
