import argparse,json,shutil
from pathlib import Path

base=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--pages',type=Path,help='输出 GitHub Pages 静态页面和配图')
pages=parser.parse_args().pages
route=[]
start=0
for line in (base/'route.tsv').read_text().splitlines():
    i,length,name,note=line.split('\t')
    route.append(dict(id=int(i),name=name,note=note,duration=int(length),start=start))
    start+=int(length)
assert start==420
readings=dict(line.split('\t') for line in (base/'src/reading.tsv').read_text().splitlines())
assert len(route)==len(readings)==71
park='https://www.yuanmingyuanpark.cn/'
dpm='https://www.dpm.org.cn/'
album=['四十景图览','https://visualizingcultures.mit.edu/garden_perfect_brightness/ymy1_visnav01.html']
poems=['武英殿刻本',dpm+'ancient/hall/158709.html']
studies=['郭黛姮论四十景',park+'xs/ktsb/201611/t20161113_4171370.html']
history=['三园沿革',park+'xs/ktsb/201504/t20150420_4171353.html']
bronze=['西洋楼铜版画册',dpm+'collection/paint/228650.html']
fountains=['西洋楼水法',park+'xs/ktsb/202505/t20250506_4768240.html']
plan=['三园格局底图','https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg']
entry={
1:['正大光明殿',park+'ymyyj/yj016/201012/t20101226_229480.html'],
2:history,3:['九洲清晏',park+'ts/tgs/202511/t20251105_4792214.html'],
4:studies,5:history,6:history,9:studies,10:['御制诗文中的观鱼池',park+'ymwy/201808/t20180830_1533474.html'],
13:['水殿空间研究',dpm+'journal/246859.html'],14:studies,
20:['田字房发掘',park+'xw/202211/t20221107_4562127.html'],
29:['方壶胜境',park+'cgll/zyjd/ymy/fhjq/201101/t20110105_231470.html'],
32:['蓬岛瑶台',park+'ts/tgs/202608/t20260803_4824124.html'],
35:['图志 · 夹镜鸣琴',park+'xs/yjbg/202008/P020200803382569071850.pdf#page=57'],
39:['图志 · 曲院风荷',park+'xs/yjbg/202008/P020200803382569071850.pdf#page=115'],
42:['海岳开襟复原初探',park+'xs/ktsb/202406/t20240627_4658366.html'],
43:['含经堂与淳化轩',park+'ts/kww/202006/t20200610_4409256.html'],
47:['延清堂复原研究',park+'xs/yjbg/202403/t20240328_4646527.html'],
51:['海晏堂与十二生肖',park+'cgll/zyjd/ccy/201101/t20110105_231507.html'],
52:['海晏堂西面',dpm+'collection/paint/370850.html'],
63:['绮春园旧地名考辨',park+'xs/ktsb/202203/t20220331_4517711.html'],
64:['含晖楼图志',park+'xs/yjbg/202008/P020200803370589108407.pdf#page=168']}
entry[44]=entry[43]
sites={41:501,42:497,45:490,46:491,47:488,48:492,57:486,58:479,59:484,60:481,61:481,63:483,65:480}
def links(i):
    if i in [0,70,71]:return [history,plan]
    if i==1:return [album,entry[i],['正大光明匾考',dpm+'Uploads/File/2023/02/15/u63ec3acd177b7.pdf#page=9']]
    if i==3:return [album,entry[i],['前殿匾额档案','https://iqh.ruc.edu.cn/old/qdhjylyjzx/xszl/wxda/b28da7543d124b48957b833abbb765a3.htm']]
    if i in (51,52):return [entry[52],entry[51],['水法与集水盆','https://m.thepaper.cn/newsDetail_forward_25106980']]
    if i<=40:return [album,entry.get(i,poems)]
    if i in sites:
        return [['园方景点说明',park+'cgll/zyjd/'+('ccy' if i<57 else 'qcy')+'/201101/t20110105_231'+str(sites[i])+'.html'],entry.get(i,history)]
    if i<49:return [entry[i],history]
    if i<=56:return [bronze,entry.get(i,fountains)]
    return [history]+([entry[i]] if i in entry else [])
def stamp(t):return f'{t//60:02}:{t%60:02}'
rows=[]
for n,q in enumerate(route):
    i=q['id']
    q['time']=stamp(q['start'])
    q['chapter']=n
    q['guide']=readings[str(i)]
    q['group']=0 if n<=40 else 1 if n<=57 else 2
    q['links']=links(i)
    q['short']={51:'海晏堂 · 十二辰',52:'海晏堂 · 正午',61:'涵秋馆 · 叠石喷泉',0:'三园总览',70:'转入长春园',71:'转入绮春园'}.get(i,q['name'])
    if n in (0,41,58):
        title=['圆明园与四十景','长春园','绮春园'][q['group']]
        rows+=['',f'### {title}','','| 时间 | 景点 | 看片提示与取舍 | 对读 |','|---|---|---|---|']
    sources=' · '.join(f'[{title}]({url})' for title,url in q['links'])
    rows.append(f"| {q['time']} | {q['short']} | {q['guide']} | {sources} |")
html=(base/'src/guide.html').read_text().replace('ROUTE_DATA',json.dumps(route,ensure_ascii=False))
assets=base.parent/'public'
media=('Preview.jpg','Forty-Views.jpg','Changchun-Qichun.jpg','Tablets-Haiyantang.jpg')
if pages:
    pages.mkdir(parents=True,exist_ok=True)
    if assets.resolve()!=pages.resolve():
        for name in media:
            shutil.copyfile(assets/name,pages/name)
    output=pages/'index.html'
    quality='1080p'
    html=html.replace('src="MOVIE_FILE"', 'src="MOVIE_FILE?v=2"')
    links='<a href="MOVIE_FILE" download>下载全片 · 1080p</a>'
else:
    for name in media:
        html=html.replace('"'+name+'"','"../public/'+name+'"')
    output=base/'Guide.html'
    quality='4K'
    links='<a href="NOTES.md">逐景资料与制作说明</a><a href="MOVIE_FILE">4K 原片</a>'
    (base/'NOTES.md').write_text((base/'src/notes.md').read_text().replace('CHAPTER_TABLE','\n'.join(rows)))
output.write_text(html.replace('FILM_LINKS',links).replace('MOVIE_FILE',f'Yuanmingyuan-Grand-Tour-{quality}.mp4'))
