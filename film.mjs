// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import {atlas} from './atlas.mjs';
import * as T from 'three';
import {build,shots} from './scenes.mjs';
import {atmosphere} from './air.mjs';

const labels=[
 ['后湖九洲','九岛环湖　水道相通'],
 ['正大光明','御园听政　面阔七间'],
 ['九洲清晏','后湖南岸　前后三殿相接'],
 ['万方安和','三十三间水殿，曲折相连'],
 ['蓬岛瑶台','福海之中　一池三山'],
 ['海晏堂','长春园西洋楼　十二生肖水法'],
 ['福海夕照',''],['圆明园','清代三园格局示意 · 三维艺术复原']
];
function titles(id,duration){
 const overlay=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,0,10);
 const c=document.createElement('canvas');c.width=2048;c.height=640;
 const ctx=c.getContext('2d'),intro=id===7;
 const [name,note]=labels[id];
 const x=204,y=325;
 ctx.shadowColor='#071723';ctx.shadowBlur=16;ctx.shadowOffsetY=3;
 function line(s,pos,size,spacing,fill){
   ctx.fillStyle=fill;ctx.textAlign='center';ctx.textBaseline='middle';
   ctx.font=size+'px "Songti SC","STSong","Noto Serif CJK SC",serif';
   const step=size+spacing,origin=x+size/2;
   [...s].forEach((ch,i)=>ctx.fillText(ch,origin+i*step,pos));
 }
 if(intro){
  line(name,y-80,163,46,'#fff5db');
  ctx.fillStyle='#f8df9f';ctx.fillRect(x,y+54,554,3);
  line(note,y+134,44,5,'#fff4db');
 }else{
  ctx.fillStyle='#ad3821';ctx.fillRect(x-36,y-52,9,113);
  line(name,y,103,14,'#fffaec');line(note,y+121,46,6,'#fff3da');
 }
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
 const caption=new T.Mesh(new T.PlaneGeometry(2048/1920,640/1080),new T.MeshBasicMaterial({map,transparent:true,depthTest:false,depthWrite:false}));
 caption.position.set(-1+1024/1920,-1+320/1080,-1);caption.renderOrder=2;overlay.add(caption);
 const uniforms={fade:{value:0},shade:{value:0}};
 const grad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  uniforms,depthTest:false,depthWrite:false,transparent:true,
  vertexShader:'varying vec2 q; void main(){q=uv;gl_Position=vec4(position,1.);}',
  fragmentShader:`varying vec2 q;uniform float fade,shade;
   void main(){
    float v=length((q-.5)*vec2(1.,.88));
    float a=.205*smoothstep(.28,.79,v);
    a+=shade*.56*(1.-smoothstep(.03,.43,length((q-vec2(.084,.015))*vec2(.86,1.1))));
    gl_FragColor=vec4(.029,.066,.078,mix(a,1.,fade));
   }`
 }));overlay.add(grad);
 const smooth=u=>T.MathUtils.smoothstep(u,0,1);
 return (renderer,t)=>{
  const opacity=smooth((t-.38)/.79)*smooth(((intro?6.6:4.72)-t)/.73);
  caption.material.opacity=opacity;uniforms.shade.value=opacity;
  uniforms.fade.value=id===7?1-smooth(t/.94):id===6?1-smooth((duration-t-.18)/1.52):0;
  renderer.autoClear=false;renderer.render(overlay,camera);renderer.autoClear=true;
 };
}
export function make(id,W){
 const [duration,start,end,look1,look2,fov]=shots[id];
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 renderer.setSize(W,W*9/16,false);
 document.body.appendChild(renderer.domElement);
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(fov,16/9,.54,3500);
 const air=id===7?()=>{}:atmosphere(scene,renderer,cam,id,W);
 const motion=id===7?atlas(scene,renderer):build(scene,id),label=titles(id,duration);
 const V=a=>new T.Vector3(...a);
 function draw(t){
   const f=t/duration,u=.65*f+.35*f*f*(3-2*f);
   cam.position.lerpVectors(V(start),V(end),u);cam.lookAt(V(look1).lerp(V(look2),u));
   motion(t);air(t);
   renderer.render(scene,cam);label(renderer,t);
   if(renderer.getContext().isContextLost())throw Error('WebGL context lost');
 }
 return {canvas:renderer.domElement,draw,duration};
}
