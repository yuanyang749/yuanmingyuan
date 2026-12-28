// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';

const labels=[
 ['圆明园','三园格局示意　·　清代园景艺术复原'],
 ['九洲清晏','圆明园　后湖南岸的三重殿宇'],
 ['正大光明','圆明园　面阔七间的听政正殿'],
 ['万方安和','圆明园　三十三间水殿曲折相连'],
 ['蓬岛瑶台','圆明园　福海之中的一池三山'],
 ['方壶胜境','圆明园　福海东北的三座重檐亭'],
 ['海晏堂','长春园　西洋楼的十二生肖水法'],
 ['涵秋馆','绮春园　枫林掩映的五间廊桥']
];
function letter(g,msg,x,y,size,gap,fill,weight=500){
 g.textBaseline='middle';g.textAlign='center';
 g.font=String(weight)+' '+size+'px "Songti SC","STSong","Noto Serif CJK SC",serif';
 g.fillStyle=fill;
 [...msg].forEach((ch,i)=>g.fillText(ch,x+size/2+(size+gap)*i,y));
}
const ease=x=>(.5-.5*Math.cos(Math.PI*Math.max(0,Math.min(x,1))));
export function titles(id,duration,renderer){
 const overlay=new T.Scene(),ortho=new T.OrthographicCamera(0,3840,2160,0,0,10);
 function decal(w,h,paint,order){
   const c=document.createElement('canvas');c.width=w;c.height=h;
   const g=c.getContext('2d');paint(g);
   const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
   const plane=new T.Mesh(new T.PlaneGeometry(w,h),
      new T.MeshBasicMaterial({map,depthWrite:false,depthTest:false,transparent:true}));
   plane.position.set(w*.5,h*.5,-1);plane.renderOrder=order;overlay.add(plane);
   return plane;
 }
 const caption=decal(1730,640,g=>{
    g.shadowBlur=13;g.shadowOffsetY=4;g.shadowColor='rgba(1,13,17,.9)';
    const [name,note]=labels[id];
    if(id===0){
       letter(g,name,205,285,161,33,'#fff6df',600);
       g.fillStyle='#e1c590';g.fillRect(214,406,540,3);
       letter(g,note,210,482,49,5,'#fff2d8');
    }else{
       g.fillStyle='#dbb981';g.fillRect(193,266,5,113);
       letter(g,name,239,323,109,15,'#fffaec',600);
       letter(g,note,230,448,51,4,'#f9efd8');
    }
 },5);
 const names=[];
 if(!id)for(const [name,x,y] of [['圆明园',211,231],['长春园',618,182],['绮春园',515,394]]){
   const plane=decal(410,230,g=>{
      g.shadowColor='#031716';g.shadowBlur=12;g.shadowOffsetY=3;
      g.fillStyle='rgba(7,30,30,.78)';g.fillRect(65,12,280,98);
      letter(g,name,96,61,65,12,'#fff2d5',600);
      g.strokeStyle='#f1d99d';g.lineWidth=3;
      g.beginPath();g.moveTo(205,111);g.lineTo(205,185);g.stroke();
      g.fillStyle='#ffe5a9';g.beginPath();g.arc(205,192,8,0,2*Math.PI);g.fill();
   },4);
   names.push([plane,new T.Vector3((x-378)*3.65,(262-y)*3.65,5)]);
 }
 const shade={value:0},fade={value:0};
 const layer=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
    uniforms:{shade,fade},depthTest:false,depthWrite:false,transparent:true,
    vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=vec4(position,1.);}',
    fragmentShader:`varying vec2 q;uniform float shade,fade;
      void main(){
        float v=.17*smoothstep(.30,.69,length(q-.5));
        float dark=shade*.69*(1.-smoothstep(.08,.49,length((q-vec2(.064,.065))*vec2(1.,1.12))));
        gl_FragColor=vec4(.018,.045,.051,mix(1.-(1.-v)*(1.-dark),1.,fade));
      }`
 }));
 layer.frustumCulled=false;layer.renderOrder=1;overlay.add(layer);
 return(t,camera)=>{
    const alpha=ease((t-.18)/.78)*ease(((id?4.34:6.8)-t)/.92);
    shade.value=alpha;
    caption.position.y=320-16*(1.-alpha);
    caption.material.opacity=alpha;
    for(const [plane,loc] of names){
       const p=loc.clone().project(camera);
       plane.position.set((1+p.x)*1920,(1+p.y)*1080+77,-1);
       plane.material.opacity=ease((t-.8)/.9)*ease((6.56-t)/.83);
    }
    fade.value=id===0?1-ease(t/.77):id===7?1-ease((duration-t-.07)/1.64):0;
    renderer.render(overlay,ortho);
 };
}
