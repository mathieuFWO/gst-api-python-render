# v56-37 : second fichier facultatif « une ligne par commande » : panier moyen, CA par visiteur et articles par commande deviennent des métriques testées.
# Les totaux sans test rejoignent les « Métriques secondaires » (pastille « Sans test ») ; une quantité n'est plus lue comme un taux.
s=open('repo/calculateur-sequentiel-v56-36.html',newline='').read()
NL='\r\n' if '\r\n' in s else '\n'
def rep(a,b,n=1):
    global s
    a=a.replace('\n',NL);b=b.replace('\n',NL)
    assert s.count(a)==n,(a[:80],s.count(a));s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));i=s.index(a);j=s.index(b,i);s=s[:i]+new.replace('\n',NL)+s[j:]

# --- statistique : une moyenne peut porter son propre effectif (commandes) au lieu des visiteurs
rep("""  var mA,mB,seP,seU,vA,vB;
  if(m.type==='continue'){mA=va.s/a.n;mB=vb.s/b.n;var sA=(va.ss-va.s*va.s/a.n)/(a.n-1),sB=(vb.ss-vb.s*vb.s/b.n)/(b.n-1);if(!(sA>=0)||!(sB>=0))return null;seU=Math.sqrt(sA/a.n+sB/b.n);seP=seU;vA=sA;vB=sB;}""",
"""  var mA,mB,seP,seU,vA,vB,nA=a.n,nB=b.n;
  if(m.type==='continue'){if(va.n!=null||vb.n!=null){nA=va.n;nB=vb.n;if(!(nA>1)||!(nB>1))return null;}
    mA=va.s/nA;mB=vb.s/nB;var sA=(va.ss-va.s*va.s/nA)/(nA-1),sB=(vb.ss-vb.s*vb.s/nB)/(nB-1);if(sA<0&&sA>-1e-6)sA=0;if(sB<0&&sB>-1e-6)sB=0;if(!(sA>=0)||!(sB>=0))return null;seU=Math.sqrt(sA/nA+sB/nB);seP=seU;vA=sA;vB=sB;}""")
rep("""seNi=Math.sqrt(vB/b.n+Math.pow(1-sg*marge,2)*vA/a.n);""","""seNi=Math.sqrt(vB/nB+Math.pow(1-sg*marge,2)*vA/nA);""")
rep("""Math.sqrt(vB/(b.n*mB*mB)+vA/(a.n*mA*mA))""","""Math.sqrt(vB/(nB*mB*mB)+vA/(nA*mA*mA))""")

