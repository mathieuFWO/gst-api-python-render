// Banc v56-37 : fichier des commandes (une ligne par commande ou par ligne de commande) : panier moyen, CA par visiteur, articles par commande testés ;
// totaux sans test rangés dans les métriques secondaires ; une quantité n'est pas lue comme un taux. Données fictives. Valeurs attendues recalculées ici, à part.
const { chromium } = require('playwright'); const path=require('path');
const FILE=process.argv[2]||path.join(__dirname,'..','calculateur-sequentiel-v56-37.html');
const res=[]; let fails=0; const ok=(n,c,i)=>{res.push((c?'✅ ':'❌ ')+n+(i!==undefined?' — '+JSON.stringify(i):''));if(!c)fails++;};
// --- fichier principal : deux appareils par variation (pour vérifier l'absence de segmentation sur les métriques de commandes)
const MAIN=m=>'Test;Variante;Appareil;Visiteurs;Visiteurs convertis;Quantités ajoutées;Pages vues;CA TTC (visites)\n'+[['t','off','Mobile',600,30,40,2000,'2100.50'],['t','off','Desktop',400,25,30,1500,'1900.00'],['t','carte','Mobile',610,34,45,2100,'2500.25'],['t','carte','Desktop',390,27,33,1480,'2050.00']].map(r=>r.map((x,i)=>i>=3&&i<7?Math.round(x*m):i===7?(parseFloat(x)*m).toFixed(2):x).join(';')).join('\n')+'\n';
// --- commandes : générateur déterministe
let seed=7;const rnd=()=>{seed=(seed*1103515245+12345)%2147483648;return seed/2147483648;};
function orders(nA,nB,tag){const L=[];const mk=(arm,n,base)=>{for(let i=0;i<n;i++){const id=tag+arm+i,vis=i%9===8?'v'+tag+arm+(i-1):'v'+tag+arm+i,lines=i%4===0?2:1;for(let k=0;k<lines;k++){const amt=Math.round((base+rnd()*60+(k?15:0))*100)/100,q=1+Math.floor(rnd()*3);L.push({arm,id,vis,amt,q});}}};mk('off',nA,30);mk('carte',nB,36);return L;}
const csvO=(L,extra)=>'Test;Variante;Commande - ID;Visiteur - ID;Montant TTC;Quantité\n'+L.map(o=>['t',o.arm,o.id,o.vis,String(o.amt).replace('.',','),o.q].join(';')).join('\n')+'\n'+(extra||'');
function expect(L,nVis){const E={};for(const arm of ['off','carte']){const O={},U={};L.filter(o=>o.arm===arm).forEach(o=>{O[o.id]=O[o.id]||{a:0,q:0,v:o.vis};O[o.id].a+=o.amt;O[o.id].q+=o.q;});Object.values(O).forEach(o=>{U[o.v]=(U[o.v]||0)+o.a;});
  const a=Object.values(O).map(o=>o.a),q=Object.values(O).map(o=>o.q),u=Object.values(U),sum=x=>x.reduce((s,v)=>s+v,0),sq=x=>x.reduce((s,v)=>s+v*v,0);E[arm]={n:a.length,s:sum(a),ss:sq(a),q:sum(q),qq:sq(q),vv:sq(u),nu:u.length,N:nVis[arm]};}return E;}
