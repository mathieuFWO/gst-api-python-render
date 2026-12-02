// Banc v56-39 : dispersion étalonnée. Un total devient une moyenne testée quand on saisit sa dispersion par visiteur. Données fictives ; valeurs attendues recalculées ici.
const { chromium } = require('playwright'); const path=require('path');
const FILE=process.argv[2]||path.join(__dirname,'..','calculateur-sequentiel-v56-39.html');
const res=[]; let fails=0; const ok=(n,c,i)=>{res.push((c?'✅ ':'❌ ')+n+(i!==undefined?' — '+JSON.stringify(i):''));if(!c)fails++;};
const V={off:[['Mobile',600,30,2000,2100.5],['Desktop',400,25,1500,1900]],carte:[['Mobile',610,34,2150,2500.25],['Desktop',390,27,1520,2050]]};
const MAIN=m=>'Variante;Appareil;Visiteurs;Visiteurs convertis;Pages vues;CA TTC (visites)\n'+Object.keys(V).map(a=>V[a].map(r=>[a,r[0],r[1]*m,r[2]*m,r[3]*m,(r[4]*m).toFixed(2)].join(';')).join('\n')).join('\n')+'\n';
const tot=(a,i,m)=>V[a].reduce((s,r)=>s+r[i]*m,0);
const zCv=(sA,nA,sB,nB,cv)=>{const mA=sA/nA,mB=sB/nB;return {mA,mB,z:(mB-mA)/Math.sqrt(Math.pow(cv*mA,2)/nA+Math.pow(cv*mB,2)/nB)};};
const near=(a,b,t)=>Math.abs(a-b)<=(t||1e-9)*Math.max(1,Math.abs(b));const clean=t=>String(t).replace(/ | /g,' ');
// --- cohérence avec des données par visiteur : la dispersion mesurée, réinjectée sur les seuls totaux, redonne le Z du test exact
let seed=3;const rnd=()=>{seed=(seed*1103515245+12345)%2147483648;return seed/2147483648;};
(function(){const gen=(n,k)=>{const x=[];for(let i=0;i<n;i++)x.push(1+Math.floor(-Math.log(1-rnd())*k));return x;};const a=gen(4000,2.5),b=gen(4000,2.65);const S=x=>x.reduce((s,v)=>s+v,0),Q=x=>x.reduce((s,v)=>s+v*v,0);
 const vA=(Q(a)-S(a)**2/a.length)/(a.length-1),vB=(Q(b)-S(b)**2/b.length)/(b.length-1),zW=(S(b)/b.length-S(a)/a.length)/Math.sqrt(vA/a.length+vB/b.length);
 const cv=Math.sqrt(((Q(a)-S(a)**2/a.length)+(Q(b)-S(b)**2/b.length))/(a.length+b.length-2))/((S(a)+S(b))/(a.length+b.length));const zE=zCv(S(a),a.length,S(b),b.length,cv).z;
 ok('méthode : sur 8 000 visiteurs simulés, le Z estimé depuis les totaux et la dispersion s\'écarte de moins de 3 % du Z exact',Math.abs(zE/zW-1)<0.03,{exact:+zW.toFixed(4),estime:+zE.toFixed(4),cv:+cv.toFixed(3)});})();