# --- fichier des commandes : lecture
rep("""function lockErr(d){""","""/* Fichier des commandes (facultatif) : une ligne par commande, ou par ligne de commande. Donne ce qu'un export agrégé ne donne pas : la dispersion.
   aov : montant par commande ; qty : articles par commande ; rpv : montant par visiteur (les visiteurs sans commande comptent pour zéro). */
var ORD={aov:'Panier moyen',rpv:'CA par visiteur',qty:'Articles par commande'};
function isOrd(m){return !!m&&/^@commandes:/.test(m.src||'');}
function ordKind(m){return isOrd(m)?m.src.slice(11):'';}
function ordParse(t,d){
  var H=t[0].map(function(h){return String(h).trim();}),N=H.map(norm),rows=t.slice(1),R={ok:false,err:''};
  var numCol=function(i){var ok=0,tot=0;rows.forEach(function(r){if((r[i]||'').trim()!==''){tot++;if(isFinite(toNum(r[i])))ok++;}});return tot>0&&ok/tot>=0.9;};
  var cV=-1;H.forEach(function(h,i){if(cV>=0)return;var a=false,b=false;rows.forEach(function(r){var v=(r[i]||'').trim();if(v===d.control)a=true;else if(v===d.variant)b=true;});if(a&&b)cV=i;});
  if(cV<0){R.err='Fichier des commandes : aucune colonne ne contient les deux variations « '+d.control+' » et « '+d.variant+' ». Exportez les commandes avec la même colonne de variation que le fichier principal.';return R;}
  var cT=-1;if(d.cTest>=0&&d.test)H.forEach(function(h,i){if(cT<0&&i!==cV&&rows.some(function(r){return (r[i]||'').trim()===d.test;}))cT=i;});
  var find=function(re,num,not){for(var i=0;i<N.length;i++)if(i!==cV&&i!==cT&&re.test(N[i])&&!(not&&not.test(N[i]))&&(num==null||numCol(i)===num))return i;return -1;};
  var AMT=/\\bca\\b|chiffre|montant|revenue|revenu|turnover|amount|\\bttc\\b|\\bht\\b|prix|total/,QTY=/quantit|qty|articles|unites|(nb|nombre).*produit/;
  var cId=find(/(commande|order|transaction|achat).*(id|identifiant|numero|ref)|(id|identifiant|numero|ref).*(commande|order|transaction|achat)/,null);
  if(cId<0)cId=find(/commande|order|transaction/,null,new RegExp(AMT.source+'|'+QTY.source+'|nombre|\\\\bnb\\\\b|date|jour'));
  var cU=find(/(visiteur|visitor|utilisateur|user|client).*(id|identifiant)|(id|identifiant).*(visiteur|visitor|utilisateur|user|client)/,null);if(cU===cId)cU=-1;
  var cA=-1;for(var i=0;i<N.length;i++)if(i!==cV&&i!==cT&&i!==cId&&i!==cU&&AMT.test(N[i])&&!/quantit|moyen/.test(N[i])&&numCol(i)){cA=i;break;}
  if(cA<0)for(var j=0;j<N.length;j++)if(j!==cV&&j!==cT&&j!==cId&&j!==cU&&!QTY.test(N[j])&&numCol(j)&&rows.some(function(r){var x=toNum(r[j]);return isFinite(x)&&x!==Math.round(x);})){cA=j;break;}
  if(cA<0){R.err='Fichier des commandes : aucune colonne de montant reconnue (attendu : « Montant », « CA TTC », « Revenue »...).';return R;}
  var cQ=-1;for(var k=0;k<N.length;k++)if(k!==cV&&k!==cT&&k!==cId&&k!==cU&&k!==cA&&QTY.test(N[k])&&numCol(k)){cQ=k;break;}
  var ord={},seq=0,skip=0,conf=0;
  rows.forEach(function(r){if(!r||r.join('').trim()==='')return;if(cT>=0&&(r[cT]||'').trim()!==d.test)return;var v=(r[cV]||'').trim(),arm=v===d.control?'A':v===d.variant?'B':'';if(!arm)return;
    var a=toNum(r[cA]),id=cId>=0?(r[cId]||'').trim():'';if(!isFinite(a)||a<0||(cId>=0&&(!id||NA_RE.test(id)))){skip++;return;}
    var q=cQ>=0?toNum(r[cQ]):0;if(!isFinite(q)||q<0)q=0;var key=cId>=0?'#'+id:'r'+(seq++),o=ord[key];
    if(!o)ord[key]={arm:arm,a:a,q:q,u:cU>=0?(r[cU]||'').trim():''};else if(o.arm!==arm)o.bad=true;else{o.a+=a;o.q+=q;}});
  var S={A:{n:0,s:0,ss:0,q:0,qq:0,u:{}},B:{n:0,s:0,ss:0,q:0,qq:0,u:{}}};
  Object.keys(ord).forEach(function(key){var o=ord[key];if(o.bad){conf++;return;}var x=S[o.arm];x.n++;x.s+=o.a;x.ss+=o.a*o.a;x.q+=o.q;x.qq+=o.q*o.q;var uk=cU>=0&&o.u&&!NA_RE.test(o.u)?'#'+o.u:'?'+key;x.u[uk]=(x.u[uk]||0)+o.a;});
  ['A','B'].forEach(function(p){var x=S[p];x.vv=0;x.nu=0;Object.keys(x.u).forEach(function(uk){x.vv+=x.u[uk]*x.u[uk];x.nu++;});delete x.u;});
  if(S.A.n<2||S.B.n<2){R.err='Fichier des commandes : moins de deux commandes lues pour '+(S.A.n<2?'« '+d.control+' »':'« '+d.variant+' »')+'.';return R;}
  return {ok:true,err:'',A:S.A,B:S.B,skip:skip,conf:conf,hasQty:cQ>=0&&S.A.q+S.B.q>0,cols:{v:H[cV],id:cId>=0?H[cId]:'',amt:H[cA],qty:cQ>=0?H[cQ]:'',vis:cU>=0?H[cU]:''}};
}
/* Rattache le fichier des commandes au brouillon d'import : refait à chaque relecture (changement de contrôle, de test...). */
function ordAttach(d){
  if(!d)return;var old=d.metrics.filter(function(m){return m.ord;});d.metrics=d.metrics.filter(function(m){return !m.ord;});d.ord=null;
  if(!ui.ord||d.mode!=='instantane'||d.api||!d.control||!d.variant||(state.weeks.length&&!state.metrics.some(isOrd)))return;
  d.ord=ordParse(ui.ord.table,d);if(!d.ord.ok)return;
  ['aov','rpv','qty'].forEach(function(k){if(k==='qty'&&!d.ord.hasQty)return;var src='@commandes:'+k,ex=state.metrics.filter(function(x){return x.src===src;})[0],o=old.filter(function(x){return x.src===src;})[0];
    d.metrics.push({src:src,name:ex?ex.name:(o?o.name:ORD[k]),type:'continue',ord:k,na:'',ratio:false,did:null,dinc:false,include:ex?true:(o?o.include:(!state.metrics.length&&d.metrics.filter(function(m){return m.include;}).length<MAX_METRICS)),role:ex?ex.role:(o?o.role:'secondaire'),sens:ex?ex.sens:(o?o.sens:'hausse'),marge:ex?ex.marge:1,id:ex?ex.id:null});});
}
function ordOpen(text,name){
  if(!ui.draft)return;var hn=headLines(text);text=String(text).replace(/^\\uFEFF/,'');if(hn)text=text.split(/\\r?\\n/).slice(hn).join('\\n');var t=parseCSV(text);
  if(/^PK/.test(text)||t.length<3||t[0].length<2){ui.ord={file:String(name||'').slice(0,120),table:[['']]};ui.draft.metrics=ui.draft.metrics.filter(function(m){return !m.ord;});ui.draft.ord={ok:false,err:/^PK/.test(text)?'Fichier des commandes : c\\'est un classeur Excel. Enregistrez-le en CSV.':'Fichier des commandes illisible : il faut une ligne d\\'en-têtes puis une ligne par commande.'};return render();}
  ui.ord={file:String(name||'').slice(0,120),table:t};ui.draft.errors=[];ordAttach(ui.draft);render();
}
function ordRead(f){var rd=new FileReader();rd.onload=function(){var t=rd.result;if(t.indexOf('\\uFFFD')>=0){var r2=new FileReader();r2.onload=function(){ordOpen(r2.result,f.name);};r2.readAsText(f,'windows-1252');}else ordOpen(t,f.name);};rd.readAsText(f,'utf-8');}
function ordBlock(d){
  var O=d.ord,cl=cleanLabs(d.control,d.variant),need=state.weeks.length?state.metrics.filter(isOrd):[],late=state.weeks.length&&!need.length;
  var h='<div class="dv-sec dv-ord"><div class="kicker"><span>Commandes · facultatif</span></div>';
  if(O&&O.ok){var C=O.cols,nt=[];
    if(!C.id)nt.push('Aucun identifiant de commande reconnu : chaque ligne compte pour une commande.');
    if(!C.vis)nt.push('Sans identifiant visiteur, le CA par visiteur suppose une commande par acheteur : son intervalle est un peu trop étroit si des visiteurs commandent plusieurs fois.');
    if(O.skip)nt.push(nf(O.skip)+' ligne'+(O.skip>1?'s écartées':' écartée')+' (montant ou identifiant manquant).');
    if(O.conf)nt.push(nf(O.conf)+' commande'+(O.conf>1?'s vues':' vue')+' dans les deux variations, écartée'+(O.conf>1?'s':'')+'.');
    if(late)nt.push('Ce test a démarré sans ces métriques : elles ne peuvent pas être ajoutées en cours de route.');
    h+='<p class="dv-read">'+ICON.ok+'<span><b>'+esc(ui.ord.file)+'</b> · <b class="num">'+nf(O.A.n)+'</b> commandes pour '+esc(cl[0])+' (total <span class="num">'+nf(O.A.s,2)+'</span>), <b class="num">'+nf(O.B.n)+'</b> pour '+esc(cl[1])+' (total <span class="num">'+nf(O.B.s,2)+'</span>). Colonnes lues : variation « '+esc(C.v)+' », montant « '+esc(C.amt)+' »'+(C.id?', commande « '+esc(C.id)+' »':'')+(C.qty?', quantité « '+esc(C.qty)+' »':'')+(C.vis?', visiteur « '+esc(C.vis)+' »':'')+'.</span></p>'
      +(nt.length?'<p class="hint dv-ordn">'+nt.map(esc).join(' ')+'</p>':'')+'<p class="hint dv-ordn">Vérifiez que ces totaux sont ceux de la période du fichier principal. <button type="button" class="link" data-act="ordx">Retirer ce fichier</button></p>';}
  else h+=(O&&!O.ok?'<div class="err" role="alert">'+esc(O.err)+'</div>':'')
    +(need.length&&!(O&&O.ok)?'<div class="dv-warn" role="alert"><b>Ce test suit '+need.map(function(m){return '« '+esc(m.name)+' »';}).join(', ')+'.</b> Ajoutez le fichier des commandes couvrant la même période que ce fichier, du premier jour du test à la fin de la semaine.</div>':'')
    +'<p class="muted dv-ordp">Pour tester le <b>panier moyen</b> et le <b>CA par visiteur</b>, ajoutez un export avec <b>une ligne par commande</b> : variation, identifiant de commande, montant, et si possible quantité et identifiant visiteur. Même période que le fichier principal.'+(late?' À faire dès la première lecture : ces métriques ne s\\'ajoutent pas en cours de test.':'')+'</p>'
    +'<p class="row"><button type="button" data-act="ordpick">'+(O?'Choisir un autre fichier':'Ajouter le fichier des commandes')+'</button>'+(O?'<button type="button" class="link" data-act="ordx">Retirer</button>':'')+'</p>';
  return h+'</div>';
}
function lockErr(d){""")

