# v56-40 : lecteur de dispersion (export par utilisateur déposé une fois, l'outil mesure la dispersion de chaque métrique) et
# dispersions rangées par client, enregistrées dans le compte quand on est connecté (extension 0.4.5), sinon dans le navigateur.
s=open('repo/calculateur-sequentiel-v56-39.html',newline='').read()
NL='\r\n' if '\r\n' in s else '\n'
def rep(a,b,n=1):
    global s
    a=a.replace('\n',NL);b=b.replace('\n',NL)
    assert s.count(a)==n,(a[:80],s.count(a));s=s.replace(a,b)
def cut(a,b,new):
    global s
    a=a.replace('\n',NL);assert s.count(a)==1,(a[:60],s.count(a));i=s.index(a);j=s.index(b.replace('\n',NL),i);s=s[:i]+new.replace('\n',NL)+s[j:]

# --- mémoire des dispersions : par client, navigateur + compte
cut("""var CV_KEY='gstCv_v1';""","""var ORD={aov:""","""var CV_KEY='gstCv_v2',CV_SITE='gstCvSite';
function cvClean(o){var out={},ns=0;o=o&&typeof o==='object'&&o.sites&&typeof o.sites==='object'?o.sites:{};
  Object.keys(o).forEach(function(sn){var S=o[sn],name=String(sn).trim().slice(0,80),cols={},nc=0;if(ns>=40||!S||typeof S!=='object'||out[name])return;
    Object.keys(S).forEach(function(k){var x=S[k],v=x&&typeof x==='object'?Number(x.v):NaN,key=norm(k).slice(0,160);if(nc>=40||!key||!isFinite(v)||v<0.05||v>50)return;cols[key]={v:Math.round(v*1000)/1000,t:String(x.t==null?'':x.t).slice(0,80),d:/^\\d{4}-\\d{2}-\\d{2}$/.test(x.d)?x.d:''};nc++;});
    if(nc){out[name]=cols;ns++;}});return {sites:out};}
function cvAll(){try{return cvClean(JSON.parse(localStorage.getItem(CV_KEY)||'{}'));}catch(e){return {sites:{}};}}
function cvWrite(o,push){o=cvClean(o);try{localStorage.setItem(CV_KEY,JSON.stringify(o));}catch(e){}if(push&&ACC.user&&ACC.cvOk)accFetch('cv','PUT',o).catch(function(){});return o;}
/* À la connexion : les dispersions du compte complètent celles du navigateur (le compte l'emporte), puis l'ensemble est renvoyé au compte. */
function cvPull(){return accFetch('cv').then(function(j){ACC.cvOk=true;var L=cvAll().sites,S=cvClean(j).sites,n0=JSON.stringify(S);Object.keys(S).forEach(function(sn){L[sn]=L[sn]||{};Object.keys(S[sn]).forEach(function(k){L[sn][k]=S[sn][k];});});var M=cvWrite({sites:L},false);if(JSON.stringify(M.sites)!==n0)accFetch('cv','PUT',M).catch(function(){});},function(){ACC.cvOk=false;});}
function cvSite(){if(ui.cvSite!=null)return ui.cvSite;var v='';try{v=String(localStorage.getItem(CV_SITE)||'');}catch(e){}return ui.cvSite=v.trim().slice(0,80);}
function cvSites(){return Object.keys(cvAll().sites).filter(function(x){return x;}).sort(function(a,b){return a.localeCompare(b,'fr');});}
function cvRemember(list,test){var o=cvAll(),sn=cvSite();o.sites[sn]=o.sites[sn]||{};list.forEach(function(x){o.sites[sn][norm(x.col).slice(0,160)]={v:x.cv,t:String(test||'').slice(0,80),d:todayISO()};});cvWrite(o,true);}
function cvHint(src){var S=cvAll().sites[cvSite()],x=S?S[norm(src).slice(0,160)]:null;return x?{v:x.v,t:x.t||''}:null;}
/* Lecteur de dispersion : export avec une ligne par utilisateur (ou plusieurs, additionnées). Sert une fois par client, jamais à l'analyse elle-même. */
function cvFileParse(t,d){
  var H=t[0].map(function(h){return String(h).trim();}),N=H.map(norm),rows=t.slice(1),R={ok:false,err:''},lc=function(x){return String(x==null?'':x).trim().toLowerCase();},cA=lc(d.control),cB=lc(d.variant);
  var cV=-1;H.forEach(function(h,i){if(cV>=0)return;var a=false,b=false;for(var k=0;k<rows.length&&!(a&&b);k++){var v=lc(rows[k][i]);if(v===cA)a=true;else if(v===cB)b=true;}if(a&&b)cV=i;});
  if(cV<0){R.err='Export par utilisateur : aucune colonne ne contient les deux variations « '+d.control+' » et « '+d.variant+' ».';return R;}
  var cT=-1;if(d.cTest>=0&&d.test)H.forEach(function(h,i){if(cT<0&&i!==cV&&rows.some(function(r){return (r[i]||'').trim()===d.test;}))cT=i;});
  var distinct=function(i){var o={},n=0;rows.forEach(function(r){var v=(r[i]||'').trim();if(v&&!o['#'+v]){o['#'+v]=1;n++;}});return n;};
  var cI=-1,best=0;H.forEach(function(h,i){if(i===cV||i===cT||!/(^|[^a-z])(id|identifiant)([^a-z]|$)/.test(N[i]))return;var n=distinct(i);if(n>best){best=n;cI=i;}});
  if(cI<0||best<60){R.err='Export par utilisateur : aucune colonne d\\'identifiant reconnue (attendu : « ID Utilisateur », « Visiteur - ID »...).';return R;}
  var numCol=function(i){var ok=0,tot=0;rows.forEach(function(r){if((r[i]||'').trim()!==''){tot++;if(isFinite(toNum(r[i])))ok++;}});return tot>0&&ok/tot>=0.9;};
  var mc=[];H.forEach(function(h,i){if(i!==cV&&i!==cT&&i!==cI&&numCol(i))mc.push(i);});
  if(!mc.length){R.err='Export par utilisateur : aucune colonne de métrique numérique.';return R;}
  var U={A:{},B:{}},skip=0;
  rows.forEach(function(r){if(!r||r.join('').trim()==='')return;if(cT>=0&&(r[cT]||'').trim()!==d.test)return;var v=lc(r[cV]),arm=v===cA?'A':v===cB?'B':'';if(!arm)return;var id=(r[cI]||'').trim();if(!id||NA_RE.test(id)){skip++;return;}
    var a=U[arm]['#'+id];if(!a){a=U[arm]['#'+id]=mc.map(function(){return 0;});}mc.forEach(function(c,k){var x=toNum(r[c]);if(isFinite(x))a[k]+=x;});});
  var both=0;Object.keys(U.A).forEach(function(k){if(U.B[k]){both++;delete U.A[k];delete U.B[k];}});
  var nA=Object.keys(U.A).length,nB=Object.keys(U.B).length;
  if(nA<30||nB<30){R.err='Export par utilisateur : moins de 30 utilisateurs identifiés par variation ('+nA+' et '+nB+').';return R;}
  var st=function(arm,k){var s1=0,s2=0,n=0,o=U[arm];Object.keys(o).forEach(function(id){var x=o[id][k];s1+=x;s2+=x*x;n++;});var m=s1/n,v=(s2-s1*s1/n)/(n-1);return {n:n,s:s1,m:m,v:v>0?v:0};};
  var mets=mc.map(function(c,k){var a=st('A',k),b=st('B',k),mu=(a.s+b.s)/(a.n+b.n),pv=(a.v*(a.n-1)+b.v*(b.n-1))/(a.n+b.n-2),o={h:H[c],mA:a.m,mB:b.m,cvA:a.m>0?Math.sqrt(a.v)/a.m:null,cvB:b.m>0?Math.sqrt(b.v)/b.m:null,cv:mu>0?Math.sqrt(pv)/mu:null,mi:-1};
    o.st=!(mu>0)||o.cv==null||!(o.cv>0)?'vide':(o.cv<0.05||o.cv>50?'hors':(o.cvA>0&&o.cvB>0&&Math.max(o.cvA,o.cvB)/Math.min(o.cvA,o.cvB)>1.25?'fragile':'ok'));
    d.metrics.forEach(function(m,i){if(o.mi<0&&m.na&&!m.ratio&&norm(m.src)===norm(H[c]))o.mi=i;});return o;});
  return {ok:true,err:'',nA:nA,nB:nB,skip:skip,both:both,idCol:H[cI],mets:mets};
}
function cvFileRes(d){var F=ui.cvf;if(!F)return null;var key=[d.control,d.variant,d.test,d.metrics.map(function(m){return m.src+(m.na||'');}).join('|')].join('\\u0001');if(F.key!==key){F.key=key;F.res=d.control&&d.variant?cvFileParse(F.table,d):{ok:false,err:'Choisissez d\\'abord le contrôle et la variante.'};}return F.res;}
function cvFileOpen(text,name){
  if(!ui.draft)return;var hn=headLines(text);text=String(text).replace(/^\\uFEFF/,'');if(hn)text=text.split(/\\r?\\n/).slice(hn).join('\\n');var t=/^PK/.test(text)?[]:parseCSV(text);
  ui.cvf={file:String(name||'').slice(0,120),table:t,key:null,res:null};if(t.length<3||t[0].length<3){ui.cvf.key='x';ui.cvf.res={ok:false,err:/^PK/.test(text)?'Export par utilisateur : c\\'est un classeur Excel. Enregistrez-le en CSV.':'Export par utilisateur illisible : il faut une ligne d\\'en-têtes puis une ligne par utilisateur.'};ui.cvf.fixed=true;}
  render();
}
function cvFileRead(f){var rd=new FileReader();rd.onload=function(){var t=rd.result;if(t.indexOf('\\uFFFD')>=0){var r2=new FileReader();r2.onload=function(){cvFileOpen(r2.result,f.name);};r2.readAsText(f,'windows-1252');}else cvFileOpen(t,f.name);};rd.readAsText(f,'utf-8');}
function cvBlock(d){
  var F=ui.cvf,Rz=F?(F.fixed?F.res:cvFileRes(d)):null,cl=cleanLabs(d.control,d.variant),sites=cvSites(),site=cvSite(),fx=function(v){return v==null||!isFinite(v)?'—':nf(v,Math.abs(v)>=100?1:2);};
  var h='<div class="dv-sec dv-dsp"><div class="kicker"><span>Dispersion · facultatif</span></div>'
    +'<div class="dv-dspt"><label for="gst-cvsite">Client ou site</label><input id="gst-cvsite" type="text" data-cvsite list="gst-cvsites" maxlength="80" value="'+esc(site)+'" placeholder="ex. nom du client"><datalist id="gst-cvsites">'+sites.map(function(x){return '<option value="'+esc(x)+'">';}).join('')+'</datalist>'
    +'<span class="hint">Les dispersions sont rangées par client : seules celles de ce client sont proposées. '+(ACC.user&&ACC.cvOk?'Elles sont enregistrées dans votre compte.':'Elles restent dans ce navigateur'+(ACC.user?' (extension du site à mettre à jour pour les garder dans le compte).':' ; connectez-vous pour les retrouver ailleurs.'))+'</span></div>';
  if(Rz&&Rz.ok){var okm=Rz.mets.filter(function(x){return x.st==='ok'&&x.mi>=0;});
    h+='<p class="dv-read">'+ICON.ok+'<span><b>'+esc(F.file)+'</b> · <b class="num">'+nf(Rz.nA)+'</b> utilisateurs pour '+esc(cl[0])+', <b class="num">'+nf(Rz.nB)+'</b> pour '+esc(cl[1])+', identifiés par « '+esc(Rz.idCol)+' ».'
      +(Rz.both?' <b class="num">'+nf(Rz.both)+'</b> utilisateur'+(Rz.both>1?'s vus':' vu')+' dans les deux variations ('+nf(Rz.both/(Rz.nA+Rz.nB+Rz.both)*100,1)+' %), écarté'+(Rz.both>1?'s':'')+'.':'')
      +(Rz.skip?' <b class="num">'+nf(Rz.skip)+'</b> ligne'+(Rz.skip>1?'s':'')+' sans identifiant écartée'+(Rz.skip>1?'s':'')+' : ce sont les visiteurs non identifiés, regroupés par l\\'export.':'')+'</span></p>'
      +'<div class="dv-dspl">'+Rz.mets.map(function(x,i){var m=x.mi>=0?d.metrics[x.mi]:null,done=m&&m.cv>0&&x.cv!=null&&Math.abs(m.cv-Math.round(x.cv*1000)/1000)<1e-9;
        return '<div class="dv-dspr'+(x.st==='vide'||x.st==='hors'?' off':'')+'"><span class="dv-dspn">'+esc(x.h)+'</span><span class="dv-dspm num">'+fx(x.mA)+' · '+fx(x.mB)+'</span>'
          +'<span class="dv-dspv">'+(x.st==='vide'?'<span class="hint">Non renseignée dans cet export</span>':x.st==='hors'?'<span class="hint">Dispersion hors des bornes acceptées ('+cvTxt(x.cv)+')</span>':'<b class="num">'+cvTxt(x.cv)+'</b>'+(x.st==='fragile'?' <span class="dv-dspw">fragile : '+cvTxt(x.cvA)+' et '+cvTxt(x.cvB)+' selon la variation, quelques valeurs extrêmes pèsent lourd</span>':''))+'</span>'
          +'<span class="dv-dspa">'+(x.st==='ok'||x.st==='fragile'?(m?(done?'<span class="hint">'+ICON.ok+' appliquée</span>':'<button type="button" class="link" data-act="cvapply" data-v="'+i+'">Appliquer</button>'):'<span class="hint">aucune colonne de ce nom dans le fichier principal</span>'):'')+'</span></div>';}).join('')+'</div>'
      +'<p class="hint dv-ordn">Moyennes par utilisateur ('+esc(cl[0])+' · '+esc(cl[1])+') puis dispersion (écart-type ÷ moyenne). Mesure faite sur les utilisateurs identifiés de ce fichier : elle sert de référence pour ce client, sur une durée de test comparable.</p>'
      +'<p class="row">'+(okm.length>1||(okm.length===1&&!(d.metrics[okm[0].mi].cv>0))?'<button type="button" data-act="cvapply" data-v="all">Appliquer les dispersions fiables ('+okm.length+')</button>':'')+'<button type="button" class="link" data-act="cvfx">Retirer ce fichier</button></p>';}
  else h+=(Rz&&!Rz.ok?'<div class="err" role="alert">'+esc(Rz.err)+'</div>':'')
    +'<p class="muted dv-ordp">Pour tester une moyenne (pages vues, quantités, chiffre d\\'affaires), l\\'outil a besoin de sa <b>dispersion</b>. Saisissez-la dans la ligne de la métrique, ou mesurez-la une fois : déposez un export avec <b>une ligne par utilisateur</b> (variation, identifiant, métriques), sur un test passé de durée comparable.</p>'
    +'<p class="row"><button type="button" data-act="cvpick">'+(F?'Choisir un autre export':'Mesurer depuis un export par utilisateur')+'</button>'+(F?'<button type="button" class="link" data-act="cvfx">Retirer</button>':'')+'</p>';
  return h+'</div>';
}
""")
rep("""cvRemember(res.cvs,state.name);""","""cvRemember(res.cvs,state.name);ui.cvf=null;""")
rep("""function openDraft(text,name,lm){
  ui.ord=null;ui.error='';""","""function openDraft(text,name,lm){
  ui.ord=null;ui.cvf=null;ui.error='';""")
