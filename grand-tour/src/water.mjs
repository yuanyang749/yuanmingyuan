import * as T from 'three';
const V=(...p)=>new T.Vector3(...p),{sin,cos,PI,sqrt}=Math;
const circle=(r,a,y,h)=>V(r*cos(a),y+r*sin(a),h);

// All dimensions in metres, h is the arc's peak above the straight line between the ends.
async function channels(id){
 const paths=[];
 const jet=(a,b,h,r,foam=1)=>paths.push({a,b,h,r,foam});
 if(id===51||id===52){
   const convert=p=>V(p.x,-p.z,p.y);
   for(const {a,b,height:h,r} of await(await fetch('work/jets.json')).json()){
     const aa=convert(a),bb=convert(b);
     if(aa.z===4.51)aa.y=-5.47;
     jet(aa,bb,h,r,h>2?1.22:.58);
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
   const count=h>1?83:33,steps=7;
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
   const N=h>1?224:46;
   for(let j=0;j<N;j++){
     const scatter=(.032+rand()**3*.29)*foam;
     const v=v0.clone().addScaledVector(V(rand()-.5,rand()-.5,rand()-.5),2*scatter);
     drop(a,v,travel*(.982+.025*rand()),r*(.19+.77*rand()),0);
   }
   for(let j=0;j<Math.ceil(foam*91);j++){
     const angle=rand()*2*PI, speed=foam*(.39+rand()*1.58),vz=foam*(.41+rand()**2*2.57);
     const point=b.clone().add(V((rand()-.5)*r*6,(rand()-.5)*r*6,.031));
     const v=V(speed*cos(angle),speed*sin(angle),vz);
     drop(point,v,vz*2/9.81,(.009+.026*rand())*foam,1);
     if(j%7===0)drop(point,v.multiplyScalar(.61),.3+.24*rand(),(.17+rand()*.31)*foam,2);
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
 const uniforms={clock,width:{value:W},depth:stage.depthMap,baseView:{value:camera.matrixWorldInverse.clone()},proj:{value:camera.projectionMatrix.clone()}};
 const common=`uniform float clock,width;uniform mat4 baseView,proj;
 varying vec3 originView;
 void projectPoint(vec3 p){
    vec4 v=baseView*vec4(p,1.);vec4 q=proj*v;
    originView=vec3(q.xy/q.w*vec2(.5,-.5)+.5,-v.z);
    gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
 }`;
 const occlusion=`uniform sampler2D depth;varying vec3 originView;
 void clipHidden(){
   float z=textureLod(depth,originView.xy,0.).r;
   if(z>0.&&originView.z>z+.087)discard;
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
     float surge=sin(phase*.31)+.52*cos(phase*.66);
     float jitter=sin(phase*2.1)+.72*sin(1.17*phase+.29*arc.w);
     float radius=arc.z*(.9-.2*u+(.06+.18*u)*jitter);
     float response=u*(1.-u);
     vec3 p=position+radial*radius;
     p+=response*vec3(.056*sin(.42*phase),.044*cos(.31*phase),.204*surge);
     N=radial;data=vec3(phase,u,jitter);view=cameraPosition-p;
     projectPoint(p);
   }`,
  `varying vec3 data,N,view;
   void main(){
      clipHidden();
      float phase=data.x,u=data.y;
      vec3 n=normalize(N),v=normalize(view);
      float fresnel=pow(1.-abs(dot(n,v)),1.62);
      float fine=.5+.5*sin(3.2*phase+7.3*n.x+2.5*data.z);
      float sparkle=pow(fine,5.);
      vec3 c=mix(vec3(.29,.484,.56),vec3(.92,.96,.971),.48+.38*fresnel+.21*data.z);
      c+=vec3(.59,.55,.46)*sparkle;
      float opacity=(.39+.38*fresnel+.26*sparkle)*(1.-.52*u*u);
      gl_FragColor=vec4(c,opacity);
   }`,4,face);
 // Reflect the streams through the pool plane, clip them to the water pass, and
 // break up the highlight in the same time domain as the concentric waves.
 uniforms.waterline={value:id===61?1.81:(id===51||id===52)?.5:.4};
 add(T.Mesh,{position:[centers,3],radial:[dirs,3],arc:[profile,4]},
  `attribute vec3 radial;attribute vec4 arc;uniform float waterline;varying float opacity;
   void main(){
      vec3 p=position+radial*arc.z*1.46;
      float phase=11.4*length(p.xy)-clock*8.8;
      p.z=2.*waterline-p.z+.056*sin(phase)+.027*sin(phase*2.2);
      p.x+=.036*sin(phase*.77+3.*p.y);
      opacity=.093+.078*sin(phase-2.7*p.x);
      projectPoint(p);
   }`,
   `varying float opacity;
    void main(){
      if(textureLod(depth,originView.xy,0.).r>=0.)discard;
      gl_FragColor=vec4(.78,.914,.93,opacity);
    }`,2,face);
 add(T.Points,{position:[particles,3],velocity:[velocity,3],cycle:[cycle,4]},
  `attribute vec3 velocity;attribute vec4 cycle;varying vec3 type;
   void main(){
      float f=fract(clock/cycle.y+cycle.x),t=f*cycle.y;
      vec3 p=position+velocity*t;
      p.z-=(cycle.w>1.5?1.37:4.905)*t*t;
      projectPoint(p);
      gl_PointSize=clamp(width*.5*projectionMatrix[0][0]*cycle.z/gl_Position.w,1.33,160.);
      type=vec3(cycle.w,f,.39+.58*pow(.5+.5*sin(clock*13.56+cycle.x*284.),2.));
   }`,
  `varying vec3 type;
   void main(){
     clipHidden();
     float d=length(gl_PointCoord-.5);
     float o=(1.-smoothstep(.062,.497,d))*type.z;
     if(type.x>1.5)o*=.065*sin(3.14159*type.y);
     else if(type.x<.5)o*=.44+.56*type.y;
     gl_FragColor=vec4(.93,.977,1.,o);
   }`,5);
 add(T.LineSegments,{position:[rings,3],wave:[wave,3]},
   `attribute vec3 wave;varying float a;
    void main(){
       float f=fract(clock*.81+wave.y);
       float r=.085+wave.z*f*(1.+.026*sin(5.*wave.x+clock));
       projectPoint(position+vec3(r*cos(wave.x),r*sin(wave.x),0.));
       a=.33*(1.-f)*(.59+.41*cos(wave.x*3.+clock));
    }`,
   `varying float a;void main(){clipHidden();gl_FragColor=vec4(.86,.94,.95,a);}`,3);
}
