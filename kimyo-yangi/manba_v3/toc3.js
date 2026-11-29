// node toc3.js -> frag/p00_b_toc.html (C uslubi, haqiqiy sahifa raqamlari). Sahifa soni o'zgarsa qayta ishga tushiring.
const fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const dir=__dirname,F=path.join(dir,'frag','p00_b_toc.html');
const CSS=`<style>
.tc{position:absolute;left:16mm;right:16mm;top:14mm;bottom:14mm}
.tc h1{font:800 60pt/.9 var(--disp);letter-spacing:-.05em;color:var(--k);margin:0 0 7mm}.tc h1 u{text-decoration:none;color:#4B2BFF}
.tc .ch{display:grid;grid-template-columns:22mm 1fr auto;align-items:center;column-gap:4mm;margin-top:6mm;padding:3mm 4mm;background:var(--c1);color:#fff}
.tc .ch em{font:800 34pt/.9 var(--disp);font-style:normal;color:var(--c2);letter-spacing:-.06em}
.tc .ch b{font:800 17pt/1.1 var(--disp);letter-spacing:-.02em}.tc .ch span{font:800 14pt/1 var(--disp);color:var(--c2)}
.tc .r{display:grid;grid-template-columns:22mm 1fr auto;column-gap:4mm;align-items:baseline;padding:1.7mm 4mm;border-bottom:.15mm solid #DAD6EE;font:500 9.4pt/1.3 var(--sans)}
.tc .r i{font:800 9pt/1 var(--disp);font-style:normal;color:var(--c1)}.tc .r span{font:800 10pt/1 var(--disp);color:var(--k)}
</style>`;
function page(rows,n,per){
 const chunk=rows.slice(n*per,(n+1)*per);
 return `<section class="page nohead" data-chapter="Mundarija">${n==0?CSS:''}<div class="tc">${n==0?'<h1>Mundarija<u>.</u></h1>':'<div style="height:2mm"></div>'}${chunk.map(r=>r.ch?`<div class="ch" data-theme="${r.th}" style="${r.th=='2'?'--c1:#F0431A;--c2:#FFE45C':r.th=='3'?'--c1:#0E7C66;--c2:#FFA8DC':''}"><em>${r.no}</em><b>${r.t}</b><span>${r.pg}</span></div>`:`<div class="r" style="${r.th=='2'?'--c1:#F0431A':r.th=='3'?'--c1:#0E7C66':''}"><i>${r.p}</i><div>${r.t}</div><span>${r.pg}</span></div>`).join('')}</div></section>`;
}
(async()=>{
 let tot=1,rows=[],per=20;
 for(let it=0;it<4;it++){
  fs.writeFileSync(F,Array.from({length:tot},()=>'<section class="page nohead" data-chapter="Mundarija"></section>').join('\n'));
  require('child_process').execSync('node build.js',{cwd:dir,stdio:'ignore'});
  const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+path.join(dir,'kimyo_new.html'));
  rows=await p.evaluate(()=>{
   const SECS=[["1.1","Atom"],["1.2","Kimyoviy element"],["1.3","Molekula"],["1.4","Moddaning xossalari"],["1.5","Modda"],["1.6","Oddiy moddalar"],["1.7","Allotropiya"],["1.8","Murakkab moddalar"],["1.9","Binar birikmalar"],["1.10","Kimyo laboratoriyasida xavfsizlik qoidalari"],["1.11","Laboratoriya jihozlari"],["1.12","Sof modda va aralashma"],["1.13","Moddaning agregat holatlari"],["1.14","Hodisa"],["1.15","Molekulyar va nomolekulyar moddalar"],["1.16","Indeks va koeffitsiyent"],["1.17","Kimyoviy formulalar"],["1.18","Valentlik"],["1.19","Atom o‘lchami"],["1.20","Atomning haqiqiy massasi"],["1.21","Atomning nisbiy massasi"],["1.22","Nisbiy molekulyar massa"],["1.23","Molyar massa"],["1.24","Avogadro doimiysi va mol miqdori"],["1.25","Kimyoviy reaksiya turlari"],["2.1","Asosli oksidlar"],["2.2","Kislotali oksidlar"],["2.3","Amfoter oksidlar"],["2.5","Peroksidlar va superoksidlar"],["2.6","Qo‘sh oksidlar"],["3.1","Asoslarning nomlanishi"],["3.2","Asoslarning klassifikatsiyasi"],["3.3","Asoslarning xossalari"],["3.4","Asoslarning olinishi"],["3.5","Asoslarning kimyoviy xossalari"],["3.6","Asoslarning ishlatilishi"]];
   const pages=[...document.querySelectorAll('.page')].map((el,i)=>({el,i,ch:el.dataset.chapter||'',txt:el.innerText||'',op:el.classList.contains('opener'),skip:el.classList.contains('cover')||el.classList.contains('nohead')}));
   const th=c=>/^III/.test(c)?'3':/^II/.test(c)?'2':'1';
   const o=[];const miss=[];
   const chap={'1':null,'2':null,'3':null};
   pages.forEach(p=>{if(p.op){const k=th(p.ch);chap[k]={ch:1,th:k,no:p.ch.replace(' bob','').trim(),t:p.el.querySelector('h1').textContent.trim(),pg:p.i+1}}});
   let last='0';
   SECS.forEach(([n,t])=>{const k=n[0];
     if(chap[k]&&last!==k){o.push(chap[k]);last=k}
     const re=new RegExp('§\\s*'+n.replace('.','\\.')+'(?!\\d)');
     let pg=pages.find(p=>!p.op&&!p.skip&&re.test(p.txt));
     if(!pg){const re2=new RegExp('^'+t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'$','im');pg=pages.find(p=>!p.op&&!p.skip&&re2.test(p.txt))}
     if(pg)o.push({ch:0,th:k,p:n+'-§',t,pg:pg.i+1});else miss.push(n)});
   window.__miss=miss;return o});
  console.log('topilmadi:',await p.evaluate(()=>window.__miss));
  await b.close();
  const need=Math.max(1,Math.ceil(rows.length/per));if(need===tot)break;tot=need;
 }
 const per2=Math.ceil(rows.length/tot);
 fs.writeFileSync(F,Array.from({length:tot},(_,n)=>page(rows,n,per2)).join('\n'));
 console.log('TOC pages',tot,'entries',rows.length);
})();
