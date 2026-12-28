// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';

// Normalized positions along the spine, half-width, height above and below it.
const rings=[
 [0,.008,.006,.016],[.025,.043,.039,.041],[.068,.062,.065,.063],
 [.128,.078,.089,.084],[.192,.087,.109,.098],[.275,.091,.117,.108],
 [.355,.088,.111,.105],[.435,.078,.098,.089],[.533,.057,.073,.061],
 [.624,.032,.044,.037],[.69,.019,.029,.026],[.744,.013,.026,.025],[.766,.003,.004,.003]
];
function fishGeometry(){
 const pos=[],uv=[],parts=[],idx=[];
 function patch(rows,cols,part,point){
   for(let j=0;j<=rows;j++)for(let k=0;k<=cols;k++){
     const u=j/rows,v=k/cols,i=pos.length/3;
     const [x,y,z]=point(u,v,j);
     pos.push(.36-x,y,z);uv.push(u,v);parts.push(part);
     if(j&&k)idx.push(i-cols-2,i-cols-1,i,i-cols-2,i,i-1);
   }
 }
 const {PI,cos,sin}=Math;
 patch(rings.length-1,32,0,(u,v,j)=>{
   const [s,r,top,bottom]=rings[j],a=2*PI*v;
   return [s,r*cos(a),(sin(a)>0?top:bottom)*sin(a)];
 });
 // A forked, curved caudal fin and an arched dorsal fin, attached at the roots.
 patch(10,26,1,(u,v)=>{
   const h=2*v-1;
   return [.692+u*(.196+.135*Math.abs(h)**1.4-.031*h**10),.035*u*u*cos(PI*h),h*(.021+.131*u**1.4)];
 });
 patch(7,18,2,(u,v)=>[.225+.38*v+.088*u,.009*u*sin(v*PI),.105-.061*v*v+u*(.012+.067*sin(PI*v)**.56)*(1.25-.81*v)]);
 for(const side of [-1,1]){
   for(const pair of [0,1])patch(8,12,3,(u,v)=>{
     const spread=u*(.52+.48*sin(PI*v)**.62)*(pair?.71:1);
     return [.172+pair*.224+.056*v+spread*(.063+.128*v),side*((pair?.033:.052)+spread*(.159-.069*v)),-.016-.024*pair-spread*.055*v];
   });
   patch(9,14,4,(u,v)=>{
     const a=u*PI,b=2*PI*v;
     return [.091+.02*cos(a),side*(.065+.016*sin(a)*cos(b)),.026+.019*sin(a)*sin(b)];
   });
 }
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 geo.setAttribute('part',new T.Float32BufferAttribute(parts,1));
 geo.setIndex(idx);geo.computeVertexNormals();
 return geo;
}

const vertexShader=`
 attribute float part;
 uniform vec3 eye;
 uniform float beat,drive;
 varying vec3 N,P,local;
 varying vec2 fin;
 varying float kind;
 void main(){
   vec3 p=position;
   float s=.36-p.x;
   float wave=beat-5.8*s;
   float arm=.014+.14*s*s*s;
   float slope=drive*(.42*s*s*sin(wave)-5.8*arm*cos(wave));
   p.y+=drive*arm*sin(wave);
   p.x+=.042*drive*drive*pow(max(0.,s),4.)*(1.+.48*cos(2.*wave));
   if(part==3.){
      p.z+=.054*uv.x*sin(beat*.63+uv.y*1.2);
      p.y+=.031*uv.x*sign(position.y)*cos(beat*.63);
   }
   if(part==1.)p.y+=.034*uv.x*sin(wave+4.*uv.y);
   vec3 n=normal;
   n.xy=mat2(1.,-slope,slope,1.)*n.xy;
   N=normalize(mat3(modelMatrix)*n);
   P=(modelMatrix*vec4(p,1.)).xyz;
   // Project through the water plane along the refracted viewing direction.
   vec2 d=P.xy-eye.xy;
   vec2 surface=P.xy+P.z*d/sqrt(1.333*1.333*(dot(d,d)+eye.z*eye.z)-dot(d,d));
   gl_Position=vec4((surface-vec2(2.,-13.))/vec2(7.,5.),-P.z,1.);
   fin=uv;local=position;kind=part;
 }`;
