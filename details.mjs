// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
const pi=Math.PI;

export function plaque(parent,words,y,z,w){
 const c=document.createElement('canvas');c.width=1024;c.height=300;
 const p=c.getContext('2d');
 p.fillStyle='#172e39';p.fillRect(0,0,1024,300);
 p.strokeStyle='#cc9444';p.lineWidth=17;p.strokeRect(9,9,1006,282);
 p.lineWidth=3;p.strokeRect(26,26,972,248);
 p.fillStyle='#f5ce80';p.textAlign='center';p.textBaseline='middle';
 p.font='bold 192px "Songti SC",serif';
 [...words].reverse().forEach((s,i)=>p.fillText(s,200+i*207,150));
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8;
 const obj=new T.Mesh(new T.PlaneGeometry(w,w*.293),new T.MeshLambertMaterial({map}));
 obj.position.set(0,y,z);obj.receiveShadow=true;parent.add(obj);
}
export function bridge(g,x,z,X,Z,y=1.5,h=2.1,w=3.3,wood=false,curve=0){
 const {box,branch}=g;
 const L=Math.hypot(X-x,Z-z),dx=(X-x)/L,dz=(Z-z)/L;
 const stone=wood?0x9c4934:0xccc4ae;
 const p=(t,side=0,up=0)=>{
  let f=4*t*(1-t);
  return new T.Vector3(x+dx*t*L-(curve*f+side)*dz,y+h*f+up,z+dz*t*L+(curve*f+side)*dx);
 };
 let n=Math.max(10,Math.ceil(L/1.5));
 for(let i=0;i<n;i++){
  const a=p(i/n),b=p((i+1)/n),q=a.clone().lerp(b,.5);
  const len=a.distanceTo(b),theta=Math.atan2(a.z-b.z,b.x-a.x),slope=Math.asin((b.y-a.y)/len);
  box(q.x,q.y-.24,q.z,len+.08,.46,w,wood?0x70432a:0xafa694,theta,0,slope);
  box(q.x,q.y+.016,q.z,len+.065,.11,w+.14,wood?0xae7649:0xddd2b9,theta,0,slope);
  for(const s of [-1,1]){
   const r=(w/2-.13)*s,top=p(i/n,r,.58);
   box(...top.toArray(),.19,1.15,.19,stone,theta);
   box(top.x,top.y+.58,top.z,.24,.13,.24,wood?0xd7a45e:0xeee5cd,theta);
   for(let j of [.32,.92]){
    let c=p(i/n,r,j).lerp(p((i+1)/n,r,j),.5);
    box(...c.toArray(),len+.08,.10,.115,stone,theta,0,slope);
   }
   if(!wood)for(let j=1;j<=3;j++)box(...p((i+j/4)/n,r,.59).toArray(),.086,.53,.098,stone,theta);
   if(i%3===0){
    const a=p(i/n,r);
    box(a.x,(a.y-1)/2,a.z,.38,a.y+1,.38,wood?0x643924:0x9a9281,theta);
   }
  }
 }
}
export function lotus(g,x,z,r,n){
 const {batch,range,rnd,branch,pick}=g;
 const leafGeo=new T.CircleGeometry(1,20,.18,Math.PI*1.88).rotateX(-pi/2);
 const pos=leafGeo.attributes.position;
 for(let i=1;i<pos.count;i++)pos.setY(i,.22+.13*Math.sin(i*2.8));
 leafGeo.computeVertexNormals();
 const put=batch(leafGeo),petal=batch(new T.SphereGeometry(1,6,4));
 for(let i=0;i<n;i++){
  const a=rnd()*2*pi,rr=r*Math.sqrt(rnd()),X=x+rr*Math.sin(a),Z=z+rr*Math.cos(a)*.55;
  const h=range(.04,.68),w=range(.18,.43);
  branch(new T.Vector3(X,-.1,Z),new T.Vector3(X,h,Z),.014,0x59713a);
  put(X,h,Z,w,w,w,pick([0x56783e,0x768c47,0x406740,0x749343]),rnd()*6,range(-.4,.4),range(-.32,.32));
  if(i%9)continue;
  const H=h+.31;
  branch(new T.Vector3(X+.19,-.11,Z),new T.Vector3(X+.26,H,Z),.011,0x5e8447);
  for(let k=0;k<13;k++){
   const phi=k*2.4,t=.1-.006*k;
   petal(X+.26+Math.sin(phi)*t,H+.003*k,Z+Math.cos(phi)*t,.05,.121,.033,k<6?0xe7728f:0xffc8c7,phi,1.15-.085*k);
  }
  petal(X+.26,H+.07,Z,.04,.026,.04,0xe4ac32);
 }
}
export function egrets(scene,id){
 const flock=[];
 const mat=new T.MeshLambertMaterial({color:0xfffae7,side:T.DoubleSide});
 const wings=new T.BufferGeometry();
 wings.setAttribute('position',new T.Float32BufferAttribute([.15,0,0,-.16,0,0,.07,.095,.38,-.25,.09,.38,-.08,0,.84,-.33,0,.75],3));
 wings.setIndex([0,2,1,1,2,3,2,4,3,3,4,5]);wings.computeVertexNormals();
 for(let k=0;k<5;k++){
  const b=new T.Group();
  const body=new T.Mesh(new T.SphereGeometry(1,7,5),mat);body.scale.set(.34,.077,.092);b.add(body);
  for(const s of [-1,1]){
    const w=new T.Mesh(wings,mat);w.scale.z=s;b.add(w);
  }
  const neck=new T.Mesh(new T.SphereGeometry(1,6,4),mat);neck.position.set(.28,.04,0);neck.scale.set(.24,.045,.038);b.add(neck);
  scene.add(b);flock.push(b);
 }
 return t=>{
  flock.forEach((b,i)=>{
   const side=i%2===0?1:-1;
   const a=2*pi*t*1.49+i*4.1,flap=.1+.51*Math.sin(a)*Math.max(.06,Math.sin(t*1.44+i));
   b.children[1].rotation.x=flap;b.children[2].rotation.x=-flap;
   b.position.set(-33+t*8.3-Math.abs(i)*1.79,7+i*.8+Math.sin(t+i)*.62,32+side*i*1.94-1.3*t);
   if(id===0){b.position.multiplyScalar(2.7);b.position.y+=49;b.position.z+=22;b.scale.setScalar(1.21)}
   if(id===6){b.position.y+=8;b.position.z=-16+i*2.2;b.position.x+=5}
   b.rotation.y=.14;
  });
 };
}