const welch=(s1,ss1,n1,s2,ss2,n2)=>{const m1=s1/n1,m2=s2/n2,v1=(ss1-s1*s1/n1)/(n1-1),v2=(ss2-s2*s2/n2)/(n2-1);return {mA:m1,mB:m2,z:(m2-m1)/Math.sqrt(v1/n1+v2/n2)};};
const near=(a,b,t)=>Math.abs(a-b)<=(t||1e-6)*Math.max(1,Math.abs(b));
const fr=(x,d)=>x.toLocaleString('fr-FR',{minimumFractionDigits:d,maximumFractionDigits:d});const clean=t=>String(t).replace(/ | /g,' ');
(async()=>{ const b=await chromium.launch();
 for(const vw of [360,1280]){ seed=7;const p=await b.newPage({viewport:{width:vw,height:900}});p.errs=[];p.on('pageerror',e=>p.errs.push(String(e)));p.on('dialog',d=>d.accept());
  await p.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await p.goto('file://'+path.resolve(FILE));await p.waitForTimeout(200);
  const setD=async(f,v)=>{await p.fill('[data-d='+f+']',v);await p.dispatchEvent('[data-d='+f+']','change');await p.waitForTimeout(250);};
  const tick=async()=>{await p.evaluate(()=>document.querySelectorAll('#gst-app .dv-ck input').forEach(x=>{if(!x.checked)x.click()}));await p.waitForTimeout(250);};
  const ov=()=>p.evaluate(()=>document.scrollingElement.scrollWidth-innerWidth);
  const mets=()=>p.evaluate(()=>[...document.querySelectorAll('#gst-app .dv-m')].map(e=>(e.querySelector('input[data-dm=name]')||{value:e.querySelector('.dv-nn')&&e.querySelector('.dv-nn').textContent}).value+'|'+e.querySelector('.pill').textContent+'|'+e.querySelector('input[type=checkbox]').checked+'|'+[...e.querySelectorAll('select[data-dm=role] option')].map(o=>o.value).join(',')));
  await p.evaluate(c=>window.GST.openCSV(c,'t.csv'),MAIN(1));await p.waitForTimeout(300);await setD('startDate','2026-10-05');
  let v=await p.evaluate(()=>({blk:(document.querySelector('#gst-app .dv-ord')||{}).textContent||'',btn:!!document.querySelector('#gst-app [data-act=ordpick]'),h:document.querySelector('#gst-app [data-act=ordpick]').getBoundingClientRect().height}));
  ok(vw+' : bloc « Commandes · facultatif » proposé à l\'import, bouton de 44 px au moins',/facultatif/i.test(v.blk)&&/une ligne par commande/.test(v.blk)&&v.btn&&v.h>=44&&await ov()<=0,v.h);
  let m0=await mets();
  ok(vw+' : une quantité sous le nombre de visiteurs n\'est pas lue comme un taux ; totaux en « Sans test »',m0.join('#')==='Visiteurs convertis|Taux|true|principale,garde-fou,secondaire#Quantités ajoutées|Sans test|true|#Pages vues|Sans test|true|#CA TTC (visites)|Sans test|true|',m0);
  // fichier sans les variations
  await p.evaluate(c=>window.GST.openOrders(c,'cmd.csv'),'Variante;Commande - ID;Montant TTC\nx;1;10,5\ny;2;11\nx;3;12\n');await p.waitForTimeout(300);
  v=await p.evaluate(()=>({err:(document.querySelector('#gst-app .dv-ord .err')||{}).textContent||'',n:document.querySelectorAll('#gst-app .dv-m').length}));
  ok(vw+' : fichier de commandes sans les deux variations : refusé avec un message, rien n\'est ajouté',/aucune colonne ne contient les deux variations/.test(v.err)&&v.n===4,v);
  // fichier valide, avec une ligne sans montant, une commande dans les deux variations, une autre variation
  const L1=orders(40,44,'a'),E1=expect(L1,{off:1000,carte:1000});
  await p.evaluate(c=>window.GST.openOrders(c,'commandes-s1.csv'),csvO(L1,'t;off;zz1;vz1;;1\nt;off;zz2;vz2;20;1\nt;carte;zz2;vz2;20;1\nt;autre;zz3;vz3;99;1\n'));await p.waitForTimeout(400);
  v=await p.evaluate(()=>({t:(document.querySelector('#gst-app .dv-ord')||{}).textContent||'',err:document.querySelectorAll('#gst-app .dv-ord .err').length}));m0=await mets();
  ok(vw+' : commandes lues : nombres et totaux par variation, colonnes nommées, lignes écartées signalées',!v.err&&clean(v.t).includes(E1.off.n+' commandes pour off (total '+clean(fr(E1.off.s,2))+')')&&clean(v.t).includes(E1.carte.n+' pour carte (total '+clean(fr(E1.carte.s,2))+')')&&/commande « Commande - ID »/.test(v.t)&&/visiteur « Visiteur - ID »/.test(v.t)&&/1 ligne écartée/.test(v.t)&&/1 commande vue dans les deux variations/.test(v.t)&&await ov()<=0,clean(v.t).slice(0,260));
  ok(vw+' : trois métriques « Moyenne » ajoutées, cochées, jamais proposées en principale',m0.slice(4).join('#')==='Panier moyen|Moyenne|true|garde-fou,secondaire#CA par visiteur|Moyenne|true|garde-fou,secondaire#Articles par commande|Moyenne|true|garde-fou,secondaire',m0.slice(4));
  await tick();await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  let s=await p.evaluate(()=>{const st=window.GST.getState(),c=window.GST.compute(),w=c.weeks[0];const R={};w.rows.forEach(r=>{R[r.metric.name]={mA:r.st&&r.st.mA,mB:r.st&&r.st.mB,z:r.st&&r.st.z,lo:r.st&&r.st.lo,hi:r.st&&r.st.hi,role:r.metric.role,src:r.metric.src,v:st.weeks[0].A.m[r.metric.id]};});
    const row=n=>[...document.querySelectorAll('#gst-app .mrw:not(.hd):not(.sub)')].filter(x=>x.querySelector('.mn')&&x.querySelector('.mn').firstChild.textContent===n)[0];const T=n=>{const x=row(n);return x?{a:x.querySelector('.c-a').textContent,b:x.querySelector('.c-b').textContent,seg:!!x.querySelector('.sgl'),tip:x.querySelector('.tip').textContent,hint:x.querySelector('.hint').textContent,bar:!!x.querySelector('.c-ci rect, .c-ci line')}:null;};
    return {R,errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent),pm:T('Panier moyen'),rpv:T('CA par visiteur'),qty:T('Articles par commande'),conv:T('Visiteurs convertis'),grp:[...document.querySelectorAll('#gst-app .grp h3')].map(x=>x.textContent),dsr:[...document.querySelectorAll('#gst-app .mrw.dsr')].map(x=>x.querySelector('.mn').textContent+'|'+x.querySelector('.c-st').textContent.trim()+'|'+x.closest('.ml').previousElementSibling.querySelector('h3').textContent),dims:(st.weeks[0].dims||[]).length,dimKeys:Object.keys(st.weeks[0].dims[0].v[0].A.m).length,ov:document.scrollingElement.scrollWidth-innerWidth};});
  const A=E1.off,B=E1.carte,wP=welch(A.s,A.ss,A.n,B.s,B.ss,B.n),wR=welch(A.s,A.vv,A.N,B.s,B.vv,B.N),wQ=welch(A.q,A.qq,A.n,B.q,B.qq,B.n);
  const eq=(r,w)=>r&&near(r.mA,w.mA)&&near(r.mB,w.mB)&&near(r.z,w.z,1e-5);
  ok(vw+' : import accepté sans erreur',s.errs.length===0,s.errs);
  ok(vw+' : panier moyen : moyennes par commande et Z identiques au calcul indépendant (Welch sur les commandes)',eq(s.R['Panier moyen'],wP)&&s.R['Panier moyen'].v.n===A.n,{vu:s.R['Panier moyen'],attendu:wP});
  ok(vw+' : CA par visiteur : visiteurs sans commande comptés pour zéro, achats d\'un même visiteur regroupés',eq(s.R['CA par visiteur'],wR)&&s.R['CA par visiteur'].v.n==null&&A.vv>A.ss,{vu:s.R['CA par visiteur'],attendu:wR});
  ok(vw+' : articles par commande : identique au calcul indépendant',eq(s.R['Articles par commande'],wQ),{vu:s.R['Articles par commande'],attendu:wQ});
  ok(vw+' : intervalle encadrant l\'écart observé pour les trois métriques',['Panier moyen','CA par visiteur','Articles par commande'].every(n=>{const r=s.R[n],l=r.mB/r.mA-1;return r.lo<l&&l<r.hi;}));
  ok(vw+' : affichage : valeurs à 2 décimales, intervalle tracé, mention « par commande », ligne « Commandes » dans l\'infobulle',s.pm&&clean(s.pm.a)===clean(fr(wP.mA,2))&&clean(s.pm.b)===clean(fr(wP.mB,2))&&s.pm.bar&&/par commande/.test(s.pm.hint)&&clean(s.pm.tip).includes('Commandes'+A.n+B.n)&&/Moyenne par commande/.test(s.pm.tip)&&/p-value/.test(s.pm.tip)&&/par visiteur/.test(s.rpv.hint)&&/Moyenne par visiteur/.test(s.rpv.tip),s.pm&&{a:s.pm.a,b:s.pm.b,e:[fr(wP.mA,2),fr(wP.mB,2)],bar:s.pm.bar,hint:s.pm.hint,rh:s.rpv.hint,tip:s.pm.tip.slice(150,420),rt:/Moyenne par visiteur/.test(s.rpv.tip)});
  ok(vw+' : pas de segmentation proposée sur les métriques de commandes ; elle reste sur les autres',s.dims===1&&s.conv.seg&&!s.pm.seg&&!s.rpv.seg&&!s.qty.seg&&s.dimKeys===1,{dims:s.dims,k:s.dimKeys});
  ok(vw+' : totaux sans test rangés dans « Métriques secondaires », pastille « Sans test » ; plus de groupe à part',!s.grp.includes('Indicateurs descriptifs')&&s.dsr.length===3&&s.dsr.every(x=>/\|Sans test\|Métriques secondaires$/.test(x))&&s.ov<=0,s.dsr);
  // semaine 2 sans le fichier des commandes
  const L2=L1.concat(orders(35,38,'b')),E2=expect(L2,{off:2000,carte:2000});
  await p.evaluate(c=>window.GST.openCSV(c,'t2.csv'),MAIN(2));await p.waitForTimeout(300);
  v=await p.evaluate(()=>({warn:(document.querySelector('#gst-app .dv-ord .dv-warn')||{}).textContent||'',same:!!document.querySelector('#gst-app .dv-same')}));
  await tick();await p.click('[data-act=apply]');await p.waitForTimeout(600);
  let e2=await p.evaluate(()=>({errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent).join(' '),n:window.GST.getState().weeks.length}));
  ok(vw+' : lecture suivante sans fichier des commandes : alerte dans le bloc, import refusé, rien n\'est ajouté',/Ce test suit « Panier moyen »/.test(v.warn)&&/ajoutez le fichier des commandes/.test(e2.errs)&&e2.n===1,{warn:v.warn.slice(0,80),errs:e2.errs.slice(0,120)});
  // commandes plus anciennes (cumul qui baisse)
  await p.evaluate(c=>window.GST.openOrders(c,'court.csv'),csvO(L1.slice(0,30).concat(L1.filter(o=>o.arm==='carte').slice(0,30))));await p.waitForTimeout(300);await tick();await p.click('[data-act=apply]');await p.waitForTimeout(600);
  e2=await p.evaluate(()=>({errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent).join(' '),n:window.GST.getState().weeks.length}));
  ok(vw+' : commandes cumulées en baisse : refusé',/commandes cumulées baissent/.test(e2.errs)&&e2.n===1,e2.errs.slice(0,160));
  await p.evaluate(c=>window.GST.openOrders(c,'commandes-s2.csv'),csvO(L2));await p.waitForTimeout(300);await tick();await p.click('[data-act=apply]');await p.waitForTimeout(2500);
  s=await p.evaluate(()=>{const st=window.GST.getState(),c=window.GST.compute(),w=c.weeks[1];const R={};w.rows.forEach(r=>{R[r.metric.name]={mA:r.st&&r.st.mA,mB:r.st&&r.st.mB,z:r.st&&r.st.z};});return {n:st.weeks.length,R,ids:st.metrics.filter(m=>/^@commandes:/.test(m.src)).length,errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent)};});
  const A2=E2.off,B2=E2.carte;
  ok(vw+' : lecture suivante avec le fichier : semaine 2 ajoutée, mêmes métriques, valeurs du cumul',s.n===2&&s.ids===3&&eq(s.R['Panier moyen'],welch(A2.s,A2.ss,A2.n,B2.s,B2.ss,B2.n))&&eq(s.R['CA par visiteur'],welch(A2.s,A2.vv,A2.N,B2.s,B2.vv,B2.N)),s);
  // partage : l'effectif propre (commandes) survit au nettoyage de l'état
  const link=await p.evaluate(()=>window.GST.share());const q=await b.newPage({viewport:{width:vw,height:900}});await q.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await q.goto('file://'+path.resolve(FILE)+'#t='+link);await q.waitForTimeout(2500);
  const sh=await q.evaluate(()=>{const c=window.GST.compute(),r=c.weeks[1].rows.filter(r=>r.metric.name==='Panier moyen')[0];return r&&r.st?{mA:r.st.mA,z:r.st.z}:null;});
  ok(vw+' : lien de partage : panier moyen identique après rechargement',sh&&near(sh.mA,s.R['Panier moyen'].mA)&&near(sh.z,s.R['Panier moyen'].z,1e-5),sh);await q.close();
  ok(vw+' : aucune erreur de script',p.errs.length===0,p.errs);await p.close();
  // plus d'acheteurs que de visiteurs ; commandes ajoutées en cours de test ; fichier sans identifiants
  const r2=await b.newPage({viewport:{width:vw,height:900}});r2.on('dialog',d=>d.accept());await r2.route('**/*',r=>r.request().url().startsWith('file://')?r.continue():r.fulfill({status:200,body:''}));await r2.goto('file://'+path.resolve(FILE));await r2.waitForTimeout(200);
  const small='Variante;Visiteurs;Visiteurs convertis\noff;30;10\ncarte;31;11\n';
  await r2.evaluate(c=>window.GST.openCSV(c,'p.csv'),small);await r2.waitForTimeout(300);await r2.fill('[data-d=startDate]','2026-10-05');await r2.dispatchEvent('[data-d=startDate]','change');await r2.waitForTimeout(250);
  await r2.evaluate(c=>window.GST.openOrders(c,'c.csv'),csvO(L1));await r2.waitForTimeout(300);await r2.evaluate(()=>document.querySelectorAll('#gst-app .dv-ck input').forEach(x=>{if(!x.checked)x.click()}));await r2.waitForTimeout(250);await r2.click('[data-act=apply]');await r2.waitForTimeout(600);
  let x=await r2.evaluate(()=>({errs:[...document.querySelectorAll('#gst-app .err')].map(e=>e.textContent).join(' '),n:window.GST.getState().weeks.length}));
  ok(vw+' : plus d\'acheteurs que de visiteurs : import refusé (périodes différentes)',/plus d'acheteurs/.test(x.errs)&&x.n===0,x.errs.slice(0,140));
  await r2.click('[data-act=ordx]');await r2.waitForTimeout(300);
  await r2.evaluate(c=>window.GST.openOrders(c,'sansid.csv'),'Variante;Montant\n'+[12.5,30,18.25,44].map(a=>'off;'+a).join('\n')+'\n'+[15.5,33,21.25,40,19].map(a=>'carte;'+a).join('\n')+'\n');await r2.waitForTimeout(300);
  x=await r2.evaluate(()=>({t:(document.querySelector('#gst-app .dv-ord')||{}).textContent||'',m:[...document.querySelectorAll('#gst-app .dv-m input[data-dm=name]')].map(e=>e.value)}));
  ok(vw+' : fichier sans identifiants ni quantité : une ligne = une commande, deux métriques, limites dites',/4 commandes pour off/.test(clean(x.t))&&/chaque ligne compte pour une commande/.test(x.t)&&/suppose une commande par acheteur/.test(x.t)&&x.m.join()==='Visiteurs convertis,Panier moyen,CA par visiteur',x.m);
  await r2.click('[data-act=ordx]');await r2.waitForTimeout(300);await r2.click('[data-act=apply]');await r2.waitForTimeout(2000);
  await r2.evaluate(c=>window.GST.openCSV(c,'p2.csv'),'Variante;Visiteurs;Visiteurs convertis\noff;60;20\ncarte;62;22\n');await r2.waitForTimeout(300);
  const blk=await r2.evaluate(()=>!!document.querySelector('#gst-app .dv-ord'));await r2.evaluate(c=>window.GST.openOrders(c,'c.csv'),'Variante;Montant\noff;12\noff;14\ncarte;13\ncarte;18\n');await r2.waitForTimeout(300);
  await r2.evaluate(()=>document.querySelectorAll('#gst-app .dv-ck input').forEach(x=>{if(!x.checked)x.click()}));await r2.waitForTimeout(250);await r2.click('[data-act=apply]');await r2.waitForTimeout(2000);
  const fin=await r2.evaluate(()=>({w:window.GST.getState().weeks.length,m:window.GST.getState().metrics.length}));
  ok(vw+' : test démarré sans commandes : le bloc n\'est plus proposé aux lectures suivantes, rien n\'est ajouté en cours de route',!blk&&fin.w===2&&fin.m===1,{blk,fin});await r2.close(); }
 console.log(res.join('\n'));console.log(fails?`❌ ${fails} échec(s) sur ${res.length}`:`✅ ${res.length}/${res.length}`);await b.close();process.exit(fails?1:0);})();
