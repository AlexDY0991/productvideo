const { chromium } = require('playwright');
(async()=>{
 const b=await chromium.launch({args:['--allow-file-access-from-files']});
 const S='/tmp/claude-0/s/956474375747/scratchpad/build/';
 for (const n of ['A_en','A_cn','B_en','B_cn']){
  const p=await b.newPage({viewport:{width:864,height:1152},deviceScaleFactor:2});
  await p.goto('file://'+S+n+'.html',{waitUntil:'networkidle'});
  await p.evaluate(()=>document.fonts.ready);
  await p.screenshot({path:S+n+'.png'}); await p.close();
 }
 await b.close();
})();