# --- analyse : rattachement, et une quantité n'est jamais un nombre de visiteurs
rep("""replace(/\\.[a-z]+$/i,''));
  return d;
}""","""replace(/\\.[a-z]+$/i,''));
  ordAttach(d);
  return d;
}""")
rep("""      mets.push({src:h,name:h,type:'binaire',col:i,na:na});}});""","""      if(!na&&/quantit|pages? vues|nombre de pages/.test(N[i]))na='volume';
      mets.push({src:h,name:h,type:'binaire',col:i,na:na});}});""")

# --- construction des lectures
rep("""      inc.forEach(function(m){
        if(m.type==='continue'){var s=toNum(r[m.col])""","""      inc.forEach(function(m){
        if(m.ord){var X=d.ord&&d.ord.ok?d.ord[p[0]]:null;if(!X)return;if(X.nu>n&&!ordBad[p[0]]){ordBad[p[0]]=1;errs.push(lab+' : '+p[1]+' : le fichier des commandes compte plus d\\'acheteurs ('+nf(X.nu)+') que le fichier principal ne compte de visiteurs ('+nf(n)+'). Les deux fichiers ne couvrent sans doute pas la même période.');}
          o.m[m.id]=m.ord==='aov'?{s:X.s,ss:X.ss,n:X.n}:m.ord==='qty'?{s:X.q,ss:X.qq,n:X.n}:{s:X.s,ss:X.vv};return;}
        if(m.type==='continue'){var s=toNum(r[m.col])""")
