// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
const tau=Math.PI*2, C=c=>new T.Color(c);
const vec=(...a)=>new T.Vector3(...a);
function foliage(rnd,droop){
 const cvs=document.createElement('canvas');cvs.width=cvs.height=256;
 const p=cvs.getContext('2d');
 for(let j=0;j<(droop?33:68);j++){
  const theta=rnd()*tau,rad=Math.sqrt(rnd())*98;
  let x=droop?28+200*rnd():128+Math.cos(theta)*rad;
  let y=droop?rnd()*39:128+Math.sin(theta)*rad*.94;
  const end=140+104*rnd(), lean=(rnd()-.5)*42;
  if(droop){
   p.strokeStyle='#999';p.lineWidth=1.2;p.beginPath();p.moveTo(x,y);p.quadraticCurveTo(x+lean*.73,90,x+lean,end);p.stroke();
  }
  const n=droop?39:45;
  for(let k=0;k<n;k++){
   const u=k/n;
   const a=droop?x+u*lean+(rnd()-.5)*9:x+19*(rnd()+rnd()+rnd()-1.5);
   const b=droop?y+u*(end-y):y+22*(rnd()+rnd()+rnd()-1.5);
   const col=Math.round((.67+.33*rnd())*(1-.16*b/256)*255);
   p.fillStyle='rgb('+[col,col,col]+')';
   p.beginPath();p.ellipse(a,b,2+rnd()*2,droop?8:3+5*rnd(),droop?(rnd()-.5)*1.25:rnd()*tau,0,tau);p.fill();
  }
 }
 const tx=new T.CanvasTexture(cvs);tx.colorSpace=T.SRGBColorSpace;
 return new T.MeshLambertMaterial({map:tx,side:T.DoubleSide,alphaTest:.38,alphaToCoverage:true});
}

