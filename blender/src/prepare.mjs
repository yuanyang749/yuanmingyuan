import fs from 'node:fs';

import {barge} from '../../barge.mjs';
fs.mkdirSync('work',{recursive:true});
const mapText=fs.readFileSync('../atlas.mjs','utf8');
const plan={};
for(const key of ['bounds','lakes','rivers','buildings']){
  plan[key]=JSON.parse(mapText.split('const '+key+'=')[1].split(';')[0]);
}
fs.writeFileSync('work/plan.json',JSON.stringify(plan));
function exportMesh(name,mesh){
  const g=mesh.geometry;
  const index=Uint32Array.from(g.index.array);
  const bytes=[new Uint32Array([g.attributes.position.count,index.length/3]),g.attributes.position.array,g.attributes.color.array,index];
  fs.writeFileSync('work/'+name+'.bin', Buffer.concat(bytes.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))));
}
// Keep adjacent, overlapping pool capstones on different planes in Cycles.
const facade=fs.readFileSync('../west.mjs','utf8').replace('sin(a),y,13-(7.65+r)','sin(a),y+.001*(k%2),13-(7.65+r)').replace('return {group,update}', 'return {group,jets}');
fs.writeFileSync('work/facade.mjs',facade);
const {west}=await import('../work/facade.mjs');
const {group,jets}=west();
fs.writeFileSync('work/jets.json',JSON.stringify(jets));
exportMesh('western',group.children[0]);exportMesh('jets',group.children[1]);
let boat;barge().traverse(m=>{if(m.isMesh)boat=m});
exportMesh('boat',boat);
