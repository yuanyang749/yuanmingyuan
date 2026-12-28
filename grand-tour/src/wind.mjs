// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
const {sin,cos,PI}=Math;
const maple=[[0,1],[.16,.61],[.41,.84],[.33,.55],[.75,.67],[.54,.45],[.63,.42],[.35,.32],[.46,.19],[.17,.22],[0,0],[-.22,.2],[-.47,.18],[-.33,.31],[-.73,.43],[-.52,.44],[-.77,.71],[-.33,.52],[-.45,.82],[-.16,.62]];

// All twigs, petioles and folded blades are placed in a common 3D frame at the
// beginning of the take. The new camera moves independently of it.
export function boughs(scene,id,camera,dist,random,renderer,sunDirection){
 const red=[31,60,61].includes(id), willow=[5,10,18,21,23,39,45,59,68].includes(id);
 const side=[4,10,14,18,23,31,45,60,67].includes(id)?-1:1;
 const group=new T.Group(),depth=dist*(id===61?.45:.28);
 group.position.copy(camera.position).addScaledVector(camera.getWorldDirection(new T.Vector3()),depth);
 group.quaternion.copy(camera.quaternion);
 group.scale.setScalar(depth*Math.tan(camera.fov*PI/360)*camera.aspect);
 const near=new T.Scene();near.add(group);
 const verts=[],detail=[],tint=[],bend=[],faces=[];
 const V=(x,y,z)=>new T.Vector3(x,y,z);
 function add(p,c,s,h=0,f=0,x=0,y=0){
   detail.push(x,y);
   verts.push(...p.toArray());tint.push(...c);bend.push(s,h,f);
   return verts.length/3-1;
 }
 function color(c,gain){return c.map(x=>x*gain)}
 const bark=[.174,.134,.087];
 function rod(a,b,r,u,v){
    const axis=b.clone().sub(a).normalize(),X=V(0,0,1).cross(axis).normalize(),Y=axis.clone().cross(X);
    for(let j=0;j<=5;j++){
      const delta=X.clone().multiplyScalar(r*cos(j*PI*.4)).addScaledVector(Y,r*sin(j*PI*.4));
      const c=color(bark,.73+.35*cos(j*PI*.4));
      const n=add(a.clone().add(delta),c,u);add(b.clone().addScaledVector(delta,.89),c,v);
      if(j)faces.push(n-2,n-1,n,n,n-1,n+1);
    }
 }
 const shape=willow?[[0,0],[-.042,.18],[-.061,.44],[-.052,.68],[0,1],[.05,.68],[.058,.43],[.042,.18]]:
 [[0,0],[-.13,.14],[-.21,.36],[-.2,.58],[-.11,.82],[0,1],[.12,.81],[.23,.56],[.21,.34],[.147,.11]];
 const blade=[];
 for(let i=0;i<shape.length;i++){
   const p=shape[i],q=shape[(i+1)%shape.length];
   for(let k=0;k<5;k++){
      const t=k/5;
      blade.push([(p[0]*(1-t)+q[0]*t)*(k%2?.976:1.),p[1]*(1-t)+q[1]*t]);
   }
 }
 function leaf(base,ax,s,len){
    const contour=red?maple:blade;
    const twist=random()*1.87-1.07, A=ax.normalize(),X=A.clone().cross(V(0,0,1)).normalize().applyAxisAngle(A,twist),up=X.clone().cross(A);
    const key=random()*6.283;
    const sun=.64+.67*random();
    const c=red?[.37+random()*.39,.078+.17*random(),.024]:[.142+.163*random(),.233+.151*random(),.047+.046*random()];
    const point=(x,y,z)=>base.clone().addScaledVector(A,y*len).addScaledVector(X,x*len).addScaledVector(up,z*len);
    const first=add(point(0,.42,.089),color(c,sun*1.14),s,.42*len,key,0,.42);
    contour.forEach(([x,y],j)=>{
      const h=.24*y*(1-y)-.097*y*y-.205*Math.abs(x)+.13*x*sin(5.*y+key);
      add(point(x,y,h),color(c,sun*(.815+.26*y+.31*x)),s,y*len,key,x,y);
      faces.push(first,first+1+j,first+1+(j+1)%contour.length);
    });
 }
 for(let i=0;i<(willow?13:9);i++){
   const x=.54+random()*.62,depth0=(random()-.55)*.39;
   const start=V(side*x,.702+random()*.13,depth0);
   const length=willow?.29+random()*.37+(x-.56)*.59:.22+random()*.29+(x-.54)*.42;
   const tilt=side*(willow?-.12+random()*.26:-.53+random()*.73),phase=random()*6.28;
   let prev=start;
   const n=willow?27:15;
   for(let j=1;j<=n;j++){
     const u=j/n;
     const p=start.clone().add(V(tilt*u*.44+.026*sin(5*u+phase),-u*length,.073*sin(phase+u*3)));
     rod(prev,p,(.00127+(willow?0:.0036))*(1.14-u),(j-1)/n,u);
     const dir=(j%2?1:-1);
     if(willow){
       leaf(p,V(dir*(.19+.48*random()),-1,random()-.5),u,.081+random()*.085);
     }else{
       let P=p;
       for(let k=1;k<=3;k++){
         const Q=p.clone().add(V(dir*k*.031,-.019*k+.008*k*cos(j),k*.026*sin(j*3.89)));
         rod(P,Q,.0012,u,u);
         leaf(Q,V(dir*.65,-.44+(k%2?-.63:.99),random()-.52),u,(.039+.042*random())*(red?.81:1));P=Q;
       }
     }
     prev=p;
   }
 }
 const clock={value:0};
 const geo=new T.BufferGeometry();
 for(const [k,a] of [['position',verts],['shade',tint],['flex',bend]])geo.setAttribute(k,new T.Float32BufferAttribute(a,3));
 geo.setAttribute('detail',new T.Float32BufferAttribute(detail,2));
 geo.setIndex(faces);
 const mat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{clock,lightDir:{value:sunDirection.clone().applyQuaternion(group.quaternion.clone().invert())}},
   vertexShader:`
    uniform float clock;attribute vec3 shade,flex;attribute vec2 detail;varying vec3 point;varying vec2 q;varying vec3 tint;
    void main(){
      q=detail; vec3 p=position;
      float phase=clock*2.34-3.4*p.x+1.84*p.y-2.9*p.z;
      float gust=sin(phase)+.27*cos(phase*2.23)+.34*cos(clock*1.11-2.1*p.x);
      float bend=gust*flex.x*flex.x;
      float flutter=sin(clock*7.2+flex.z+phase)+.4*sin(clock*11.7+flex.z);
      p+=vec3(.053*bend,.017*bend*bend,.025*bend);
      p+=flex.y*vec3(.11*flutter,.057*flutter,.22*flutter);
      point=p;tint=shade*(.95+.047*gust+.053*flutter);
      gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
    }`,
    fragmentShader:`varying vec3 tint,point;varying vec2 q;uniform vec3 lightDir;
      void main(){
        vec3 n=normalize(cross(dFdx(point),dFdy(point)));
        float lit=dot(n,lightDir);
        float rib=1.-smoothstep(.001,.007,abs(q.x+.003*sin(q.y*4.)));
        float veins=pow(max(0.,cos(72.*(q.y-.72*abs(q.x)-q.x*q.x))),8.);
        float gain=step(.01,q.y)*(.21*rib+.104*veins);
        float gleam=pow(max(0.,dot(n,normalize(lightDir+vec3(0.,0.,1.)))),27.);
        vec3 albedo=tint*(.76+.48*abs(lit)+gain);
        albedo+=vec3(.14,.134,.09)*gleam+vec3(.072,.067,.016)*max(-lit,0.);
        gl_FragColor=vec4(albedo,1.);
      }`});
 const mesh=new T.Mesh(geo,mat);mesh.frustumCulled=false;group.add(mesh);
 // Near leaves fall slightly outside the focal plane. Filter premultiplied
 // colour and coverage together to avoid a halo around fine twigs.
 const width=renderer.domElement.width;
 const aperture=new T.WebGLRenderTarget(width/2,width*9/32,{samples:4});
 const screen=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
   uniforms:{layer:{value:aperture.texture},blur:{value:1.96/3840}},
   depthTest:false,depthWrite:false,transparent:true,premultipliedAlpha:true,
   vertexShader:`varying vec2 uv0;
     void main(){uv0=uv;gl_Position=vec4(position,1.);}`,
   fragmentShader:`uniform sampler2D layer;uniform float blur;varying vec2 uv0;
     void main(){
       vec2 h=vec2(blur,blur*1.77778);
       vec4 c=texture2D(layer,uv0)*.28;
       c+=.18*(texture2D(layer,uv0+h)+texture2D(layer,uv0-h));
       h.y=-h.y;
       c+=.18*(texture2D(layer,uv0+h)+texture2D(layer,uv0-h));
       gl_FragColor=c;
     }`
 }));
 screen.frustumCulled=false;screen.renderOrder=9;scene.add(screen);
 return t=>{
   clock.value=t+id*.46;
   renderer.setRenderTarget(aperture);renderer.setClearColor(0,0);
   renderer.clear();renderer.render(near,camera);
   renderer.setRenderTarget(null);renderer.setClearColor(0,1);
 };
}

