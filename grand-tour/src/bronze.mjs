// Extend the Haiyantang set at the water-clock end. All coordinates in this builder are Y up.
import fs from 'node:fs';
let facade=fs.readFileSync('../west.mjs','utf8')
 .replace('sin(a),y,13-(7.65+r)','sin(a),y+.001*(k%2),13-(7.65+r)')
 .replace('return {group,update}', 'return {group,jets}')
 .replace('SphereGeometry(1,10,7)','SphereGeometry(1,16,12)')
 .replace('CylinderGeometry(1,1,1,12)','CylinderGeometry(1,1,1,24)');
const sculpt=`
    const patina=0x5d4732,groove=0x372e28,trim=0x896c49,eye=0x1a1715;
    function oval(c,u,y,d,w,h,l){
      const p=local(u,y,d);
      stamp(ball,c,p.x,y,p.z,w,h,l,new T.Quaternion().setFromAxisAngle(up,rot));
    }
    function sweep(c,p,r){tube(c,p.map(q=>local(...q)),r,10)}
    oval(patina,0,1.71,.015,.441,.415,.405);
    oval(patina,0,2,.015,.331,.399,.288);
    oval(patina,0,2.23,-.041,.401,.173,.283);
    for(let j=-7;j<=7;j++){
      const a=j*.204,U=sin(a),D=cos(a);
      sweep(j%3?patina:bronze,[[.32*U,1.83,.31*D],[.4*U,1.61,.39*D],[.49*U,1.347,.43*D]],.054);
    }
    sweep(trim,[[-.232,2.36,.091],[-.097,2.19,.277],[.161,1.949,.276],[.284,1.83,.194]],.027);
    oval(patina,0,2.56,0,.28,.295,.27);
    const long=[1,4,6,7,10].includes(beast),small=[0,5,9].includes(beast);
    oval(patina,0,2.595,.183,small?.116:long?.154:.184,.14,.175);
    oval(groove,0,2.563,.333,beast===11?.174:.108,.067,.064);
    oval(trim,0,2.477,.261,.139,.052,.11);
    for(const v of [-1,1]){
      oval(patina,.243*v,1.67,.315,.243,.231,.263);
      oval(patina,.107*v,1.863,.415,.123,.098,.112);
      sweep(bronze,[[.315*v,2.211,-.02],[.441*v,1.91,.137],[.411*v,1.83,.273],[.197*v,1.87,.394]],.145);
      for(let j=0;j<3;j++)sweep(j===0?trim:patina,[[.355*v,2.233-j*.05,.002],[.527*v,1.91-j*.055,.156],[.388*v,1.94-j*.044,.424],[.234*v,1.97-j*.045,.468]],.033);
      oval(groove,.162*v,2.666,.201,.082,.061,.057);
      oval(trim,.162*v,2.665,.225,.062,.043,.036);
      oval(eye,.157*v,2.666,.246,.033,.034,.029);
      oval(eye,.055*v,2.575,.388,.021,.018,.012);
      sweep(patina,[[.056*v,2.69,.248],[.18*v,2.735,.186],[.245*v,2.72,.102]],.034);
      const ear=[.107,.078,.086,.352,.136,.02,.147,.084,.085,.037,.112,.131][beast];
      if(beast!==5){
        oval(bronze,.222*v,2.763+ear*.52,-.04,.088,.097+ear*.55,.052);
        oval(trim,.221*v,2.768+ear*.54,.001,.05,.066+ear*.46,.024);
      }
      if([1,4,7].includes(beast))sweep(trim,[[.181*v,2.763,-.001],[.369*v,2.894,-.105],[.393*v,3.042,-.196],[.31*v,3.108,-.256]],.045);
      if([2,4,6].includes(beast))for(let k=0;k<6;k++){
        sweep(k%2?patina:bronze,[[.04*v,2.859,-.011-k*.026],[.255*v,2.802-k*.06,-.14],[.301*v,2.686-k*.074,-.213]],.033);
      }
    }
    if(beast===9)for(let j=0;j<5;j++)oval(trim,0,2.868,.153-.077*j,.035,.1-.012*j,.059);
    for(let j=0;j<13;j++){
      const a=(j-6)*.216;
      oval(j%3?trim:bronze,.3*sin(a),2.302-.226*cos(a),.306*cos(a),.027,.028,.026);
    }
`;
facade=facade.slice(0,facade.indexOf('    stamp(taper,bronze,x,1.79'))+sculpt+facade.slice(facade.indexOf('    jet(local(0,2.52'));
facade=facade.replace('// Pool and perimeter mouldings',`
  // Carved panel borders, mouldings and the low relief behind the shell.
  for(let level=0;level<3;level++) {
    const w=2.55-.15*level, z=5.154+.07*level;
    for(const s of [-1,1]) {
      box(level===1?stone:white,s*w,3.35,z,.114,3.61-.21*level,.151)
      box(level===1?stone:white,0,3.35+s*(1.79-.105*level),z,2*w,.105,.108)
    }
  }
  for(const side of [-1,1]){
    for(let j=0;j<4;j++){
      const d=side*(j*.426+.79), y=3.74-.27*j;
      tube(cream,[V(0,4.42,5.36),V(d*.54,y-.46,5.26),V(d,y,5.25),V(d*1.02,y+.256,5.25),V(d*.91,y+.19,5.25)],.064);
      orb(white,d,y+.19,5.23,.105);
    }
  }
  for(let j=0;j<24;j++){
     const a=PI*j/12;
     orb(cream,.621*sin(a),4.07+.608*cos(a),5.209,.098,.108,.136)
  }
  orb(ochre,0,4.19,5.237,.52,.536,.185);
  orb(cream,0,4.22,5.327,.381,.412,.178);
  // Pool and perimeter mouldings`);
fs.writeFileSync('work/facade.mjs',facade);
const {west}=await import('../work/facade.mjs');
const {group,jets}=west();
fs.writeFileSync('work/jets.json',JSON.stringify(jets));
for(const [i,name] of ['western','jets'].entries()){
  const g=group.children[i].geometry,indices=Uint32Array.from(g.index.array);
  const parts=[new Uint32Array([g.attributes.position.count,indices.length/3]),g.attributes.position.array,g.attributes.color.array,indices];
  fs.writeFileSync('work/'+name+'.bin',Buffer.concat(parts.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))));
}
