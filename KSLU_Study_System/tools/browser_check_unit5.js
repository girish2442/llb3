// Browser checks for the HTML-only Family Law I Unit V page. Usage: node browser_check_unit5.js <dir containing KSLU_Semester_1> <screenshot dir>
const {chromium}=require('playwright');const base='file://'+process.argv[2]+'/KSLU_Semester_1/';const U='04_Family_Law_I/unit-5.html';
(async()=>{const b=await chromium.launch();const ctx=await b.newContext();const r={};const errs=[];
const pages=['index.html','04_Family_Law_I/index.html',U];
for(const f of pages)for(const w of [360,390,768,1200]){const p=await ctx.newPage();await p.setViewportSize({width:w,height:900});p.on('pageerror',e=>errs.push(f+': '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push(f+': '+m.text())});
 await p.goto(base+f);if(f===U)await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
 r[`hscroll ${f} ${w}`]=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
 if(f===U&&(w===390||w===1200))await p.screenshot({path:process.argv[3]+'/unit5_'+w+'.png'});await p.close();}
const p=await ctx.newPage();await p.setViewportSize({width:1200,height:900});p.on('pageerror',e=>errs.push(e.message));
await p.goto(base+U);
r.tabsOk=await p.evaluate(()=>{let bad=[];document.querySelectorAll('article.q').forEach(q=>{q.querySelectorAll('.tabs button').forEach(b=>{b.click();const vis=[...q.querySelectorAll('.ans')].filter(a=>!a.hidden).map(a=>a.dataset.m);if(vis.length!==1||vis[0]!==b.dataset.m)bad.push(q.id+':'+b.dataset.m)})});return bad.length?bad:'all tabs ok'});
r.tabCount=await p.evaluate(()=>document.querySelectorAll('.tabs button').length);
const sel=await p.$$('.toolbar select');for(const m of ['6','10','16']){await sel[0].selectOption(m);r['filter'+m]=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);}await sel[0].selectOption('');
await sel[1].selectOption('practice');r.filterPractice=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);await sel[1].selectOption('');
await p.fill('#ft','Ghisalal');await p.waitForTimeout(100);r.textFilterGhisalal=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').map(q=>q.id));await p.fill('#ft','');await p.waitForTimeout(50);
await p.check('#checklist input[type=checkbox]');await p.reload();r.checklistPersist=await p.isChecked('#checklist input[type=checkbox]');await p.uncheck('#checklist input[type=checkbox]');
r.anchors=await p.evaluate(()=>{const bad=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>h.length>1&&!document.getElementById(decodeURIComponent(h.slice(1))));return bad.length?bad:'all in-page links resolve'});
for(const s of ['overview','notes','question-bank','answers','cases','statutes','revision','checklist','problems','practice']){await p.click(`.unitnav a[href="#${s}"]`);if(await p.evaluate(()=>location.hash)!=='#'+s)r['nav_'+s]='FAIL';}
r.navAll='checked 10 section links';
r.studyNotes=await p.evaluate(()=>document.querySelectorAll('details.sn').length);r.qnavLinks=await p.evaluate(()=>document.querySelectorAll('.qnav').length);
r.warningsKept=await p.evaluate(()=>({nv:document.querySelectorAll('mark.nv').length,dag:document.querySelectorAll('.dag').length,notVerified:document.body.textContent.includes('NOT VERIFIED')}));
await p.goto(base+U+'#a-fl1-u5-q004-16');await p.waitForTimeout(100);
r.hashOpens16=await p.evaluate(()=>{const a=document.getElementById('a-fl1-u5-q004-16');return !a.hidden&&[...a.closest('.q').querySelectorAll('.ans')].filter(x=>!x.hidden).length===1});
await p.goto(base+U+'#question-bank');await p.click('#question-bank a[href="#a-fl1-u5-q010-16"]');await p.waitForTimeout(100);
r.bankMarksLink=await p.evaluate(()=>!document.getElementById('a-fl1-u5-q010-16').hidden);
await p.click('#fl1-u5-q010 .qnav a[href="#fl1-u5-q011"]');r.nextLink=await p.evaluate(()=>location.hash);
await p.emulateMedia({media:'print'});r.printShowsAllAnswers=await p.evaluate(()=>[...document.querySelectorAll('.ans')].every(a=>getComputedStyle(a).display!=='none'));r.printHidesToolbar=await p.evaluate(()=>getComputedStyle(document.querySelector('.toolbar')).display==='none');
await p.pdf({path:process.argv[3]+'/unit5_print.pdf'});await p.emulateMedia({media:'screen'});
await p.goto(base+'index.html');
async function search(t){await p.fill('#q',t);await p.waitForTimeout(150);return p.evaluate(()=>[...document.querySelectorAll('#results .result a')].map(a=>a.getAttribute('href')));}
r.search_Ghisalal=(await search('Ghisalal')).filter(h=>h.includes('unit-5'));
r.search_Abhilasha=(await search('Abhilasha')).filter(h=>h.includes('unit-5'));
r.search_Githa=(await search('Githa Hariharan')).filter(h=>h.includes('unit-5'));
await search('Ghisalal');await p.click('#results a[href$="#fl1-u5-q014"]');await p.waitForLoadState();
r.searchLandsOn=p.url().split('/').pop();r.targetVisible=await p.evaluate(()=>{const e=document.querySelector(location.hash);const b=e.getBoundingClientRect();return b.top>=-5&&b.top<200});
r.jsErrors=errs;console.log(JSON.stringify(r,null,1));await b.close();})();
