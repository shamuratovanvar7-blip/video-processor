const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const N=+process.argv[2]||10;const b=await chromium.launch(),p=await b.newPage();
await p.goto('file://'+path.join(__dirname,'kimyo_new.html'));await p.waitForLoadState('networkidle');
await p.evaluate((N)=>{document.querySelectorAll('.page').forEach((el,i)=>{
  if(el.classList.contains('cover')||el.classList.contains('opener')||el.classList.contains('nohead'))return;
  const ch=el.dataset.chapter||'';el.dataset.theme=/^III/.test(ch)?'3':/^II/.test(ch)?'2':'1';
  const n=/^III/.test(ch)?'3':/^II/.test(ch)?'2':'1';
  el.insertAdjacentHTML('afterbegin',`<div class="rn">${n}</div><div class="rv">${ch.replace(/^[IV]+ bob · /,'')}</div><div class="rp">${i+1}</div>`)});
  [...document.querySelectorAll('.page')].slice(N).forEach(e=>e.remove())},N);
let html=await p.evaluate(()=>'<!doctype html>'+document.documentElement.outerHTML);await b.close();
const mime=f=>({'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.svg':'image/svg+xml','.woff2':'font/woff2','.gif':'image/gif'}[path.extname(f).toLowerCase()]||'application/octet-stream');
const data=f=>{const fp=path.join(__dirname,f);if(!fs.existsSync(fp))return null;return `data:${mime(f)};base64,`+fs.readFileSync(fp).toString('base64')};
// CSS ichidagi shriftlar
let css=fs.readFileSync(path.join(__dirname,'design.css'),'utf8').replace(/url\((fonts\/[^)]+)\)/g,(m,u)=>{const d=data(u);return d?`url(${d})`:m});
html=html.replace(/<link rel="stylesheet" href="design.css">/,'<style>'+css+'\n@media screen{body{padding:8mm 0}}</style>');
// rasmlar
html=html.replace(/(src=["'])((?:crops|img|st)\/[^"']+)(["'])/g,(m,a,u,c)=>{const d=data(u);return d?a+d+c:m});
html=html.replace(/url\(["']?((?:crops|img|st)\/[^"')]+)["']?\)/g,(m,u)=>{const d=data(u);return d?`url(${d})`:m});
const out=process.argv[3];fs.writeFileSync(out,html);console.log('yozildi',out,(html.length/1048576).toFixed(1)+' MB',(html.match(/class="page/g)||[]).length+' sahifa')})();
