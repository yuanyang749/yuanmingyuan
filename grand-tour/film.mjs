// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {goldfish} from './src/goldfish.mjs';
import {fountains} from './src/water.mjs';
import {titles} from './src/titles.mjs';
import {weather} from './src/motion.mjs';
import {surface} from './src/surface.mjs';
import {editor,blendFrames} from './src/edit.mjs';
import {cues} from './src/cues.mjs';

// Focal length multiplier, forward track, lateral track, pan, rise and roll.
// Motion is continuous on both sides of a chapter boundary.
const moves=[
 [1.058,1.204,.018,-.018,-.016,.032,0],
 [1.054,1.199,.033,.009,.015,-.013,0],
 [1.153,1.117,.011,.038,.08,-.014,0],
 [1.121,1.15,.017,-.023,-.028,-.082,-.004],
 [1.139,1.151,.016,-.041,-.081,.016,0],
 [1.197,1.059,-.024,-.019,-.018,.016,0],
 [1.116,1.156,.032,.036,.061,.01,.014],
 [1.145,1.122,-.008,.024,.019,.078,.006]
];
async function stage(renderer,view,W,H){
 const {id,motion,frames,lead}=view;
 const [z0,z1,dolly,truck,pan,tilt,roll]=moves[motion];
 const map=id===70||id===71;
 const cfg=await(await fetch('work/'+(map?0:id)+'.json')).json();
 const camera=new T.PerspectiveCamera(2*Math.atan(10.125/cfg.lens)*180/Math.PI,16/9,.15,18000);
 const origin=new T.Vector3(...cfg.eye),aim=new T.Vector3(...cfg.aim);
 const distance=origin.distanceTo(aim);
 camera.up.set(0,0,1);camera.position.copy(origin);camera.lookAt(aim);camera.updateMatrixWorld();
 const axis=new T.Vector3().subVectors(aim,origin).normalize();
 const side=new T.Vector3().crossVectors(axis,camera.up).normalize();
 const scene=new T.Scene();
 const plate=await surface(scene,id,cfg,camera,distance);
 const update=await weather(scene,id,W,camera,distance,renderer,plate.sunDirection.value);
 if(cfg.water>0)await fountains(scene,id,W,camera,plate);
 const pond=id===10?goldfish(renderer,plate):null;
 return (frame,buffer)=>{
   const t=(frame+lead)/24;
   const a=(frame+lead)/(frames+lead),s=a-.29*Math.sin(a*2*Math.PI)/(2*Math.PI),q=s-.5;
   const macro=id>=80;
   const gain=macro?.41:1;
   camera.position.copy(origin).addScaledVector(axis,dolly*q*distance*gain).addScaledVector(side,truck*q*distance*gain);
   camera.lookAt(aim);camera.rotateZ(roll*q*gain);
   let zoom=z0+(z1-z0)*s,x=pan*q*gain,y=tilt*q*gain;
   if(id===0){zoom=1.251-.185*s;x=-.028*(1.-s);y=-.019*(1.-s)}
   if(map){zoom=1.095+.532*s;x=(id===70?.221:.142)*s;y=(id===70?-.096:.189)*s}
   if(id===1||id===29||id===5||id===8){
      zoom=1.045+.087*(motion===5?1.-s:s);
      y-=.011;
   }
   if(id===51){zoom=1.069+.064*(1.-s);y=.017}
   if(id===10){zoom=1.043+.531*s;x=.016*s;y=.184*s}
   if(id===82){zoom=1.09+.072*s;y=-.016*s-.006;x=.024*(1.-s)}
   if(id===85){zoom=1.141-.061*s;x=.032*(1.-s);y=-.014}
   if(id===81||id===83){zoom=1.04+.081*s;x=.011*q;y=id===83?.038*q:-.016*s}
   if(id===68){zoom=1.242-.173*s;x=.026*(1.-s);y=.036*(1.-s)}
   camera.zoom=zoom;camera.setViewOffset(W,H,W*x,H*y,W,H);camera.updateMatrixWorld();
   plate.time.value=t;
   if(pond)pond(t);
   update(t);
   renderer.setRenderTarget(buffer);
   renderer.clear();renderer.render(scene,camera);
   renderer.setRenderTarget(null);
   return camera;
 };
}

export async function make(id,W) {
 const H=W*9/16;
 const route=await (await fetch('work/route.json')).json();
 const i=route.findIndex(q=>q.id===id),info=route[i],{duration}=info;
 const renderer=new T.WebGLRenderer({powerPreference:'high-performance',preserveDrawingBuffer:true});
 renderer.setSize(W,H,false);renderer.autoClear=false;
 const {planes,compose}=editor(renderer,W,H);
 const views=[];
 for(const chapter of route.slice(i,i+2)){
    for(const [k,[at,view,cut=cues[chapter.id][1],motion=cues[chapter.id][0]]] of chapter.views.entries()){
       const start=at+(chapter.start-info.start)*24;
       const frames=(chapter.views[k+1]?.[0]??chapter.duration*24)-at;
       const lead=chapter.id===0&&k===0?0:blendFrames[cut];
       const draw=await stage(renderer,{id:view,motion,frames,lead},W,H);
       views.push({start,lead,cut,motion,draw});
       if(chapter!==info)break;
    }
 }
 const caption=titles(info,renderer);
 function draw(t){
   const f=Math.min(duration*24-1,Math.round(t*24));
   const j=views.findLastIndex(v=>v.start<=f);
   const v=views[j],next=views[j+1];
   const camera=v.draw(f-v.start,planes[0]);
   const progress=next?Math.max(0,1+(f-next.start)/next.lead):0;
   if(progress>0)next.draw(f-next.start,planes[1]);
   compose(info.start+t,progress,next?.cut??0,[4,5].includes(next?.motion)?-1:1);
   caption(t,camera);
 }
 return {draw,duration,canvas:renderer.domElement};
}
