// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {cruise} from './cruise.mjs';
const {sin,cos,PI,sqrt}=Math;
const V=(x,y,z)=>new T.Vector3(x,y,z);
export async function weather(scene,id,W,camera,distance) {
 let seed=id*137+74;
 const random=()=>((seed=seed*16807%2147483647)/2147483647);
 const sky=new T.HemisphereLight(0xfff9e7,0x7c8898,1.67);sky.position.set(0,0,1);scene.add(sky);
 const sun=new T.DirectionalLight(0xffe2bd,2.15);sun.position.set(id===7?1:-1,-.45,.6);scene.add(sun);
 if(id===6)return spray(scene,W,random);
 if(id===4)return cruise(scene,camera); if(id===5)return birds(scene,camera);
 if(id===7 || id===1)return leaves(scene,random,id);
 if(id===2)return pollen(scene,random,W,camera,distance);
 return ()=>{};
}

function pollen(scene,random,W,camera,distance){
 const v=[],a=[],p=[];
 for(let i=0;i<154;i++){
    const point=V(2.3*random()-1.15,random()*2.31-1.15,-.1).unproject(camera)
       .sub(camera.position).normalize().multiplyScalar(distance*(.09+.56*random())).add(camera.position);
    v.push(...point.toArray());p.push(2*PI*random());a.push(.4+.52*random());
 }
 const geo=new T.BufferGeometry();
 const attr=new T.Float32BufferAttribute(v,3);geo.setAttribute('position',attr);
 const mat=new T.ShaderMaterial({
    uniforms:{size:{value:.014*W},clock:{value:0}},
    vertexShader:`uniform float size,clock;varying float glow;
      void main(){vec4 c=modelViewMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*c;gl_PointSize=clamp(size/(-c.z),1.2,15.);
        glow=.135+.114*sin(float(gl_VertexID)*31.+clock*1.84);}`,
    fragmentShader:`varying float glow;
      void main(){gl_FragColor=vec4(1.,.891,.646,glow*(1.-smoothstep(0.,.49,length(gl_PointCoord-.5))));}`,
    transparent:true,depthWrite:false,blending:T.AdditiveBlending
 });
 const points=new T.Points(geo,mat);points.frustumCulled=false;scene.add(points);
 return t=>{
    mat.uniforms.clock.value=t;
    for(let i=0;i<p.length;i++)attr.setXYZ(i,v[3*i]+t*.22*a[i]+.07*sin(p[i]+t),v[3*i+1]-.09*cos(p[i]+t),
       v[3*i+2]-.115*t*a[i]+.11*sin(p[i]+1.8*t));
    attr.needsUpdate=true;
 };
}

async function spray(scene,W,random){
 const paths=await (await fetch('./work/jets.json')).json();
 const drops=[];
 for(const {a,b,r,height:h} of paths) {
    const n=h>1?221:59;
    const travel=sqrt(8*h/9.81);
    for(let i=0;i<n;i++)drops.push({a,b,h,travel:travel*(.96+.08*random()),phase:random(),
       x:r*1.94*(random()-.5),y:r*2.4*(random()-.5),z:r*2.1*(random()-.5),sz:r*(.26+random()*.83)});
 }
 const geo=new T.BufferGeometry(),attr=new T.BufferAttribute(new Float32Array(drops.length*3),3);
 geo.setAttribute('position',attr);geo.setAttribute('radius',new T.Float32BufferAttribute(drops.map(d=>d.sz),1));
 const mat=new T.ShaderMaterial({
    uniforms:{width:{value:W},clock:{value:0}},
    vertexShader:`uniform float width,clock;attribute float radius;varying float glitter;
      void main(){
       vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;
       gl_PointSize=max(1.2,1.13*width*radius/(-v.z));
       glitter=.27+.56*pow(.5+.5*cos(14.*clock+float(gl_VertexID)*36.),3.);
      }`,
    fragmentShader:`varying float glitter;
      void main(){float r=length(gl_PointCoord-.5);
       gl_FragColor=vec4(.942,.987,1.,(1.-smoothstep(.07,.49,r))*glitter);}`,
    transparent:true,depthWrite:false
 });
 const points=new T.Points(geo,mat);scene.add(points);points.frustumCulled=false;
 return t=>{
   mat.uniforms.clock.value=t;
   for(let i=0;i<drops.length;i++){
     const {a,b,h,travel,phase,x,y,z}=drops[i];
     const u=(t/travel+phase)%1,r=.48+2.4*u*u;
     attr.setXYZ(i,a.x+(b.x-a.x)*u+x*r,-a.z+(a.z-b.z)*u+y*r,a.y+(b.y-a.y)*u+4*h*u*(1-u)+z*r);
   }
   attr.needsUpdate=true;
 };
}

