import * as T from 'three';

const vertex=`
uniform sampler2D depthMap;
uniform float focus,time;
uniform sampler2D canopy;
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
 #if SHOT != 0
 // Bend the leafy part of each crown coherently in a travelling gust.
 float leaves=textureLod(canopy,coord,2.).r;
 float w=coord.x*18.+coord.y*9.;
 float gust=.73*sin(2.8*time-w)+.31*sin(5.3*time-w*2.12)+.38*sin(1.47*time+coord.y*6.);
 vec2 sway=vec2(gust+.28*cos(w*3.+time*4.1),.37*sin(time*3.91-w*2.));
 pt+=rays*vec3(sway*d*.00195*leaves*clamp(55./focus,.45,1.42),0.);
 #endif
 vec4 clip=projectionMatrix*viewMatrix*vec4(pt,1.);
 gl_Position=clip/clip.w;
}`;

const fragment=`
uniform sampler2D imageMap,depthMap,canopy;
#if SHOT == 10
uniform sampler2D school;
uniform vec3 wakes[4];
#endif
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
   float leaf=textureLod(canopy,uv,0.).r;
   if(leaf>.01){
     vec2 q=uv*vec2(76.,48.);
     float a=noise(q-vec2(1.96,.4)*time);
     float b=noise(2.5*q+vec2(-2.88,1.3)*time);
     vec2 offset=vec2(a-.5,b-.5)*.00187;
     c=mix(c,color(uv+offset),leaf*.72);
     c*=1.+.185*(a+b-1.);
     c+=vec3(.13,.117,.057)*pow(a*b,4.);
   }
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
     #if SPRAY == 1
       float r1=length(p-vec2(0.,CENTER));
       float pulse=sin(14.6*r1-11.1*t+1.28*a+.44*b);
       wave+=.54*pulse+.31*sin(28.*r1-16.*t+b);
       c+=vec3(.044,.082,.091)*(pulse+.4);
       c+=.16*pow(max(0.,pulse*(.42+.66*f)),4.);

     #endif
     #if SHOT == 10
       float ring=0.;
       for(int j=0;j<4;j++){
         float age=t-wakes[j].z;
         if(age>0.&&age<2.2){
           float R=distance(p,wakes[j].xy);
           float front=R-.61*age;
           float ripple=sin(37.*front+.48*h)*exp(-24.*front*front);
           ring+=ripple*smoothstep(.0,.24,age)*(1.-smoothstep(.32,2.2,age))*smoothstep(.0,.15,R);
         }
       }
       wave+=.28*ring;
     #endif
     vec2 ofs=vec2(.00042*(a-b+.3*h),.0035*wave)*clamp(48./d,.23,1.39);
     vec2 r=uv+ofs;
     if(textureLod(depthMap,r,0.).r<0.)c=mix(c,color(r),.84);
     #if SHOT == 10
       // Only pixels tagged as water in the Cycles object pass transmit fish.
       vec2 refraction=vec2((a-b)*.026,(wave+.3*f)*.025);
       vec2 st=(p+refraction-vec2(2.,-13.))/vec2(14.,10.)+.5;
       vec4 fish=textureLod(school,st,0.);
       float reflective=smoothstep(.14,.55,c.g);
       c+=fish.a*(fish.rgb*(.91-.26*reflective+.049*wave)-.57*c);
       c+=vec3(.026,.038,.042)*ring;
     #endif
     float shine=pow(max(0.,.46*f+.37*b+.17*a),12.);
     c+=vec3(.88,.96,1.)*(.021*wave+.024*(a-.5))+.46*shine*vec3(1.,.91,.71);
   }
   #if SHOT == 32
     float mist=smoothstep(145.,400.,d);
     c=mix(c,vec3(.72,.82,.83),.36*mist);
   #else
     vec3 air=vec3(.858,.874,.863);
     float a=smoothstep(105.,341.,d);
     #if LATE == 1
        air=vec3(.989,.846,.71);
     #endif
     if(d<30000.){
        float haze=.66*a+.071*smoothstep(38.,168.,d);
        c=mix(c,air,haze);
     } else {
        float sky=cloud(vec2(6.,14.)*uv+vec2(.009*time,.043));
        c=mix(c,air,min(.69,2.14*uv.y+.12*sky));
        c+=vec3(.1,.086,.075)*(sky-.53);
     }
   #endif
   #if LATE == 1
     float sun=exp(-2.78*length((uv-vec2(1.035,.126))*vec2(1.71,.96)));
     c=mix(c*vec3(1.052,1.004,.966),vec3(1.,.813,.502),.41*sun);
   #else
     c+=vec3(.052,.039,.021)*exp(-3.7*length(uv-vec2(.04,.086)));
   #endif
   c=pow(max(c,vec3(.0)),vec3(.886,.901,.924));
   #if SHOT == 61
     c=pow(c,vec3(.84));
   #endif
   #if SHOT == 34
     c=mix(c,vec3(.78,.84,.88),.055+.31*smoothstep(52.,175.,d));
   #endif
   c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,.941);
 #endif
 float grain=(hash(floor(uv*vec2(4320,2430)))-.5)*.007;
 gl_FragColor=vec4(c+grain,1.);
}`;

export async function surface(scene,id,cfg,camera,distance){
 if(id>=70)id=0;
 const path='work/'+id;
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
 const mask=new Uint8Array(pixels.width*pixels.height);
 if(![0,1,3,13,29,32,60].includes(id)){
    const bits=new Uint8Array(await (await fetch(path+'.canopy')).arrayBuffer());
    for(let j=0;j<mask.length;j++)mask[j]=((bits[j>>3]>>(7-(j&7)))&1)*255;
 }else if(id){
    const canvas=new OffscreenCanvas(pixels.width,pixels.height),g=canvas.getContext('2d');
    g.drawImage(pixels,0,0);
    const rgb=g.getImageData(0,0,pixels.width,pixels.height).data;
    for(let j=0;j<mask.length;j++){
      const r=rgb[4*j],g=rgb[4*j+1],b=rgb[4*j+2];
      if((g>1.065*r&&g>1.17*b)||(id===60&&r>127&&r>g*1.49&&b<.66*g))mask[j]=218;
    }
 }
 const canopy=new T.DataTexture(mask,pixels.width,pixels.height,T.RedFormat);
 canopy.generateMipmaps=true;canopy.minFilter=T.LinearMipMapLinearFilter;canopy.magFilter=T.LinearFilter;canopy.needsUpdate=true;
 const basis=new T.Matrix3().setFromMatrix4(camera.matrixWorld);
 basis.multiply(new T.Matrix3().set(18/cfg.lens,0,0,0,10.125/cfg.lens,0,0,0,1));
 const uniforms={
   canopy:{value:canopy},time:{value:0},depthMap:{value:depth},imageMap:{value:tex},origin:{value:camera.position.clone()},
   focus:{value:distance},rays:{value:basis}
 };
 const mat=new T.ShaderMaterial({uniforms,vertexShader:vertex,fragmentShader:fragment,
    defines:{SHOT:id,LATE:+[8,31,60,61,63,64,68].includes(id),SPRAY:+(cfg.water>0),
             CENTER:(id===61?0:[51,52].includes(id)?-13:-12).toFixed(1),LAKE:(cfg.water||0).toFixed(2)},side:T.DoubleSide});
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2,960,540),mat);
 mesh.frustumCulled=false;mesh.renderOrder=-10;scene.add(mesh);
 return uniforms;
}