rep("""  var keys=d.mode==='serie'?d.keys:[null],weeks=[];""","""  var keys=d.mode==='serie'?d.keys:[null],weeks=[],ordBad={};""")
rep("""state.metrics.forEach(function(m){if(!inc.some(function(x){return x.src===m.src;}))errs.push('Métrique « '+m.name+' » absente du fichier (colonne « '+m.src+' »).');});}""",
"""var ordMiss=state.metrics.filter(function(m){return isOrd(m)&&!inc.some(function(x){return x.src===m.src;});});if(ordMiss.length)errs.push(d.ord&&!d.ord.ok?d.ord.err:(d.ord&&d.ord.ok?'Le fichier des commandes ne donne pas '+ordMiss.map(function(m){return '« '+m.name+' »';}).join(', ')+' (colonne de quantité absente ?).':'Ce test suit '+ordMiss.map(function(m){return '« '+m.name+' »';}).join(', ')+' : ajoutez le fichier des commandes de la même période (bloc « Commandes » ci-dessous).'));
    state.metrics.forEach(function(m){if(!isOrd(m)&&!inc.some(function(x){return x.src===m.src;}))errs.push('Métrique « '+m.name+' » absente du fichier (colonne « '+m.src+' »).');});}""")
rep("""inc.forEach(function(m){a.m[m.id]=m.type==='continue'?{s:rs.length?segSum(rs,m.col):0""","""inc.forEach(function(m){if(m.ord)return;a.m[m.id]=m.type==='continue'?{s:rs.length?segSum(rs,m.col):0""")
rep("""errs.push('Semaine '+(j+1)+' : « '+m.name+' » cumulé baisse.');});});""","""errs.push('Semaine '+(j+1)+' : « '+m.name+' » cumulé baisse.');if(m.ord&&m.ord!=='rpv'&&c.m[m.id]&&p.m[m.id]&&c.m[m.id].n<p.m[m.id].n)errs.push('Semaine '+(j+1)+' : les commandes cumulées baissent ('+nf(p.m[m.id].n)+' → '+nf(c.m[m.id].n)+') pour « '+m.name+' ». Le fichier des commandes doit couvrir toute la période depuis le premier jour du test.');});});""")

