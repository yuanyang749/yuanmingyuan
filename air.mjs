// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
const noise=`
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float n(vec2 p){
 vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fb(vec2 p){
 return .53*n(p)+.265*n(p*2.06)+.133*n(p*4.17)+.067*n(p*8.31);
}
`;
const vert=`
varying vec3 wp;
void main(){
 wp=(modelMatrix*vec4(position,1.)).xyz;
 gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
}`;

export function atmosphere(scene,renderer,cam,id,W){
 const last=id===6,wide=id===0;
 const horizon=new T.Color(last?0xffcf92:0xffefd2),high=new T.Color(last?0x7295ad:0x74a6bc);
 const sunDir=new T.Vector3(...(last?[.53,.175,-1]:id===2?[-.94,.65,.1]:[-.88,.86,.56])).normalize();
 const mist=new T.Color(last?0xe9ba86:0xe2e4d9);
 scene.fog=new T.FogExp2(mist,[.00152,.0043,.0041,.0044,.003,.0049,.0037][id]);
 const uni={sd:{value:sunDir},horizon:{value:horizon},high:{value:high},tm:{value:0}};
 const sky=new T.Mesh(new T.SphereGeometry(2900,40,24),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,uniforms:uni,vertexShader:vert,
  fragmentShader:`varying vec3 wp;uniform vec3 sd,horizon,high;uniform float tm;`+noise+`
  void main(){
   vec3 v=normalize(wp-cameraPosition);
   float h=max(v.y,0.);
   float d=length(v-sd);
   vec3 c=mix(horizon,high,1.-exp(-h*3.5));
   vec2 u=v.xz/(h+.065)*vec2(1.4,3.9)+vec2(.008*tm,1.);
   float cl=fb(u+1.6*fb(u*.9))*.86+.14*fb(6.*u);
   c=mix(c,mix(vec3(1.,.87,.76),horizon,.7),.69*smoothstep(.5,.77,cl)*smoothstep(.01,.16,h));
   c+=vec3(1.,.65,.34)*(.63*exp(-6.*d)+1.35*exp(-23.*d))+vec3(4.)*(1.-smoothstep(.015,.016,d));
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
  }`
 }));
 sky.renderOrder=-100;scene.add(sky);
 for(let j=0;j<4;j++){
  const pos=[],idx=[],r=wide?1100+j*220:390+j*120;
  for(let i=0;i<=1500;i++){
   let a=i*Math.PI/750;
   let h=.06+j*.031;
   for(let k=0;k<8;k++)h+=.038*Math.sin(a*Math.floor(7.5*1.91**k)+.84*j*(k+3)+k)*.54**k;
   const x=r*Math.sin(a),z=r*Math.cos(a);
   pos.push(x,-240,z,x,r*h,z);
   if(i){let m=i*2;idx.push(m-2,m-1,m,m-1,m,m+1)}
  }
  const geom=new T.BufferGeometry();geom.setAttribute('position',new T.Float32BufferAttribute(pos,3));geom.setIndex(idx);
  scene.add(new T.Mesh(geom,new T.ShaderMaterial({uniforms:{base:{value:new T.Color(last?0x6a6664:0x53777a).lerp(horizon,.12+j*.18)},r:{value:r},horizon:uni.horizon},
  vertexShader:vert,side:T.DoubleSide,fragmentShader:`uniform vec3 horizon,base;uniform float r;varying vec3 wp;
   void main(){gl_FragColor=vec4(mix(horizon,base,.4+.6*smoothstep(.0,.145,wp.y/r)),1.);
   #include <colorspace_fragment>
   }`})));
 }
 const sun=new T.DirectionalLight(last?0xffbf77:0xffe1ae,last?3.85:3.05);
 const span=[610,94,114,120,160,98,119][id];
 sun.target.position.set(0,0,id===1?17:id===5?12:0);
 sun.position.copy(sunDir).multiplyScalar(650).add(sun.target.position);
 scene.add(sun.target,sun,new T.HemisphereLight(last?0xffebdf:0xe4f3ff,last?0xd09a79:0xcdba97,last?1.36:1.57));
 sun.castShadow=true;
 sun.shadow.mapSize.set(4096,4096);
 Object.assign(sun.shadow.camera,{left:-span/2,right:span/2,top:span/2,bottom:-span/2,near:10,far:1430});
 sun.shadow.bias=-.000045;sun.shadow.normalBias=wide?.23:.042;sun.shadow.radius=2;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
 if([1,5].includes(id))return t=>{uni.tm.value=t};
 const ref=new T.WebGLRenderTarget(W/2,W*9/32,{samples:2});
 const mirror=cam.clone();
 const water=new T.Mesh(new T.PlaneGeometry(2200,2200).rotateX(-Math.PI/2),new T.ShaderMaterial({
  uniforms:{...uni,reflectTex:{value:ref.texture},size:{value:new T.Vector2(W,W*9/16)},glow:{value:last?1:0},aerial:{value:wide?1:0}},
  vertexShader:vert,fragmentShader:`
   varying vec3 wp;
   uniform vec2 size;uniform vec3 sd;uniform float tm,glow,aerial;uniform sampler2D reflectTex;
   `+noise+`
   void main(){
    vec2 uv=gl_FragCoord.xy/size;uv.y=1.-uv.y;
    vec3 v=normalize(cameraPosition-wp);
    float dst=distance(wp,cameraPosition);
    float t=tm;
    vec2 p=wp.xz*vec2(.83,4.6);
    vec2 q=p*1.95+vec2(-t*.21,-t*.95);
    vec2 wave=vec2(fb(q.yx),fb(p+vec2(t*.51,t*.73)+1.7*n(q*.31)))-.49;
    wave+=.23*(vec2(n(q*.4),n(q*3.))-.5);
    float strength=1./(1.+dst*.012);
    vec3 rr=texture2D(reflectTex,clamp(uv+wave*vec2(.019,.064)*strength,vec2(.001),vec2(.999))).rgb;
    float fres=.39+.55*pow(1.-max(v.y,0.),3.);
    vec3 deep=mix(vec3(.026,.135,.138),vec3(.07,.122,.11),glow);
    deep+=vec3(.045,.063,.037)*fb(wp.xz*.045);
    vec3 c=mix(deep,rr,fres)+.045*wave.y;
    vec3 h=normalize(sd+v);
    vec3 N=normalize(vec3(wave.x*.095,1.,wave.y*.19));
    c+=vec3(1.,.71,.34)*(pow(max(dot(h,N),0.),390.)*.62+pow(max(dot(h,N),0.),2500.)*2.2);
    c=mix(c,vec3(.62,.68,.63),.41*smoothstep(150.,560.,dst));
    gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
   }`
 }));
 scene.add(water);
 return t=>{
   uni.tm.value=t;
   mirror.copy(cam); mirror.position.y*=-1;
   const d=cam.getWorldDirection(new T.Vector3());d.y*=-1;
   mirror.lookAt(d.add(mirror.position));water.visible=false;
   renderer.setRenderTarget(ref);renderer.render(scene,mirror);
   renderer.setRenderTarget(null);water.visible=true;
 };
}
