const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1280}});
await p.goto('file://'+process.argv[2]+'/index.html');
const N=Math.round(await p.evaluate(()=>TOTAL*FPS));
const only=process.argv[4]?process.argv[4].split(',').map(Number):null;
const out=process.argv[3];require('fs').mkdirSync(out,{recursive:true});
for(let i=0;i<N;i++){if(only&&!only.includes(i))continue;
 await p.evaluate(t=>render(t),i/20);
 await p.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.png`});}
await b.close();})();