export function garden(scene,id){
 let seed=189419;
 const rnd=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 const range=(a,b)=>a+rnd()*(b-a);
 const pick=arr=>arr[Math.floor(arr.length*rnd())];
 const wide=id===0, v=new T.Object3D(),up=vec(0,1,0);
 const basic=new T.MeshLambertMaterial({side:T.DoubleSide});
 const batches=[];
 function batch(geometry,mat=basic){
  const items=[];batches.push({geometry,mat,items});
  return (x,y,z,w,h,d,col,ry=0,rx=0,rz=0)=>{
   v.position.set(x,y,z);v.scale.set(w,h,d);
   if(typeof ry==='number')v.rotation.set(rx,ry,rz,'YXZ');else v.quaternion.copy(ry);
   v.updateMatrix();items.push([v.matrix.clone(),C(col)]);
  };
 }
 const box=batch(new T.BoxGeometry()), stick=batch(new T.CylinderGeometry(.67,1,1,6));
 const ico=new T.IcosahedronGeometry(1,0);
 const rock=batch(ico),leaf=batch(new T.PlaneGeometry(),foliage(rnd,false)),fronds=batch(new T.PlaneGeometry(),foliage(rnd,true));
 const canopy=batch(new T.IcosahedronGeometry(1,1));
 const branch=(a,b,r,c)=>{
  const D=b.clone().sub(a),P=a.clone().lerp(b,.5);
  stick(...P.toArray(),r,D.length(),r,c,new T.Quaternion().setFromUnitVectors(up,D.normalize()));
 };
 const greens=[0x46613c,0x627d3e,0x72803c,0x626c33,0x315642,0x516d39,0x3a614a,0x778647,0x899643];
 function tree(x,y,z,h=8,type='normal',far=wide){
  const pine=type==='pine',willow=type==='willow';
  let tone=C(pine?0x325646:willow?0x889a43:type==='peach'?pick([0xedbfac,0xd57768,0xf2c8b2]):pick(greens)).multiplyScalar(range(.82,1.24));
  const bark=pick([0x67513d,0x594737,0x493e33]);
  const root=vec(x,y-.25,z),fork=vec(x+h*range(-.05,.05),y+h*.37,z+h*range(-.04,.04));
  branch(root,fork,h*.029,bark);
  const r=h*(pine?.215:range(.29,.39));
  branch(fork,vec(x,y+h*.84,z),h*.018,bark);
  const N=far?5:pine?15:12;
  for(let i=0;i<N;i++){
   const a=i*2.4+rnd()*.46,f=i/(N-1),dist=(1-f**1.6)*range(.53,.92)*r;
   const cx=x+dist*Math.sin(a),cz=z+dist*Math.cos(a),cy=y+h*(.43+f*.46+range(-.04,.04));
   const rw=r*range(.48,.83)*(far?1.32:1)*(pine?1-.54*f:1);
   const b=tone.clone().multiplyScalar((.66+.59*f)*range(.90,1.15));
   if(!far){
    branch(pine?vec(x,y+h*(.32+f*.425),z):fork,vec(cx,cy,cz),h*.008,bark);
   }
   if(far)rock(cx,cy,cz,rw*.56,rw*.4,rw*.55,b.clone().multiplyScalar(.7),a);
   else canopy(cx,cy,cz,rw*.43,rw*(pine?.16:.37),rw*.44,b.clone().multiplyScalar(.51),a);
   for(let k=0;k<(far?5:12);k++){
    const q=k*2.4+a;
    leaf(cx+rw*.22*Math.cos(q),cy+rw*range(-.14,.18),cz+rw*.22*Math.sin(q),
     rw*2.15,rw*(pine?.86:1.88),1,b.clone().multiplyScalar(1.46),q,k%3===0?-1.34:range(-.67,.15),range(-.22,.22));
   }
   if(willow&&!far&&i<8)for(let k=0;k<7;k++){
    const drop=h*range(.28,.58);
    fronds(cx+rw*Math.sin(a+k)*.74,cy-drop*.32,cz+rw*Math.cos(a+k)*.74,rw*.69,drop,1,b.clone().multiplyScalar(1.44),a+k,range(-.18,.18));
   }
  }
 }
 function rocks(x,y,z,s,n=5){
  for(let i=0;i<n;i++){
   const w=s*range(.46,1.21);
   rock(x+range(-s,s),y+s*range(-.1,.18),z+range(-s,s),w,w*range(.47,1.33),w*range(.54,1.3),
    pick([0x898779,0x746f5d,0xa29984,0xa3a08a,0x656658,0x58584e]),rnd()*tau,rnd()*.6,rnd()*.45);
  }
 }
 function ground(X,Z,rx,rz,level=1.55,rough=.065,outer=false){
   const phase=rnd()*tau;
   function at(a,f=1){
    const k=1+rough*(.66*Math.sin(a*3+phase)+.34*Math.cos(7*a+phase)+.25*Math.sin(11*a)+.09*Math.cos(23*a));
    let x=X+rx*k*Math.sin(a)*f,z=Z+rz*k*Math.cos(a)*f;
    if(!outer&&X===0&&(id===2||id===4||id===6)){
      const u=T.MathUtils.smoothstep(Math.abs(x),5.6,11);
      z=Math.min(z,(id===2?30.2:22.4)+u*60);
    }
    return [x,z];
   }
   const pos=[],col=[],idx=[];
   const N=wide?100:188, rings=outer?[.96,1,1.028,1.08,1.145,1.22,1.35,1.51,1.78,2,2.5,3.3,5.8,12]:[.001,.24,.5,.72,.88,.94,.981,1,1.025];
   for(const [j,f] of rings.entries())for(let i=0;i<N;i++){
    const a=i*tau/N,[x,z]=at(a,f);
    let y=outer?j===0?-2:j===1?0:Math.min(level,level*(j-1)*.62)+Math.min(12,(j-2)*1.27)*(1.04+.49*Math.cos(7*a+j*.66)+.32*Math.sin(17*a-j*.42)+rnd()*.3):
      f>1?-1.7:f===1?0:f>.94?level*.72+range(-.08,.08):level;
    pos.push(x,y,z);
    const color=C(y<level*.82?0x847e67:pick([0xa19a5d,0x90924f,0x969b55,0x869350,0x81884f])).multiplyScalar(range(.86,1.08));
    col.push(...color.toArray());
    if(j){let l=j*N+i,r=j*N+(i+1)%N;idx.push(l-N,l,r,l-N,r,r-N)}
   }
   const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   geo.setAttribute('color',new T.Float32BufferAttribute(col,3));geo.setIndex(idx);geo.computeVertexNormals();
   const mesh=new T.Mesh(geo,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}));mesh.receiveShadow=true;scene.add(mesh);
   if(!wide)for(let i=0;i<(rx+rz)*(outer?.95:3.6);i++){
    const [x,z]=at(rnd()*tau,range(.974,1.016));if(!(X===0&&Math.abs(x)<6.4&&z>18))rocks(x,.25,z,range(.38,1.17),3);
   }
   if(outer)for(let i=0;i<(wide?3200:1250);i++){
    let a=rnd()*tau,f=1.02+rnd()**2*(wide?.95:.73);
    const [x,z]=at(a,f);
    tree(x,level*.35+Math.min(8,(f-1.02)*15),z,range(6,16),rnd()<.2?'pine':'normal',wide||i>87||rx>130);
   }
   return at;
 }
 function finish(){
  for(const {geometry,mat,items} of batches){
   if(!items.length)continue;
   const mesh=new T.InstancedMesh(geometry,mat,items.length);
   items.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);mesh.setColorAt(i,c)});
   mesh.castShadow=mesh.receiveShadow=true;scene.add(mesh);
  }
 }
 return {rnd,range,pick,box,rock,branch,tree,rocks,ground,finish,batch};
}
