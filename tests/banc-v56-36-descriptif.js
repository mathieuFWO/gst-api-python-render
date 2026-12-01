// Banc v56-36 : totaux non testables acceptés en indicateurs descriptifs (par visiteur, sans test), moyenne déjà calculée écartée, contrôle « off » reconnu.
// Données fictives de même forme que l'export réel (deux dimensions, montants, volumes, moyenne).
const { chromium } = require('playwright'); const path=require('path');
const FILE=process.argv[2]||path.join(__dirname,'..','calculateur-sequentiel-v56-36.html');
const res=[]; let fails=0; const ok=(n,c,i)=>{res.push((c?'✅ ':'❌ ')+n+(i!==undefined?' — '+JSON.stringify(i):''));if(!c)fails++;};
const R=[['t','off','nouveau','non',6000,1200,60,19.5,1100,17000,'60000.50'],['t','carte','nouveau','non',5900,1230,66,19.1,1250,17300,'61800.25'],['t','off','ancien','non',4000,1300,22,16.2,5900,22000,'62000.00'],['t','carte','ancien','non',4100,1320,28,15.6,6400,22400,'62900.75'],['t','off','nouveau','oui',1100,250,6,19.9,750,3500,'11800.10'],['t','carte','nouveau','oui',800,235,6,20.5,1000,3300,'10400.40']];
const H='MVT - Test;MVT - Variante;Ancienneté;Carte;Visiteurs;Visiteurs convertis;Ajouts au panier;CA moyen TTC (utilisateurs);Quantités produits;Pages vues;CA TTC (visites)';
const csv=m=>H+'\n'+R.map(r=>r.map((x,i)=>i>=4&&i!==7&&i!==10?Math.round(x*m):i===10?(parseFloat(x)*m).toFixed(2):x).join(';')).join('\n')+'\n';
const tot=(v,i)=>R.filter(r=>r[1]===v).reduce((a,r)=>a+parseFloat(r[i]),0);
const fr=(x,d)=>x.toLocaleString('fr-FR',{minimumFractionDigits:d,maximumFractionDigits:d});const dg=v=>Math.abs(v)>=100?1:Math.abs(v)>=1?2:3;
const exp=i=>{const a=tot('off',i)/tot('off',4),b=tot('carte',i)/tot('carte',4),l=Math.round((b/a-1)*1e4)/100;return [fr(a,dg(a)),fr(b,dg(b)),(l>0?'+':'')+fr(l,2)+' %'];};
const clean=t=>t.replace(/ | /g,' ');
(async()=>{ const b=await chromium.launch();
 for(const vw of [360,1280]){ const p=await b.newPage({viewport:{width:vw,height:900}});p.errs=[];p.on('pageerror',e=>p.errs.push(String(e)));p.on('dialog',d=>d.accept());
  await p.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await p.goto('file://'+path.resolve(FILE));await p.waitForTimeout(200);
  const setD=async(f,v)=>{await p.fill('[data-d='+f+']',v);await p.dispatchEvent('[data-d='+f+']','change');await p.waitForTimeout(250);};
  const tick=async()=>{await p.evaluate(()=>document.querySelectorAll('#gst-app .dv-ck input').forEach(x=>{if(!x.checked)x.click()}));await p.waitForTimeout(250);};
  await p.evaluate(c=>window.GST.openCSV(c,'t.csv'),csv(1));await p.waitForTimeout(300);await setD('startDate','2026-10-05');
  let d=await p.evaluate(()=>({ctl:document.querySelector('#gst-da').selectedOptions[0].textContent,mets:[...document.querySelectorAll('#gst-app .dv-m')].map(e=>(e.querySelector('input[data-dm=name]')||{value:e.querySelector('.dv-nn')&&e.querySelector('.dv-nn').textContent}).value+'|'+e.querySelector('.pill').textContent+'|'+e.querySelector('input[type=checkbox]').checked+'|'+e.querySelector('input[type=checkbox]').disabled),n:document.querySelector('#gst-app .dv-sec:last-of-type .kicker .num').textContent,err:document.querySelectorAll('#gst-app .err').length,ov:document.scrollingElement.scrollWidth-innerWidth}));
  ok(vw+' : « off » est pris comme contrôle',d.ctl==='off',d.ctl);
  ok(vw+' : volumes et montant proposés en « Descriptif », cochés ; la moyenne déjà calculée est écartée ; aucun message d\'erreur',d.mets.join('#')==='Visiteurs convertis|Taux|true|false#Ajouts au panier|Taux|true|false#CA moyen TTC (utilisateurs)|Moyenne|false|true#Quantités produits|Descriptif|true|false#Pages vues|Descriptif|true|false#CA TTC (visites)|Descriptif|true|false'&&d.err===0,d.mets);
  ok(vw+' : le compteur de métriques testées ne compte pas les descriptifs (2 / 15), sans débordement',/2 \/ 15/.test(d.n)&&d.ov<=0,d.n);
  await p.uncheck('#gst-app .dv-m.na input[data-dm=dinc] >> nth=1');await p.waitForTimeout(300);
  await tick();await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  let s=await p.evaluate(()=>{const st=window.GST.getState(),c=window.GST.compute();return {descr:st.descr.map(x=>x.name),nm:st.metrics.length,rows:c.weeks[0].rows.length,grp:[...document.querySelectorAll('#gst-app .grp h3')].map(x=>x.textContent),hint:(document.querySelectorAll('#gst-app .grp')[document.querySelectorAll('#gst-app .grp').length-1]||{}).textContent,dsr:[...document.querySelectorAll('#gst-app .mrw.dsr')].map(x=>({n:x.querySelector('.mn').textContent,a:x.querySelector('.c-a').textContent,b:x.querySelector('.c-b').textContent,l:x.querySelector('.lift').textContent,st:x.querySelector('.c-st').textContent,bar:!!x.querySelector('.c-ci rect'),act:x.getAttribute('data-act'),seg:!!x.querySelector('.sgl'),tip:!!x.querySelector('.tip')})),ov:document.scrollingElement.scrollWidth-innerWidth,errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent)};});
  ok(vw+' : import accepté ; l\'indicateur décoché n\'est pas repris ; les métriques testées restent 2',s.errs.length===0&&s.descr.join()==='Quantités produits,CA TTC (visites)'&&s.nm===2&&s.rows===2,s);
  ok(vw+' : groupe « Indicateurs descriptifs » après les métriques, avec la mise en garde',s.grp[s.grp.length-1]==='Indicateurs descriptifs'&&/sans test statistique/.test(s.hint),s.grp);
  const e1=exp(8),e2=exp(10);
  ok(vw+' : valeurs par visiteur et écarts justes (recalculés à part)',s.dsr.length===2&&[e1,e2].every((e,i)=>clean(s.dsr[i].a)===clean(e[0])&&clean(s.dsr[i].b)===clean(e[1])&&clean(s.dsr[i].l)===clean(e[2])),{vus:s.dsr.map(x=>[x.a,x.b,x.l]),attendus:[e1,e2]});
  ok(vw+' : aucune apparence de test : « Non testé », ni intervalle, ni p-value, ni sélection, ni segmentation',s.dsr.every(x=>/Non testé/.test(x.st)&&!x.bar&&!x.act&&!x.seg&&!x.tip)&&s.ov<=0,s.dsr.map(x=>x.st));
  // lecture suivante : mêmes colonnes
  await p.evaluate(c=>window.GST.openCSV(c,'t2.csv'),csv(2));await p.waitForTimeout(300);
  const same=await p.evaluate(()=>!!document.querySelector('#gst-app .dv-same'));await tick();await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  s=await p.evaluate(()=>{const st=window.GST.getState();return {n:st.weeks.length,descr:st.descr.map(x=>x.name),v:st.descr.map(x=>st.weeks[1].A.m[x.id]&&st.weeks[1].A.m[x.id].s),dsr:document.querySelectorAll('#gst-app .mrw.dsr').length};});
  ok(vw+' : lecture suivante : structure reconnue, mêmes indicateurs repris (et pas celui décoché), valeurs de la semaine 2',same&&s.n===2&&s.descr.join()==='Quantités produits,CA TTC (visites)'&&s.v[0]===2*tot('off',8)&&Math.abs(s.v[1]-2*tot('off',10))<0.02,s);
  // partage et rechargement local
  const link=await p.evaluate(()=>window.GST.share());const q=await b.newPage({viewport:{width:vw,height:900}});await q.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await q.goto('file://'+path.resolve(FILE)+'#t='+link);await q.waitForTimeout(2500);
  ok(vw+' : le lien de partage porte les indicateurs descriptifs',await q.evaluate(()=>document.querySelectorAll('#gst-app .mrw.dsr').length)===2);await q.close();
  // nettoyage : identifiant invalide, doublon, texte long
  const cs=await p.evaluate(()=>{const st=JSON.parse(JSON.stringify(window.GST.getState()));st.descr.push({id:'<x>',name:'a'},{id:st.metrics[0].id,name:'doublon'},{id:'ok1',name:'n'.repeat(300),src:'s'});localStorage.setItem('gstSeq_v40_zz',JSON.stringify(Object.assign(st,{name:'zz'})));return true;});
  await p.reload();await p.waitForTimeout(400);await p.selectOption('#gst-app [data-act=load]','gstSeq_v40_zz').catch(()=>{});await p.waitForTimeout(2500);
  const cl=await p.evaluate(()=>window.GST.getState().descr.map(x=>x.id.length+':'+x.name.length));
  ok(vw+' : état relu : identifiant invalide et doublon d\'une métrique écartés, nom borné à 120 caractères',cl.length===3&&cl[2]==='3:120',cl);
  ok(vw+' : aucune erreur de script',p.errs.length===0,p.errs);await p.close(); }
 console.log(res.join('\n'));console.log(fails?`❌ ${fails} échec(s) sur ${res.length}`:`✅ ${res.length}/${res.length}`);await b.close();process.exit(fails?1:0);})();
