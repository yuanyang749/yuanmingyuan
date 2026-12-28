// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';

// Seed fixed groups of blades on the exposed grass of the islands. Resolve
// the material by colour and height since older plates lack a grass pass.
export function groundcover(scene,id,pixels,z,mask,uniforms){
 if(!id||id===34||uniforms.focus.value>105)return;
 const {width:w,height:h}=pixels,origin=uniforms.origin.value,basis=uniforms.rays.value;
 const g=new OffscreenCanvas(w,h).getContext('2d');
 g.drawImage(pixels,0,0);
 const rgb=g.getImageData(0,0,w,h).data;
 let seed=177+id;
 const random=()=>((seed=seed*16807%2147483647)/2147483647);
 const roots=[],tints=[],v=new T.Vector3();
 for(let j=0;j<550000;j++){
    const x=random(),y=.16+.84*random();
    const k=Math.floor(x*w)+w*Math.floor(y*h),i=4*k;
    const r=rgb[i],a=rgb[i+1],b=rgb[i+2];
    if(a<24||a<r*1.044||b>a*.78||b>r*.89||mask[i]+mask[i+1]+mask[i+2]+mask[i+3])continue;
    const d=T.DataUtils.fromHalfFloat(z[k]);
    if(d<=2||d>78)continue;
    v.set(2*x-1,1-2*y,-1).applyMatrix3(basis);
    const height=origin.z+d*v.z;
    if(height<.69||height>1.62||v.z>-.016)continue;
    const len=(.028+.088*random()**2)*(.97+.22*Math.sin(v.x*d*2)+.16*Math.cos(v.y*d*4));
    for(let n=0;n<3;n++){
       roots.push(x,y,d,len*(.7+.55*random()));
       tints.push(r/255,a/255,b/255,random());
    }
 }
 if(!roots.length)return;
 const geo=new T.InstancedBufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute([-1,0,0,1,0,0,-.57,.6,0,.57,.6,0,0,1,0],3));
 geo.setIndex([0,1,2,1,3,2,2,3,4]);
 geo.setAttribute('root',new T.InstancedBufferAttribute(new Float32Array(roots),4));
 geo.setAttribute('shade',new T.InstancedBufferAttribute(new Float32Array(tints),4));
 geo.instanceCount=roots.length/4;
 const material=new T.ShaderMaterial({uniforms,side:T.DoubleSide,transparent:true,depthWrite:false,depthTest:false,
   vertexShader:`attribute vec4 root,shade;uniform float time,focus;uniform mat3 rays;uniform vec3 origin;varying vec4 tint;
   void main(){
     vec3 dir=rays*vec3(2.*root.x-1.,1.-2.*root.y,-1.);
     vec3 p=origin+dir*root.z;
     float h=position.y,angle=6.283*shade.w;
     float wind=sin(2.31*time-dot(p.xy,vec2(.46,.25)))+.28*sin(5.12*time-2.51*p.y);
     vec3 delta=vec3(vec2(cos(angle),sin(angle))*(.016+h*h*root.w*.55),h*root.w);
     delta.xy+=vec2(.22,.09)*root.w*h*h*wind+normalize(rays[0].xy)*position.x*max(.004,root.z*.00018);
     vec3 pt=origin+(dir*root.z+delta)*clamp(focus/root.z,.64,1.57);
     gl_Position=projectionMatrix*viewMatrix*vec4(pt,1.);
     vec3 c=shade.rgb*(.86+.409*h+.086*cos(3.*angle))+.022*h*vec3(1.,.98,.52);
     tint=vec4(c,.73-.36*smoothstep(27.,73.,root.z));
   }`,
   fragmentShader:`varying vec4 tint;void main(){gl_FragColor=tint;}`
 });
 material.forceSinglePass=true;
 const grass=new T.Mesh(geo,material);
 grass.frustumCulled=false;scene.add(grass);
}
