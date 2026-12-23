// 画面：node render.mjs build/plates --mode plate；加字：node render.mjs build/en --plates build/plates --lang en --mode text
// node render.mjs <outDir> [--from 0 --to 28 | --stills 1,2.5] [--scale 1] [--n 8] [--workers 4] [--step 1] [--lang zh|en]
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {fileURLToPath} from 'node:url';
const req=createRequire('/opt/node22/lib/node_modules/');const {chromium}=req('playwright');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),".."),a=process.argv.slice(2),o=(k,d)=>{const i=a.indexOf('--'+k);return i<0?d:a[i+1];};
const dir=path.resolve(a[0]);fs.mkdirSync(dir,{recursive:true});const MT={'.html':'text/html','.js':'text/javascript','.css':'text/css','.woff2':'font/woff2','.woff':'font/woff'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(root)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':MT[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(0,'127.0.0.1');
await new Promise(r=>srv.once('listening',r));
const FPS=24,st=o('stills'),step=+o('step',1);let jobs=[];
if(st)jobs=st.split(',').map(t=>({t:+t,f:`s_${(+t).toFixed(2).padStart(5,'0')}.jpg`}));else for(let i=Math.round(+o('from',0)*FPS);i<Math.round(+o('to',28)*FPS);i+=step)jobs.push({t:i/FPS,f:`f_${String(i).padStart(4,'0')}.jpg`});
jobs=jobs.filter(j=>st||!fs.existsSync(path.join(dir,j.f)));const T0=Date.now();let done=0;const total=jobs.length;
await Promise.all(Array.from({length:Math.min(+o('workers',4),jobs.length)},async()=>{
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--force-color-profile=srgb']});const p=await b.newPage();p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall|ReadPixels/.test(m.text())&&console.log('[page]',m.text().slice(0,900)));p.on('pageerror',e=>console.log('[err]',e.stack));p.setDefaultTimeout(0);
  await p.goto(`http://127.0.0.1:${srv.address().port}/newyear/index.html?scale=${o('scale',1)}&n=${o('n',8)}&lang=${o('lang','zh')}&mode=${o('mode','full')}`);await p.waitForFunction(()=>window.__ready,null,{timeout:90000});
  for(let j;(j=jobs.shift());){const u=o('plates')?await p.evaluate(async([t,u])=>{await window.__text(t,u);return window.__grab();},[j.t,'data:image/jpeg;base64,'+fs.readFileSync(path.join(o('plates'),j.f)).toString('base64')]):await p.evaluate(async t=>{await window.__seek(t);return window.__grab();},j.t);const tmp=path.join(dir,j.f+'.tmp');fs.writeFileSync(tmp,Buffer.from(u.split(',')[1],'base64'));fs.renameSync(tmp,path.join(dir,j.f));if(++done%24===0||st)console.log(`${done}/${total} ${j.f} ${((Date.now()-T0)/1000).toFixed(0)}s`);}
  await b.close();}));srv.close();console.log('done',done,((Date.now()-T0)/1000).toFixed(0)+'s');
