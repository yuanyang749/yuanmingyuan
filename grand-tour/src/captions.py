# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import json

out=Path('narration')
out.mkdir(exist_ok=True)
def cues():
    route=json.loads(Path('work/route.json').read_text())
    script=Path('src/narrative.tsv').read_text().splitlines()
    assert len(script)==sum(len(q['views']) for q in route)==78
    n=0
    for q in route:
        frames=[view[0] for view in q['views']]+[q['duration']*24]
        for start,end in zip(frames,frames[1:]):
            i,z,e=script[n].split('\t')
            n+=1
            assert int(i)==n
            a=q['start']+round((start+3)/24,3)
            b=q['start']+round((end-6)/24,3)
            if n==len(script): b-=81/24  # Leave the closing shot to the music.
            yield n,a,b,{'zh':z,'en':e}

def stamp(t,ass=False):
    unit=100 if ass else 1000
    m,r=divmod(round(t*unit),60*unit)
    s,frac=divmod(r,unit)
    return f'0:{m:02}:{s:02}.{frac:02}' if ass else f'00:{m:02}:{s:02},{frac:03}'

header=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: ZH,Songti SC,47,&H00EFFFFF,&H00FFFFFF,&H7311130B,&H73040605,-1,0,0,0,100,100,1,0,1,1.5,2.2,1,110,110,121,1
Style: EN,Georgia,40,&H00BBE3F7,&H00FFFFFF,&H77090C07,&H65080602,0,0,0,0,100,100,0,0,1,1.1,2.1,1,111,100,68,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""
veil=r'{\an7\pos(0,0)\1c&H0F1106&\1a&H39&\bord0\shad0\blur94\p1\fad(180,220)}m -300 861 l 832 861 b 1210 861 1240 1040 1300 1310 l -300 1310'
def captions():
    ass=[header]
    subs={'zh-Hans':[],'en':[],'zh-en':[]}
    for i,start,end,txt in cues():
        z,e=txt['zh'],txt['en']
        end=min(end,start+6.15)
        span=f'{stamp(start,True)},{stamp(end,True)}'
        ass.append(f'Dialogue: 0,{span},ZH,,0,0,0,,{veil}')
        for style,t in [('ZH',z),('EN',e.replace('田',r'{\fnSongti SC\fs36}田{\rEN}'))]:
            ass.append(f'Dialogue: 1,{span},{style},,0,0,0,,{{\\fad(120,160)}}{t}')
        for track,t in zip(subs,[z,e,z+'\n'+e]):
            subs[track].append(f'{i}\n{stamp(start)} --> {stamp(end)}\n{t}\n')
    for track,lines in subs.items():
        (out/f'Guide.{track}.srt').write_text('\n'.join(lines),encoding='utf-8-sig')
    (out/'Guide.zh-en.ass').write_text('\n'.join(ass)+'\n',encoding='utf-8-sig')
if __name__=='__main__':captions()