export function drifting(scene,id,camera,dist,random){
 const snow=id===34,red=[31,61].includes(id);
 const N=snow?1600:red?24:51;
 const geo=red?new T.BufferGeometry():new T.SphereGeometry(1,7,5);
 if(red){
    const v=[0,0,.21],f=[];
    maple.forEach(([x,y],i)=>{v.push(1.25*x,1.33*(y-.42),x*x*.41);f.push(0,i+1,(i+1)%maple.length+1)});
    geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setIndex(f);
 }
 const mat=new T.MeshBasicMaterial({transparent:true,side:T.DoubleSide,depthWrite:false,opacity:snow?.67:.94});
 const mesh=new T.InstancedMesh(geo,mat,N);
 const axis=camera.getWorldDirection(new T.Vector3());
 const right=V3(1,0,0).applyQuaternion(camera.quaternion);
 function V3(...v){return new T.Vector3(...v)}
 const states=[];
 for(let j=0;j<N;j++){
   const z=(red?.24:.12)+(red?.54:.66)*random(), meter=dist*z;
   const point=camera.position.clone().addScaledVector(axis,meter).addScaledVector(right,meter*(random()*1.62-.92));
   const span=meter*.98;
   const shade=snow?0xfffefa:red?[0xf17922,0xc52b09,0xeba338][j%3]:[0xffeedc,0xffcfc8,0xf8d6d9][j%3];
   mesh.setColorAt(j,new T.Color(shade));
   states.push({point,span,phase:random()*6.28,alt:random(),speed:(snow?.62:.79)*(.65+random()),r:(.52+.87*random())*(snow?.012:red?(id===61?.024:.042):.024)});
 }
 mesh.frustumCulled=false;scene.add(mesh);
 const node=new T.Object3D();
 return t=>{
    states.forEach(({point,span,phase,alt,speed,r},j)=>{
      const p=phase+speed*t,off=(alt-t*speed/span+3)%1;
      node.position.copy(point).addScaledVector(right,.31*t+.38*sin(p*2.17)+.12*cos(phase*11+t*.86));
      node.position.z+=span*(off-.5)+.1*sin(3.6*p);
      node.rotation.set(p*3.61,phase+cos(3*p),p*2.21);
      node.scale.set(r,r*(snow?.89:1.48),r*(snow?.68:.136));
      if(node.position.z<(id===61?1.85:.1))node.scale.setScalar(0);
      node.updateMatrix();mesh.setMatrixAt(j,node.matrix);
    });
    mesh.instanceMatrix.needsUpdate=true;
 };
}
