// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {groundcover} from './grass.mjs';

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
 // Surface coordinates separate nearby rushes from the distant crowns.
 vec4 m=textureLod(canopy,coord,2.);
 float w=dot(pt,vec3(.46,.25,.33));
 float gust=.63*sin(2.32*time-w)+.34*sin(3.78*time-w*1.41)+.31*sin(1.07*time-w*.55);
 float flutter=sin(6.31*time-1.88*w+3.1*pt.z);
 float amplitude=dot(m,vec4(.07,.018,.024,.042));
 float root=smoothstep(-.06,2.,pt.z);
 float sway=(.44+.56*root)*amplitude*(gust+.22*flutter);
 pt+=vec3(sway,sway*.28,.18*sway*flutter+.012*m.g*gust);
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

uniform sampler2D sky,hills;
uniform vec2 bearing;
uniform float sunSide;
uniform float skyOffset;
uniform vec3 sunDirection;
vec3 skyLight(vec3 dir){
 float u=skyOffset+atan(dir.x,dir.y)*.15915494+.00059*time;
 float e=asin(clamp(dir.z,0.,1.));
 // Equirectangular upper hemisphere. Small upward bias hides the distant
 // ground cut in the pure-sky images; the same transform is used on the lake.
 #if LATE == 1
    float elevation=.034+e*1.04;
 #else
    float elevation=.061+e*1.33;
 #endif
 vec3 L=textureLod(sky,vec2(u,1.-clamp(elevation*.63662,0.,1.)),0.).rgb;
 #if LATE == 1
    L*=vec3(.628,.447,.356);
 #elif THIN == 1
    L=max(L-vec3(.21,.15,.05),vec3(0.))*vec3(1.31,1.16,1.);
 #else
    L=max(L-vec3(.079,.029,.012),vec3(0.))*vec3(2.08,2.28,2.49);
    L+=vec3(.039,.045,.036);
 #endif
 vec3 outColor=pow(1.-exp(-L),vec3(.45455));
 #if SHOT != 0
   // Match the same view of the distant range in the lake and the sky.
   if(e<.255){
     vec2 S=vec2(bearing.y,-bearing.x);
     float theta=atan(dot(dir.xy,S),dot(dir.xy,bearing));
     float lens=.41+.082*sin(float(SHOT)*3.21);
     float u0=.5+lens*theta*sunSide+.154*sin(float(SHOT)*2.31);
     float elev=e*(1.419+.089*cos(float(SHOT)))+max(0.,origin.z-7.)*.00045;
     vec4 ridge=textureLod(hills,vec2(u0,elev/.246),.25);
     float k=ridge.r/max(.1,ridge.a);
     float fog=ridge.g/max(.1,ridge.a);
     float wooded=ridge.b/max(.1,ridge.a);
     vec3 earth=mix(vec3(.061,.138,.165),vec3(.371,.436,.342),k)+vec3(.027,.07,.024)*(wooded-.4);
     vec3 vapor=mix(vec3(.679,.812,.907),outColor,.273);
     #if LATE == 1
        earth=mix(vec3(.096,.121,.166),vec3(.452,.355,.253),k);
        vapor=mix(vec3(.934,.736,.586),outColor,.413);
     #elif SHOT == 34
        earth=mix(earth,vec3(.769,.822,.859),smoothstep(.432,.813,k)*.91);
     #endif
     vec3 rangeColor=mix(earth,vapor,fog);
     outColor=mix(outColor,rangeColor,ridge.a);
   }
 #endif
 return outColor;
}
// k in rad/m, gravity in m/s². Integrate out wavelengths below a pixel.
vec2 slope(vec2 p,vec2 k,float scale,float footprint,float phase){
 float K=length(k);
 return k*(scale/K)*cos(dot(p,k)-sqrt(9.81*K)*time+phase)*(1.-smoothstep(1.5,4.2,K*footprint));
}
vec3 garden(vec3 base,vec3 world,vec4 mask,float d){
 float leaf=max(max(mask.r,mask.g),max(mask.b,mask.a));
 float grass=smoothstep(.003,.095,base.g-max(base.r*.99,base.b*1.19))*(1.-leaf);
 vec2 p=world.xy+world.z*vec2(.23,.36);
 float cover=cloud(.038*(world.xy-world.z*sunDirection.xy/max(sunDirection.z,.18))-vec2(.045,.017)*time+float(SHOT));
 float key=smoothstep(.18,.74,cover);
 float Y=dot(base,vec3(.2126,.7152,.0722));
 float light=smoothstep(.065,.51,Y);
 vec3 colorShift=mix(vec3(.006,.012,.022),vec3(.085,.058,.009),light);
 vec3 c=base*(.943+.138*key)+colorShift*(.54+.45*key);
 if(leaf+grass>.08){
   float wind=(.75+.25*sin(dot(p,vec2(.68,.53))-1.87*time));
   float speck=noise(p*1.45-vec2(1.2,.37)*time+.11*wind);
   float mottling=noise(vec2(384.,216.)*coord+vec2(.85*time,-.38*time));
   float flicker=(speck-.5)*wind*.32+(mottling-.5)*.135;
   // Green transmission and scattered light from the sunlit tips.
   c*=1.+flicker*(.87*leaf+.47*grass);
   c+=vec3(.091,.084,.024)*smoothstep(.51,.91,speck)*leaf*smoothstep(.14,.56,Y);
   c+=vec3(.045,.028,.016)*mask.b*light;
   c*=1.+grass*.16*(noise(p*vec2(18.,8.))-.5)*(1.-smoothstep(50.,110.,d));
 }
 #if LATE == 1
   c*=vec3(1.06,.982,.909);
   c+=vec3(.12,.062,.021)*light*(.53+.58*key);
 #endif
 return c;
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
   c*=.966+.072*vapor;
   if(z<0.){
      vec3 dir=normalize(ray);
      vec3 reflection=skyLight(vec3(dir.xy,-dir.z));
      c=mix(c,reflection,.104+.048*vapor);
   }
 #else

   vec3 dir=normalize(ray);
   vec3 world=origin+ray*d;
   bool ridge=z>235.&&world.z>3.&&dir.z>-.033;
   if(z<0.){
     vec2 p=origin.xy+ray.xy*((LAKE-origin.z)/min(-.0001,ray.z));
     float t=time;
     float footprint=d*.00032/max(.13,abs(dir.z));
     float a=noise(p*.79-vec2(.52,.23)*t);
     float b=noise(p*vec2(1.2,3.4)+vec2(-.47,.61)*t+1.43*a);
     float f=noise(p*vec2(4.1,8.3)-vec2(1.64,.29)*t+1.42*b);
     vec2 q=p+.063*vec2(a,b);
     vec2 tilt=slope(q,vec2(1.27,3.58),.013,footprint,2.4*a)
              +slope(q,vec2(5.64,-4.27),.012,footprint,.88*b)
              +slope(q,vec2(-3.7,11.3),.017,footprint,1.55*a)
              +slope(q,vec2(8.5,17.6),.017,footprint,1.14*b)
              +slope(q,vec2(-13.4,28.1),.016,footprint,3.64*f)
              +slope(q,vec2(13.6,45.7),.012,footprint,1.12*a)
              +slope(q,vec2(33.2,76.4),.01,footprint,.8*b);
     tilt*=.42+.65*a;
     float h=sin(dot(q,vec2(3.1,10.3))-10.26*t+4.3*a);
     #if SPRAY == 1
       vec2 pool=p-vec2(0.,CENTER);
       float r1=length(pool);
       float radius=length(pool+vec2(.54,-.33));
       float pulse=sin(14.6*r1-11.1*t+3.18*a+1.44*b);
       pulse=mix(pulse,sin(18.55*radius-13.41*t+3.6*b),.25+.31*a);
       float strength=.94-.57*smoothstep(2.,8.,r1);
       tilt+=pool/max(.1,r1)*(.029*pulse+.014*sin(28.*r1-16.*t+2.68*b))*strength;
       tilt+=vec2(a-.5,b-.5)*.028;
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
       tilt.y+=.013*ring;
     #endif
     vec3 N=normalize(vec3(-tilt,1.));
     vec3 R=reflect(dir,N);
     float fresnel=.0204+.9796*pow(1.-clamp(dot(-dir,N),.0,1.),5.);
     vec2 screenSlope=vec2(dot(vec2(dir.y,-dir.x),tilt),dot(dir.xy,tilt));
     float wave=screenSlope.y*22.+.24*(b-.5)+.11*h;
     vec2 ofs=vec2(.055*screenSlope.x,.00475*wave)*clamp(49./d,.18,1.4);
     vec2 r=uv+ofs;
     // Only distort the reflection, never a balcony, lotus leaf or fish above it.
     if(textureLod(depthMap,r,0.).r<0.)c=mix(c,color(r),.89);
     float skylit=smoothstep(.165,.58,c.b+.15*c.g);
     vec3 env=skyLight(R);
     float openSky=skylit*(.16+.54*fresnel)+.025+.061*fresnel;
     vec3 lake=c*vec3(.96,1.02,1.05)+vec3(.004,.011,.013);
     lake+=vec3(.016,.047,.044)*(a-.45+wave*.47);
     c=mix(lake,env*vec3(.86,.94,.994),openSky);
     c+=vec3(.98,.87,.63)*pow(max(0.,dot(R,sunDirection)),630.)*.94;
     #if SHOT == 10
       vec2 refraction=vec2((a-b)*.021+.38*tilt.x,(wave+.3*f)*.024);
       vec2 st=(p+refraction-vec2(2.,-13.))/vec2(14.,10.)+.5;
       vec4 fish=textureLod(school,st,0.);
       float reflective=smoothstep(.14,.55,c.g);
       c+=fish.a*(fish.rgb*(.94-.24*reflective+.056*wave)-.56*c)*(1.-.26*fresnel);
       c+=vec3(.035,.049,.051)*ring;
     #endif
     #if SPRAY == 1
       c+=vec3(.019,.039,.055)*(pulse+.44)*strength;
       c+=.14*pow(max(0.,pulse*(.42+.66*f)),4.);
     #endif
   }else if(ridge && d<30000.){
     c=skyLight(dir);
   }else if(d>=30000.){
     // Preserve antialiasing at silhouettes of individual leaves and roof tips.
     c=mix(c,skyLight(dir),smoothstep(.11,.59,c.b));
   }else{
     vec4 vegetation=textureLod(canopy,uv,0.);
     c=garden(c,world,vegetation,d);
     if(dir.z>.034&&c.b>.36&&c.r>c.g*.73){
       vec2 dx=vec2(1.4,0.)/vec2(textureSize(imageMap,0));
       vec2 dy=vec2(0.,1.4)/vec2(textureSize(imageMap,0));
       float air=max(max(textureLod(depthMap,uv+dx,0.).r,textureLod(depthMap,uv-dx,0.).r),
                     max(textureLod(depthMap,uv+dy,0.).r,textureLod(depthMap,uv-dy,0.).r));
       if(air>=30000.)c=mix(c,skyLight(dir),.86*smoothstep(.36,.78,c.b));
     }
   }
   if(d<30000.&&!ridge){
     float air=1.-exp(-.00153*max(d-23.,0.));
     vec3 haze=vec3(.69,.794,.885);
     #if LATE == 1
        haze=vec3(.979,.752,.566);
     #endif
     #if SHOT == 34
        haze=vec3(.78,.84,.88);
        air+=.055+.23*smoothstep(52.,175.,d);
     #endif
     #if SHOT == 32
        air*=.71;
     #endif
     c=mix(c,haze,air);
     c=pow(max(c,vec3(.0)),vec3(.896,.915,.934));
     #if SHOT == 61
       c=pow(c,vec3(.84));
     #endif
     c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,.946);
   }
 #endif
 float grain=(hash(floor(uv*vec2(4320,2430)))-.5)*.007;
 gl_FragColor=vec4(c+grain,1.);
}`;

export async function surface(scene,id,cfg,camera,distance){
 if(id===70||id===71)id=0;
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
 const count=pixels.width*pixels.height;
 const mask=new Uint8Array(count*4);
 if(id){
    const bits=new Uint8Array(await (await fetch(path+'.canopy')).arrayBuffer());
    const plane=Math.ceil(count/8);
    if(bits.length!==plane&&bits.length!==4*plane)throw Error('Invalid canopy pass '+id);
    for(let k=0;k<bits.length/plane;k++)
     for(let j=0;j<count;j++)mask[4*j+k]=((bits[k*plane+(j>>3)]>>(7-(j&7)))&1)*255;
 }
 const canopy=new T.DataTexture(mask,pixels.width,pixels.height,T.RGBAFormat);
 canopy.generateMipmaps=true;canopy.minFilter=T.LinearMipMapLinearFilter;canopy.magFilter=T.LinearFilter;canopy.needsUpdate=true;
 const late=[8,31,60,61,63,64,68].includes(id);
 const thin=[6,12,17,20,28,32,34,42,49,56,66].includes(id);
 const skyFile=await fetch('work/sky'+(late?2:thin?1:0)+'.f16');
 if(!skyFile.ok)throw Error('Run src/sky_probe.py before rendering');
 const raw=new Uint16Array(await skyFile.arrayBuffer());
 if(raw.length!==4096*1024*4)throw Error('Incomplete sky radiance file');
 const sky=new T.DataTexture(raw,4096,1024,T.RGBAFormat,T.HalfFloatType);
 sky.minFilter=sky.magFilter=T.LinearFilter;sky.wrapS=T.RepeatWrapping;sky.needsUpdate=true;
 const axis=camera.getWorldDirection(new T.Vector3());
 const sunDirection=new T.Vector3(...cfg.sun).normalize();
 const direction=late?({8:.742,31:.481,60:.718,61:.718,63:.77,64:.465,68:.699})[id]:
     thin?[.767,.19,.312,.91][id%4]:[.139,.256,.854,.286,.377,.942,.194,.786,.355,.896,.248,.056,.821][id%13];
 const skyOffset=direction-Math.atan2(axis.x,axis.y)/(2*Math.PI);
 const basis=new T.Matrix3().setFromMatrix4(camera.matrixWorld);
 basis.multiply(new T.Matrix3().set(18/cfg.lens,0,0,0,10.125/cfg.lens,0,0,0,1));
 const ridgeMap=await fetch('work/hills.rgba');
 if(!ridgeMap.ok)throw Error('Run src/hills.py');
 const hills=new T.DataTexture(new Uint8Array(await ridgeMap.arrayBuffer()),8192,1024,T.RGBAFormat);
 hills.minFilter=hills.magFilter=T.LinearFilter;hills.needsUpdate=true;
 const bearing=new T.Vector2(axis.x,axis.y).normalize();
 const uniforms={
   hills:{value:hills},bearing:{value:bearing},sunSide:{value:bearing.y*sunDirection.x-bearing.x*sunDirection.y>0?-1:1},
   sky:{value:sky},skyOffset:{value:skyOffset},sunDirection:{value:sunDirection},
   canopy:{value:canopy},time:{value:0},depthMap:{value:depth},imageMap:{value:tex},origin:{value:camera.position.clone()},
   focus:{value:distance},rays:{value:basis}
 };
 const mat=new T.ShaderMaterial({uniforms,vertexShader:vertex,fragmentShader:fragment,
    defines:{SHOT:id,LATE:+late,THIN:+thin,SPRAY:+(cfg.water>0),
             CENTER:(id===61?0:[51,52,82,85].includes(id)?-13:-12).toFixed(1),LAKE:(cfg.water||0).toFixed(2)},side:T.DoubleSide});
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2,960,540),mat);
 mesh.frustumCulled=false;mesh.renderOrder=-10;scene.add(mesh);
 if(id<80)groundcover(scene,id,pixels,depth.image.data,mask,uniforms);
 return uniforms;
}
