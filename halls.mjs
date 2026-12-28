// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three'

// All distances in metres. Each building shares three materials and its meshes
// are reused for matching pavilions along the shore.
const stored = new Map()
const color = new T.Color()
const red = 0xa33622, wine = 0x6b2820, teal = 0x22635c, blue = 0x224758
const gold = 0xd9ad59, stone = 0xc1bcaa, shadow = 0x40302b
function pattern(w,h,sample){
  const data = new Uint8Array(w*h*4)
  for(let y=0; y<h; y++) for(let x=0; x<w; x++) {
    color.setHex(sample((x+.5)/w,(y+.5)/h),T.SRGBColorSpace)
    color.convertLinearToSRGB()
    const i = 4*(y*w+x)
    data[i]=255*color.r; data[i+1]=255*color.g; data[i+2]=255*color.b; data[i+3]=255
  }
  const texture = new T.DataTexture(data,w,h)
  texture.colorSpace = T.SRGBColorSpace
  texture.wrapS=texture.wrapT=T.RepeatWrapping
  texture.magFilter=T.LinearFilter
  texture.minFilter=T.LinearMipmapLinearFilter
  texture.generateMipmaps=true
  texture.anisotropy=4
  texture.needsUpdate=true
  return texture
}
const tileMap = pattern(96,96,(u,v)=>{
  const x=Math.abs(u-.5), joint=(v+.08*Math.cos(6.283*u))%1
  const val=Math.round(255*(x<.12?1-.15*(x/.12)**2:x<.17?.55:.73+.14*(x-.17)/.33)*(joint<.043?.64:joint<.1?1:.96))
  return val*65793
})
const doors = pattern(256,768,(u,v)=>{
  const x=Math.min(u,1-u)
  if(x<.014 || v<.012) return 0x301d17
  if(x<.074 || Math.min(Math.abs(v-.33),Math.abs(v-.1),Math.abs(v-.925))<.026 || v>.972) return red
  if(x<.088 || Math.min(Math.abs(v-.33),Math.abs(v-.1),Math.abs(v-.925))<.032) return gold
  if(v<.33 || v>.93) {
    const y=v<.1? .05 : v<.33? .214 : .95
    const diamond=Math.abs(u-.5)+3*Math.abs(v-y)
    return Math.abs(diamond-.19)<.013 || diamond<.035 ? gold: wine
  }
  const a=u*7, b=(v-.36)*21
  const edge=Math.min(Math.abs(a-Math.round(a)),Math.abs(b-Math.round(b)))
  if(edge<.057) return 0x8e3825
  if(Math.abs(Math.abs(a-Math.round(a))+Math.abs(b-Math.round(b))-.43)<.062) return 0x663020
  return 0x76796b
})
const materials = [null,tileMap,doors].map((map,i)=>new T.MeshPhongMaterial({
  side:T.DoubleSide,vertexColors:true,map,shininess:i===1?22:8,specular:i===1?0x303436:0x151414
}))

