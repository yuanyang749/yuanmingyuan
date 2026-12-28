// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';

// The incoming camera has already started tracking during the previous chapter.
// All transition lengths are integral frame counts at 24 fps.
export const blendFrames=[28,17,12,4,14,19,21,16];
const fragmentShader=`
varying vec2 uv0;
uniform sampler2D outgoing,incoming;
uniform float t,beat,hand;
uniform int kind;
float Y(vec3 a){return dot(a,vec3(.2126,.7152,.0722));}
float fhash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711,.005837))));}
vec3 diffuseLens(sampler2D source,vec2 p,float radius,float x){
  vec3 light=texture2D(source,p).rgb*2.;
  vec2 r=vec2(.44,.046);
  for(int i=0;i<8;i++){
     vec2 delta=radius*vec2(r.x,r.y*1.77778)+vec2(x*(float(i)-3.5),0.);
     light+=texture2D(source,p+delta).rgb;
     r=mat2(-.737,.675,-.675,-.737)*r*1.116;
  }
  return light*.1;
}
vec3 transition(vec2 p){
  vec3 a=texture2D(outgoing,p).rgb;
  if(t<=0.)return a;
  float x=smoothstep(0.,1.,t),wave=sin(x*3.14159265);
  vec3 b=texture2D(incoming,p).rgb;
  float luma=(Y(b)+Y(a))*.5-.48;
  if(kind==0){
     float soft=sin(5.*p.x+7.*p.y+beat*.66)*.44+.24*sin(14.6*p.x-8.1*p.y+beat);
     float k=clamp(x+wave*(soft*.157+luma*.25),0.,1.);
     return mix(mix(a,b,k),vec3(.916,.911,.84),wave*(.155+.071*soft));
  }
  if(kind==1){
     a=diffuseLens(outgoing,p,.0128*x,0.);
     b=diffuseLens(incoming,p,.0128*(1.-x),0.);
     return sqrt(mix(a*a,b*b,x));
  }
  if(kind==2){
     vec2 drift=vec2(hand*.036,0.);
     a=diffuseLens(outgoing,p*(1.-.067*x)+.0335*x+drift*x,.0017*wave,.0091*wave);
     b=diffuseLens(incoming,p*(1.-.067*(1.-x))+.0335*(1.-x)-drift*(1.-x),.0017*wave,.0091*wave);
     return mix(a,b,smoothstep(.26,.74,x));
  }
  if(kind==4){
     float edge=(p.x-.5)*hand+.057*(p.y-.5)-1.756*(t-.5);
     float cover=1.-smoothstep(.013,.27,abs(edge));
     vec3 scene=mix(b,a,smoothstep(-.045,.045,edge));
     return mix(scene,vec3(.072,.041,.026)+.091*scene,cover*.897);
  }
  if(kind==5){
     float s=sin(122.*p.y+sin(16.*p.x+beat*4.)+beat*9.25);
     vec2 delta=wave*vec2(.0015*s,.0047*s+.0015*cos(47.*p.x));
     float k=smoothstep(-.31,.31,t-.5+.288*(p.y-.5)+luma*.139);
     return mix(texture2D(outgoing,p+delta).rgb,texture2D(incoming,p-delta).rgb,k)+.041*wave*max(s,0.);
  }
  if(kind==7){
     float beam=exp(-5.*pow(abs(t*1.6-.3-p.x*.84-(1.-p.y)*.16),2.));
     return mix(a,b,clamp(x+.27*luma*wave,0.,1.))+.173*vec3(1.,.821,.565)*beam*wave;
  }
  return mix(a,b,x);
}
void main(){
   vec2 p=uv0;
   vec3 c=transition(p);
   // A small halation around the brightest stone, bronze and moving water.
   vec2 stepUV=vec2(.00141,.00252);
   vec3 glow=vec3(0.);
   for(int i=-1;i<2;i+=2)for(int j=-1;j<2;j+=2){
     vec2 st=p+vec2(float(i),float(j))*stepUV;
     vec3 tap=texture2D(outgoing,st).rgb;
     if(t>0.)tap=mix(tap,texture2D(incoming,st).rgb,t);
     glow+=max(tap-.739,0.);
   }
   float y=Y(c);
   float key=smoothstep(.29,.87,y);
   c=mix(vec3(y),c,1.024);
   c+=vec3(.064,.05,.032)*glow;
   c+=mix(vec3(-.011,.003,.015),vec3(.026,.009,-.009),key);
   c+=.088*(c-.415)*(1.-abs(c*2.-1.));
   c-=.47*max(c-.891,0.);
   c*=1.-.179*smoothstep(.253,.741,length((p-.5)*vec2(1.071,.952)));
   c+=(fhash(gl_FragCoord.xy+mod(floor(beat*24.),17.))-.5)*.008;
   gl_FragColor=vec4(c,1.);
}`;
export function editor(renderer,w,h){
 const planes=[0,1].map(()=>new T.WebGLRenderTarget(w,h,{depthBuffer:true,stencilBuffer:false}));
 const scene=new T.Scene(),lens=new T.OrthographicCamera(-1,1,1,-1,0,2);
 const uniforms={outgoing:{value:planes[0].texture},incoming:{value:planes[1].texture},
    t:{value:0},beat:{value:0},kind:{value:0},hand:{value:1}};
 const mat=new T.ShaderMaterial({uniforms,depthWrite:false,depthTest:false,
    vertexShader:'varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader});
 scene.add(new T.Mesh(new T.PlaneGeometry(2,2),mat));
 return {planes,compose(at,t,kind,sign){
   uniforms.beat.value=at;uniforms.t.value=t;uniforms.kind.value=kind;uniforms.hand.value=sign;
   renderer.setRenderTarget(null);
   renderer.clear();renderer.render(scene,lens);
 }};
}