(async()=>{ const b=await chromium.launch();
 for(const vw of [360,1280]){ const ctx=await b.newContext({viewport:{width:vw,height:900}});const errs=[];
  const open=async()=>{const p=await ctx.newPage();p.on('pageerror',e=>errs.push(String(e)));p.on('dialog',d=>d.accept());await p.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await p.goto('file://'+path.resolve(FILE));await p.waitForTimeout(250);return p;};
  const setD=async(p,f,v)=>{await p.fill('[data-d='+f+']',v);await p.dispatchEvent('[data-d='+f+']','change');await p.waitForTimeout(250);};
  const tick=async p=>{await p.evaluate(()=>document.querySelectorAll('#gst-app .dv-ck input').forEach(x=>{if(!x.checked)x.click()}));await p.waitForTimeout(250);};
  const rows=p=>p.evaluate(()=>[...document.querySelectorAll('#gst-app .dv-m')].map(e=>({n:(e.querySelector('input[data-dm=name]')||{value:e.querySelector('.dv-nn')&&e.querySelector('.dv-nn').textContent}).value,pill:e.querySelector('.pill').textContent,cv:e.querySelector('input[data-dm=cv]')?e.querySelector('input[data-dm=cv]').value+'|'+e.querySelector('input[data-dm=cv]').disabled:null,h:e.querySelector('input[data-dm=cv]')?e.querySelector('input[data-dm=cv]').getBoundingClientRect().height:0,t:(e.querySelector('.dv-na')||{}).textContent||'',use:(e.querySelector('[data-act=cvuse]')||{}).textContent||''})));
  const setCv=async(p,name,v)=>{const i=await p.evaluate(n=>[...document.querySelectorAll('#gst-app .dv-m')].findIndex(e=>e.querySelector('.dv-nn')&&e.querySelector('.dv-nn').textContent===n),name);const sel=`#gst-app .dv-m:nth-of-type(${i+1}) input[data-dm=cv]`;const h=await p.$$('#gst-app .dv-m');await (await h[i].$('input[data-dm=cv]')).fill(v);await (await h[i].$('input[data-dm=cv]')).dispatchEvent('change');await p.waitForTimeout(300);};
  const ov=p=>p.evaluate(()=>document.scrollingElement.scrollWidth-innerWidth);
  let p=await open();await p.evaluate(c=>window.GST.openCSV(c,'t.csv'),MAIN(1));await p.waitForTimeout(300);await setD(p,'name','Test dispersion');await setD(p,'startDate','2026-10-05');
  let r=await rows(p);
  ok(vw+' : chaque total « Sans test » propose un champ « Dispersion par visiteur » de même hauteur que les autres champs (42 px), vide, facultatif',r[1].pill==='Sans test'&&r[1].cv==='|false'&&r[2].cv==='|false'&&r[1].h>=42&&/Facultatif/.test(r[1].t)&&r[0].cv===null&&await ov(p)<=0,{h:r[1].h,ov:await ov(p),t:r[1].t});
  await setCv(p,'Pages vues','abc');r=await rows(p);
  ok(vw+' : saisie invalide : message, la métrique reste sans test',r[1].pill==='Sans test'&&/Valeur attendue entre 0,05 et 50/.test(r[1].t),r[1].t.slice(-60));
  await setCv(p,'Pages vues','500');r=await rows(p);const big=r[1].pill==='Sans test'&&/Valeur attendue/.test(r[1].t);
  await setCv(p,'Pages vues','1,4');r=await rows(p);
  ok(vw+' : valeur hors bornes refusée ; « 1,4 » acceptée : pastille « Estimée », hypothèse dite',big&&r[1].pill==='Estimée'&&/dispersion de 1,40/.test(clean(r[1].t))&&/même répartition/.test(r[1].t)&&r[2].pill==='Sans test'&&await ov(p)<=0,r[1].t.slice(0,120));
  await tick(p);await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  const read=(pg,wi)=>pg.evaluate(wi=>{const st=window.GST.getState(),c=window.GST.compute(),w=c.weeks[wi],x=w.rows.filter(r=>/Pages vues/.test(r.metric.name))[0];const row=[...document.querySelectorAll('#gst-app .mrw[data-act=sel]')].filter(e=>/^Pages vues/.test(e.querySelector('.mn').textContent))[0];
    return {src:x&&x.metric.src,type:x&&x.metric.type,role:x&&x.metric.role,mA:x&&x.st&&x.st.mA,mB:x&&x.st&&x.st.mB,z:x&&x.st&&x.st.z,lo:x&&x.st&&x.st.lo,hi:x&&x.st&&x.st.hi,n:st.weeks.length,nm:st.metrics.length,hint:row?row.querySelector('.hint').textContent:'',tip:row?row.querySelector('.tip').textContent:'',seg:row?!!row.querySelector('.sgl'):false,bar:row?!!row.querySelector('.c-ci rect, .c-ci line'):false,dsr:[...document.querySelectorAll('#gst-app .mrw.dsr .mn')].map(e=>e.textContent),errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent),ov:document.scrollingElement.scrollWidth-innerWidth};},wi);
  let s=await read(p,0);const e1=zCv(tot('off',3,1),1000,tot('carte',3,1),1000,1.4);
  ok(vw+' : import accepté ; métrique « moyenne » secondaire portant sa dispersion, l\'autre total reste sans test',s.errs.length===0&&s.src==='@cv=1.4@Pages vues'&&s.type==='continue'&&s.role==='secondaire'&&s.nm===2&&s.dsr.join()==='CA TTC (visites)',s);
  ok(vw+' : moyennes par visiteur et Z identiques au calcul indépendant ; intervalle autour de l\'écart',near(s.mA,e1.mA)&&near(s.mB,e1.mB)&&near(s.z,e1.z,1e-7)&&s.lo<s.mB/s.mA-1&&s.mB/s.mA-1<s.hi,{vu:[s.mA,s.mB,s.z],attendu:e1});
  ok(vw+' : affichage : « fiabilité estimée, dispersion 1,40 », p-value et hypothèse dans l\'infobulle, intervalle tracé, segmentation proposée',/fiabilité estimée, dispersion 1,40/.test(clean(s.hint))&&/p-value/.test(s.tip)&&/estimés : dispersion par visiteur de 1,40/.test(clean(s.tip))&&s.bar&&s.seg&&s.ov<=0,s.hint);
  await p.evaluate(()=>[...document.querySelectorAll('#gst-app .mrw[data-act=sel]')].filter(e=>/^Pages vues/.test(e.querySelector('.mn').textContent))[0].click());await p.waitForTimeout(500);
  await p.evaluate(()=>{const b=[...document.querySelectorAll('#gst-app .sgl')].filter(x=>/Pages vues/.test(x.getAttribute('aria-label')))[0];b&&b.click();});await p.waitForTimeout(400);
  const g=await p.evaluate(()=>({t:(document.querySelector('#gst-app .detail h3')||{}).textContent,sub:[...document.querySelectorAll('#gst-app .mrw.sub:not(.dsr)')].map(x=>x.querySelector('.mn').textContent+' '+x.querySelector('.c-a').textContent)}));
  ok(vw+' : sélectionnable pour le graphique séquentiel ; détail par appareil calculé (3,33 et 3,75 pages)',/Trajectoire : Pages vues/.test(g.t)&&g.sub.join('|')==='Mobile 3,33|Desktop 3,75',g);
  // lecture suivante
  await p.evaluate(c=>window.GST.openCSV(c,'t2.csv'),MAIN(2));await p.waitForTimeout(300);const same=await p.evaluate(()=>!!document.querySelector('#gst-app .dv-same'));
  await p.evaluate(()=>{const f=document.querySelector('[data-act=dvfull]');f&&f.click();});await p.waitForTimeout(300);r=await rows(p);
  await tick(p);await p.click('[data-act=apply]');await p.waitForTimeout(2500);s=await read(p,1);const e2=zCv(tot('off',3,2),2000,tot('carte',3,2),2000,1.4);
  ok(vw+' : lecture suivante : structure reconnue, dispersion verrouillée à 1,4, champ absent des totaux restés sans test, semaine 2 calculée',same&&r[1].cv==='1,4|true'&&r[1].pill==='Estimée'&&r[2].cv===null&&s.n===2&&s.errs.length===0&&near(s.z,e2.z,1e-7),{same,cv:r[1].cv,z:s.z,att:e2.z});
  const link=await p.evaluate(()=>window.GST.share());const q=await b.newPage({viewport:{width:vw,height:900}});await q.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await q.goto('file://'+path.resolve(FILE)+'#t='+link);await q.waitForTimeout(2500);const sh=await read(q,1);
  ok(vw+' : lien de partage : même Z, mention « fiabilité estimée » conservée',near(sh.z,e2.z,1e-7)&&/fiabilité estimée/.test(sh.hint),sh.hint);await q.close();
  // fichier suivant sans la colonne
  await p.evaluate(c=>window.GST.openCSV(c,'t3.csv'),MAIN(3).split('\n').map(l=>{const c=l.split(';');c.splice(4,1);return c.join(';');}).join('\n'));await p.waitForTimeout(300);await tick(p);await p.click('[data-act=apply]');await p.waitForTimeout(600);
  const miss=await p.evaluate(()=>({e:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent).join(' '),n:window.GST.getState().weeks.length}));
  ok(vw+' : colonne disparue à la lecture suivante : import refusé, colonne nommée',/« Pages vues » absente du fichier \(colonne « Pages vues »\)/.test(miss.e)&&miss.n===2,miss.e.slice(0,120));await p.close();
  // autre test du même navigateur : la valeur est proposée, pas appliquée
  p=await open();await p.evaluate(c=>window.GST.openCSV(c,'autre.csv'),MAIN(1));await p.waitForTimeout(300);await setD(p,'name','Autre test');await setD(p,'startDate','2026-10-05');r=await rows(p);
  const prop=r[1].pill==='Sans test'&&r[1].cv==='|false'&&/Reprendre 1,40 \(test « Test dispersion »\)/.test(clean(r[1].use))&&r[2].use==='';
  await p.click('#gst-app [data-act=cvuse]');await p.waitForTimeout(300);r=await rows(p);
  ok(vw+' : autre test : dernière dispersion proposée avec son test d\'origine, jamais appliquée d\'office ; un clic la reprend',prop&&r[1].pill==='Estimée'&&r[1].cv==='1,4|false'&&await ov(p)<=0,{prop,use:r[1].use,cv:r[1].cv});await p.close();
  // dispersion mesurée avec le fichier des commandes, puis réutilisée seule : même lecture
  p=await open();const N={off:1000,carte:1000};let O='Variante;Commande - ID;Visiteur - ID;Montant TTC\n';const sums={off:0,carte:0},sq={off:0,carte:0},cnt={off:0,carte:0};seed=5;
  for(const [arm,n,base] of [['off',55,30],['carte',61,33]])for(let i=0;i<n;i++){const a=Math.round((base+rnd()*80)*100)/100;sums[arm]+=a;sq[arm]+=a*a;cnt[arm]++;O+=[arm,arm+i,'v'+arm+i,String(a).replace('.',',')].join(';')+'\n';}
  const M2='Variante;Visiteurs;Visiteurs convertis;CA TTC (visites)\noff;1000;55;'+sums.off.toFixed(2)+'\ncarte;1000;61;'+sums.carte.toFixed(2)+'\n';
  await p.evaluate(c=>window.GST.openCSV(c,'m.csv'),M2);await p.waitForTimeout(300);await setD(p,'name','Avec commandes');await setD(p,'startDate','2026-10-05');await p.evaluate(c=>window.GST.openOrders(c,'o.csv'),O);await p.waitForTimeout(400);await tick(p);await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  const mo=await p.evaluate(()=>{const c=window.GST.compute(),x=c.weeks[0].rows.filter(r=>r.metric.name==='CA par visiteur')[0];const row=[...document.querySelectorAll('#gst-app .mrw[data-act=sel]')].filter(e=>/^CA par visiteur/.test(e.querySelector('.mn').textContent))[0];return {z:x.st.z,hint:row.querySelector('.hint').textContent,tip:row.querySelector('.tip').textContent};});
  const cvT=Math.sqrt(((sq.off-sums.off**2/1000)+(sq.carte-sums.carte**2/1000))/1998)/((sums.off+sums.carte)/2000),cvS=cvT.toLocaleString('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2});
  ok(vw+' : fichier des commandes : la dispersion mesurée du CA par visiteur est affichée (ligne et infobulle) et juste',clean(mo.hint).includes('dispersion mesurée '+clean(cvS))&&clean(mo.tip).includes('Dispersion mesurée (écart-type ÷ moyenne) : '+clean(cvS)),{hint:mo.hint,att:cvS});await p.close();
  p=await open();await p.evaluate(c=>window.GST.openCSV(c,'m.csv'),M2);await p.waitForTimeout(300);await setD(p,'name','Sans commandes');await setD(p,'startDate','2026-10-05');await setCv(p,'CA TTC (visites)',cvT.toFixed(3).replace('.',','));await tick(p);await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  const z2=await p.evaluate(()=>{const c=window.GST.compute(),x=c.weeks[0].rows.filter(r=>/CA TTC/.test(r.metric.name))[0];return x&&x.st?x.st.z:null;});
  ok(vw+' : cette dispersion ressaisie sur le seul total redonne le Z du fichier des commandes à moins de 3 %',z2!=null&&Math.abs(z2/mo.z-1)<0.03,{commandes:+mo.z.toFixed(4),estime:z2&&+z2.toFixed(4)});await p.close();
  ok(vw+' : aucune erreur de script',errs.length===0,errs);await ctx.close(); }
 console.log(res.join('\n'));console.log(fails?`❌ ${fails} échec(s) sur ${res.length}`:`✅ ${res.length}/${res.length}`);await b.close();process.exit(fails?1:0);})();
