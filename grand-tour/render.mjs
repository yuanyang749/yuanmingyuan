// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: GPL-3.0-or-later
import {chromium} from 'playwright-core';
import {createServer} from 'node:http';
import {once} from 'node:events';
import fs from 'node:fs';
import path from 'node:path';
import {pipeline} from 'node:stream/promises';
import {spawnSync} from 'node:child_process';

const [mode='proof',ids='0',width=1280,positions='0.5']=process.argv.slice(2);
const encode=mode==='render', W=encode?3840:+width;
fs.mkdirSync('work',{recursive:true});
const server=createServer(async (req,res)=>{
 const key=req.url.slice(1);
 if (req.method==='POST' && /^work\/[0-9]+(-[0-9.]+\.jpg|\.h264)$/.test(key)){
   await pipeline(req, fs.createWriteStream(key,{flags:key.endsWith('.jpg')?'w':'a'}));
   return res.end('ok');
 }
 const file=path.resolve(key||'index.html');
 if(!file.startsWith(process.cwd()+'/')||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);return res.end()}
 res.setHeader('content-type',file.endsWith('.html')?'text/html':'text/javascript');
 fs.createReadStream(file).pipe(res);
});
server.listen(0,'127.0.0.1');await once(server,'listening');
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-dev-shm-usage']});
try{
 for(const id of ids.split(',').map(Number)){
   const page=await browser.newPage({viewport:{width:960,height:540}});
   let shaderError;
   page.on('console',m=>{
     if(m.type()!=='debug') console.log(m.text());
     if(m.type()==='error'&&/SHADER|WebGLProgram|context lost/i.test(m.text()))shaderError=m.text();
   });
   page.on('pageerror',e=>console.error(e));
   await page.goto('http://127.0.0.1:'+server.address().port+'/');
   const dest='work/'+id;
   if(encode) fs.writeFileSync(dest+'.h264','');
   await page.evaluate(async ({id,W,encode,positions,dest})=>{
    const {make}=await import('./film.mjs');
    const {draw,canvas,duration}=await make(id,W);
    async function post(data,file) {
      if(!(await fetch('/'+dest+file,{method:'POST',body:data})).ok)throw Error('write failed');
    }
    if(!encode){
      for(let k of positions.split(',')) {
        draw(duration*(+k));
        const img=await new Promise(r=>canvas.toBlob(r,'image/jpeg',.96));
        await post(img,'-'+k+'.jpg');
      }
      return;
    }
    let fault,parts=[],writing=Promise.resolve();
    function send(){
      if(!parts.length)return;
      const blob=new Blob(parts); parts=[];
      writing=writing.then(()=>post(blob,'.h264'));
    }
    const encoder=new VideoEncoder({output:c=>{
      const a=new Uint8Array(c.byteLength);c.copyTo(a);parts.push(a);
      if(parts.length>=20)send();
    },error:e=>{fault=e}});
    encoder.configure({codec:'avc1.640033',width:W,height:W*9/16,bitrate:39000000,
      framerate:24,avc:{format:'annexb'},hardwareAcceleration:'prefer-hardware',latencyMode:'realtime'});
    const start=performance.now();
    for(let i=0;i<duration*24;i++){
      if(fault)throw fault;
      draw(i/24);
      const frame=new VideoFrame(canvas,{timestamp:Math.round(i*1e6/24),duration:41667});
      encoder.encode(frame,{keyFrame:i%48===0});frame.close();
      while(encoder.encodeQueueSize>5&&!fault)await new Promise(r=>setTimeout(r,5));
      if(i%24===23)console.log('Shot',id, i+1,'/',duration*24,'frames',((performance.now()-start)/1000).toFixed(1)+'s');
    }
    await encoder.flush();encoder.close();send();await writing;
   },{id,W,encode,positions,dest});
   await page.close();
   if(shaderError)throw Error(shaderError);
   if(encode){
     const r=spawnSync('ffmpeg',['-loglevel','error','-y','-r','24','-i',dest+'.h264','-c','copy','-video_track_timescale','24000',dest+'.mp4'],{stdio:'inherit'});
     if(r.status)throw Error('ffmpeg failed');
     fs.unlinkSync(dest+'.h264');
   }
 }
}finally{await browser.close();server.closeAllConnections();server.close()}
