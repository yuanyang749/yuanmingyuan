// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {barge} from '../work/barge.mjs';

export function cruise(scene,camera){
 const side=new T.Vector3(1,0,0).applyQuaternion(camera.quaternion);
 const north=new T.Vector3(-side.y,side.x,0);
 const origin=camera.position.clone().addScaledVector(north,86);
 origin.z=0;
 const group=new T.Group(),clock={value:0};
 scene.add(group);
 const hull=barge().children[0];
 hull.geometry.rotateX(Math.PI*.5);
 const boat=new T.Group();group.add(boat);
 hull.material.transparent=true;
 hull.material.onBeforeCompile=shader=>{
    shader.vertexShader='varying float waterline;\n'+shader.vertexShader.replace('#include <begin_vertex>',
       '#include <begin_vertex>\nwaterline=(modelMatrix*vec4(position,1.)).z;');
    shader.fragmentShader='varying float waterline;\n'+shader.fragmentShader.replace('#include <color_fragment>',
       '#include <color_fragment>\nif(waterline<0.)discard;diffuseColor.rgb*=.53+.25*smoothstep(0.,.8,waterline);');
 };
 hull.renderOrder=3;boat.add(hull);
 const mirror=new T.Mesh(hull.geometry,new T.ShaderMaterial({
    uniforms:{clock},vertexColors:true,transparent:true,depthTest:false,depthWrite:false,side:T.DoubleSide,
    vertexShader:`varying vec3 tint;varying float h;
      void main(){
        tint=sqrt(max(color,vec3(0.)));
        h=(modelMatrix*vec4(position,1.)).z;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`uniform float clock;varying vec3 tint;varying float h;
      void main(){
        if(h>0.)discard;
        float p=gl_FragCoord.y+sin(.11*gl_FragCoord.x+clock)*2.;
        gl_FragColor=vec4(mix(vec3(.078,.239,.246),tint,.32),.27+.14*sin(1.26*p+clock*4.));
      }`
 }));
 mirror.scale.z=-1;mirror.renderOrder=2;boat.add(mirror);
 const wake=new T.Mesh(new T.PlaneGeometry(27,17),new T.ShaderMaterial({
   uniforms:{clock},transparent:true,depthTest:false,depthWrite:false,
   vertexShader:'varying vec2 q;void main(){q=position.xy-vec2(6.5,0.);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`varying vec2 q;uniform float clock;
    void main(){
       float d=4.74-q.x,t=clock;
       float b=abs(q.y)+.051*sin(7.*q.x+t*5.+q.y)+.032*sin(21.*q.x+t*3.);
       float mask=smoothstep(-.15,1.1,d)*(1.-smoothstep(8.,24.,d));
       float edge=b-d*.31;
       float ribs=pow(.5+.5*cos(edge*10.+t*2.+d*.48),4.);
       float wash=exp(-2.4*abs(edge))*ribs;
       wash+=.24*exp(-.62*b)*smoothstep(7.5,9.,d)*(.53+.47*sin(q.x*7.+b*4.+clock*5.));
       float shadow=.67*(1.-smoothstep(.67,1.18,length((q-vec2(.22,.65))/vec2(5.22,2.28))));
       float foam=clamp(wash*mask*.43,0.,1.);
       gl_FragColor=vec4(mix(vec3(.012,.078,.067),vec3(.85,.956,.913),foam/max(.0001,foam+shadow)),foam+shadow);
    }`
 }));
 wake.position.x=-6.5;wake.renderOrder=1;group.add(wake);
 return t=>{
    group.position.copy(origin).addScaledVector(side,10.2-t*2.02).addScaledVector(north,.31*t);
    group.rotation.z=Math.atan2(side.y,side.x)+Math.PI-.151;
    boat.rotation.set(.017*Math.cos(t*2.4),.007*Math.sin(1.8*t),.003*Math.cos(t));
    boat.position.z=.019+.024*Math.sin(t*1.75);clock.value=t;
 };
}