# --- cycle de vie du fichier des commandes
rep("""function openDraft(text,name,lm){
  ui.error='';""","""function openDraft(text,name,lm){
  ui.ord=null;ui.error='';""")
rep("""  ui.draft=null;ui.rawTable=null;ui.apiQ=null;ui.week=null;ui.sel=null;ui.tab='resultats';""","""  ui.draft=null;ui.ord=null;ui.rawTable=null;ui.apiQ=null;ui.week=null;ui.sel=null;ui.tab='resultats';""")
rep("""  else if(name==='cancel'){ui.draft=null;}""","""  else if(name==='cancel'){ui.draft=null;ui.ord=null;}
  else if(name==='ordx'){ui.ord=null;if(ui.draft){ui.draft.errors=[];ordAttach(ui.draft);}}
  else if(name==='ordpick'){var oi=document.createElement('input');oi.type='file';oi.accept='.csv,.txt,.tsv,text/csv';oi.onchange=function(){if(oi.files&&oi.files[0])ordRead(oi.files[0]);};oi.click();return;}""")
rep("""compute:compute,openCSV:openDraft,""","""compute:compute,openCSV:openDraft,openOrders:ordOpen,""")

# --- import : bloc commandes, rôles, libellés
rep("""      +'<p class="row dv-act"><button type="button" class="pri big" data-act="apply">""","""      +(d.mode==='instantane'&&!d.api&&(!state.weeks.length||state.metrics.some(isOrd))?ordBlock(d):'')
      +'<p class="row dv-act"><button type="button" class="pri big" data-act="apply">""")
rep("""<select data-dm="role" data-i="'+i+'"'+(locked?' disabled':'')+'>'+[['principale','Principale'],['garde-fou','Garde-fou'],['secondaire','Secondaire']].map(""",
"""<select data-dm="role" data-i="'+i+'"'+(locked?' disabled':'')+'>'+[['principale','Principale'],['garde-fou','Garde-fou'],['secondaire','Secondaire']].filter(function(o){return !(m.ord&&o[0]==='principale');}).map(""")
rep("""'<span class="pill" title="'+(m.type==='continue'?'Valeur moyenne par visiteur (colonnes somme et somme des carrés)'""","""'<span class="pill" title="'+(m.ord?(m.ord==='rpv'?'Montant moyen par visiteur, calculé depuis le fichier des commandes':'Moyenne par commande, calculée depuis le fichier des commandes'):m.type==='continue'?'Valeur moyenne par visiteur (colonnes somme et somme des carrés)'""")
rep("""sel(m.role,[['principale','Principale'],['garde-fou','Garde-fou'],['secondaire','Secondaire']])""","""sel(m.role,[['principale','Principale'],['garde-fou','Garde-fou'],['secondaire','Secondaire']].filter(function(o){return !(isOrd(m)&&o[0]==='principale');}))""")
rep("""<span class="pill">Descriptif</span><span class="dv-na">Affiché par visiteur, sans test : '+(m.na==='montant'?'pour un montant, l\\'export ne donne que le total, pas la dispersion d\\'un visiteur à l\\'autre.':'ce total dépasse le nombre de visiteurs, ce n\\'est donc pas un nombre de visiteurs ayant fait l\\'action.')""",
"""<span class="pill">Sans test</span><span class="dv-na">Secondaire, affichée par visiteur sans test : '+(m.na==='montant'?'pour un montant, l\\'export ne donne que le total, pas la dispersion d\\'un visiteur à l\\'autre. Le fichier des commandes permet de la tester.':'ce total compte des événements, pas des visiteurs ayant fait l\\'action.')""")
rep("""<b>Descriptif</b> : total ramené au visiteur, affiché sans test.""","""<b>Sans test</b> : total ramené au visiteur, affiché parmi les secondaires sans intervalle ni p-value, faute de dispersion dans l\\'export.""")