// Folding leaf blades with a small upturned edge. Their vertical speed decreases at water level.
function leaves(scene,random,id){
 const autumn=id===7, geometry=new T.BufferGeometry(),verts=[0,0,-.11],idx=[];
 const silhouette=autumn?[[0,1],[.22,.44],[.61,.75],[.46,.26],[1,.27],[.66,-.07],[.78,-.32],[.13,-.47],
     [0,-.39],[-.13,-.47],[-.78,-.32],[-.66,-.07],[-1,.27],[-.46,.26],[-.61,.75],[-.22,.44]]:
     [[0,1],[.12,.48],[.18,-.16],[0,-1],[-.18,-.16],[-.12,.48]];
 silhouette.forEach(([x,y],i)=>{
    verts.push(x,y,.21*x*x+.11*y*y);idx.push(0,1+i,1+(i+1)%silhouette.length);
 });
 geometry.setAttribute('position',new T.Float32BufferAttribute(verts,3));geometry.setIndex(idx);
 geometry.computeVertexNormals();
 const leaves=[];
 const n=autumn?65:34;
 const mesh=new T.InstancedMesh(geometry,new T.MeshLambertMaterial({side:T.DoubleSide}),n);
 scene.add(mesh);mesh.frustumCulled=false;
 for(let i=0;i<n;i++){
    const x=autumn?(i%3===0?18:-16)+11*(random()-.5):-22+8*random();
    const y=autumn?-17-random()*7:-18-random()*10;
    const near=autumn&&i%7===0;
    leaves.push({x:near?-16+13*(random()-.5):x,y:near?-45+random()*8:y,
      z:1.5+random()*15.9,v:.7+.61*random(),a:6.28*random(),s:(autumn?.063:.078)*(.63+.6*random())});
    mesh.setColorAt(i,new T.Color(autumn?[0xcc4c17,0xba2d0b,0xf5a12d,0xeb7816][i%4]:0xb6c04f));
 }
 const o=new T.Object3D();
 return t=>{
   leaves.forEach(({x,y,z,v,a,s},i)=>{
     const u=t*v,b=u*3.3+a;
     const h=z-u+.094*cos(b);
     const fall=Math.min(z,u),drift=fall+Math.max(0,u-z)*.23;
     o.position.set(x+.64*drift+.44*sin(drift*2.72+a),y-.42*drift+cos(.9*drift+a),Math.max(.021,h));
     o.rotation.set(h>0?.85*sin(b)+.43:0,h>0?.88*cos(1.21*b):0,a+1.31*drift,'ZXY');
     o.scale.setScalar(s);o.updateMatrix();mesh.setMatrixAt(i,o.matrix);
   });
   mesh.instanceMatrix.needsUpdate=true;
 };
}

// White egrets skim the water. The elbow leads each downstroke and the outer feathers trail.
function birds(scene,camera){
 const right=V(1,0,0).applyQuaternion(camera.quaternion),forward=V(-right.y,right.x,0);
 const path=camera.position.clone().addScaledVector(forward,81);

 const flock=[];
 const reflection=new T.MeshBasicMaterial({color:0xb0c5c5,transparent:true,opacity:.32,depthTest:false,depthWrite:false,side:T.DoubleSide});
 for(let j=0;j<2;j++){
   const body=new T.Group();scene.add(body);
   function ellipsoid(x,y,z,a,b,c,col,pitch=0){
     const m=new T.Mesh(new T.SphereGeometry(1,12,8),new T.MeshLambertMaterial({color:col}));
     m.scale.set(a,b,c);m.position.set(x,y,z);m.rotation.y=pitch;body.add(m);
   }
   ellipsoid(0,0,0,.28,.077,.08,0xf7f4e5);
   ellipsoid(.176,0,.056,.122,.043,.041,0xf7f8f0,-.46);
   ellipsoid(.252,0,.115,.071,.044,.042,0xfffff4);
   ellipsoid(.354,0,.112,.091,.011,.009,0xaa8642);
   ellipsoid(-.232,0,.004,.157,.084,.028,0xe0e2dd);
   for(const s of [-1,1])ellipsoid(-.332,s*.029,-.018,.251,.009,.009,0x423524,-.048);
   const wings=[];
   for(const s of [-1,1]){
     const g=new T.BufferGeometry(),inds=[];
     for(let i=0;i<9;i++)inds.push(i*2,i*2+1,i*2+2,i*2+2,i*2+1,i*2+3);
     g.setAttribute('position',new T.BufferAttribute(new Float32Array(60),3));g.setIndex(inds);
     const wing=new T.Mesh(g,new T.MeshLambertMaterial({color:0xfffdf3,side:T.DoubleSide}));
     wing.frustumCulled=false;body.add(wing);wings.push([s,g]);
   }
   const mirror=body.clone();
   mirror.children.forEach(m=>{m.material=reflection;m.frustumCulled=false});
   scene.add(mirror);
   flock.push({body,wings,mirror});
 }
 return t=>flock.forEach(({body,wings,mirror},j)=>{
   const phase=2*PI*(2.34+j*.14)*t+3.78*j;
   const a=t-.28*j;
   const along=40-a*11.6;
   const cross=sin(1.06*a)*1.71+(j%2?4.09:-.33)*j;
   body.position.copy(path).addScaledVector(right,along).addScaledVector(forward,cross);
   body.position.z=2.3+.061*sin(phase-PI)+.41*j+.77*cos(1.53*a);
   body.rotation.set(.16*sin(1.52*a),.06*sin(a),Math.atan2(right.y,right.x)+PI+.095*cos(a),'ZYX');
   const glide=.68+.32*Math.cos(2.6*t+j);
   for(const [s,g] of wings){
     let y=0,z=0;
     for(let i=0;i<10;i++){
       const u=i/9,theta=.17+glide*(.97*sin(phase-u*u*1.1))-.36*u;
       if(i){y+=cos(theta)*.078;z+=sin(theta)*.078;}
       const x=.011+.085*sin(u*PI)-.19*u*u;
       const w=.142*(.73+.42*sin(u*PI))*sqrt(1.-u**4);
       g.attributes.position.setXYZ(i*2,x+w,s*y,z);
       g.attributes.position.setXYZ(i*2+1,x-w,s*y,z+.03*cos(phase-.3)*glide);
     }
     g.attributes.position.needsUpdate=true;
     g.computeVertexNormals();
   }
   mirror.position.copy(body.position);mirror.position.z*=-1;
   mirror.rotation.copy(body.rotation);
   mirror.scale.z=-1;
   mirror.position.x+=sin(t*21+j)*.052;
 });
}
