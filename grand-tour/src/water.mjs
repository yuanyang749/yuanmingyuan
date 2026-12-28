// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
const V=(...p)=>new T.Vector3(...p),{sin,cos,PI,sqrt}=Math;
const circle=(r,a,y,h)=>V(r*cos(a),y+r*sin(a),h);

// All dimensions in metres, h is the arc's peak above the straight line between the ends.
async function channels(id){
 const paths=[];
 const jet=(a,b,h,r,foam=1)=>paths.push({a,b,h,r,foam});
 if([51,52,82,85].includes(id)){
   const convert=p=>V(p.x,-p.z,p.y);
   // Three moments in the same pool. Keep the shell running through the cut.
   const active=({52:3,82:4,85:6})[id];
   for(const {a,b,height:h,r,beast} of await(await fetch('work/jets.json')).json()){
     if(beast!==undefined && active!==undefined && beast!==active)continue;
     const aa=convert(a),bb=convert(b);
     if(aa.z===4.51)aa.y=-5.47;
     if(beast===undefined)jet(aa,bb,h,r,.48);
     else {
       const mouth=aa.clone().sub(bb);mouth.z=0;
       const near=id===82||id===85;
       if(near)aa.addScaledVector(mouth.normalize(),.119);
       jet(aa,bb,near?(aa.z-bb.z)*.242:h,r,near?.64:.92);
     }
   }
   for(let i=0;i<52;i++){
     const a=i*PI/26;
     jet(circle(.92,a,-13,1.387),circle(1.27+.088*sin(17*a),a,-13,.5),.151,.028+.014*sin(a*7),.54);
   }
 }else if(id===61){
   for(let j=0;j<7;j++){
     const a=2*PI*j/7-.71;
     const to=V(3.58*cos(a),2.89*sin(a),1.815);
     jet(circle(.53,a,0,3.73+.24*cos(2*a)),to,.65+.17*cos(3*a),.027,.76);
   }
   for(let j=0;j<6;j++){
     const a=2*PI*j/6;
     jet(V(0,0,3.96),circle(.68,a,0,3.46),.48+.09*sin(a*2),.014,.31);
   }
 }else{
   const hunt=id===53;
   for(let j=0;j<10;j++){
     const a=2*PI*j/10;
     jet(circle(hunt?6.886:5.77,a,-12,hunt?1.682:1.475),circle(.48,a,-12,hunt?2.17:2.38),hunt?1.39:1.73,.046);
   }
   const x=hunt?.91:0,z=hunt?2.78:3.16;
   for(let j=0;j<13;j++){
     const a=2*PI*j/13;
     jet(V(x,-12,z),circle(1.69,a,-12,.4),3.91+.37*cos(5*a),j===0?.086:.026,.84);
   }
   if(hunt){
     for(const s of [-1,1])for(let j=0;j<19;j++){
       const a=j*2*PI/19;
       jet(V(s*12,-4,6.52),V(s*12+1.47*cos(a),-4+1.13*sin(a),5.44),1.73+.48*cos(5*a),.038,.58);
     }
     for(let j=-8;j<=8;j++){
       jet(V(.04*j,-1.68,4.42),V(j*.347,-4.32,.41),1.29-.009*j*j,.061,.85);
     }
   }
 }
 return paths;
}

