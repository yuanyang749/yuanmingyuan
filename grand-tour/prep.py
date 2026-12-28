# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
import json,shutil
from pathlib import Path
work=Path('work')
work.mkdir(exist_ok=True)
old=Path('../blender/work')
def write(name,content):
    (work/name).write_text(json.dumps(content,ensure_ascii=False,indent=1))
if (old/'final0.png').exists():
    for ext in ['png','z']:
        shutil.copyfile(old/f'final0.{ext}',work/f'0.{ext}')
    write('0.json',json.loads((old/'shots.json').read_text())[0])
for file in ['three.core.js','three.module.js']:
    shutil.copyfile(Path('../node_modules/three/build')/file,work/file)
shutil.copyfile('../barge.mjs',work/'barge.mjs')
# In-chapter cuts: local frame, view ID, transition, camera motion.
inserts={
    0:[[0,80,0,2],[74,0,0,0]],
    1:[[0,1,1,1],[87,81,1,1]],
    3:[[0,3,2,3],[94,83,3,7]],
    23:[[0,90,5,4],[63,23,1,5]],
    29:[[0,29,0,5],[106,89,3,2]],
    51:[[0,52,7,2],[98,82,1,1]],
    52:[[0,85,3,4],[64,51,5,5]]
}
route=[]
now=0
metadata=[';FFMETADATA1','title=圆明三园 · 画中行 | 全园宣传片','comment=清代园景艺术推演。鸟瞰图依据 Kallgan 的 Yuanmingyuan plan 简化改绘，增设地形建筑，地图部分 CC BY-SA 3.0。https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg  https://creativecommons.org/licenses/by-sa/3.0/']
for line in Path('route.tsv').read_text().splitlines():
    n,length,name,note=line.split('\t')
    i,duration=int(n),int(length)
    route.append(dict(id=i,name=name,note=note,duration=duration,start=now,views=inserts.get(i,[[0,i]])))
    caption={0:'圆明三园 · 总览',70:'转入长春园',71:'转入绮春园',51:'海晏堂 · 十二辰',52:'海晏堂 · 正午',61:'涵秋馆 · 叠石喷泉'}.get(i,name)
    metadata+=['[CHAPTER]','TIMEBASE=1/1000',f'START={now*1000}',f'END={(now+duration)*1000}',f'title={caption}']
    now+=duration
assert len(route)==len(set(q['id'] for q in route))==71 and now==420
print('Shots',len(route),'length',now,'frames',now*24)
write('route.json',route)
write('events.json',{'cuts':[q['start']+u[0]/24 for q in route for u in q['views']][1:]})
(work/'chapters.txt').write_text('\n'.join(metadata)+'\n')
(work/'sequence.txt').write_text(''.join("file '%d.mp4'\n"%q['id'] for q in route))
