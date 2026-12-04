// Browser checks for the HTML-only Family Law I Unit II page. Usage: node browser_check_unit2.js <dir containing KSLU_Semester_1> <screenshot dir>
const {chromium}=require('playwright');const base='file://'+process.argv[2]+'/KSLU_Semester_1/';
(async()=>{const b=await chromium.launch();const ctx=await b.newContext();const r={};const errs=[];
const pages=['index.html','04_Family_Law_I/index.html','04_Family_Law_I/unit-2.html','04_Family_Law_I/unit-1.html','04_Family_Law_I/revision-checklist.html'];
for(const f of pages)for(const w of [390,1200]){const p=await ctx.newPage();await p.setViewportSize({width:w,height:900});p.on('pageerror',e=>errs.push(f+': '+e.message));
 await p.goto(base+f);r[`hscroll ${f} ${w}`]=await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth);
 if(f.endsWith('unit-2.html'))await p.screenshot({path:process.argv[3]+'/unit2_'+w+'.png'});await p.close();}
const p=await ctx.newPage();await p.setViewportSize({width:1200,height:900});p.on('pageerror',e=>errs.push(e.message));
await p.goto(base+'04_Family_Law_I/unit-2.html#fl1-u2-q023');await p.click('#fl1-u2-q023 .tabs button[data-m="16"]');r.tab16=await p.isVisible('#a-fl1-u2-q023-16');
const sel=await p.$$('.toolbar select');await sel[0].selectOption('16');r.filter16=await p.evaluate(()=>[...document.querySelectorAll('article.q')].filter(q=>q.style.display!=='none').length);await sel[0].selectOption('');
await p.check('#checklist input[type=checkbox]');await p.reload();r.checklistPersist=await p.isChecked('#checklist input[type=checkbox]');await p.uncheck('#checklist input[type=checkbox]');
await p.click('.unitnav a[href="#problems"]');r.navHash=await p.evaluate(()=>location.hash);
await p.goto(base+'04_Family_Law_I/unit-2-qa.html#fl1-u2-q041');await p.waitForURL(/unit-2\.html/);r.redirectQa=p.url().split('/').pop();
await p.goto(base+'04_Family_Law_I/unit-2-qa.html');await p.waitForURL(/unit-2\.html/);r.redirectQaNoHash=p.url().split('/').pop();
await p.goto(base+'04_Family_Law_I/unit-2-roadmap.html');await p.waitForURL(/unit-2\.html/);r.redirectRoadmap=p.url().split('/').pop();
await p.goto(base+'04_Family_Law_I/revision-checklist.html');await p.click('a[href="unit-2-roadmap.html"]');await p.waitForURL(/unit-2\.html/);r.checklistPageLink=p.url().split('/').pop();
await p.goto(base+'index.html');
async function search(t){await p.fill('#q',t);await p.waitForTimeout(150);return p.evaluate(()=>[...document.querySelectorAll('#results .result a')].map(a=>a.getAttribute('href')));}
r.search_s13A=(await search('alternative decree (s.13A)')).filter(h=>h.includes('Family_Law_I'));
r.search_Satyabrata=await search('Satyabrata');
r.search_Rajnesh=(await search('Rajnesh')).filter(h=>h.includes('unit-2'));
await search('alternative decree (s.13A)');await p.click('#results a[href$="#fl1-u2-q023"]');await p.waitForLoadState();
r.searchLandsOn=p.url().split('/').pop();r.targetVisible=await p.evaluate(()=>{const e=document.querySelector(location.hash);const b=e.getBoundingClientRect();return b.top>=-5&&b.top<200});
r.jsErrors=errs;console.log(JSON.stringify(r,null,1));await b.close();})();
