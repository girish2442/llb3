// Browser checks for the HTML-only Family Law I Unit III page. Usage: node browser_check_unit3.js <dir containing KSLU_Semester_1> <screenshot dir>
const {chromium}=require('playwright');const base='file://'+process.argv[2]+'/KSLU_Semester_1/';
(async()=>{const b=await chromium.launch();const ctx=await b.newContext();const r={};const errs=[];
const pages=['index.html','04_Family_Law_I/index.html','04_Family_Law_I/unit-3.html','04_Family_Law_I/unit-1.html','04_Family_Law_I/unit-2.html'];
for(const f of pages)for(const w of [390,1200]){const p=await ctx.newPage();await p.setViewportSize({width:w,height:900});p.on('pageerror',e=>errs.push(f+': '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push(f+': '+m.text())});
 await p.goto(base+f);if(f.endsWith('unit-3.html'))await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
 r[`hscroll ${f} ${w}`]=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
 if(f.endsWith('unit-3.html'))await p.screenshot({path:process.argv[3]+'/unit3_'+w+'.png'});await p.close();}
const p=await ctx.newPage();await p.setViewportSize({width:1200,height:900});p.on('pageerror',e=>errs.push(e.message));
await p.goto(base+'04_Family_Law_I/unit-3.html');
// every question: each tab shows exactly its own answer
r.tabsOk=await p.evaluate(()=>{let bad=[];document.querySelectorAll('article.q').forEach(q=>{q.querySelectorAll('.tabs button').forEach(b=>{b.click();const vis=[...q.querySelectorAll('.ans')].filter(a=>!a.hidden).map(a=>a.dataset.m);if(vis.length!==1||vis[0]!==b.dataset.m)bad.push(q.id+':'+b.dataset.m)})});return bad.length?bad:'all tabs ok'});
r.tabCount=await p.evaluate(()=>document.querySelectorAll('.tabs button').length);
const sel=await p.$$('.toolbar select');for(const m of ['6','10','16']){await sel[0].selectOption(m);r['filter'+m]=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);}await sel[0].selectOption('');
await sel[1].selectOption('practice');r.filterPractice=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);await sel[1].selectOption('');
await p.check('#checklist input[type=checkbox]');await p.reload();r.checklistPersist=await p.isChecked('#checklist input[type=checkbox]');await p.uncheck('#checklist input[type=checkbox]');
r.anchors=await p.evaluate(()=>{const bad=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(decodeURIComponent(h.slice(1))));return bad.length?bad:'all in-page links resolve'});
for(const s of ['overview','notes','question-bank','answers','cases','statutes','revision','checklist','problems','practice']){await p.click(`.unitnav a[href="#${s}"]`);if(await p.evaluate(()=>location.hash)!=='#'+s)r['nav_'+s]='FAIL';}
r.navAll='checked 10 section links';
r.studyNotes=await p.evaluate(()=>document.querySelectorAll('details.sn').length);
r.qnavLinks=await p.evaluate(()=>document.querySelectorAll('.qnav').length);
await p.goto(base+'04_Family_Law_I/unit-3.html#a-fl1-u3-q021-16');await p.waitForTimeout(100);
r.hashOpens16=await p.evaluate(()=>{const a=document.getElementById('a-fl1-u3-q021-16');return !a.hidden&&[...a.closest('.q').querySelectorAll('.ans')].filter(x=>!x.hidden).length===1});
await p.goto(base+'04_Family_Law_I/unit-3.html#question-bank');await p.click('#question-bank a[href="#a-fl1-u3-q032-16"]');await p.waitForTimeout(100);
r.bankMarksLink=await p.evaluate(()=>!document.getElementById('a-fl1-u3-q032-16').hidden);
await p.click('#fl1-u3-q032 .qnav a[href="#fl1-u3-q033"]');r.nextLink=await p.evaluate(()=>location.hash);
await p.goto(base+'04_Family_Law_I/index.html');await p.click('a[href="unit-3.html"]');r.subjectIndexLink=p.url().split('/').pop();
await p.goto(base+'index.html');
async function search(t){await p.fill('#q',t);await p.waitForTimeout(150);return p.evaluate(()=>[...document.querySelectorAll('#results .result a')].map(a=>a.getAttribute('href')));}
r.search_Puttarangamma=(await search('Puttarangamma')).filter(h=>h.includes('unit-3'));
r.search_pious=(await search('avyavaharika')).filter(h=>h.includes('unit-3'));
r.search_Satyabrata=await search('Satyabrata');
r.search_Unit2_still=(await search('Bhaurao')).filter(h=>h.includes('unit-2')).length;
await search('avyavaharika');await p.click('#results a[href$="#fl1-u3-q028"]');await p.waitForLoadState();
r.searchLandsOn=p.url().split('/').pop();r.targetVisible=await p.evaluate(()=>{const e=document.querySelector(location.hash);const b=e.getBoundingClientRect();return b.top>=-5&&b.top<200});
r.jsErrors=errs;console.log(JSON.stringify(r,null,1));await b.close();})();
