// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
// Export the exact same outlet coordinates as the sculpted figures.
import fs from 'node:fs';
import {west} from '../../west.mjs';
const {group,jets}=west();
fs.writeFileSync('work/jets.json',JSON.stringify(jets));
for(const [i,name] of ['western','jets'].entries()){
  const g=group.children[i].geometry,indices=Uint32Array.from(g.index.array);
  const parts=[new Uint32Array([g.attributes.position.count,indices.length/3]),g.attributes.position.array,g.attributes.color.array,indices];
  fs.writeFileSync('work/'+name+'.bin',Buffer.concat(parts.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))));
}
