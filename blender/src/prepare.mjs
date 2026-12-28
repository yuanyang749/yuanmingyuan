// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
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
let boat;barge().traverse(m=>{if(m.isMesh)boat=m});
exportMesh('boat',boat);
