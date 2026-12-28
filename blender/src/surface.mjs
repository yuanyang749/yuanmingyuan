// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';

const vertex=`
uniform sampler2D depthMap;
uniform float focus;
uniform vec3 origin;
uniform mat3 rays;
varying vec2 coord;
varying vec3 ray;
float di(vec2 q){
 return clamp(focus/abs(textureLod(depthMap,q,0.).r),.64,1.57);
}
void main(){
 coord=vec2(uv.x,1.-uv.y);
 ray=rays*vec3(position.xy,-1.);
 // Smooth the inverse-depth field over a small footprint at visibility edges.
 float a=0.;
 for(int j=-1;j<=1;++j) for(int i=-1;i<=1;++i)
    a+=di(coord+vec2(float(i),float(j))*vec2(.0013,.0023));
 float d=focus/(a/9.);
 vec3 pt=origin+ray*d;
 vec4 clip=projectionMatrix*viewMatrix*vec4(pt,1.);
 gl_Position=clip/clip.w;
}`;

const fragment=`
uniform sampler2D imageMap,depthMap;
uniform float time,focus;
uniform vec3 origin;
varying vec2 coord;
varying vec3 ray;
float hash(vec2 p) {
 vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
float noise(vec2 p) {
 vec2 cell=floor(p), f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(cell),hash(cell+vec2(1,0)),f.x),
            mix(hash(cell+vec2(0,1)),hash(cell+1.),f.x),f.y);
}
vec3 color(vec2 p){return textureLod(imageMap,p,0.).rgb;}
float cloud(vec2 p){
 return .55*noise(p)+.25*noise(2.2*p)+.14*noise(4.3*p)+.06*noise(10.73*p);
}
void main(){
 vec2 uv=coord;
 float z=textureLod(depthMap,uv,0.).r, d=abs(z);
 vec3 c=color(uv);
 #if SHOT == 0
   float distanceHaze=smoothstep(.71,1.74,d/focus);
   float vapor=cloud(uv*vec2(5.7,7.3)+vec2(.028*time,-.009*time));
   float mist=pow(smoothstep(.17,.85,vapor),2.)*smoothstep(.21,.56,length((uv-.5)*vec2(.73,1.14)));
   c=mix(c*vec3(1.07,1.018,.96),vec3(.94,.884,.752),.58*distanceHaze*distanceHaze+.35*mist);
   c*=.973+.064*vapor;
 #else
   if(z<0.){
     // Intersect rays with the level of the lake, so the waves stay in world space.
     vec2 p=origin.xy+ray.xy*((LAKE-origin.z)/ray.z);
     vec2 q=vec2(p.x*.54,p.y*2.84);
     float t=time;
     float a=noise(q+vec2(.36,-.82)*t);
     float b=noise(q*2.73+vec2(-.37,-1.39)*t+vec2(3.1*a,a));
     float f=noise(q*5.1+vec2(.48,2.07)*t+2.53*b);
     float h=sin((q.y+.3*q.x)*2.61+5.3*a+2.4*b-2.13*t);
     float wave=.53*h+.75*(b-.5)+.71*(f-.5);
     #if SHOT == 6
       wave+=.48*sin(13.*distance(p,vec2(0.,-13.))-8.7*t+2.*b);
     #endif
     vec2 ofs=vec2(.00042*(a-b+.3*h),.0035*wave)*clamp(48./d,.23,1.39);
     vec2 r=uv+ofs;
     if(textureLod(depthMap,r,0.).r<0.)c=mix(c,color(r),.84);
     float shine=pow(max(0.,.46*f+.37*b+.17*a),12.);
     c+=vec3(.88,.96,1.)*(.021*wave+.024*(a-.5))+.46*shine*vec3(1.,.91,.71);
   }
   #if SHOT == 4
     float mist=smoothstep(145.,400.,d);
     c=mix(c,vec3(.72,.82,.83),.36*mist);
   #elif SHOT == 1 || SHOT == 5 || SHOT == 7
     vec3 air=vec3(.858,.874,.863);
     float a=smoothstep(165.,465.,d);
     #if SHOT == 7
        air=vec3(.989,.846,.71);
     #endif
     if(d<30000.){
        float haze=.76*a+.046*smoothstep(48.,180.,d);
        c=mix(c,air,haze);
     } else {
        float sky=cloud(vec2(6.,14.)*uv+vec2(.009*time,.043));
        c=mix(c,air,min(.69,2.14*uv.y+.12*sky));
        c+=vec3(.1,.086,.075)*(sky-.53);
     }
   #endif
   #if SHOT == 7
     float sun=exp(-2.78*length((uv-vec2(1.035,.126))*vec2(1.71,.96)));
     c=mix(c*vec3(1.052,1.004,.966),vec3(1.,.813,.502),.41*sun);
   #elif SHOT == 5 || SHOT == 1 || SHOT == 2
     c+=vec3(.052,.039,.021)*exp(-3.7*length(uv-vec2(.04,.086)));
   #endif
   c=pow(max(c,vec3(.0)),vec3(.948,.96,.979));
   c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,.941);
 #endif
 float grain=(hash(floor(uv*vec2(4320,2430)))-.5)*.007;
 gl_FragColor=vec4(c+grain,1.);
}`;

export async function surface(scene,id,cfg,camera,distance){
 const path='work/final'+id;
 const [rgb,z]=await Promise.all(['.png','.z'].map(async ext=>{
   const r=await fetch(path+ext);
   if(!r.ok)throw Error(path+ext);
   return r.arrayBuffer();
 }));
 const pixels=await createImageBitmap(new Blob([rgb],{type:'image/png'}),{colorSpaceConversion:'none'});
 if(z.byteLength!==pixels.width*pixels.height*2)throw Error('Depth resolution mismatch');
 const tex=new T.Texture(pixels);tex.flipY=false;tex.minFilter=T.LinearFilter;
 tex.generateMipmaps=false;tex.needsUpdate=true;
 const depth=new T.DataTexture(new Uint16Array(z),pixels.width,pixels.height,T.RedFormat,T.HalfFloatType);
 depth.needsUpdate=true;
 const basis=new T.Matrix3().setFromMatrix4(camera.matrixWorld);
 basis.multiply(new T.Matrix3().set(18/cfg.lens,0,0,0,10.125/cfg.lens,0,0,0,1));
 const uniforms={
   time:{value:0},depthMap:{value:depth},imageMap:{value:tex},origin:{value:camera.position.clone()},
   focus:{value:distance},rays:{value:basis}
 };
 const mat=new T.ShaderMaterial({uniforms,vertexShader:vertex,fragmentShader:fragment,
    defines:{SHOT:id,LAKE:(cfg.water||0).toFixed(2)},side:T.DoubleSide});
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2,960,540),mat);
 mesh.frustumCulled=false;mesh.renderOrder=-10;scene.add(mesh);
 return uniforms;
}