rep("""  else if(name==='cancel'){ui.draft=null;ui.ord=null;}""","""  else if(name==='cancel'){ui.draft=null;ui.ord=null;ui.cvf=null;}
  else if(name==='cvfx'){ui.cvf=null;}
  else if(name==='cvpick'){var ci=document.createElement('input');ci.type='file';ci.accept='.csv,.txt,.tsv,text/csv';ci.onchange=function(){if(ci.files&&ci.files[0])cvFileRead(ci.files[0]);};ci.click();return;}
  else if(name==='cvapply'){var cd=ui.draft,cr=cd&&ui.cvf?(ui.cvf.fixed?ui.cvf.res:cvFileRes(cd)):null;if(cr&&cr.ok&&!state.weeks.length)cr.mets.forEach(function(x,i){if(x.mi<0||x.cv==null||(v==='all'?x.st!=='ok':(String(i)!==String(v)||(x.st!=='ok'&&x.st!=='fragile'))))return;var cm=cd.metrics[x.mi];if(cm&&cm.na&&!cm.ratio&&!cm.cvx){cm.cv=Math.round(x.cv*1000)/1000;cm.cvRaw=null;cm.dinc=true;}});}""")
rep("""  if(t.matches('[data-f=file]')){if(t.files[0])readFile(t.files[0]);return;}""","""  if(t.matches('[data-f=file]')){if(t.files[0])readFile(t.files[0]);return;}
  if(t.hasAttribute('data-cvsite')){ui.cvSite=String(t.value).trim().slice(0,80);try{localStorage.setItem(CV_SITE,ui.cvSite);}catch(e){}return later();}""")
