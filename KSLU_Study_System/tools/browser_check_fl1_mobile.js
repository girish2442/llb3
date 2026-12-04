// Phone (iPhone 13, Pixel 7) and desktop usability checks for Family Law I Units II-V: touch targets, answer font size, no horizontal scroll, print, console errors. Usage: node browser_check_fl1_mobile.js <dir containing KSLU_Semester_1> <screenshot dir>
const {chromium,devices}=require('playwright');const base='file://'+process.argv[2]+'/KSLU_Semester_1/04_Family_Law_I/';const out=process.argv[3];
(async()=>{const b=await chromium.launch();const R={};
for(const [dev,opt] of [['iPhone 13',devices['iPhone 13']],['Pixel 7',devices['Pixel 7']],['desktop',{viewport:{width:1280,height:900}}]]){
 const ctx=await b.newContext(opt);
 for(const n of [2,3,4,5]){const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(base+'unit-'+n+'.html');
  const r=await p.evaluate(()=>{const vis=e=>e.offsetParent!==null;const small=[...document.querySelectorAll('.tabs button,.toolbar select,.toolbar input,.fab a,.unitswitch a')].filter(vis).filter(e=>e.getBoundingClientRect().height<43.5).length;
   const fs=parseFloat(getComputedStyle(document.querySelector('.ans p:not(.meta)')||document.body).fontSize);
   const hs=document.documentElement.scrollWidth>document.documentElement.clientWidth;
   const sw=[...document.querySelectorAll('.unitswitch a')].map(a=>a.getAttribute('href'));
   return {smallTargets:small,answerFontPx:fs,hscroll:hs,unitLinks:[...new Set(sw)],irac:document.querySelectorAll('h4.irac').length,topicRev:document.querySelectorAll('.topicrev').length,dag:document.querySelectorAll('.dag').length,nv:document.querySelectorAll('mark.nv').length}});
  // open a problem question and screenshot on phones
  const prob=await p.evaluate(()=>{const h=document.querySelector('h4.irac');if(!h)return null;const q=h.closest('.q');return q.id});
  if(prob&&dev!=='desktop'&&n===5){await p.goto(base+'unit-'+n+'.html#'+prob);await p.waitForTimeout(200);await p.screenshot({path:out+'/u'+n+'_'+dev.replace(' ','')+'_problem.png'});}
  if(dev!=='desktop'&&n===4){await p.goto(base+'unit-4.html#a-fl1-u4-q005-16');await p.waitForTimeout(200);await p.screenshot({path:out+'/u4_'+dev.replace(' ','')+'_answer.png'});}
  await p.emulateMedia({media:'print'});r.printHidesFab=await p.evaluate(()=>getComputedStyle(document.querySelector('.fab')).display==='none');await p.emulateMedia({media:'screen'});
  r.errors=errs;R[dev+' unit-'+n]=r;await p.close();}
 await ctx.close();}
console.log(JSON.stringify(R));await b.close();})();
