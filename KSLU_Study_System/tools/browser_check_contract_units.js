// Browser checks for the HTML-only Contract I unit pages.
// Usage: node browser_check_contract_units.js <dir containing KSLU_Semester_1> <screenshot dir>
const {chromium}=require('playwright');const root=process.argv[2];const base='file://'+root+'/KSLU_Semester_1/02_Contract_I/';
(async()=>{const b=await chromium.launch();const ctx=await b.newContext();const out={};
for(let n=1;n<=5;n++){const f=`unit-${n}.html`;const r={};const errs=[];
 for(const w of [390,1200]){const p=await ctx.newPage();await p.setViewportSize({width:w,height:900});
  p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(base+f);r['hscroll'+w]=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
  await p.screenshot({path:process.argv[3]+`/contract_unit${n}_${w}.png`});await p.close();}
 const p=await ctx.newPage();await p.setViewportSize({width:1200,height:900});p.on('pageerror',e=>errs.push(e.message));await p.goto(base+f);
 r.tabs=await p.evaluate(()=>{let bad=[];document.querySelectorAll('article.q').forEach(q=>{q.querySelectorAll('.tabs button').forEach(b=>{b.click();
   const vis=[...q.querySelectorAll('.ans')].filter(a=>!a.hidden).map(a=>a.dataset.m);if(vis.length!==1||vis[0]!==b.dataset.m)bad.push(q.id+':'+b.dataset.m)})});return bad.length?bad:'ok'});
 const sel=await p.$$('.toolbar select');
 for(const m of ['6','10','16','0']){await sel[0].selectOption(m);r['filter'+m]=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);}
 await sel[0].selectOption('');
 await p.check('#checklist input[type=checkbox]');await p.reload();r.checklistPersist=await p.isChecked('#checklist input[type=checkbox]');await p.uncheck('#checklist input[type=checkbox]');
 r.anchors=await p.evaluate(()=>{const bad=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(decodeURIComponent(h.slice(1))));return bad.length?bad:'ok'});
 const id16=await p.evaluate(()=>{const a=document.querySelector('.ans[data-m="16"]');return a?a.id:null});
 if(id16){await p.goto(base+f+'#'+id16);await p.waitForTimeout(100);r.hashOpens16=await p.evaluate(id=>!document.getElementById(id).hidden,id16);}
 r.errors=errs.length?errs.slice(0,3):'none';out[f]=r;await p.close();}
const p=await ctx.newPage();await p.goto('file://'+root+'/KSLU_Semester_1/index.html');
async function search(t){await p.fill('#q',t);await p.waitForTimeout(200);
 return p.evaluate(()=>[...document.querySelectorAll('#results a')].map(a=>a.getAttribute('href')).filter(h=>h&&h.includes('02_Contract_I/unit-')).slice(0,3));}
out.portalSearch={Satyabrata:await search('Satyabrata'),'substituted performance':await search('substituted performance'),'Mohori Bibee':await search('Mohori Bibee')};
console.log(JSON.stringify(out,null,1));await b.close();})();