export async function fountains(scene,id,W,camera,stage){
 const paths=await channels(id);
 let seed=73*id+17;
 const rand=()=>((seed=seed*16807%2147483647)/2147483647);
 const centers=[],dirs=[],profile=[],face=[];
 const particles=[],velocity=[],cycle=[],rings=[],wave=[];
 function drop(a,v,life,size,kind){
    particles.push(...a.toArray());velocity.push(...v.toArray());cycle.push(rand(),life,size,kind);
 }
 for(const [index,{a,b,h,r,foam}] of paths.entries()){
   const travel=sqrt(8*h/9.81),diff=b.clone().sub(a);
   const v0=diff.clone().divideScalar(travel);v0.z+=4.905*travel;
   const normal=V(-diff.y,diff.x,0).normalize();
   const macro=(id===82||id===85)&&a.z>2.3&&a.z<2.7;
   const count=macro?288:h>1?135:51,steps=macro?30:10;
   for(let j=0;j<=count;j++){
     const u=j/count,t=travel*u;
     const center=a.clone().addScaledVector(v0,t);center.z-=4.905*t*t;
     const tangent=v0.clone();tangent.z-=9.81*t;
     const cross=tangent.clone().cross(normal).normalize();
     for(let k=0;k<=steps;k++){
       const angle=k*2*PI/steps;
       const D=normal.clone().multiplyScalar(cos(angle)).addScaledVector(cross,sin(angle));
       const n=centers.length/3;
       centers.push(...center.toArray());dirs.push(...D.toArray());
       profile.push(t,u,r*sqrt(v0.length()/Math.max(tangent.length(),2.5)),index*.763);
       if(k&&j)face.push(n-steps-2,n-1,n,n-steps-2,n,n-steps-1);
     }
   }
   // Mist entrained by the jet and droplets splitting off with varying velocities.
   const N=macro?862:h>1?535:82;
   for(let j=0;j<N;j++){
     const scatter=(.016+rand()**2.4*.264)*foam;
     const v=v0.clone().addScaledVector(V(rand()-.5,rand()-.5,rand()-.5),2*scatter);
     const fall=v.z*v.z+19.62*(a.z-b.z);
     const end=fall>0?(v.z+sqrt(fall))/9.81:travel;
     drop(a,v,end,Math.min(.043,r*(.13+.74*rand()**2)),0);
   }
   for(let j=0;j<Math.ceil(foam*124);j++){
     const angle=rand()*2*PI, speed=foam*(.39+rand()*1.58),vz=foam*(.41+rand()**2*2.57);
     const point=b.clone().add(V((rand()-.5)*r*6,(rand()-.5)*r*6,.031));
     const v=V(speed*cos(angle),speed*sin(angle),vz);
     drop(point,v,vz*2/9.81,(.009+.026*rand())*foam,1);
     if(j%5===0)drop(point,v.clone().multiplyScalar(.56),.27+.19*rand(),(.13+rand()*.31)*foam,2);
     if(j%3===0&&(b.z<.69||id===61&&b.z<2)){
       const drift=V(.76*cos(angle),.76*sin(angle),0).multiplyScalar(.34+.58*rand());
       drop(point,drift,.37+.47*rand(),(.027+rand()*.12)*foam,3);
     }
   }
   if(b.z<.69||id===61&&b.z<2){
     for(let i=0;i<3;i++){
       const phase=rand(),rad=.41+rand()*.77;
       for(let j=0;j<40;j++)for(const k of [j,j+1]){
         rings.push(b.x,b.y,b.z+.01);wave.push(k*PI/20,phase,rad);
       }
     }
   }
 }
 const clock=stage.time;
 const uniforms={clock,back:stage.imageMap,sky:stage.sky,skyOffset:stage.skyOffset,light:stage.sunDirection,width:{value:W},depth:stage.depthMap,baseView:{value:camera.matrixWorldInverse.clone()},proj:{value:camera.projectionMatrix.clone()}};
 const common=`uniform float clock,width;uniform mat4 baseView,proj;
 varying vec3 originView;
 void projectPoint(vec3 p){
    vec4 v=baseView*vec4(p,1.);vec4 q=proj*v;
    originView=vec3(q.xy/q.w*vec2(.5,-.5)+.5,-v.z);
    gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
 }`;
 const close=id===82||id===85;
 const occlusion=`uniform sampler2D depth;varying vec3 originView;
 void clipHidden(){
   float z=textureLod(depth,originView.xy,0.).r;
   if(z>0.&&originView.z>z+${close?'.154':'.087'})discard;
 }`;
 function add(cls,attributes,vs,fs,order,idx){
   const g=new T.BufferGeometry();
   for(const [key,[values,n]] of Object.entries(attributes))g.setAttribute(key,new T.Float32BufferAttribute(values,n));
   if(idx)g.setIndex(idx);
   const m=new T.ShaderMaterial({uniforms,vertexShader:common+vs,fragmentShader:occlusion+fs,transparent:true,depthWrite:false,depthTest:false,side:T.DoubleSide});
   m.forceSinglePass=true;
   const ob=new cls(g,m);ob.frustumCulled=false;ob.renderOrder=order;scene.add(ob);
 }
 add(T.Mesh,{position:[centers,3],radial:[dirs,3],arc:[profile,4]},
  `attribute vec3 radial;attribute vec4 arc;
   varying vec3 data,N,view;
   void main(){
     float phase=(arc.x-clock)*32.+arc.w, u=arc.y;
     float surge=.75*sin(phase*.24)+.32*cos(phase*.41);
     float jitter=sin(phase*2.1)+.72*sin(1.17*phase+.29*arc.w);
     float contact=smoothstep(.0,.042,u);
     float radius=arc.z*(.79-.27*u+(.041+.138*u)*jitter)*(.94+.069*surge);
     ${close?`radius*=.51+.49*contact;radius*=1.+.042*sin(phase*7.4+radial.z*12.);`:``}
     float response=u*(1.-u);
     vec3 p=position+radial*radius;
     p+=response*vec3(.056*sin(.42*phase),.044*cos(.31*phase),.204*surge);
     p.xy+=arc.z*u*u*vec2(.32*sin(phase*1.87),.74*cos(phase*.91));
     N=radial;data=vec3(phase,u,jitter);view=cameraPosition-p;
     projectPoint(p);
   }`,
  `varying vec3 data,N,view;
   uniform vec3 light;uniform sampler2D sky,back;uniform float skyOffset;
   void main(){
      clipHidden();
      float phase=data.x,u=data.y;
      vec3 n=normalize(N),v=normalize(view);
      float breakup=smoothstep(.33,.97,u);
      float ripple=sin(phase*13.68+n.y*9.4+cos(14.3*phase+11.3*n.z));
      float micro=sin(13.2*n.x+4.6*phase+sin(n.z*25.8+phase)+.7*ripple);
      float turbulence=sin(phase*4.7+15.7*n.x+micro)*sin(phase*1.28+17.*n.z+.82*micro);
      n=normalize(n+(.106+.32*breakup)*vec3(turbulence,data.z,cos(3.*phase)));
      vec3 refl=reflect(-v,n);
      vec2 st=vec2(skyOffset+atan(refl.x,refl.y)*.159155,1.-.63662*asin(clamp(refl.z,0.,1.)));
      vec3 L=texture2D(sky,st).rgb;
      vec3 tint=mix(vec3(.24,.358,.356),pow(1.-exp(-L*2.2),vec3(.455)),smoothstep(-.16,.18,refl.z));
      float fresnel=pow(1.-min(1.,abs(dot(n,v))),1.74);
      float sparkle=pow(clamp(.49+.42*turbulence+.17*data.z,0.,1.),3.);
      float shine=pow(max(0.,dot(refl,light)),60.);
      vec3 c=mix(tint,vec3(.937,.969,.982),.36+.37*fresnel+.22*breakup);
      c+=vec3(.93,.87,.78)*(sparkle+shine);
      float core=1.-breakup*smoothstep(-.22,.58,turbulence+.38*data.z);
      float opacity=(.263+.284*fresnel+.43*sparkle+.21*breakup+.116*micro)*core;
      vec3 through=textureLod(back,originView.xy+.012*n.xz+.003*vec2(micro,turbulence),0.).rgb;
      c=mix(c,.66*through+.34*tint,.55*(1.-fresnel)*(1.-breakup));
      c+=vec3(.26,.31,.31)*pow(abs(n.z),8.)*(.85+.15*micro);
      float density=clamp(opacity+.21*(1.-breakup),0.,.92);
      ${close?`float contact=smoothstep(.009,.048,u);
      density*=smoothstep(.002,.032,u);
      c*=.261+.739*contact;
      c+=vec3(.038,.049,.053)*(ripple+micro*data.z);
      c+=vec3(.13,.147,.163)*smoothstep(.25,.76,turbulence)*contact;`:''}
      gl_FragColor=vec4(c,density);
   }`,4,face);
 // Reflect the streams through the pool plane, clip them to the water pass, and
 // break up the highlight in the same time domain as the concentric waves.
 uniforms.waterline={value:id===61?1.81:[51,52,82,85].includes(id)?.5:.4};
 add(T.Mesh,{position:[centers,3],radial:[dirs,3],arc:[profile,4]},
  `attribute vec3 radial;attribute vec4 arc;uniform float waterline;varying float opacity;
   void main(){
      float height=max(0.,position.z-waterline);
      float rough=smoothstep(.0,.51,height);
      vec3 p=position+radial*arc.z*(1.1+.98*rough);
      vec3 mirror=vec3(p.xy,2.*waterline-p.z);
      vec3 hit=mix(cameraPosition,mirror,clamp((cameraPosition.z-waterline)/max(.01,cameraPosition.z-mirror.z),0.,1.));
      float phase=12.4*length(hit.xy)-clock*10.1;
      p.z=mirror.z+rough*(.054*sin(phase)+.024*sin(phase*2.2));
      p.xy+=rough*vec2(.083*sin(phase*.77+5.1*hit.y),.08*sin(phase*1.84));
      opacity=(.045+.034*sin(phase-2.7*hit.x))*exp(-.35*height);
      projectPoint(p);
   }`,
   `varying float opacity;uniform float clock;
    void main(){
      if(textureLod(depth,originView.xy,0.).r>=0.)discard;
      float wave=sin(originView.y*1790.+clock*9.8+sin(originView.x*743.));
      gl_FragColor=vec4(.78,.914,.93,opacity*(.82+.69*wave));
    }`,2,face);
 add(T.Points,{position:[particles,3],velocity:[velocity,3],cycle:[cycle,4]},
  `attribute vec3 velocity;attribute vec4 cycle;varying vec3 type;varying vec2 streak;
   void main(){
      float f=fract(clock/cycle.y+cycle.x),t=f*cycle.y;
      vec3 p=position+velocity*t;
      p.z-=(cycle.w>2.5?0.:cycle.w>1.5?1.37:4.905)*t*t;
      vec3 v=velocity-vec3(0.,0.,9.81*t);
      streak=normalize((viewMatrix*vec4(v,0.)).xy+vec2(.00001));
      projectPoint(p);
      gl_PointSize=clamp(width*.5*projectionMatrix[0][0]*cycle.z*(cycle.w<.5?1.45:1.)/gl_Position.w,1.31,184.);
      type=vec3(cycle.w,f,.39+.58*pow(.5+.5*sin(clock*13.56+cycle.x*284.),2.));
   }`,
  `varying vec3 type;varying vec2 streak;
   void main(){
     clipHidden();
     vec2 p=(gl_PointCoord-.5)*vec2(1.,-1.);
     float d=length(p);
     if(type.x<.5)d=length(vec2(dot(p,streak),2.13*dot(p,vec2(-streak.y,streak.x))));
     if(type.x>2.5&&textureLod(depth,originView.xy,0.).r>=0.)discard;
     float o=(1.-smoothstep(.062,.497,d))*type.z;
     if(type.x>2.5)o*=.35*(1.-type.y)*(.65+.35*cos(d*27.));
     else if(type.x>1.5)o*=.051*sin(3.14159*type.y);
     else if(type.x<.5)o*=.081+.841*smoothstep(.13,.94,type.y);
     gl_FragColor=vec4(.93,.977,1.,o);
   }`,5);
 add(T.LineSegments,{position:[rings,3],wave:[wave,3]},
   `attribute vec3 wave;varying float a;
    void main(){
       float f=fract(clock*.81+wave.y);
       float r=.085+wave.z*f*(1.+.063*sin(5.*wave.x+clock)+.026*cos(11.*wave.x-3.4*clock));
       projectPoint(position+vec3(r*cos(wave.x),r*sin(wave.x),0.));
       a=.221*(1.-f)*(.53+.47*cos(wave.x*5.+clock))*(.81+.19*sin(wave.x*17.+4.*clock));
    }`,
   `varying float a;void main(){if(textureLod(depth,originView.xy,0.).r>=0.)discard;gl_FragColor=vec4(.86,.94,.95,a);}`,3);
}
