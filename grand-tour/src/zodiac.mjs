// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
// The 12 figures stand on either side of the shell. u, height, d are local
// coordinates in metres. d points from the neck toward the receiving vessel.
import * as T from 'three';
const {cos,sin,PI,sqrt}=Math, tau=2*PI;
export function zodiac(n,local,rot,stamp,ball){
 const copper=0x79583d, worn=0x936e4c, dark=0x553e2e, rim=0xb48d5c, recess=0x231811, cloth=0x574839;
 const q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),rot);
 function egg(c,u,y,d,w,h,l,roll=0,tilt=0){
    let p=local(u,y,d);
    stamp(ball,c,p.x,y,p.z,w,h,l,q.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(tilt,0,roll))));
 }
 function skin(c,m,k,pos){
    const vs=[],ix=[];
    for(let i=0;i<=m;i++)for(let j=0;j<k;j++){
      vs.push(...pos(i/m,tau*j/k,i).toArray());
      if(i===0)continue;
      let a=(i-1)*k+j,b=(i-1)*k+(j+1)%k;
      ix.push(a,b,a+k,b,b+k,a+k);
    }
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vs,3));
    g.setIndex(ix);g.computeVertexNormals();stamp(g,c);
 }
 // Cross-sections [height, depth offset, half width, half length].
 function loft(c,profile,fold=0,axial=false){
   let path=new T.CatmullRomCurve3(profile.map(([y,d,w])=>new T.Vector3(w,y,d)),false,'catmullrom',.38);
   let depth=new T.CatmullRomCurve3(profile.map(([y,d,w,h])=>new T.Vector3(h,y,d)),false,'catmullrom',.38);
   skin(c,profile.length*3,40,(t,a)=>{
     const {x:w,y,z:d}=path.getPoint(t),h=depth.getPoint(t).x;
     const f=1+fold*(1-t)*cos(17*a+.96*t+.44*sin(a*7));
     return axial?local(w*sin(a),y-h*cos(a),d):local(w*sin(a)*f,y,d+h*cos(a)*f);
   });
 }
 function stroke(c,p,r,end=r,steps=14,detail=8){
   const curve=new T.CatmullRomCurve3(p.map(v=>local(...v))),b=curve.computeFrenetFrames(steps,false);
   skin(c,steps,detail,(t,a,i)=>{
     let radius=end===0?r*Math.pow(1-t,.67):r+(end-r)*t;
     return curve.getPointAt(t).addScaledVector(b.normals[i],cos(a)*radius).addScaledVector(b.binormals[i],sin(a)*radius);
   });
 }
 const dragon=n===4,horse=n===6,ox=n===1,tiger=n===2,goat=n===7,boar=n===11,dog=n===10,rat=n===0,hare=n===3,cock=n===9,monkey=n===8,snake=n===5;
 const lip=[.316,.424,.376,.325,.529,.348,.607,.388,.293,.378,.433,.424][n];
 const mouth=horse?2.418:dragon?2.535:2.505;
 // Seated robe, crossed lapels, incised hem, gathered sleeves, folded hands.
 loft(cloth,[[1.29,.035,.45,.37],[1.32,.064,.496,.45],[1.36,.061,.505,.447],[1.61,.034,.452,.412],[1.88,0,.335,.294],[2.06,0,.367,.291],[2.192,-.028,.41,.271],[2.253,-.043,.39,.252],[2.316,-.04,.254,.232],[2.323,-.038,.091,.124]],.084);
 for(let i=0;i<3;i++)loft(i===1?worn:dark,[[2.254+i*.026,-.03,.264,.243],[2.274+i*.026,-.03,.274,.254],[2.28+i*.026,-.03,.258,.249]]);
 for(const s of [-1,1]){
    egg(cloth,.246*s,1.604,.27,.236,.192,.293);
    for(let j=0;j<4;j++)stroke(j===0?dark:cloth,[[.419*s,1.497-j*.039,.428],[.317*s,1.611-j*.051,.555],[.152*s,1.488-j*.034,.516],[.071*s,1.348,.435]],.018,.009);
    stroke(cloth,[[.296*s,2.147,0],[.423*s,1.979,.128],[.389*s,1.901,.277],[.193*s,1.938,.41]],.157,.144);
    for(let j=0;j<5;j++)stroke(j===0?copper:cloth,[[.374*s,2.255-j*.038,.036],[.544*s,1.992-j*.027,.118],[.441*s,1.84-j*.017,.319],[.232*s,1.839+j*.036,.447+j*.032]],.022,.008);
    egg(dark,s*.181,1.953,.399,.048,.155,.153,s*.19);
    egg(cloth,s*.155,1.952,.406,.032,.145,.148,.19*s);
    egg(copper,.079*s,1.972+.019*s,.458,.104,.074,.074);
    for(let j=0;j<4;j++)egg(copper,.043*s,1.948+.026*j+.018*s,.516,.076,.017,.024,-s*.23);
    stroke(dark,[[.215*s,2.315,.114],[.118*s,2.239,.225],[0,2.142,.295],[-s*.268,1.931,.211]],.029,.019);
    stroke(worn,[[.208*s,2.312,.122],[.117*s,2.257,.239],[0,2.16,.313],[-s*.258,1.95,.226]],.011,.007);
 }
 // A continuous neck and skull, each species has a different silhouette.
 const w=dragon?.306:ox?.309:horse?.215:snake?.154:tiger?.304:rat?.199:cock?.18:hare?.203:.246;
 const crown=horse?2.954:dragon?2.916:snake?2.735:2.832;
 loft(copper,[[2.242,-.025,.181,.146],[2.317,-.023,.216,.207],[2.411,-.046,horse?.161:.2,.201],[2.513,-.018,.89*w,.239],[2.625,.008,w,.244],[crown-.081,-.034,.87*w,.213],[crown-.027,-.056,.61*w,.151],[crown,-.053,.014,.014]]);
 const width=dragon?.178:horse?.138:ox?.186:rat?.054:cock?.054:tiger?.172:boar?.149:.112;
 const snout=dragon?.122:horse?.113:ox?.153:cock?.059:.096;
 // Blend facial planes into the muzzle, then indent both nares in its surface.
 const upper=[[2.628,.025,w*.82,.148],[2.627,.141,w*.822,.153],
   [mouth+snout*1.19,lip*.628,width*(horse?.847:.90),snout*1.08],
   [mouth+snout*.976,lip*.866,width,snout],[mouth+snout*.97,lip*.963,width*1.031,snout*.91],
   [mouth+snout*.925,lip*1.047,width*.864,snout*.789],[mouth+snout*.89,lip*1.119,width*.37,snout*.437],
   [mouth+snout*.87,lip*1.123,.001,.001]];
 const span=new T.CatmullRomCurve3(upper.map(([y,d,w])=>new T.Vector3(w,y,d)),false,'catmullrom',.43);
 const thick=new T.CatmullRomCurve3(upper.map(([y,d,w,h])=>new T.Vector3(h,y,d)),false,'catmullrom',.43);
 const fine=dragon||horse;
 skin(copper,fine?98:36,fine?120:54,(t,a)=>{
   let {x:w,y,z:d}=span.getPoint(t),h=thick.getPoint(t).x;
   const dx=(t-.709)/(boar?.084:.102),da=(Math.abs(a-PI)-1.207)/(horse?.373:.328);
   let radius=sqrt(dx*dx+da*da);
   let p=(cock?0:.139*Math.exp(-17*(radius-1.02)**2)-.47*Math.exp(-2.3*radius**2));
   return local(w*sin(a)*(1+p),y-h*cos(a)*(1+p),d+.14*p);
 });
 egg(recess,0,mouth,lip*.482,width*.848,.061,lip*.452);
 loft(copper,[[2.481,.051,.157,.112],[mouth-.072,lip*.448,width*.976,.079],[mouth-.071,lip*.87,width*.904,.044],[mouth-.057,lip*1.011,width*.71,.032],[mouth-.049,lip*1.069,.001,.001]],0,true);
 for(const s of [-1,1]){
    if(fine){
      stroke(worn,[[.021*s,mouth+.022,lip*1.083],[width*.61*s,mouth+.016,lip*1.049],[width*.848*s,mouth+.022,lip*.848],[.104*s,mouth+.044,lip*.551]],.009,.002);
      for(let j=0;j<7;j++)stroke(copper,[[s*.041,mouth-.094,lip*.961-j*.008],[s*.132,mouth-.089,lip*.811-j*.037],[s*.174,2.453+j*.006,.109],[s*.168,2.496+j*.006,.046]],.004,.001);
    }
    const e=w*(horse?.797:dragon?.748:.641),y=horse?2.713:dragon?2.761:snake?2.677:2.684,d=horse?.089:dragon?.134:.163;
    const R=horse?.042:dragon?.064:rat?.031:.043;
    egg(dark,e*s,y,d,1.391*R,1.23*R,1.157*R);
    egg(dragon?rim:worn,e*s,y,d+.018,1.09*R,.955*R,R);
    if(!dragon)egg(dark,(e+.21*R)*s,y+.004,d+.876*R,.49*R,.48*R,.289*R);
    stroke(copper,[[.48*s*e,y-.012,d+.042],[.88*s*e,y+1.32*R,d+.037],[1.22*s*e,y+.91*R,d+.022],[1.417*s*e,y+.031,d-.103]],R*.49,0);
    stroke(copper,[[.71*s*e,y-.02,d+.051],[1.011*s*e,y-1.021*R,d+.044],[1.31*s*e,y-.029,d-.027]],.013,.004);
    if(!snake&&!cock){
       const base=w*.707;
       if(rat||monkey||tiger){
          egg(copper,s*base,2.813,-.071,rat?.105:.083,rat?.111:.088,.049);
          egg(dark,s*base,2.813,-.045,rat?.081:.067,rat?.085:.061,.029);
       }else{
         const L=hare?.412:horse?.23:dog?.168:.1;
         const X=hare?.064:horse?.042:dog?.068:dragon?.256:.159;
         const rise=crown-.086;
         egg(copper,s*(base+X*.47),rise+L*.453,-.089,.078,.713*Math.hypot(X,L),.051,-s*Math.atan2(X,L));
         egg(dark,s*(base+X*.5),rise+L*.451,-.049,.051,.57*Math.hypot(X,L),.022,-s*Math.atan2(X,L));
       }
    }
    if(ox)stroke(worn,[[.191*s,2.777,-.074],[.379*s,2.804,-.112],[.521*s,2.914,-.142],[.516*s,3.054,-.164]],.081,0);
    if(goat)stroke(copper,[[s*.151,2.79,-.012],[s*.241,2.964,-.16],[s*.252,2.935,-.35],[s*.242,2.739,-.316],[s*.201,2.741,-.239]],.073,0);
    if(boar)stroke(rim,[[.12*s,2.406,.323],[.176*s,2.501,.414],[.181*s,2.601,.42]],.028,0);
    if(tiger)for(let k=0;k<4;k++)stroke(dark,[[s*.205,2.768-k*.053,-.152],[s*.312,2.691-k*.046,.022],[s*.241,2.638-k*.046,.159]],.021,0);
    if(snake){
      egg(copper,s*.157,2.549,-.089,.128,.216,.093,-s*.381);
      for(let j=0;j<4;j++)stroke(worn,[[s*.178,2.603-j*.038,.035],[s*.251,2.631-j*.039,-.013],[s*.268,2.659-j*.039,-.041]],.007,.001);
    }
    if(dragon){
      // Rolled eyelids, brow scrolls, forehead scales and whisker follicles.
      for(let j=0;j<3;j++){
        stroke(j?copper:worn,[[s*.031,2.781,.203],[s*.149,2.817+j*.017,.203],[s*.228,2.833+j*.014,.176],[s*.32,2.805+j*.018,.098],[s*.352,2.857+j*.014,-.042]],.022-j*.003,.001,27);
        stroke(copper,[[s*.17,2.704-j*.013,.201],[s*.249,2.689-.014*j,.17],[s*.295,2.694-.017*j,.112],[s*.321,2.731-.014*j,.059]],.008,.002);
      }
      for(let j=0;j<8;j++)for(let k=0;k<4;k++){
        let a=(k+.44+.38*(j%2))*.221,z=2.63-.042*j;
        let rd=.209+.088*Math.min(1,Math.max(0,(z-2.39)/.191));
        function arc(a,t){return [s*rd*cos(a),z+t,(z<2.47?-.035:0)+.23*sin(a)];}
        stroke(worn,[arc(a-.12,.01),arc(a-.102,-.011),arc(a,-.02),arc(a+.102,-.011),arc(a+.12,.01)],.004,.0035,12);
      }
      for(let k=0;k<5;k++)for(let j=0;j<4;j++){
        let a=.031*((k-.372)+.49*(j%2)),y=2.822-.019*j-1.75*a*a,d=.174+.0195*j;
        stroke(copper,[[s*(a-.016),y+.013,d-.005],[s*a,y-.006,d+.006],[s*(a+.016),y+.009,d-.009]],.005,.004,9);
      }
      // Sweep the antlers out of the cranium; grow the two branches from each root.
      stroke(worn,[[s*.193,2.832,-.071],[s*.283,2.989,-.135],[s*.307,3.143,-.225],[s*.421,3.238,-.355]],.065,0,24,14);
      stroke(copper,[[s*.291,3.023,-.169],[s*.412,3.11,-.153],[s*.46,3.217,-.141]],.039,0);
      stroke(worn,[[s*.313,3.141,-.22],[s*.276,3.226,-.211],[s*.273,3.319,-.231]],.026,0);
      for(let j=0;j<8;j++)stroke(j%3?copper:worn,[[s*.169,2.797-.052*j,-.01],[s*(.341-.01*j),2.819-.055*j,-.133],[s*(.425-.014*j),2.906-.076*j,-.308],[s*(.47-.019*j),2.98-.108*j,-.399]],.068,.0,20,10);
      stroke(copper,[[.128*s,2.665,.475],[.302*s,2.628,.381],[.534*s,2.718,.24],[.719*s,2.832,.176],[.839*s,2.772,.216],[.853*s,2.667,.371]],.019,.001,53,12);
      stroke(worn,[[s*.125,2.561,.47],[s*.124,2.511,.491],[s*.113,2.456,.499]],.021,0);
      for(let j=0;j<10;j++){
         const u=s*(.046+.011*j);
         stroke(j%4?worn:copper,[[u,2.453,.424],[u*1.135,2.357,.448],[u*1.33,2.227-j*.003,.407],[u*1.49,2.188-.007*j,.44]],.012,0,18);
      }
      for(let j=0;j<4;j++)egg(worn,s*(.014+j*.026),2.504,.54-j*j*.002,.014,.023,.015);
      for(let j=0;j<6;j++)stroke(j%3?copper:worn,[[s*(.012+.02*j),2.797,.174],[s*(.016+.022*j),2.898,.098],[s*(.016+.028*j),2.912-j*.005,-.114],[s*(.074+.023*j),2.836,-.212]],.017,.007);
      for(let row=0;row<4;row++)for(let col=2;col<5;col++){
        const v=row*.047,theta=.777+.21*col+(row%2)*.098;
        function scale(k,z){
          let A=theta+k*.104,H=2.654-v+z;
          let radius=.256+.040*Math.min(1,Math.max(0,(H-2.5)*7));
          return [s*(radius+.008)*sin(A),H,-.013+.241*cos(A)];
        }
        stroke(worn,[scale(-1,.016),scale(0,-.021),scale(1,.016)],.005,.002,7,6);
      }
    }
    if(horse){
       for(let j=0;j<8;j++)stroke(j%3?copper:worn,[[s*(.051+.009*j),2.903,.062],[s*(.057+.012*j),2.835,.14],[s*(.111+.006*j),2.763,.149]],.004,.001);
       egg(copper,s*.142,2.559,.016,.087,.119,.127,.14*s);
       for(let k=0;k<19;k++){
         let x=s*(.009+.007*k),h=k*.009;
         stroke(k%4?copper:worn,[[x,2.905,.011],[x*1.111,2.972-.29*h,-.096],[x*1.373,2.881-h,-.257],[x*1.439,2.66-h,-.286],[x*1.528,2.468-h,-.195]],.021,.003,26);
       }
       for(let k=0;k<8;k++){
         let x=s*(.006+.007*k);
         stroke(k%3?copper:worn,[[x,2.928,-.029],[x*1.17,2.921,.112],[x*1.361+.019,2.862,.182],[x*1.337+.041,2.779+k*.009,.246]],.012,.001,18);
       }
    }
 }
 if(cock){
   for(let j=0;j<6;j++)egg(copper,0,2.862,.128-.06*j,.058,.188-.018*j,.076);
   egg(copper,0,2.398,.226,.061,.124,.083);
 }
 if(goat)stroke(copper,[[0,2.469,.185],[0,2.384,.283],[0,2.273,.319]],.082,0);
 return {lip,mouth};
}
