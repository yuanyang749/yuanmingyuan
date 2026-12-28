// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';

const ease=x=>.5-.5*Math.cos(Math.PI*Math.max(0,Math.min(x,1)));
const pale='#fff6df',gold='#f0d5a0';
function type(g,text,x,y,size,gap,ink=pale,weight=500,brush=false){
  g.font=String(weight)+' '+size+'px '+(brush?'"Kaiti SC","STKaiti",':'')+'"Songti SC","STSong","Noto Serif CJK SC",serif';
  g.textBaseline='middle';g.textAlign='center';g.fillStyle=ink;
  [...text].forEach((ch,j)=>g.fillText(ch,x+(size+gap)*j,y));
}
// Anchor all three lines to the same safe right edge, keeping normal reading order.
function endLine(g,text,y,size,gap,ink){
   type(g,text,1468-size*.5-(size+gap)*([...text].length-1),y,size,gap,ink,600);
}
function seal(g,x,y){
  g.save();g.translate(x,y);g.rotate(-.035);
  g.fillStyle='#a33324';g.fillRect(-42,-102,84,204);
  g.shadowColor='transparent';g.strokeStyle='#f4d7b3';g.lineWidth=3;
  g.strokeRect(-35,-95,70,189);
  [...'画中行'].forEach((ch,i)=>type(g,ch,0,60*(i-1),53,0,'#fff1d3',600,true));
  g.restore();
}
export function titles({id,duration,name,note},renderer){
 const scene=new T.Scene(),ortho=new T.OrthographicCamera(0,3840,2160,0,0,10);
 const run=[];
 function decal(w,h,x,y,paint,animate){
   const c=document.createElement('canvas');c.width=w;c.height=h;
   const g=c.getContext('2d');g.shadowBlur=11;g.shadowOffsetY=5;g.shadowColor='rgba(7,12,13,.87)';paint(g);
   const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
   const plane=new T.Mesh(new T.PlaneGeometry(w,h),
      new T.MeshBasicMaterial({map,depthWrite:false,depthTest:false,transparent:true}));
   plane.position.set(x,y,-1);plane.renderOrder=5+run.length;scene.add(plane);
   run.push((t,camera)=>{
      const alpha=animate(t,plane,camera);
      plane.visible=alpha>0;plane.material.opacity=alpha;
   });
 }
 const shade={value:0},hero={value:0},fade={value:0};
 const layer=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    uniforms:{shade,hero,fade},depthTest:false,depthWrite:false,transparent:true,
    vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=vec4(position,1.);}',
    fragmentShader:`varying vec2 q;uniform float shade,hero,fade;
      void main(){
        float veil=shade*.708*(1.-smoothstep(.076,.481,length((q-vec2(.896,.125))*vec2(.998,1.319))));
        float silk=hero*(.24+.36*(1.-smoothstep(0.,.53,length((q-.5)*vec2(.921,1.67)))));
        gl_FragColor=vec4(.012,.034,.038,mix(max(veil,silk),1.,fade));
      }`
 }));
 layer.frustumCulled=false;layer.renderOrder=1;scene.add(layer);
 if(id===0){
   [...'圆明三园'].forEach((ch,j)=>{
     decal(410,414,0,1140,g=>{
       const pigment=g.createLinearGradient(0,48,0,384);
       pigment.addColorStop(0,'#fcdfab');pigment.addColorStop(.48,'#fff4d4');pigment.addColorStop(1,'#d9b17b');
       type(g,ch,205,211,322,0,pigment,600,true);
     },(t,p)=>{
       const a=ease((t-3.07-j*.162)/.98);
       p.position.set(1858+(j-1.5)*(351+12*(t-3.1)),1151-45*(1.-a),-1);
       return a*ease((8.16-t)/.79);
     });
   });
   decal(2100,654,1920,1050,g=>{
     seal(g,1875,221);
     type(g,'循《圆明园四十景图》游三园',615,519,58,15,gold);
     g.fillStyle='#dbc199';g.fillRect(310,515,224,3);g.fillRect(1566,515,224,3);
     type(g,'清代园景艺术推演',829,627,44,19,pale);
   },t=>ease((t-4.12)/1.03)*ease((8.07-t)/.77));
 }else{
   const heading=id>=70?'圆明三园　·　方位示意':id<=40?'圆明园　·　四十景　'+String(id).padStart(2,'0'):id<=56?'长春园　·　'+(id<49?'东部园林':'西洋楼'):'绮春园';
   const lower=id===52?45:0;
   const begin=id===23?2.68:id===52?2.79:.09;
   const hold=({1:2.92,3:3.54,23:3.33,51:3.32,52:3.29})[id]??Math.min(3.98,duration-1.01);
   const show=(t,delay=0)=>ease((t-begin-delay)/.611)*ease((hold+begin-t)/.67);
   decal(1600,362,2912,419,g=>{
     endLine(g,heading,70,63,5,gold);
     g.fillStyle='#e2be87';g.fillRect(1512,157,5,131);g.fillRect(1477,157,40,4);
     endLine(g,name,228,123,15,pale);
   },(t,p)=>{
      const a=show(t);shade.value=a;
      p.position.y=419-lower-21*(1.-ease((t-begin)/.87));return a;
   });
   decal(1600,174,2912,200-lower,g=>endLine(g,note,87,72,5,'#fff6e2'),(t,p)=>{
     p.position.x=2912+18*(1.-ease((t-begin-.17)/.77));return show(t,.216);
   });
   if(id===70||id===71){
      const [x,y]=id===70?[618,182]:[515,394];
      const loc=new T.Vector3((x-378)*3.65,(262-y)*3.65,5);
      decal(155,277,0,0,g=>{
         g.strokeStyle=gold;g.lineWidth=4;g.beginPath();g.moveTo(76,57);g.lineTo(76,239);g.stroke();
         g.beginPath();g.arc(76,240,14,0,2*Math.PI);g.stroke();
         g.fillStyle='#f3cb76';g.beginPath();g.arc(76,240,6,0,2*Math.PI);g.fill();
         g.fillStyle='#b34832';g.fillRect(49,15,55,55);
         type(g,id===70?'东':'南',77,43,43,0,'#fff0cf',600);
      },(t,p,camera)=>{
         const hit=loc.clone().project(camera);
         p.position.set((1+hit.x)*1920,(1+hit.y)*1080+102,-1);
         return ease((t-.49)/.8)*ease((4.12-t)/.69);
      });
   }
   if(id===51||id===52){
      const dragon=id===51;
      decal(1110,212,dragon?3120:3442,217,g=>{
        type(g,dragon?'辰时':'午时',211,106,87,12,gold,600,true);
        g.fillStyle=gold;g.fillRect(397,103,96,4);
        type(g,dragon?'龙首':'马首',563,106,91,12,pale,600);
        if(dragon)type(g,'形制推演',817,109,60,5,pale);
      },t=>{
        const a=dragon?ease((t-4.49)/.676)*ease((8.22-t)/.72):ease((t-.12)/.38)*ease((2.27-t)/.53);
        shade.value=Math.max(shade.value,.82*a);return a;
      });
   }
   if(id===68){
      decal(1690,470,1920,1080,g=>{
         type(g,'圆明三园',353,211,233,55,pale,600,true);
         seal(g,1430,211);
      },t=>ease((t-4.31)/1.21)*ease((8.87-t)/1.26));
   }
 }
 return (t,camera)=>{
    shade.value=0;
    for(const f of run)f(t,camera);
    hero.value=!id?ease((t-2.63)/.72)*ease((8.25-t)/.89):id===68?ease((t-4)/1.87):0;
    fade.value=id===0?1-ease(t/.87):id===68?1-ease((duration-t-.11)/1.64):0;
    renderer.render(scene,ortho);
 };
}
