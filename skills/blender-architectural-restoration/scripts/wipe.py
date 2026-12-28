# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: MIT
"""Compare two aligned renders. Python 3 and FFmpeg with libx264."""
import argparse,base64,mimetypes,subprocess
from pathlib import Path
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('before',type=Path)
cli.add_argument('after',type=Path)
cli.add_argument('folder',type=Path)
args=cli.parse_args()
args.folder.mkdir(exist_ok=True,parents=True)
images=[args.before,args.after]
def size(p):
 return subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(p)],text=True).strip()
a,b=size(images[0]),size(images[1])
if a!=b:cli.error('先统一画幅、尺寸和相机，再比较。')
def uri(p):
 mime=mimetypes.guess_type(p.name)[0]
 if mime not in ('image/png','image/jpeg','image/webp'):cli.error('请使用 PNG、JPEG 或 WebP')
 return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
html='''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>精修对照</title>
<style>body{max-width:1200px;margin:4vw auto;background:#162424;color:#ffe6bc;font:18px system-ui}figure{position:relative;margin:0}img{width:100%;display:block}#old{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}i{position:absolute;top:0;bottom:0;left:50%;width:2px;background:#ffe6bc}input{width:100%;accent-color:#edc080;margin:18px 0}</style>
<figure><img alt="精修" src="AFTER"><img id="old" alt="初版" src="BEFORE"><i></i></figure>
<input type="range" aria-label="初版占比" value="50"><span style="float:right">精修版</span>初版
<script>const bar=document.querySelector("input"),fig=document.querySelector("figure")
bar.oninput=()=>{document.querySelector("#old").style.clipPath="inset(0 "+(100-bar.value)+"% 0 0)";document.querySelector("i").style.left=bar.value+"%"}
fig.style.touchAction="pan-y";fig.onpointerdown=e=>{fig.setPointerCapture(e.pointerId);fig.onpointermove(e)}
fig.onpointermove=e=>{if(fig.hasPointerCapture(e.pointerId)){bar.value=100*(e.clientX-fig.getBoundingClientRect().left)/fig.clientWidth;bar.oninput()}}</script></html>'''
web=args.folder/'index.html'
if web.exists() or (args.folder/'wipe.mp4').exists():cli.error('请选择新输出目录')
content=html.replace('AFTER',uri(images[1])).replace('BEFORE',uri(images[0]))
cmd=['ffmpeg','-v','error','-n']
for p in images:cmd+=['-loop','1','-framerate','24','-i',str(p)]
cut='W*(0.5+0.46*sin(PI*T/3))'
fx="scale=1280:-2,format=gbrp"
filters=f"[0:v]{fx}[a];[1:v]{fx}[b];[a][b]blend=all_expr='if(lt(abs(X-{cut}),2),245,if(lt(X,{cut}),A,B))',format=yuv420p"
subprocess.run(cmd+['-filter_complex',filters,'-frames:v','144','-c:v','libx264','-crf','17','-movflags','+faststart',str(args.folder/'wipe.mp4')],check=True)
web.write_text(content,encoding='utf8')