rep("""return accFetch('me').then(function(m){ACC.user=m.user||null;});""","""return accFetch('me').then(function(m){ACC.user=m.user||null;if(ACC.user)return cvPull();});""")
rep("""compute:compute,openCSV:openDraft,openOrders:ordOpen,""","""compute:compute,openCSV:openDraft,openOrders:ordOpen,openCv:cvFileOpen,cv:{all:cvAll,pull:cvPull},""")
rep("""      +(d.mode==='instantane'&&!d.api&&(!state.weeks.length||state.metrics.some(isOrd))?ordBlock(d):'')""","""      +(!state.weeks.length&&d.mode==='instantane'&&d.metrics.some(function(m){return m.na&&!m.ratio;})?cvBlock(d):'')
      +(d.mode==='instantane'&&!d.api&&(!state.weeks.length||state.metrics.some(isOrd))?ordBlock(d):'')""")
rep("""'<button type="button" class="link" data-act="cvuse" data-v="'+i+'">Reprendre '+cvTxt(hx.v)+(hx.t?' (test « '+esc(hx.t)+' »)':'')+'</button>'""","""'<button type="button" class="link" data-act="cvuse" data-v="'+i+'">Reprendre '+cvTxt(hx.v)+(cvSite()?' · '+esc(cvSite()):'')+(hx.t?' (test « '+esc(hx.t)+' »)':'')+'</button>'""")
rep("""#gst-app .dv-cv{display:flex;""","""#gst-app .dv-dsp .row{margin-top:12px}#gst-app .dv-dspt{display:grid;grid-template-columns:auto minmax(0,280px) minmax(0,1fr);gap:8px 14px;align-items:center;margin-bottom:12px}#gst-app .dv-dspt label{font-weight:600;margin:0}#gst-app .dv-dsp button:not(.link){min-height:44px}#gst-app .dv-dsp .link{min-height:44px;padding:0 2px;font-size:13px}
#gst-app .dv-dspl{border:1px solid var(--line);border-radius:6px;margin-top:12px;overflow:hidden}#gst-app .dv-dspr{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr) minmax(0,2fr) minmax(0,1.3fr);gap:6px 14px;align-items:center;padding:8px 12px;border-top:1px solid var(--line);font-size:14px}#gst-app .dv-dspr:first-child{border-top:0}#gst-app .dv-dspr.off{color:var(--charcoal)}#gst-app .dv-dspn{font-weight:600;overflow-wrap:anywhere}#gst-app .dv-dspm{color:var(--charcoal)}#gst-app .dv-dspw{color:#B3392B;font-size:13px}#gst-app .dv-dspa{justify-self:end;text-align:right}#gst-app .dv-dspa .hint svg{vertical-align:-3px}
@media (max-width:760px){#gst-app .dv-dspt{grid-template-columns:minmax(0,1fr)}#gst-app .dv-dspr{grid-template-columns:minmax(0,1fr) auto}#gst-app .dv-dspv,#gst-app .dv-dspa{grid-column:1/-1;justify-self:start;text-align:left}}
#gst-app .dv-cv{display:flex;""")
assert s.count('v56.39')==1
s=s.replace('v56.39','v56.40')
open('repo/calculateur-sequentiel-v56-40.html','w',newline='').write(s);print(len(s))