export function hall(w,d,h,bays=5,style='hall',tile=0x525b63,detail=true){
  const key=[w,d,h,bays,style,tile,detail].join(':')
  if(stored.has(key)) return stored.get(key).clone()
  const gallery=style==='gallery', pavilion=style==='pavilion', tower=style==='tower'
  const open=gallery||pavilion, scroll=style==='scroll'
  const group=new T.Group()
  const parts=materials.map(()=>({pos:[],col:[],uv:[],indices:[]}))
  function quad(a,b,c,d,paint,mat=0,uv=null,gain=1){
    const {pos,col,indices,uv:tex}=parts[mat], j=pos.length/3
    color.setHex(paint).multiplyScalar(gain)
    pos.push(...a,...b,...c,...d)
    for(let i=0;i<4;i++)col.push(color.r,color.g,color.b)
    indices.push(j,j+1,j+2,j,j+2,j+3)
    if(uv)tex.push(...uv)
  }
  function box(x,y,z,W,H,D,paint){
    const l=x-W/2,r=x+W/2,a=z-D/2,b=z+D/2,m=y-H/2,n=y+H/2
    const A=[l,m,a],B=[r,m,a],C=[r,m,b],D1=[l,m,b]
    const E=[l,n,a],F=[r,n,a],G=[r,n,b],I=[l,n,b]
    quad(A,E,F,B,paint); quad(C,G,I,D1,paint); quad(B,F,G,C,paint); quad(D1,I,E,A,paint)
    quad(E,I,G,F,paint); quad(A,B,C,D1,paint)
  }
  function rod(a,b,r,paint,sides=4,end=r){
    const axis=new T.Vector3().subVectors(new T.Vector3(...b),new T.Vector3(...a)).normalize()
    const x=new T.Vector3().crossVectors(axis, Math.abs(axis.y)>.95?new T.Vector3(0,0,1):new T.Vector3(0,1,0)).normalize()
    const y=new T.Vector3().crossVectors(axis,x)
    let lastA,lastB
    for(let i=0;i<=sides;i++){
      const t=(i+.5)*Math.PI*2/sides
      const v=x.clone().multiplyScalar(Math.cos(t)).addScaledVector(y,Math.sin(t))
      const A=a.map((p,j)=>p+r*v.getComponent(j)), B=b.map((p,j)=>p+end*v.getComponent(j))
      if(i)quad(lastA,A,B,lastB,paint)
      lastA=A;lastB=B
    }
  }
  function path(points,r,paint,sides=4){
    for(let j=1;j<points.length;j++) rod(points[j-1],points[j],r,paint,sides)
  }
  const base=Math.min(.74,h*(open?.087:.125)), e=Math.min(h*.32,d*.39)
  const apron=gallery?.24:pavilion?.42:e*.86
  box(0,base*.46,0,w+apron*2,base*.92,d+apron*2,0x9b9689)
  box(0,base*.915,0,w+apron*2+.18,base*.17,d+apron*2+.18,stone)
  if(!gallery) {
    const n=detail?Math.ceil(base/.155):2, stepW=Math.min(w*.72,w/bays*(bays>=7?2.8:1.38))
    for(let i=0;i<n;i++) {
      const y=base*(1-i/n)
      box(0,y/2,d/2+apron+.15+i*.31,stepW,y,.32,stone)
    }
    if(detail) for(const s of [-1,1]){
      const x=s*(stepW/2+.075)
      rod([x,base-.02,d/2+apron-.01],[x,.11,d/2+apron+.31*n],.15,0xaaa698)
    }
  }
  function level(W,D,floor,top,num,upper=false){
    const H=top-floor, R=.044*H
    const depthCount=gallery||pavilion?1:Math.max(2,Math.round(D/(W/num)))
    for(const side of [false,true])for(const sign of [-1,1]){
      const L=side?D:W, K=side?W:D, n=side?depthCount:pavilion?1:num, span=L/n
      const pt=(u,y,out=0)=>side?[sign*(K/2+out),y,u]:[u,y,sign*(K/2+out)]
      const block=(u,y,out,l,dy,b,c)=>box(...pt(u,y,out),side?b:l,dy,side?l:b,c)
      if(!open){
        const back=Math.min(1.28,.13*D,.21*W)
        let doorsN=Math.max(2,Math.round((L-2*back)/.85))
        quad(pt(-L/2+back,floor,-back),pt(L/2-back,floor,-back),pt(L/2-back,top,-back),pt(-L/2+back,top,-back),0xffffff,2,[0,0,doorsN,0,doorsN,1.19,0,1.19],side?.71:.88)
        if(detail) {
          block(0,floor+.14,-back,L-2*back,.28,.17,wine)
          block(0,top-H*.205,-back,L-2*back,H*.056,.22,teal)
        }
      }
      block(0,top-.092*H,0,L+R*2,.155*H,R*2.12,blue)
      if(detail){
        block(0,top-.176*H,0,L+R*2.3,.038*H,R*2.25,teal)
        for(const k of [.042,.148])block(0,top-k*H,0,L+R*2.4,.009*H,R*2.3,gold)
      }
      for(let i=0;i<=n;i++){
        const u=-L/2+span*i
        if(!side||i>0&&i<n){
          if(detail){
            rod(pt(u,floor),pt(u,top-.08*H),R,red,10,R*.92)
            block(u,floor+.068,0,R*2.72,.136,R*2.72,stone)
            rod(pt(u,floor+.12),pt(u,floor+.27),R*1.45,0x999284,8,R*1.16)
            block(u,top-.19*H,0,2.15*R,.032*H,2.15*R,wine)
          }else block(u,(top+floor)/2,0,R*2,H,R*2,red)
        }
        if(detail){
          for(let j=0;j<(i<n?2:1);j++){
            const loc=u+j*span/2
            block(loc,top-.038*H,.056*H,.099*H,.086*H,.178*H,teal)
            block(loc,top-.082*H,.096*H,.064*H,.025*H,.061*H,red)
            block(loc,top-.047*H,.145*H,.07*H,.012*H,.016*H,gold)
            block(loc,top+.012*H,.079*H,.198*H,.041*H,.086*H,blue)
            block(loc,top+.049*H,.065*H,.064*H,.049*H,.292*H,red)
            block(loc,top+.012*H,.129*H,.048*H,.031*H,.016*H,gold)
          }
          if(i<n){
            const mid=u+span/2
            block(mid,top-.095*H,R*1.1,span*.52,.062*H,R*.1,teal)
            for(const s of [-1,1]){
              const z=R*1.25
              rod(pt(mid-.066*H,top-.095*H,z),pt(mid,top-(.095+s*.024)*H,z),.013,gold)
              rod(pt(mid+.066*H,top-.095*H,z),pt(mid,top-(.095+s*.024)*H,z),.013,gold)
            }
          }
        }
        if(i<n && (upper||pavilion&&(side||sign<0)||gallery&&!side)){
          const offset=upper?.62:0, y=floor+.84
          block(u+span/2,y,offset,span+.08,.104,.11,red)
          if(detail){
            block(u+span/2,floor+.22,offset,span,.092,.1,wine)
            const bars=Math.ceil(span/.59)
            for(let k=0;k<bars;k++)block(u+span*k/bars,floor+.44,offset,.068,.88,.068,red)
            if(upper)block(u,floor+.5,offset,.13,1.0,.13,wine)
          }
        }
      }
    }
    box(0,top+.054*H,0,W+e*.63,.132*H,D+e*.63,shadow)
  }
  function roof(W,D,top,skirt=false){
    const A=W/2+e, B=D/2+e, start=top+h*.08
    const rise=skirt?h*.263:gallery?B*.48:pavilion?B*.76:B*.64
    const q=skirt||pavilion||gallery?1:.54
    const endX=skirt?W*.41+.79:pavilion?0:gallery?A:Math.max(.18*W,W*.5-D*.14)
    const endZ=skirt?D*.41+.79:0
    const extent=t=>endX+(A-endX)*Math.max(0,1-t/q)
    const depth=t=>B-(B-endZ)*t
    const crest=t=>{
      const v=scroll ? t-Math.max(t-.84,0)**2/.32 : t
      return start+rise*v*(.48+.52*v)
    }
    const up=gallery?0:pavilion?e*.75:skirt?e*.37:e*.52
    const crown=crest(1)
    const lineWidth=tower?.123:.034*h
    const edge=tile===0x525b63?0x4b4d4b:tile
    const bottom=t=>Math.max(0,1-t/q)
    const point=(s,u,t,side=false,dy=0)=>{
      const y=crest(t)+up*bottom(t)**2*Math.abs(u)**6+dy
      return side?[s*extent(t),y,u*depth(t)]:[u*extent(t),y,s*depth(t)]
    }
    for(const sign of [-1,1]){
      for(const side of [false,true]){
        if(side && gallery)continue
        const step=detail?(gallery?4:tower?20:28):6, strips=detail?(scroll?14:tower?5:7):scroll?5:2
        const ts=Array.from({length:strips+1},(_,j)=>q*j/strips)
        if(!side && q<1)for(let i=1;i<=strips;i++)ts.push(q+(1-q)*i/strips)
        const uv=(u,t)=>[u*(side?depth(t):extent(t))/.217,t*(side?A-endX:B-endZ)/.247]
        const pt=(u,t,dy=0)=>point(sign,u,t,side,dy)
        for(let i=0;i<step;i++){
          const u=i*2/step-1, v=(i+1)*2/step-1
          for(let j=1;j<ts.length;j++){
            const t=ts[j-1],f=ts[j]
            quad(pt(u,t),pt(v,t),pt(v,f),pt(u,f),tile,1,[...uv(u,t),...uv(v,t),...uv(v,f),...uv(u,f)],1.19)
          }
          quad(pt(u,0),pt(v,0),pt(v,0,-.115),pt(u,0,-.115),edge)
          if(detail){
            const k=skirt?.17:.077
            quad(pt(u,0,-.115),pt(v,0,-.115),pt(v,0,-.205),pt(u,0,-.205),wine)
            quad(pt(u,0,-.205),pt(v,0,-.205),pt(v,k,-.225),pt(u,k,-.225),0x915039)
            quad(pt(u,k,-.225),pt(v,k,-.225),pt(v,k,-.31),pt(u,k,-.31),teal)
            quad(pt(u,k,-.31),pt(v,k,-.31),pt(v,.42,-.25),pt(u,.42,-.25),0x624235)
            if(!tower) rod(pt(v,k,-.27),pt(v,.38,-.28),.048,0x175357)
          }
        }
        if(detail && !tower){
          const n=Math.round((side?B:A)*2/.217)
          for(let i=0;i<n;i++){
            const u=(i+.5)*2/n-1
            const a=pt(u,0,-.047), b=pt(u,0,-.047)
            b[side?0:2]+=sign*.056
            rod(a,b,.078,tile,5,.081)
            const axis=side?2:0
            const p=b.slice(), f=b.slice(), g=b.slice(), l=b.slice()
            p[axis]-=.054;f[axis]+=.054;g[axis]+=.054;l[axis]-=.054
            p[1]-=.059;f[1]-=.059;g[1]+=.059;l[1]+=.059
            quad(p,f,g,l,tile,0,null,1.35)
          }
        }
      }
      if(!pavilion && !skirt){
        const n=detail?(scroll?14:7):scroll?5:2
        for(let k=0;k<n;k++){
          const t=q+(1-q)*k/n, f=q+(1-q)*(k+1)/n
          if(gallery)break
          const p=point(sign,-1,t,true),b=point(sign,1,t,true)
          const r=point(sign,-1,f,true),l=point(sign,1,f,true)
          quad(p,b,l,r,0x74382a)
          if(detail){
            rod(p,r,.092,0xad4d29);rod(b,l,.092,0xad4d29)
            rod(p,b,.048,0x50291f)
          }
        }
        if(gallery)for(const dir of [-1,1])quad([A*sign,start-.11,dir*B],[A*sign,start-.11,0],[A*sign,crown,0],[A*sign,crest(.5),dir*B*.5],wine)
        if(detail&&!gallery){
          rod([sign*(endX+.06),crest(q),0],[sign*(endX+.06),crown,0],.10,teal)
          rod([sign*(endX+.06),crest(q),-depth(q)],[sign*(endX+.06),crest(q),depth(q)],.126,edge)
        }
      }
      if(!gallery)for(const dir of [-1,1]){
        const n=detail?11:3
        const points=Array.from({length:n+1},(_,i)=>point(sign,dir,i*q/n,false,.045))
        if(detail){
          const a=points[0].slice()
          a[0]+=dir*.115; a[1]+=.11; a[2]+=sign*.115
          points.unshift(a)
          rod(a,[a[0]+dir*.07,a[1]+.23,a[2]+sign*.07],lineWidth*.8,edge,5,.015)
          rod([dir*(W*.5),top,sign*(D*.5)], [a[0]-dir*.24,a[1]-.34,a[2]-sign*.24],.16,wine)
          rod([a[0]-dir*.24,a[1]-.34,a[2]-sign*.24],a,.15,edge,5,.065)
          if(!skirt && !pavilion) for(let k=0;k<4;k++){
            const t=.11+k*.068
            const p=point(sign,dir,t,false,.128)
            const b=[p[0],p[1]+lineWidth*1.13,p[2]]
            rod(p,b,lineWidth*.73,edge,5,lineWidth*.575)
            rod(b,[b[0]+dir*.078,b[1]+lineWidth*.69,b[2]+sign*.078],lineWidth*.65,edge,5,.015)
          }
        }
        path(points,lineWidth,edge,detail?6:4)
        if(detail&&q<1)path(Array.from({length:9},(_,i)=>point(sign,dir,q+(1-q)*i/8,false,.055)),lineWidth*.84,edge,5)
      }
    }
    if(!skirt&&!pavilion&&!scroll){
      const r=lineWidth*(gallery?.8:1.35)
      box(0,crown+.066,0,endX*2+.06,r*1.65,r*1.85,edge)
      if(detail&&!gallery){
        rod([-endX,crown+r,0],[endX,crown+r,0],r*.75,edge,8)
        for(const s of [-1,1]){
          const p=(x,y)=>[s*(endX+r*x),crown+r*y,0]
          rod(p(-.65,.3),p(.22,2.45),r*1.51,edge,7,r*1.23)
          rod(p(.22,2.45),p(-.32,4.01),r*1.24,edge,7,r*.82)
          rod(p(-.32,4.01),p(-1.73,4.69),r*.84,edge,7,r*.09)
          rod(p(-1.48,1.6),p(-1.88,2.92),r*.61,edge,6,r*.11)
        }
      }
    }
    if(pavilion){
      const p=y=>[0,crown+y,0]
      rod(p(0),p(.29),.37,edge,8,.21)
      rod(p(.29),p(.61),.18,gold,8,.32)
      rod(p(.61),p(.93),.32,gold,8,.079)
      rod(p(.93),p(1.32),.106,gold,8,.008)
    }
    return crown
  }
  level(w,d,base,h,bays)
  const top=roof(w,d,h,tower)
  if(tower){
    const W=w*.82,D=d*.82
    box(0,top-.025,0,W+1.79,.235,D+1.79,wine)
    box(0,top+.09,0,W+1.93,.092,D+1.93,0x9f6746)
    level(W,D,top+.14,top+.88*h,Math.max(3,bays-2),true)
    roof(W,D,top+.88*h)
  }
  for(const [i,{pos,col,uv,indices}] of parts.entries()){
    if(!pos.length)continue
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
    geo.setAttribute('color',new T.Float32BufferAttribute(col,3))
    if(uv.length)geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    geo.setIndex(indices)
    geo.computeVertexNormals()
    const mesh=new T.Mesh(geo,materials[i])
    mesh.castShadow=mesh.receiveShadow=true
    group.add(mesh)
  }
  stored.set(key,group)
  return group.clone()
}
