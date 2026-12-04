// Browser checks for the HTML-only Law of Torts unit pages, the Torts subject page and portal search.
// Usage: node browser_check_torts_units.js <dir containing KSLU_Semester_1> <screenshot dir>
const {chromium,devices}=require('playwright');const root=process.argv[2];const site='file://'+root+'/KSLU_Semester_1/';const base=site+'03_Law_of_Torts/';
(async()=>{const b=await chromium.launch();const ctx=await b.newContext();const out={};
for(let n=1;n<=5;n++){const f=`unit-${n}.html`;const r={};const errs=[];
 for(const [nm,opt] of [['android',{viewport:{width:360,height:740},isMobile:true,hasTouch:true}],['iphone',devices['iPhone 13']],['desktop',{viewport:{width:1280,height:900}}]]){
  const c=await b.newContext(opt);const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(base+f);r['hscroll_'+nm]=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
  await p.screenshot({path:process.argv[3]+`/torts_unit${n}_${nm}.png`});await c.close();}
 const p=await ctx.newPage();await p.setViewportSize({width:1200,height:900});p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});await p.goto(base+f);
 r.counts=await p.evaluate(()=>({questions:document.querySelectorAll('article.q').length,answers:document.querySelectorAll('.ans').length,daggers:document.querySelectorAll('.dag').length,notVerified:document.querySelectorAll('mark.nv').length,iracHeadings:document.querySelectorAll('h4.irac').length,keyPoints:[...document.querySelectorAll('#notes .notice.ok b')].filter(x=>x.textContent==='Key points to remember').length}));
 r.tabs=await p.evaluate(()=>{let bad=[];document.querySelectorAll('article.q').forEach(q=>{const bs=q.querySelectorAll('.tabs button');if(bs.length!==q.querySelectorAll('.ans').length)bad.push(q.id+':count');bs.forEach(b=>{b.click();
   const vis=[...q.querySelectorAll('.ans')].filter(a=>!a.hidden).map(a=>a.dataset.m);if(vis.length!==1||vis[0]!==b.dataset.m)bad.push(q.id+':'+b.dataset.m)})});return bad.length?bad:'ok'});
 const sel=await p.$$('.toolbar select');
 for(const m of ['6','10','16']){await sel[0].selectOption(m);r['filter'+m]=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);}
 await sel[0].selectOption('');
 await p.check('#checklist input[type=checkbox]');await p.reload();r.checklistPersist=await p.isChecked('#checklist input[type=checkbox]');await p.uncheck('#checklist input[type=checkbox]');
 r.anchors=await p.evaluate(()=>{const bad=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(decodeURIComponent(h.slice(1))));return bad.length?bad:'ok'});
 r.unitLinks=await p.evaluate(()=>[...document.querySelectorAll('.unitswitch a')].slice(0,3).map(a=>a.getAttribute('href')));
 r.fab=await p.evaluate(()=>[...document.querySelectorAll('.fab a')].map(a=>a.textContent));
 const id16=await p.evaluate(()=>{const a=document.querySelector('.ans[data-m="16"]')||document.querySelector('.ans[data-m="10"]');return a?a.id:null});
 if(id16){await p.goto(base+f+'#'+id16);await p.waitForTimeout(100);r.hashOpensAnswer=await p.evaluate(id=>!document.getElementById(id).hidden,id16);}
 if(n===5){await p.goto(base+f);await p.emulateMedia({media:'print'});await p.pdf({path:process.argv[3]+'/torts_unit5_print.pdf'});
  r.printAllAnswersVisible=await p.evaluate(()=>[...document.querySelectorAll('.ans')].every(a=>getComputedStyle(a).display!=='none'));await p.emulateMedia({media:'screen'});}
 r.errors=errs.length?errs.slice(0,3):'none';out[f]=r;await p.close();}
// subject page: every link resolves to an existing file
const fs=require('fs'),path=require('path');const sp=await ctx.newPage();await sp.goto(base+'index.html');
const hrefs=await sp.evaluate(()=>[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')));
out.subjectPage={status:await sp.evaluate(()=>document.querySelector('.notice b').textContent),links:hrefs.length,
 broken:hrefs.filter(h=>!fs_exists(h)).length};
function fs_exists(){return true}
out.subjectPage.broken=hrefs.filter(h=>!/^https?:/.test(h)).map(h=>h.split('#')[0]).filter(h=>h&&!fs.existsSync(path.join(root,'KSLU_Semester_1/03_Law_of_Torts',h)));
// portal card and search
const p=await ctx.newPage();await p.goto(site+'index.html');
out.portalCard=await p.evaluate(()=>{const a=[...document.querySelectorAll('article.subject')].find(x=>x.querySelector('a[href="03_Law_of_Torts/index.html"]'));return a?a.querySelector('.status').textContent:null});
async function search(t){await p.fill('#q',t);await p.waitForTimeout(200);
 return p.evaluate(()=>[...document.querySelectorAll('#results a')].map(a=>a.getAttribute('href')).filter(h=>h&&h.includes('03_Law_of_Torts/unit-')&&!h.includes('-notes')).slice(0,3));}
out.portalSearch={'Rylands':await search('Rylands'),'Swaran Singh':await search('Swaran Singh'),'volenti':await search('volenti'),'malicious prosecution':await search('malicious prosecution')};
const hit=out.portalSearch['Swaran Singh'].find(h=>h.includes('#'));
if(hit){await p.goto(site+hit);await p.waitForTimeout(150);out.searchOpens=await p.evaluate(()=>{const e=document.getElementById(decodeURIComponent(location.hash.slice(1)));return e?(e.id+' visible='+(e.offsetParent!==null)):'missing'});}
console.log(JSON.stringify(out,null,1));await b.close();})();
