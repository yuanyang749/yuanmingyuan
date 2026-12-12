import json,shutil
from pathlib import Path
work=Path('work')
work.mkdir(exist_ok=True)
old=Path('../blender/work')
def write(name,content):
    (work/name).write_text(json.dumps(content,ensure_ascii=False,indent=1))
shots=json.loads((old/'shots.json').read_text())
for dst,src in {0:0,1:2,3:1,13:3,29:5,32:4,60:7}.items():
    for ext in ['png','z']:
        shutil.copyfile(old/f'final{src}.{ext}',work/f'{dst}.{ext}')
    write(f'{dst}.json',shots[src])
for file in ['three.core.js','three.module.js']:
    shutil.copyfile(Path('../node_modules/three/build')/file,work/file)
shutil.copyfile('../barge.mjs',work/'barge.mjs')
route=[]
now=0
metadata=[';FFMETADATA1','title=圆明三园 · 画中行','comment=清代园景艺术推演。鸟瞰图依据 Kallgan 的 Yuanmingyuan plan 简化改绘，增设地形建筑，地图部分 CC BY-SA 3.0。https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg  https://creativecommons.org/licenses/by-sa/3.0/']
for line in Path('route.tsv').read_text().splitlines():
    n,length,name,note=line.split('\t')
    i,duration=int(n),int(length)
    route.append(dict(id=i,name=name,note=note,duration=duration,start=now))
    caption={0:'圆明三园 · 总览',70:'转入长春园',71:'转入绮春园',52:'海晏堂 · 池畔',61:'涵秋馆 · 叠石喷泉'}.get(i,name)
    metadata+=['[CHAPTER]','TIMEBASE=1/1000',f'START={now*1000}',f'END={(now+duration)*1000}',f'title={caption}']
    now+=duration
assert len(route)==len(set(q['id'] for q in route))==71 and now==420
print('Shots',len(route),'length',now,'frames',now*24)
write('route.json',route)
write('events.json',{'cuts':[q['start'] for q in route[1:]]})
(work/'chapters.txt').write_text('\n'.join(metadata)+'\n')
(work/'sequence.txt').write_text(''.join("file '%d.mp4'\n"%q['id'] for q in route))