# --- résultats : les totaux sans test rejoignent les métriques secondaires
rep("""    var rows=W.rows.filter(function(r){return r.metric.role===g[0];});if(!rows.length)return;""","""    var rows=W.rows.filter(function(r){return r.metric.role===g[0];}),ds=g[0]==='secondaire'?DS:[];if(!rows.length&&!ds.length)return;""")
rep("""rows.map(function(r){return metricRow(r,wk,ax,sel,g[0]==='principale')+segSub(r,wk,ax,cur);}).join('')+'</div>';
  });""","""rows.map(function(r){return metricRow(r,wk,ax,sel,g[0]==='principale')+segSub(r,wk,ax,cur);}).join('')
      +ds.map(function(x){var a=wk.A.m[x.id].s/wk.A.n,b=wk.B.m[x.id].s/wk.B.n,l=a>0?b/a-1:null;return '<div class="mrw sub dsr"><span></span><div class="c-name"><div class="mn">'+esc(x.name)+'</div><div class="hint">par visiteur · total de l\\'export, sans test<span class="mob num"> · '+fd(a)+' → '+fd(b)+'</span></div></div><div class="c-a num">'+fd(a)+'</div><div class="c-b num">'+fd(b)+'</div><div class="c-lift"><span class="lift num">'+pct(l)+'</span></div><div class="c-ci"></div><div class="c-st"><span class="pill nc">Sans test</span></div></div>';}).join('')+'</div>';
  });""")
rep("""  [['principale','Objectif principal','C\\'est lui qui décide.""","""  var DS=(state.descr||[]).filter(function(x){return wk.A.m[x.id]&&wk.B.m[x.id]&&isFinite(wk.A.m[x.id].s)&&isFinite(wk.B.m[x.id].s);}),fd=function(v){return v==null||!isFinite(v)?'—':nf(v,Math.abs(v)>=100?1:Math.abs(v)>=1?2:3);};
  [['principale','Objectif principal','C\\'est lui qui décide.""")
cut("""  var DS=(state.descr||[]).filter(function(x){return wk.A.m[x.id]&&wk.B.m[x.id]&&isFinite(wk.A.m[x.id].s)&&isFinite(wk.B.m[x.id].s);});
  if(DS.length){""","""  var m=state.metrics.filter(function(x){return x.id===sel;})[0],mi=""","")
s=s.replace('#gst-app .ml.dsc .mrw.dsr','#gst-app .ml .mrw.dsr')
assert '.ml.dsc' not in s

# --- lignes de résultat : commandes
rep("""if(st&&cont)tags.push('métrique continue, à lire avec prudence');""","""if(st&&isOrd(m))tags.push(ordKind(m)==='rpv'?'par visiteur, depuis le fichier des commandes':'par commande');else if(st&&cont)tags.push('métrique continue, à lire avec prudence');""")
rep("""(wk.dims&&wk.dims.length&&st?'<button type="button" class="sgl" """,""" (wk.dims&&wk.dims.length&&st&&!isOrd(m)?'<button type="button" class="sgl" """.strip())
rep("""  var m=r.metric;if(!wk.dims||!wk.dims.length||!ui.segX||!ui.segX[m.id]||!r.st)return '';""","""  var m=r.metric;if(!wk.dims||!wk.dims.length||!ui.segX||!ui.segX[m.id]||!r.st||isOrd(m))return '';""")
rep("""    +'<tr><td>'+(cont?'Somme':'Conversions')+'</td>""","""    +(cont&&va.n!=null?'<tr><td>Commandes</td><td class="num">'+nf(va.n)+'</td><td class="num">'+nf(vb.n)+'</td></tr>':'')
    +'<tr><td>'+(cont?'Somme':'Conversions')+'</td>""")
rep("""'<tr><td>'+(cont?'Moyenne par visiteur':'Taux')+'</td>""","""'<tr><td>'+(cont?(va.n!=null?'Moyenne par commande':'Moyenne par visiteur'):'Taux')+'</td>""")

# --- styles
rep("""#gst-app .dv-same{display:flex;""","""#gst-app .dv-ord button:not(.link){min-height:44px}@media (max-width:760px){#gst-app .ml .mrw.dsr .c-ci{display:none}}#gst-app .dv-ord .dv-ordn{margin-top:8px}#gst-app .dv-ord .dv-ordp{margin:4px 0 12px;max-width:760px}#gst-app .dv-ord .link{min-height:44px;padding:0 2px;font-size:13px}#gst-app .dv-ord .dv-warn{margin:0 0 12px}
#gst-app .dv-same{display:flex;""")
assert s.count('v56.36')==1
s=s.replace('v56.36','v56.37')
open('repo/calculateur-sequentiel-v56-37.html','w',newline='').write(s)
print(len(s))