const fragmentShader=`
 uniform float seed,time;
 uniform vec3 pigment;
 uniform float white;
 varying vec3 N,P,local;
 varying vec2 fin;
 varying float kind;
 void main(){
   vec3 n=normalize(N);
   vec3 view=normalize(vec3(.17,-.66,.75));
   if(dot(n,view)<0.)n=-n;
   vec3 sun=normalize(vec3(-.85,-.51,1.34));
   float s=.36-local.x;
   float mark=s+.019*sin(54.*local.y+19.*s+seed)+.013*sin(42.*local.z-17.*s);
   float patchy=.5+.23*sin(mark*21.+seed+local.y*15.)+.19*sin(36.*local.y+seed+mark*8.)+.13*cos(53.*mark+local.z*38.-seed);
   vec3 pearl=vec3(.953,.90,.746);
   vec3 base=mix(pigment,pearl,smoothstep(.94-white,1.075-white,patchy));
   float a=1.;
   if(kind<.5){
     // Iridescent flank, thin operculum and a staggered pattern along the back.
     float gill=s-.166+.053*abs(local.z);
     base*=1.-.27*exp(-19000.*gill*gill);
     vec2 q=vec2(s*35.,fin.y*28.);
     q.x+=.5*mod(floor(q.y),2.);
     float row=fract(q.x+.39*pow(abs(fract(q.y)-.5),2.));
     base*=1.+.12*(row-.44)*smoothstep(.16,.23,s);
     base=mix(base,pearl,.56*smoothstep(.015,.082,-local.z));
     base*=.88+.12*smoothstep(.027,.099,local.z);
   }else if(kind<3.5){
     float rib=pow(.5+.5*cos(fin.y*(kind<1.5?94.:51.)),5.);
     a=mix(.93,.35,fin.x)+.19*rib;
     base=mix(base,pearl,.10+.36*fin.x);
   }else{
     float k=dot(n,normalize(vec3(.34,-.62,.68)));
     base=mix(vec3(.072,.069,.041),vec3(.96,.66,.24),smoothstep(.42,.69,k));
     base*=1.-.92*smoothstep(.73,.83,k);
   }
   float light=.48+.61*max(dot(n,sun),0.)+.10*n.z;
   float glint=pow(max(dot(n,normalize(view+sun)),0.),18.);
   float caustic=sin(P.x*24.+sin(P.y*12.+1.6*time)*2.+time*2.3)+cos(P.y*32.-time*2.+P.x*11.);
   vec3 c=base*(light+.092*caustic)+vec3(.26,.22,.17)*glint;
   float depth=max(.0,-P.z);
   c=c*exp(-depth*vec3(1.17,.87,.66))+vec3(.024,.17,.158)*(1.-exp(-depth*3.1));
   gl_FragColor=vec4(c,clamp(a*exp(-depth*1.32),0.,1.));
 }`;

// Length, starting depth, pigment, proportion of pale patches, four control points in metres.
const paths=[
 [.81,.17,0xff5416,.39, -1.76,-12.48, -.3,-12.1, .25,-13.33, 1.62,-13.3],
 [.57,.20,0xff9022,.03, -2.39,-13.25, -1.34,-12.94, -.76,-13.41, .25,-12.57],
 [.62,.29,0xf54c22,.24, 1.92,-14.28, 1.1,-13.62, -.2,-14.51, -.67,-13.74],
 [.72,.156,0xf4410b,.48, 4.72,-11.2, 4.26,-12.62, 3.07,-12.9, 1.67,-12.36],
 [.50,.32,0xffc242,.07, 5.42,-11.89, 4.77,-11.41, 4.01,-10.55, 3.4,-10.88],
 [.78,.17,0xff7815,.04, 4.68,-13.49, 6.31,-13.85, 6.81,-12.61, 7.04,-11.41],
 [.59,.222,0xe5461b,.60, 3.61,-13.82, 4.65,-13.39, 5.7,-14.59, 6.68,-13.32],
 [.48,.36,0xef7924,.18, 7.58,-10.73, 7.16,-9.55, 5.88,-10.09, 5.54,-10.58],
 [.68,.16,0xfa4912,.32, 6.05,-10.88, 5.65,-9.76, 4.68,-9.48, 3.88,-9.76],
 [.45,.31,0xffaa46,.32, 3.01,-13.99, 1.63,-14.19, 2.48,-15.36, 3.53,-14.5]
];

export function goldfish(renderer,water){
 const scene=new T.Scene(),cam=new T.OrthographicCamera(),geo=fishGeometry();
 const target=new T.WebGLRenderTarget(2688,1920,{samples:4});
 water.school={value:target.texture};
 const fish=paths.map(([size,depth,tint,white,...points],i)=>{
   const route=new T.CubicBezierCurve(...[0,2,4,6].map(k=>new T.Vector2(points[k],points[k+1])));
   const pigment=new T.Color(tint).convertLinearToSRGB();
   const uniforms={eye:water.origin,time:water.time,beat:{value:0},drive:{value:0},seed:{value:i*3.76},pigment:{value:pigment},white:{value:white}};
   const mat=new T.ShaderMaterial({vertexShader,fragmentShader,uniforms,side:T.DoubleSide});
   const m=new T.Mesh(geo,mat);m.frustumCulled=false;m.scale.setScalar(size);
   scene.add(m);
   const phase=2.53*i;
   const travel=t=>t/6+.026*(Math.sin(1.88*t+phase)-Math.sin(phase));
   return {m,uniforms,route,depth,phase,travel};
 });
 // A brief surface disturbance stays where the fish surfaced as it swims on.
 water.wakes={value:[[3,.59],[0,1.87],[5,3.28],[3,5.06]].map(([i,t])=>{
   const {route,m,travel}=fish[i],u=travel(t);
   const p=route.getPoint(u).addScaledVector(route.getTangent(u),.29*m.scale.x);
   return new T.Vector3(p.x,p.y,t);
 })};
 return t=>{
   fish.forEach(({m,uniforms,route,depth,phase,travel},i)=>{
     const pace=1.88*t+phase,u=travel(t);
     const p=route.getPoint(u),v=route.getTangent(u);
     const h=depth+.043*Math.cos(t*1.41+phase-(i===5?1.68:0));
     m.position.set(p.x,p.y,-h);
     m.rotation.set(.067*Math.sin(4.5*t+phase),-.051*Math.sin(t*1.41+phase),Math.atan2(v.y,v.x),'ZYX');
     uniforms.beat.value=phase+(8.1+1.34*Math.sin(phase))*t+1.16*Math.sin(pace);
     uniforms.drive.value=.68+.23*Math.cos(pace);
   });
   renderer.setRenderTarget(target);renderer.setClearColor(0,0);
   renderer.clear();renderer.render(scene,cam);
   renderer.setRenderTarget(null);renderer.setClearColor(0,1);
 };
}
