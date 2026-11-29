// node build.js [prefiks]  -> kimyo_new.html/.pdf  (yoki preview_<prefiks>.*)
const fs=require('fs'),path=require('path');const {chromium}=require('playwright');
(async()=>{
 const dir=__dirname, only=process.argv[2];
 let files=fs.readdirSync(path.join(dir,'frag')).filter(f=>f.endsWith('.html')).sort();
 if(only) files=files.filter(f=>f.startsWith(only));
 let body=files.map(f=>fs.readFileSync(path.join(dir,'frag',f),'utf8')).join('\n');
 const OP=JSON.parse(fs.readFileSync(path.join(dir,'openers.json'),'utf8'));
 body=body.replace(/<section class="page opener-slot" data-opener="(I|II|III)"[^>]*><\/section>/g,(m,k)=>OP[k]);
 const out=only?`preview_${only}`:'kimyo_new';
 fs.writeFileSync(path.join(dir,out+'.html'),`<!doctype html><html lang="uz"><head><meta charset="utf-8"><title>Kimyo 1-qism</title><link rel="stylesheet" href="design.css"></head><body>${body}</body></html>`);
 const b=await chromium.launch();const p=await b.newPage();
 await p.goto('file://'+path.join(dir,out+'.html'));await p.waitForLoadState('networkidle');
 await p.evaluate(()=>{document.querySelectorAll('.page').forEach((el,i)=>{
  if(el.classList.contains('cover')||el.classList.contains('opener')||el.classList.contains('nohead'))return;
  const ch=el.dataset.chapter||'';el.dataset.theme=/^III/.test(ch)?'3':/^II/.test(ch)?'2':'1';
  const n=/^III/.test(ch)?'3':/^II/.test(ch)?'2':'1';
  el.insertAdjacentHTML('afterbegin',`<div class="rn">${n}</div><div class="rv">${ch.replace(/^[IV]+ bob · /,'')}</div><div class="rp">${i+1}</div>`);
 })});
 const bad=await p.evaluate(()=>[...document.querySelectorAll('.page')].map((el,i)=>({i:i+1,over:el.scrollHeight>el.clientHeight+2||el.scrollWidth>el.clientWidth+2,t:(el.querySelector('h1,h2')||{}).textContent})).filter(x=>x.over));
 console.log('pages:',await p.evaluate(()=>document.querySelectorAll('.page').length),'OVERFLOW:',JSON.stringify(bad));
 await p.pdf({path:path.join(dir,out+'.pdf'),width:'210mm',height:'297mm',printBackground:true,preferCSSPageSize:true});
 await b.close();
})();
