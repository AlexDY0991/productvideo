const { chromium } = require('playwright');
(async()=>{
 const b=await chromium.launch({args:['--allow-file-access-from-files']});
 const S='/tmp/claude-0/s/956474375747/scratchpad';
 for (const l of ['en','cn']){
  const p=await b.newPage({viewport:{width:864,height:1152},deviceScaleFactor:2});
  await p.goto('file://'+S+'/build/'+l+'.html',{waitUntil:'networkidle'});
  await p.evaluate(()=>document.fonts.ready);
  const f=await p.evaluate(()=>[...document.fonts].filter(x=>x.status=='loaded').map(x=>x.family+x.weight).join(','));
  console.log(l,f.slice(0,200));
  await p.screenshot({path:S+'/build/'+l+'.png'});
 }
 await b.close();
})();
