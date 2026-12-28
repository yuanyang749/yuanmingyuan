// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'

let boat
export function barge(){
  if(boat)return boat.clone()
  const red=0xa3371d, lacquer=0x673020, wood=0x532d20, ochre=0xbd874d
  const teal=0x1d605d, eaves=0x173a42, gold=0xd7ab55, dark=0x30261f
  const vertices=[],colors=[],indices=[],c=new T.Color()
  function mesh(geo,paint){
    const pos=geo.attributes.position, first=vertices.length/3
    c.set(paint)
    for(let i=0;i<pos.count;i++){
      vertices.push(pos.getX(i),pos.getY(i),pos.getZ(i))
      colors.push(c.r,c.g,c.b)
    }
    if(geo.index)for(const i of geo.index.array)indices.push(i+first)
    else for(let i=0;i<pos.count;i++)indices.push(first+i)
  }
  function quad(a,b,d,f,paint){
    const i=vertices.length/3
    vertices.push(...a,...b,...d,...f)
    indices.push(i,i+1,i+2,i,i+2,i+3)
    c.set(paint)
    for(let j=0;j<4;j++)colors.push(c.r,c.g,c.b)
  }
  const up=new T.Vector3(0,1,0)
  function strut(a,b,r,paint,n=5,r2=r){
    const v=new T.Vector3(...b).sub(new T.Vector3(...a))
    const center=new T.Vector3(...a).addScaledVector(v,.5)
    const cylinder=new T.CylinderGeometry(r2,r,v.length(),n,1,true)
    cylinder.applyQuaternion(new T.Quaternion().setFromUnitVectors(up,v.normalize()))
    mesh(cylinder.translate(...center),paint)
  }
  function box(x,y,z,w,h,d,paint){mesh(new T.BoxGeometry(w,h,d).translate(x,y,z),paint)}
  function bead(x,y,z,r,paint,k=1){mesh(new T.SphereGeometry(r,10,7).scale(1,k,1).translate(x,y,z),paint)}

  // The broad central hull narrows and rises towards the ends.
  const stations=[[-4.9,.65,.98],[-4.3,.98,.78],[-3,1.18,.675],[-1,1.27,.65],[1.65,1.26,.65],[3.12,1.16,.67],[4.12,.95,.78],[4.78,.57,1.08],[5.12,.11,1.52]]
  function hullPoint(i,s,k){
    const [x,r,h]=stations[i]
    return [x*(.92+.08*k),-.41+(h+.41)*k,s*r*(.63+.37*k)]
  }
  const layers=[[0,dark],[.34,wood],[.5,lacquer],[.64,wood],[.68,gold],[.75,teal],[.83,red],[.94,wood],[.965,gold],[1,red]]
  for(let i=1;i<stations.length;i++){
    for(const sign of [-1,1]){
      const p=(j,k)=>hullPoint(j,sign,k)
      for(let n=1;n<layers.length;n++){
        const [k,col]=layers[n],t=layers[n-1][0]
        quad(p(i-1,t),p(i,t),p(i,k),p(i-1,k),col)
      }
      strut(p(i-1,1),p(i,1),.054,lacquer,7)
      if(i>1&&i<8){
        const a=p(i-1,1),b=p(i,1)
        const at=(t,h)=>a.map((x,j)=>x+(b[j]-x)*t+(j===1?h:0))
        for(const h of [.15,.49])strut(at(0,h),at(1,h),.035,red)
        const count=Math.max(1,Math.round((b[0]-a[0])/.32))
        for(let j=0;j<=count;j++){
          if(j===count&&i!==7)continue
          const tip=j===0||j===count
          strut(at(j/count,0),at(j/count,tip?.57:.49),tip?.041:.022,lacquer)
          if(tip)bead(...at(j/count,.57),.054,gold)
        }
      }
    }
    for(let j=0;j<12;j++){
      const p=(k,u)=>hullPoint(k,u/6-1,1)
      quad(p(i-1,j),p(i,j),p(i,j+1),p(i-1,j+1),j%2?0x9c633a:0x8e5532)
    }
  }
  for(const i of [0,stations.length-1])quad(hullPoint(i,-1,0),hullPoint(i,1,0),hullPoint(i,1,1),hullPoint(i,-1,1),lacquer)
  for(const s of [-1,1]){
    bead(4.71,.81,s*.52,.105,gold)
    bead(4.72,.816,s*.571,.068,dark)
    strut([4.77,1.1,s*.57],[5.12,1.55,s*.11],.046,gold)
  }
  bead(5.12,1.55,0,.14,gold,1.3)

  // Open bow, enclosed aft cabin and pierced window screens.
  box(-.5,.717,0,5.83,.135,2.02,lacquer)
  box(-.5,.79,0,5.71,.04,2.08,ochre)
  for(const s of [-1,1]){
    const z=s*.924
    for(let j=0;j<=4;j++){
      const x=-3.28+j*1.39
      strut([x,.8,z],[x,2.69,z],.065,red,8)
      for(const y of [.87,2.43])box(x,y,z,.16,.06,.16,gold)
      box(x,2.57,z,.31,.135,.31,teal)
      if(j>=3)continue
      const mid=x+.695
      box(mid,1.048,z,1.31,.48,.079,lacquer)
      box(mid,1.055,z,1.06,.32,.088,red)
      for(const y of [1.19,.93,1.31,2.32])box(mid,y,z,1.13,.018,.099,gold)
      for(const y of [1.28,2.37])box(mid,y,z,1.32,.06,.088,red)
      for(let m=1;m<6;m++)box(x+m*1.39/6,1.815,z,.022,1.07,.025,wood)
      for(let m=0;m<4;m++)box(mid,1.44+m*.248,z,1.31,.024,.026,wood)
      for(const dir of [-1,1]){
        strut([mid,1.63,z],[mid+dir*.25,1.815,z],.016,ochre)
        strut([mid,2,z],[mid+dir*.25,1.815,z],.016,ochre)
      }
    }
    box(-.5,2.57,z,5.9,.224,.11,eaves)
    for(const y of [2.495,2.645])box(-.5,y,z,5.95,.015,.124,gold)
    box(-1.2,1,s*.57,3.72,.36,.42,teal)
    box(-1.2,1.21,s*.57,3.75,.076,.45,0xb4874c)
    const x=2.27
    strut([x,2.48,z],[x,2.72,z],.019,gold)
    bead(x,2.235,z,.146,0xd6441d,1.37)
    for(const y of [2.04,2.43])box(x,y,z,.153,.055,.153,gold)
    strut([x,2.02,z],[x,1.84,z],.018,0xce6e28)
  }
  for(const x of [-3.28,.89,2.28])box(x,2.57,0,.092,.19,1.9,teal)
  box(-3.275,1.61,0,.065,1.675,1.77,red)
  for(let m=0;m<8;m++)box(-3.31,1.76,-.77+m*.22,.038,.97,.048,gold)
  box(-.5,2.69,0,5.69,.09,2.11,wood)
  // Painted barrel canopy with bowed ends and raised battens.
  const cover=(a,t,dy=0)=>[-.5+3.24*a,2.69+.57*(1-t*t)+.238*(a**6)*(.5+.5*t*t)+dy,1.39*t]
  for(let i=0;i<=32;i++){
    const a=i/16-1,b=(i+1)/16-1
    for(let j=0;j<16;j++){
      const t=j/8-1,u=(j+1)/8-1
      if(i<32)quad(cover(a,t),cover(b,t),cover(b,u),cover(a,u),teal)
      if(i===0||i===32){
        quad(cover(a,t),cover(a,u),cover(a,u,-.16),cover(a,t,-.16),red)
        strut(cover(a,t,-.096),cover(a,u,-.096),.016,gold)
      }
      strut(cover(a,t),cover(a,u),i%16===0?.041:.023,i%16===0?gold:0x2a7467)
    }
    if(i<32)for(const s of [-1,1]){
      quad(cover(a,s),cover(b,s),cover(b,s,-.168),cover(a,s,-.168),eaves)
      for(const k of [-.03,-.133])strut(cover(a,s,k),cover(b,s,k),.014,gold)
    }
  }
  // Stern sweep with blade partly immersed.
  strut([-3.68,1.42,.16],[-5.63,.142,1.46],.043,ochre,8)
  strut([-5.55,.19,1.41],[-6.31,-.3,1.91],.076,wood,5,.115)
  const geo=new T.BufferGeometry()
  geo.setIndex(indices)
  geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
  geo.computeVertexNormals()
  const model=new T.Mesh(geo,new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:12,specular:0x2e261e}))
  model.castShadow=model.receiveShadow=true
  boat=new T.Group()
  boat.add(model)
  return boat.clone()
}
