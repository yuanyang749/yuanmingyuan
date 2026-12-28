// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {hall} from './halls.mjs';
import {barge} from './barge.mjs';
import {west} from './west.mjs';
import {garden} from './landscape.mjs';
import {bridge,lotus,egrets,plaque} from './details.mjs';

const PI=Math.PI, gray=0x697379, jade=0x42817a, ochre=0xb78d47;
export const shots=[
 // start eye, end eye, start aim, end aim, vertical field of view
 [7,[-82,302,312],[-27,220,244],[9,0,-4],[0,0,16],42],
 [6,[-14,12.3,58],[0,4.6,34],[0,5.6,4],[0,5.3,1],39],
 [6,[-22,15.5,76],[6,3.85,57],[-1,4,12],[2,4.4,14],36],
 [6,[44,61,60],[17,83,34],[0,2,1],[0,2,0],40],
 [7,[84,48,125],[34,34,109],[-1,2,0],[0,2,0],35],
 [7,[10,8.5,52],[0,4.2,36],[0,5,5],[0,5.1,6],38],
 [9,[-27,2.8,73],[-8,5.5,59],[-3,5.1,8],[1,5.7,7],34],
 [7,[403,705,859],[365,651,823],[377,0,305],[354,0,303],36]
];

export function build(scene,id){
 const g=garden(scene,id),{box,tree,ground,range,pick,rocks,rnd,batch}=g;
 const wide=id===0, tasks=[];
 function building(x,y,z,w,d,h,n=5,style='hall',rot=0,c=gray,fine=!wide){
   const obj=hall(w,d,h,n,style,c,fine);
   obj.position.set(x,y,z);obj.rotation.y=rot;scene.add(obj);return obj;
 }
 function rail(x,y,z,l,rot=0,c=0xd1cbb8){
  const dx=Math.cos(rot),dz=-Math.sin(rot),n=Math.ceil(l/2);
  for(let i=0;i<=n;i++){
   let t=(i/n-.5)*l;
   box(x+t*dx,y+.54,z+t*dz,.2,1.08,.2,c,rot);
   box(x+t*dx,y+1.09,z+t*dz,.26,.14,.26,c,rot);
   if(i<n)for(let j=1;j<4;j++)box(x+(t+l*j/(4*n))*dx,y+.56,z+(t+l*j/(4*n))*dz,.085,.62,.085,c,rot);
  }
  for(const h of [.23,.88])box(x,y+h,z,l,.125,.162,c,rot);
 }
 function wall(x,y,z,l,rot=0){
  box(x,y+1.21,z,l,2.42,.5,0xe8dabc,rot);
  box(x,y+2.48,z,l+.22,.18,.85,0x4c5556,rot);
  box(x,y+.22,z,l,.44,.61,0x8b8980,rot);
 }
 function sail(x,z,speed,rot=0){
   const b=barge();scene.add(b);
   tasks.push(t=>{
    b.position.set(x+t*speed,.035*Math.sin(t*1.83),z-t*speed*Math.tan(rot));
    b.rotation.set(.012*Math.sin(t*1.21),rot,.009*Math.cos(t*1.74));
   });
 }
 function orchard(x,z,y,rx,rz,count,h=9,far=wide){
  for(let i=0;i<count;i++){
   const a=rnd()*2*PI,k=Math.sqrt(rnd());
   tree(x+rx*k*Math.sin(a),y,z+rz*k*Math.cos(a),h*range(.51,1.45),pick(['normal','normal','pine','normal','willow']),far);
  }
 }
 function shore(r,rz=r){
  const at=ground(0,0,r,rz,1.5,.126,true);
  for(let i=0;i<24;i++){
   let a=PI*i/12;
   const [x,z]=at(a,1.055);
   building(x,1.78,z,range(12,23),7,4.5,5,i%4?'hall':'tower',PI+a,i%6?gray:jade,false);
  }
 }
 function courts(x,z,y,s=1,type=0){
   box(x,y+.01,z,56*s,.16,47*s,0xbfb397);
   building(x,y+.1,z-12*s,29*s,12*s,5.8*s,7,type===2?'tower':'hall',0,type===1?jade:gray,false);
   building(x,y+.1,z+17*s,18*s,7*s,4.1*s,5,'hall',0,gray,false);
   for(let i of [-1,1]){
    building(x+i*22*s,y+.1,z+2*s,26*s,8*s,4.1*s,5,'hall',-i*PI/2,gray,false);
    building(x+i*15*s,y+.1,z+17*s,12*s,3.5*s,3*s,4,'gallery',0,gray,false);
    wall(x+i*27*s,y,z,48*s,PI/2);
   }
   wall(x,y,z-23*s,54*s);
 }
 function terrace(x,z,w,d,y){
  box(x,y/2-.4,z,w,y+.8,d,0xa99e87);
  box(x,y-.13,z,w+.34,.26,d+.34,0xdad4bf);
  box(x,.31,z,w+.12,.2,d+.12,0x89867b);
 }
 if(id===0){
  // 后湖与九洲。两岸水道留出环形通路，前湖之外为宫门区。
  shore(279,245);
  const islands=[[0,153,72,67],[-110,125,61,51],[-177,51,53,55],[-158,-60,64,50],[-91,-126,54,55],[14,-153,64,56],[119,-115,65,51],[170,-29,54,58],[159,79,61,55]];
  islands.forEach(([x,z,a,b],i)=>{
   const at=ground(x,z,a*.89,b*.89,1.78,.083);
   for(let k=0;k<136;k++){
    const angle=rnd()*PI*2,[u,v]=at(angle,range(.6,.983));
    if(Math.abs(u-x)<29&&Math.abs(v-z)<24)continue;
    tree(u,1.42,v,range(4.6,12.5),rnd()<.23?'pine':'normal');
   }
   if(i===0) {
    for(let n=-1;n<=1;n++){
     building(0,1.84,z+n*31,26,10,5.3,5);
     for(let j of [-1,1])building(j*23,1.85,z+n*31,22,7,4,5,'hall',PI/2);
    }
    for(let j of [-1,1])building(j*15,1.82,z,73,3,3,21,'gallery',PI/2);
   } else if(i===1||i===4||i===7){
    building(x-7,1.81,z-9,27,10,5.1,5,'hall',0,gray);
    building(x+10,1.81,z+12,17,8,4.2,5,i===7?'tower':'hall',.15,jade);
    building(x-16,1.82,z+12,16,3,3,5,'gallery',.43);
    building(x-23,1.82,z+15,6,6,3.7,1,'pavilion',.43);
    orchard(x+23,z-10,1.78,8,19,27,9);
    orchard(x-3,z+13,1.74,5,10,11,6);
   } else if(i===5){
    building(x,1.82,z+24,24,10,5,5,'tower');
    for(const j of [-1,1]){
      building(x+25*j,1.82,z+24,24,3.2,3.3,8,'gallery');
      building(x+36*j,1.82,z+14,24,3.2,3.3,8,'gallery',PI/2);
      building(x+36*j,1.82,z-2,9,9,4,1,'pavilion');
    }
    orchard(x,z-13,1.76,24,18,45,9);
   } else courts(x,z,1.78,range(.82,1.13),i===3?2:0);
   const [u,v]=at(Math.atan2(-x,-z),.84);
   building(u,1.72,v,7,7,4.1,1,'pavilion',.26,gray,false);
   const [X,Z,A,B]=islands[(i+1)%9],dx=X-x,dz=Z-z;
   const t=.74/Math.hypot(dx/a,dz/b),s=.74/Math.hypot(dx/A,dz/B);
   bridge(g,x+dx*t,z+dz*t,X-dx*s,Z-dz*s,1.8,2.8,4.5,i%4===1);
  });
  for(let i=0;i<14;i++){
   const a=i*PI/7;
   if(i%3!==1) courts(Math.sin(a)*339,Math.cos(a)*298,5.6,range(1,1.42),i%3);
   orchard(Math.sin(a)*371,Math.cos(a)*326,5.65,58,43,93,13);
  }
  sail(-27,51,1.82,-.38);sail(69,-45,-.93,.34);
  tasks.push(egrets(scene,id));
 }
 if(id===1){
  ground(0,0,410,330,0,0);
  const pavement=batch(new T.BoxGeometry());
  for(let i=-22;i<=22;i++)for(let j=0;j<54;j++){
    const x=i*1.42,z=j*1.04;
    pavement(x,.021,z,1.411,.056,1.032,pick([0xaba798,0xb4ada0,0xbdb5a6,0xb4b1a6]));
  }
  for(let j=0;j<35;j++)box(0,.076,9+j*1.53,5.9,.098,1.515,pick([0xd8d1bf,0xd3cbb8,0xcec7b7]));
  for(let s of [-1,1]){
   box(s*3.14,.105,35,.32,.18,55,0xefe3cb);
   building(s*30,.11,25,22.5,9,4.5,5,'hall',-s*PI/2);
   wall(s*36.5,0,16,68,PI/2);
   wall(s*26,0,-6,21);
   building(s*27,.08,3.7,18,3.3,3.24,6,'gallery');
   building(s*28,.08,45,16.3,3.6,3.24,5,'gallery',PI/2);
   for(let j=0;j<5;j++){
     tree(s*range(19,23),0,range(-3,7),range(8,13),'pine');
     rocks(s*range(18,24),.22,range(4,9),range(.83,1.55));
   }
   for(let j=0;j<7;j++)tree(s*34,0,range(2,52),range(10,16),'pine');
   orchard(s*52,0,0,15,64,72,12,true);
  }
  const main=building(0,.11,0,33,14,6.6,7,'scroll',0,0x70797e);
  plaque(main,'正大光明',5.36,7.48,5.42);
  for(let i=0;i<88;i++)rocks(range(-35,35),range(.1,3),range(-17,-10),range(1.6,4.3));
  orchard(0,-26,0,89,14,238,13,true);
  for(let i=0;i<9;i++)tree(range(-24,24),2,-13,range(10,16),'pine');
 }
 if(id===2){
   shore(116,125);
   ground(0,-22,59,54,1.53,.076);
   terrace(0,23,37,17,1.56);
   for(let i=-1;i<=1;i++)building(0,1.56,-6-22*i,23,9.6,4.8,5,i===0?'scroll':'hall');
   for(const s of [-1,1]){
    building(s*18,1.55,-3,45,3.42,3.4,14,'gallery',PI/2);
    building(s*31,1.56,-2,16,8.3,4.5,5,s>0?'tower':'hall',-.16*s);
    building(s*15,1.57,17,7,3.35,3.1,3,'gallery');
    rail(s*11.8,1.56,31.2,13.4);
    orchard(s*35,-19,1.48,13,26,20,9);
    for(let k=0;k<14;k++)rocks(s*range(20,35),1.33,range(12,20),range(.8,2.3));
    tree(s*24,1.3,20,11.2,'willow');
    tree(s*16,1.55,24,7,'peach');
    tree(s*34,1.25,13,8.6,'peach');
    for(let i=0;i<8;i++)tree(s*range(18,36),1.35,range(4,13),range(6,11),pick(['pine','normal','peach']));
   }
   for(let i=0;i<8;i++)box(0,1.41-.18*i,31.8+i*.405,9.98,.245,.5,0xc7bcaa);
   orchard(0,-54,1.35,28,9,65,10,true);
   lotus(g,-15,43,4.7,112);lotus(g,14,39,5,105);
   sail(-7,39,1.39,.08);
 }
 if(id===3){
   shore(57,52);
   const side=4.22,L=4*side;
   for(const q of [0,PI/2]){
    terrace(0,0,q===0?L*2+9:9,q===0?9:L*2+9,1.41+q*.01);
    building(0,1.42+q*.012,0,L*2+side,5.49,3.87,9,'scroll',q);
   }
   for(let i=0;i<4;i++){
    const a=i*PI/2,dx=Math.cos(a),dz=-Math.sin(a);
    const x=L*dx+(L/2+1.09)*dz,z=L*dz-(L/2+1.09)*dx;
    terrace(x,z,i%2?L+6.8:9,i%2?9:L+6.8,1.39);
    building(x,1.417,z,L-1.44,5.49,3.85,4,'scroll',a+PI/2);
    rail(x+dx*4.3,1.4,z+dz*4.3,L+6.3,a+PI/2);
   }
   bridge(g,17,19,19,56,1.4,.8,3.4,true,3.1);
   bridge(g,-18,-19,-23,-54,1.4,.7,3.4,true,-2.6);
   for(const [x,z] of [[27,17],[-28,-13],[16,-25],[-21,26]])lotus(g,x,z,6,95);
 }
 if(id===4||id===6){
  shore(238,254);
  const a=ground(0,0,36,28,2.21,.099);
  ground(-47,-23,14.7,12.6,1.82,.118);
  ground(43,23,11.1,9.5,1.82,.103);
  bridge(g,-21,-13,-38,-21,2,.81,2.85,true,2.41);
  bridge(g,25,13,37,22,1.8,.63,2.61,true,-2.23);
  terrace(0,18.4,21.6,10,2.32);
  terrace(0,0,37.5,24,2.34);
  building(0,2.35,-2,30,11,5.45,7,'hall',0,jade);
  building(0,2.36,16,11.99,5.49,3.8,3,'gallery',0,jade);
  building(0,2.24,-17,18,6.55,4.2,5,'tower',0,gray);
  for(let s of [-1,1]){
   building(s*16.8,2.28,8.2,14.5,3.41,3.19,5,'gallery',PI/2,jade);
   building(s*11.4,2.3,16,10,3.36,3.16,3,'gallery',0,jade);
   building(s*22,2.23,-3,12.66,6,4.3,3,s===-1?'tower':'hall',PI/2,jade);
   wall(s*19,2.2,-13,10,PI/2);
   rail(s*7.5,2.33,23.26,6.3);
   rail(s*10.73,2.31,21.2,4.3,PI/2);
   tree(s*13.6,2.18,19.69,8.49,'pine');
   tree(s*21,2.14,12.3,9.83,'willow');
   for(let j=0;j<21;j++){
    const [x,z]=a(s*range(1.34,2.65),range(.78,.95));
    if((Math.abs(x)<18&&z>-20)||(Math.abs(x)<25&&Math.abs(z)<9))continue;
    tree(x,2.05,z,range(4.3,9.6),pick(['pine','normal','normal']));
   }
   for(let j=0;j<20;j++){
    const [x,z]=a(s*range(.41,1.35),range(.9,1));
    rocks(x,1.36,z,range(.6,1.62));
   }
  }
  for(let k=0;k<11;k++)box(0,2.21-k*.207,23.65+k*.36,8.9,.25,.44,0xcec3b0);
  building(-47,1.84,-24,13.5,5.7,3.8,3,'hall',-.08,gray);
  for(let s of [-1,1])wall(-47+s*8.2,1.79,-22,9,PI/2);
  orchard(-47,-30,1.59,10,3,9,7.21);
  building(43,1.85,23,6,6,3.62,1,'pavilion',-.24,jade);
  tree(49,1.49,21,6.8,'pine');tree(39,1.54,19,7.5);
  for(let i=0;i<9;i++)rocks(range(45,48),.91,range(23,30),1.34);
  sail(id===4?-39:-15,41,1.58,id===4?-.28:.13);
  tasks.push(egrets(scene,id));
 }
 if(id===5){
   const {group,update}=west();scene.add(group);tasks.push(update);
   box(0,-.6,0,380,1.16,360,0x999e57);
   for(const s of [-1,1]){
     orchard(s*45,0,-.04,14,52,69,11,true);
     for(let j=0;j<8;j++)tree(s*range(28,33),0,range(-6,23),range(9,15),'pine');
   }
   orchard(0,-33,-.1,58,15,180,12,true);
 }
 g.finish();
 return t=>tasks.forEach(f=>f(t));
}
