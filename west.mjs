// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import {zodiac} from './grand-tour/src/zodiac.mjs';
import * as T from 'three'

// Western façade, Haiyantang. Layout after the Qianlong engraving and Guo Daiheng.
// Overall dimensions, decoration and colours are interpretive.
export function west() {
  const group = new T.Group(), {sin, cos, PI, abs} = Math
  const V = (x,y,z) => new T.Vector3(x,y,z)
  const cream=0xe4d7bd, white=0xf6ead2, stone=0xbba990, ochre=0xb99056,
    jade=0x377c75, blue=0x2c5960, bronze=0x4b4136, glass=0x385258
  let seed=321
  const rand=()=> (seed=seed*16807%2147483647)/2147483647
  // Pack repeated primitive shapes into one solid mesh and one translucent mesh.
  let pos=[], normal=[], color=[], index=[]
  const cube=new T.BoxGeometry(), ball=new T.SphereGeometry(1,22,16),
    cylinder=new T.CylinderGeometry(1,1,1,32), taper=new T.CylinderGeometry(.58,1,1,10)
  const v=V(0,0,0), col=new T.Color(), up=V(0,1,0), matrix=new T.Matrix4(), nm=new T.Matrix3()
  function stamp(g,c,x=0,y=0,z=0,w=1,h=1,d=1,q=new T.Quaternion()) {
    matrix.compose(V(x,y,z),q,V(w,h,d)); nm.getNormalMatrix(matrix)
    const off=pos.length/3, {position:P,normal:N}=g.attributes
    col.set(c)
    for(let i=0;i<P.count;i++) {
      v.fromBufferAttribute(P,i).applyMatrix4(matrix);pos.push(v.x,v.y,v.z)
      v.fromBufferAttribute(N,i).applyNormalMatrix(nm);normal.push(v.x,v.y,v.z)
      color.push(col.r,col.g,col.b)
    }
    for(let i=0;i<g.index.count;i++) index.push(off+g.index.getX(i))
  }
  function flush(mat) {
    const g=new T.BufferGeometry()
    for (const [k,attr] of [['position',pos],['normal',normal],['color',color]])
      g.setAttribute(k,new T.Float32BufferAttribute(attr,3))
    g.setIndex(index)
    const m=new T.Mesh(g,mat); m.castShadow=!mat.transparent;m.receiveShadow=true; group.add(m)
    pos=[];normal=[];color=[];index=[]
  }
  const box=(c,x,y,z,w,h,d,a=0)=>stamp(cube,c,x,y,z,w,h,d,new T.Quaternion().setFromAxisAngle(up,a))
  const orb=(c,x,y,z,r,h=r,d=r)=>stamp(ball,c,x,y,z,r,h,d)
  const drum=(c,x,y,z,r,h)=>stamp(cylinder,c,x,y,z,r,h,r)
  function beam(c,p,b,r,g=cylinder,depth=r) {
    const delta=b.clone().sub(p), m=p.clone().lerp(b,.5), len=delta.length()
    stamp(g,c,m.x,m.y,m.z,r,len,depth,new T.Quaternion().setFromUnitVectors(up,delta.normalize()))
  }
  function tube(c,path,r,n=14) {
    stamp(new T.TubeGeometry(new T.CatmullRomCurve3(path),n,r,6,false),c)
  }
  function vase(x,y,z,s=1) {
    for(const [a,r,h] of [[.08,.28,.16],[.24,.15,.23],[.68,.14,.32],[.88,.24,.12]])
      drum(cream,x,y+a*s,z,r*s,h*s)
    orb(white,x,y+.47*s,z,.26*s,.29*s,.26*s)
    orb(ochre,x,y+1.02*s,z,.105*s)
  }
  function crest(x,y,z,w) {
    for(const s of [-1,1]){
      const p=(a,b)=>V(x+a*w*s,y+b*w,z)
      tube(white,[p(0,.55),p(.21,.36),p(.73,.26),p(.91,.02),p(.61,.025),p(.66,.14)],.073*w)
      tube(ochre,[p(0,.35),p(.32,.21),p(.44,-.02),p(.5,-.24)],.041*w,8)
    }
    orb(jade,x,y+.15*w,z,.18*w,.27*w,.13*w)
    orb(ochre,x,y+.16*w,z+.1*w,.09*w,.17*w,.055*w)
  }
  function windowBay(i,z,upper) {
    const x=i*4, y=upper?5.33:.48, door=upper&&(i===0||abs(i)>=4),
      w=i===0?2.55:1.94,h=upper?3.52:3.19, base=door?0:.61
    box(stone,x,y+(h+base)/2,z+.06,w+.48,h-base+.39,.15)
    box(door?bronze:glass,x,y+(h+base)/2,z+.15,w,h-base,.12)
    for(let j=-2;j<=2;j++)
      box(j===0&&door?ochre:bronze,x+j*w/5,y+(h+base)/2,z+.23,j===0?.085:.042,h-base,.07)
    for(let j=1;j<7;j++)
      box(bronze,x,y+base+j*(h-base)/7,z+.235,w,.046,.065)
    for(const s of [-1,1]) {
      box(white,x+s*(w/2+.115),y+(h+base)/2,z+.24,.2,h-base+.25,.27)
      box(ochre,x+s*(w/2+.02),y+(h+base)/2,z+.37,.044,h-base,.04)
      if(door) for(const a of [.28,.82]) {
        box(ochre,x+s*w*a*.38,y+.47,z+.26,.05,.68,.09)
        box(cream,x+s*w*.25,y+a-.08,z+.28,w*.39,.055,.09)
      }
    }
    for(const a of [base-.05,h+.04])box(white,x,y+a,z+.24,w+.72,.17,.68)
    if (upper) {
      const top=y+h+.16
      box(blue,x,top+.18,z+.14,w+.37,.46,.2)
      crest(x,top+.1,z+.38,1.28)
      if (abs(i)>=4) for(const s of [-1,1])
        beam(cream,V(x,top+.76,z+.33),V(x+1.45*s,top+.1,z+.33),.16,cube,.36)
      if(i===0)for(const s of [-1,1]){
        const X=s*1.67
        drum(white,X,y+1.99,z+.66,.29,3.93)
        for (const [a,r,h] of [[.18,.48,.36],[.44,.39,.15],[3.69,.35,.14],[3.93,.45,.29],[4.14,.56,.17]])
          drum(cream,X,y+a,z+.66,r,h)
        for(const sign of [-1,1])orb(ochre,X+sign*.26,y+3.94,z+.98,.155)
      }
    } else {
      box(white,x,y+h+.27,z+.18,w+.25,.15,.32)
      orb(cream,x,y+h+.27,z+.29,.24,.26,.18)
    }
  }

  // Three central bays, two recessed pairs and two projecting end pavilions.
  for(const [x,w,z,hip] of [[0,12,0,false],[-10,8,-2,false],[10,8,-2,false],
    [-18,8,-.64,true],[18,8,-.64,true]]){
    const depth=10+z, Z=z-depth/2
    box(0xd5c4ab,x,5.03,Z,w,10.05,depth)
    for (const [y,h,b,c] of [[.2,.4,.25,stone],[.5,.15,.34,cream],[4.63,.12,.19,white],
      [4.87,.34,.25,stone],[5.09,.18,.4,white],[5.31,.12,.23,cream],[9.54,.24,.29,cream],
      [9.73,.15,.34,jade],[9.91,.17,.44,white],[10.065,.13,.56,cream]]) {
      box(c,x,y,Z,w+2*b,h,depth+2*b)
    }
    for(let k=0;k<w/4;k++) for (const upper of [true,false])
      windowBay((x-w/2+2+k*4)/4,hip&&!upper?z+2.29:z,upper)
    if (hip) {
      box(stone,x,2.57,z+1.125,w,5.14,2.29)
      for(const a of [5.1,5.3])box(cream,x,a,z+1.27,w+.4,.16,2.55)
      box(white,x,6.17,z+2.28,w+.22,.15,.33)
      for(let i=-8;i<=8;i++)vase(x+i*.49,5.3,z+2.28,.85)
      for(const s of [-1,1])box(white,x+3.96*s,6.17,z+1.12,.3,.15,2.5)
    }
    for(const s of [-1,1]) {
      for(const h of [0,5]) {
        const X=x+s*(w/2-.33), Z0=z+(hip&&h===0?2.31:0)
        box(cream,X,h+2.51,Z0+.12,.55,4.95,.47)
        for(let j=0;j<5;j++) {
          box(white,X,h+.56+j*.89,Z0+.3,.59,.13,.38)
          box(stone,X,h+.98+j*.89,Z0+.37,.32,.61,.045)
          orb(cream,X,h+.99+j*.89,Z0+.41,.125,.23,.08)
        }
        box(white,X,h+4.57,Z0+.34,.89,.28,.76)
      }
    }
    for(let i=0;i<w/.4;i++)box(cream,x-w/2+.18+i*.4,9.77,z+.41,.18,.2,.26)
    // Two-pitch roofs, hipped at the ends. Rows of glazed barrel tiles.
    const W=w/2+.43,D=depth/2+.45,R=hip?1.08:W, pitch=hip?2.91:2.42
    for(const s of [-1,1]) {
      const e1=V(x-W,10.13,Z+s*D),e2=V(x+W,10.13,Z+s*D)
      const r1=V(x-R,10.13+pitch,Z),r2=V(x+R,10.13+pitch,Z)
      function roofSheet(a,b,c,d) {
        const g=new T.BufferGeometry().setFromPoints([a,b,c,d])
        g.setIndex([0,1,2,2,3,0]);g.computeVertexNormals();stamp(g,blue)
        const n=Math.ceil(a.distanceTo(b)/.21)
        for(let i=0;i<=n;i++)beam(rand()>.4?jade:0x457f78,a.clone().lerp(b,i/n),d.clone().lerp(c,i/n),.071)
      }
      roofSheet(e1,e2,r2,r1)
      if(hip){
        const r=V(x+R*s,10.13+pitch,Z)
        roofSheet(V(x+s*W,10.13,Z-D),V(x+s*W,10.13,Z+D),r,r)
        for(const t of [-1,1])beam(cream,V(x+s*W,10.13,Z+t*D),r,.145)
        vase(x+s*R,10.13+pitch,Z,.8)
      }
    }
    box(jade,x,10.13+pitch,Z,R*2+.3,.29,.41)
    box(cream,x,10.32+pitch,Z,R*2+.39,.09,.31)
  }
  for(const y of [10.26,11.22,11.38])box(cream,0,y,.23,12.2,.15,.49)
  for(let k=-6;k<=6;k++) {
    box(white,k*.96,10.79,.21,.2,.98,.3)
    if(abs(k)%2===0)vase(k*.96,11.43,.19,.91)
    if(k<6)orb(jade,k*.96+.48,10.79,.11,.38,.37,.12)
  }
  orb(blue,0,11.14,.49,1.67,1.55,.25)
  orb(cream,0,11.18,.7,1.38,1.42,.27)
  crest(0,11.14,.97,1.54)
  for(const s of [-1,1])tube(white,[V(0,12.96,.6),V(1.34*s,12.4,.6),V(1.56*s,11.79,.6),
    V(2.38*s,11.51,.6),V(2.05*s,11.88,.6)],.135)
  vase(0,12.88,.58,1.12)

  // Curving flights flank the great shell. The stair parapets form a second cascade.
  const jets=[]
  const jet=(a,b,height,r=.031)=>jets.push({a,b,height,r})
  const arc=(s,a,d,y)=>V(s*(10.4+d)*sin(a),y,13-(8.3+d)*cos(a))
  box(stone,0,2.6,2.46,5.5,5.2,5.08)
  box(cream,0,5.19,2.46,6,.22,5.32)
  box(white,0,5.89,4.95,5.8,1.16,.39)
  crest(0,5.79,5.28,2.2)
  for(const s of [-1,1]) {
    for(let i=0;i<40;i++) {
      const a=.185+i*.045, h=5.3*(1-i/40)
      const p=arc(s,a,1.72,h/2)
      box(stone,p.x,h/2,p.z,.74,h,3.56,-s*a)
      box(cream,p.x,h,p.z,.754,.11,3.61,-s*a)
      for(const d of [0,3.44]) {
        const edge=arc(s,a,d,h+1.274),next=arc(s,a+.045,d,h+1.142);
        for(const H of [0,.087]){
           beam(H?cream:stone,edge.clone().add(V(0,H,0)),next.clone().add(V(0,H,0)),H?.082:.068);
        }
        if(i%3){
           drum(cream,edge.x,h+.948,edge.z,.093,.607);
           orb(white,edge.x,h+.921,edge.z,.129,.201,.129);
           drum(cream,edge.x,h+.732,edge.z,.142,.102);
        }else orb(ochre,edge.x,h+1.39,edge.z,.162,.202,.162);
        if(d===0&&i%3===1&&i<28){
           const f=arc(s,a,-.248,h), low=arc(s,a,-.261,h*.49);
           beam(cream,low,arc(s,a,-.261,h+.32),.087);
           const t=arc(s,a+.138,-.254,h);
           tube(white,[f,arc(s,a+.074,-.263,h-.731),V(t.x,h-.377,t.z)],.067);
           orb(cream,f.x,h-.156,f.z,.183,.216,.159);
        }
        const f=arc(s,a,d,h)
        box(cream,f.x,h+.23,f.z,.73,.52,.39,-s*a)
        box(white,f.x,h+.54,f.z,.784,.136,.49,-s*a)
        if(i%3===0) {
          drum(stone,f.x,h+.75,f.z,.22,.4)
          drum(white,f.x,h+.92,f.z,.39,.18)
          drum(jade,f.x,h+1.02,f.z,.3,.04)
          const end=arc(s,a+.105,d,h+.68)
          jet(V(f.x,h+1,f.z),end,.94,.022)
        }
      }
    }
  }

  // Carved panel borders, mouldings and the low relief behind the shell.
  for(let level=0;level<3;level++) {
    const w=2.55-.15*level, z=5.154+.07*level;
    for(const s of [-1,1]) {
      box(level===1?stone:white,s*w,3.35,z,.114,3.61-.21*level,.151)
      box(level===1?stone:white,0,3.35+s*(1.79-.105*level),z,2*w,.105,.108)
    }
  }
  for(const side of [-1,1]){
    for(let j=0;j<4;j++){
      const d=side*(j*.426+.79), y=3.74-.27*j;
      tube(cream,[V(0,4.42,5.36),V(d*.54,y-.46,5.26),V(d,y,5.25),V(d*1.02,y+.256,5.25),V(d*.91,y+.19,5.25)],.064);
      orb(white,d,y+.19,5.23,.105);
    }
  }
  for(let j=0;j<24;j++){
     const a=PI*j/12;
     orb(cream,.621*sin(a),4.07+.608*cos(a),5.209,.098,.108,.136)
  }
  orb(ochre,0,4.19,5.237,.52,.536,.185);
  orb(cream,0,4.22,5.327,.381,.412,.178);
  // Pool and perimeter mouldings
  const basin=new T.CylinderGeometry(1,1,1,112)
  stamp(basin,stone,0,.19,13,9.82,.45,7.89)
  for(let k=0;k<108;k++){
    const a=k*2*PI/108
    for(const [r,y,h,c] of [[0,.42,.21,stone],[.05,.58,.14,cream]]) {
      box(c,(9.57+r)*sin(a),y+.001*(k%2),13-(7.65+r)*cos(a),.62,h,.47,-a)
    }
  }
  for(const [y,r,h] of [[.47,1.12,.23],[.72,.79,.31],[.97,.54,.26],[1.17,.83,.19],[1.31,1.03,.14]])
    drum(cream,0,y,13,r,h)
  for(let i=-12;i<=12;i++){
    const a=i*.104
    tube(cream,[V(0,1,5.15),V(sin(a)*1.33,.99,5.27+cos(a)*1.47),
      V(sin(a)*2.15,1.67,5.13+cos(a)*2.72),V(sin(a)*2.25,2.05,5.11+cos(a)*2.93)],.16,8)
    jet(V(0,4.51,5.12),V(sin(a)*1.68,1.68,5.25+cos(a)*2.45),.48)
    jet(V(sin(a)*2.26,2.14,5.11+cos(a)*2.95),V(sin(a)*2.64,.49,5.09+cos(a)*3.57),.48,.043)
  }
  // Robed animal-headed bronze figures facing inwards.
  for(const s of [-1,1])for(let i=0;i<6;i++) {
    const x=s*(3.24+i*1.1),z=6.45+i*1.27,
      rot=Math.atan2(-x,13-z), beast=i*2+(s<0?1:0)
    const local=(u,y,d)=>V(x+u*cos(rot)+d*sin(rot),y,z-u*sin(rot)+d*cos(rot))
    for(const [y,r,h] of [[.64,.68,.49],[.917,.611,.087],[1.019,.498,.185],[1.139,.547,.066],[1.18,.586,.05],[1.255,.64,.10]])
      box(cream,x,y,z,r*2,h,r*1.6,rot)

    const {lip,mouth}=zodiac(beast,local,rot,stamp,ball);
    jet(local(0,mouth,lip*.932),V(x*.055,1.384,13+(z-13)*.061),.408+i*.046,.038);
    jets.at(-1).beast=beast;

  }
  // Stone paving and topiary.
  box(stone,0,.005,12,60,.04,40)
  for(let i=-20;i<20;i++)for(let k=0;k<26;k++){
    box(new T.Color(0xc9bba2).multiplyScalar(.87+rand()*.18),i*1.51+(k%2)*.755,.05,k*1.2,1.498,.049,1.186)
  }
  for(const s of [-1,1]) for(let k=0;k<4;k++){
    const x=s*22.43,z=6+k*7.1
    box(cream,x,.19,z,10.61,.32,5.48)
    box(0x576f39,x,.32,z,10.4,.34,5.23)
    for(const j of [-1,1]){
      box(0x395131,x,.62,z+j*2.22,10,.75,.51)
      box(0x415c35,x+j*4.74,.62,z,.51,.75,4.5)
      const X=x+j*3.86
      drum(bronze,X,1.34,z,.13,2.19)
      for(let d=0;d<3;d++)orb(0x3e5936,X,1.6+d*1.15,z,1.04-d*.23,.94,1.04-d*.23)
    }
    for(let i=0;i<38;i++)orb([0xd7916d,0xb05650,0xffdab0][i%3],x+rand()*5.6-2.8,.61+rand()*.22,z+rand()*3.6-1.8,.145)
  }
  flush(new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,specular:0x171411,shininess:17}))

  const arcPos=(j,u)=>j.a.clone().lerp(j.b,u).addScaledVector(up,j.height*4*u*(1-u))
  for(const j of jets) tube(0xd3f4f3,[0,.25,.5,.75,1].map(u=>arcPos(j,u)),j.r,18)
  flush(new T.MeshPhongMaterial({vertexColors:true,transparent:true,opacity:.65,
    depthWrite:false,shininess:85,specular:0xffffff,emissive:0x4c6363}))
  const surface=new T.RingGeometry(.021,1,152,72).rotateX(-PI/2).scale(9.44,1,7.59)
  const water=new T.Mesh(surface,new T.MeshPhongMaterial({color:0x55918d,specular:0xdbeadf,shininess:39}))
  const waves=surface.attributes.position, normals=surface.attributes.normal
  const phases=Array.from({length:waves.count},(_,i)=>{
    const x=waves.getX(i), z=waves.getZ(i), d=Math.hypot(x,z)
    return [d*8.2,x/d,z/d,Math.hypot(x,z+4.5)*9.3,5*x+z*2]
  })
  water.position.set(0,.50,13);water.receiveShadow=true;group.add(water)
  const drops=new T.BufferGeometry(), points=new T.BufferAttribute(new Float32Array(jets.length*32*3),3)
  drops.setAttribute('position',points)
  const spray=new T.Points(drops,new T.PointsMaterial({size:.042,color:0xffffef,transparent:true,opacity:.79,depthWrite:false}))
  spray.frustumCulled=false;group.add(spray)
  function update(t) {
    for(let k=0;k<waves.count;k++) {
      const [r,x,z,a,b]=phases[k]
      const ripple=.12*cos(r-6*t), wash=.085*cos(a-5*t), breeze=.041*cos(b+t*2)
      waves.setY(k,.015*sin(r-6*t)+.009*sin(a-5*t)+.008*sin(b+t*2))
      normals.setXYZ(k,-x*ripple-breeze,1,-z*ripple-wash)
    }
    waves.needsUpdate=normals.needsUpdate=true
    let i=0
    for(const j of jets) {
      const travel=Math.sqrt(8*j.height/9.81)
      for(let n=0;n<32;n++) {
        const u=(t/travel+.618034*i)%1
        const jitter=j.r*(.7+u*3)
        v.lerpVectors(j.a,j.b,u)
        points.setXYZ(i,v.x+sin(21*i)*jitter,v.y+j.height*4*u*(1-u)+sin(52*i)*jitter,v.z+cos(73*i)*jitter)
        i++
      }
    }
    points.needsUpdate=true
  }
  update(0)
  return {group,jets,update}
}
