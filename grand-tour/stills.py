# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Decode the delivered edit for the chapter index and review sheets."""
import json,subprocess
from pathlib import Path
film="Yuanmingyuan-Grand-Tour-4K.mp4"
route=json.loads(Path('work/route.json').read_text())
tiles=Path('work/tiles')
tiles.mkdir(exist_ok=True)
Path('stills').mkdir(exist_ok=True)
def run(*params):
    subprocess.run(['ffmpeg','-v','error','-y','-threads','3',*params],check=True)
def still(sec,out,scale=None):
    run('-ss',str(sec),'-i',film,'-frames:v','1',*(['-vf',f'scale={scale}:-2:flags=lanczos'] if scale else []),'-q:v','2',str(out))
for sec,out,width in [(184,'thumbnail.png',1920),(184,'Preview.jpg',1440),(181,'stills/31 平湖秋月.png',None),(313,'stills/51 海晏堂.png',None),(321,'stills/52 海晏堂池畔.png',None),(409,'stills/61 涵秋馆.png',None),(202,'stills/34 别有洞天.png',None),(172,'stills/29 方壶胜境.png',None),(89,'stills/14 武陵春色.png',None),(5,'stills/00 圆明三园.png',None)]:
    still(sec,out,width)
print('Stills ready',flush=True)
for n,q in enumerate(route):
    still(q['start']+2,tiles/f'{n:02}.jpg',576)
    if n in (20,40,57,70):print(n,flush=True)
for a,b,cols,rows,name in [(1,40,5,8,'Forty-Views'),(41,70,5,6,'Changchun-Qichun')]:
    run('-start_number',str(a),'-i',str(tiles/'%02d.jpg'),'-vf',f'tile={cols}x{rows}:margin=5:padding=5:color=0x142627','-frames:v','1','-q:v','2',name+'.jpg')
    run('-i',name+'.jpg','-vf','scale=1550:-2','-q:v','2','work/'+name+'-proof.jpg')
run('-skip_frame','nokey','-i',film,'-vf','setpts=N/FRAME_RATE/TB,scale=192:108,tile=16x16:padding=1:color=0x12201a','-frames:v','1','contact_sheet.png')
run('-i','contact_sheet.png','-vf','scale=1520:-2','-q:v','2','work/contact.jpg')
print('Sheets ready',flush=True)
