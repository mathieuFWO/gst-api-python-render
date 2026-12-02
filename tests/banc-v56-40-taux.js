// Banc v56-40 : une colonne comptant des visiteurs est lue comme un taux quel que soit son nom ; un total d'événements reste sans test.
const { chromium } = require('playwright'); const path=require('path');
const FILE=process.argv[2]||path.join(__dirname,'..','calculateur-sequentiel-v56-40.html');
const res=[]; let fails=0; const ok=(n,c,i)=>{res.push((c?'✅ ':'❌ ')+n+(i!==undefined?' — '+JSON.stringify(i):''));if(!c)fails++;};
const CSV='Variante;Visiteurs;Visiteurs convertis;Visiteurs ayant vu 3 pages vues ou plus;Utilisateurs avec quantité ajoutée;Pages vues;Quantités ajoutées\noff;1000;55;400;90;3500;70\ncarte;1000;61;440;99;3580;78\n';
(async()=>{ const b=await chromium.launch();
 for(const vw of [360,1280]){ const p=await b.newPage({viewport:{width:vw,height:900}});const errs=[];p.on('pageerror',e=>errs.push(String(e)));p.on('dialog',d=>d.accept());
  await p.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await p.goto('file://'+path.resolve(FILE));await p.waitForTimeout(200);
  await p.evaluate(c=>window.GST.openCSV(c,'t.csv'),CSV);await p.waitForTimeout(300);await p.fill('[data-d=startDate]','2026-10-05');await p.dispatchEvent('[data-d=startDate]','change');await p.waitForTimeout(250);
  const m=await p.evaluate(()=>[...document.querySelectorAll('#gst-app .dv-m')].map(e=>(e.querySelector('input[data-dm=name]')||{value:e.querySelector('.dv-nn')&&e.querySelector('.dv-nn').textContent}).value+'|'+e.querySelector('.pill').textContent));
  ok(vw+' : colonnes de visiteurs lues comme des taux, totaux d\'événements sans test',m.join('#')==='Visiteurs convertis|Taux#Visiteurs ayant vu 3 pages vues ou plus|Taux#Utilisateurs avec quantité ajoutée|Taux#Pages vues|Sans test#Quantités ajoutées|Sans test',m);
  await p.evaluate(()=>{document.querySelectorAll('#gst-app .dv-m input[data-dm=include]').forEach(x=>{if(!x.checked)x.click()});});await p.waitForTimeout(300);await p.evaluate(()=>document.querySelectorAll('#gst-app .dv-ck input').forEach(x=>{if(!x.checked)x.click()}));await p.waitForTimeout(250);await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  const s=await p.evaluate(()=>{const c=window.GST.compute(),r=c.weeks[0].rows.filter(r=>/3 pages/.test(r.metric.name))[0];const pp=840/2000,z=(0.44-0.40)/Math.sqrt(pp*(1-pp)*(2/1000));return {mA:r.st.mA,mB:r.st.mB,z:r.st.z,ze:z,sel:[...document.querySelectorAll('#gst-app .mrw[data-act=sel]')].some(x=>/3 pages/.test(x.textContent)),bar:[...document.querySelectorAll('#gst-app .mrw[data-act=sel]')].filter(x=>/3 pages/.test(x.textContent))[0].querySelector('.c-ci rect, .c-ci line')!==null,ov:document.scrollingElement.scrollWidth-innerWidth};});
  ok(vw+' : « au moins 3 pages vues » testée : 40 % contre 44 %, Z du test de proportions, ligne sélectionnable pour le graphique',s.mA===0.4&&s.mB===0.44&&Math.abs(s.z-s.ze)<1e-9&&s.sel&&s.bar&&s.ov<=0,s);
  await p.evaluate(()=>[...document.querySelectorAll('#gst-app .mrw[data-act=sel]')].filter(x=>/3 pages/.test(x.textContent))[0].click());await p.waitForTimeout(600);
  const g=await p.evaluate(()=>({t:(document.querySelector('#gst-app .detail h3')||{}).textContent,svg:!!document.querySelector('#gst-app .detail svg, #gst-app .detail canvas')}));
  ok(vw+' : le graphique séquentiel affiche cette métrique après sélection',/3 pages/.test(g.t)&&g.svg,g);
  ok(vw+' : aucune erreur de script',errs.length===0,errs);await p.close(); }
 console.log(res.join('\n'));console.log(fails?`❌ ${fails} échec(s) sur ${res.length}`:`✅ ${res.length}/${res.length}`);await b.close();process.exit(fails?1:0);})();
