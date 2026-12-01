# v56-36 : les totaux que l'outil ne peut pas tester (chiffre d'affaires, pages vues, quantités) sont acceptés et affichés par visiteur,
# dans un groupe « Indicateurs descriptifs », sans statut, intervalle ni p-value. Une moyenne déjà calculée reste écartée (elle ne s'additionne pas).
# Le contrôle est reconnu quand la variation s'appelle « off ».
s=open('repo/calculateur-sequentiel-v56-35.html',newline='').read()
NL='\r\n' if '\r\n' in s else '\n'
def rep(a,b,n=1):
    global s
    a=a.replace('\n',NL);b=b.replace('\n',NL)
    assert s.count(a)==n,(a[:80],s.count(a));s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# --- analyse : indicateur descriptif (dinc) ou moyenne déjà calculée
rep("""    return {src:m.src,name:ex?ex.name:m.name,type:m.type,col:m.col,col2:m.col2,na:na,include:""",
"""    var exD=(state.descr||[]).filter(function(x){return x.src===m.src;})[0],ratio=!!na&&/moyen|average|\\bavg\\b|\\bmoy\\b|\\btaux\\b|\\brate\\b|panier moyen|par (visite|visiteur|utilisateur|commande)/.test(n);
    return {src:m.src,name:ex?ex.name:m.name,type:m.type,col:m.col,col2:m.col2,na:na,ratio:ratio,did:exD?exD.id:null,dinc:!!na&&!ratio&&(state.weeks.length&&d.mode!=='serie'&&state.metrics.length?!!exD:true),include:""")
rep("""/contr|origin|reference|temoin|^a\\b/""","""/contr|origin|reference|temoin|baseline|^off$|^sans\\b|^a\\b/""")
# --- construction des lectures
rep("""        if(m.type==='continue'){var s=toNum(r[m.col]),ss=toNum(r[m.col2]);if(!isFinite(s)||!isFinite(ss)||ss<0)errs.push(lab+' : '+p[1]+' : « '+m.name+' » invalide.');o.m[m.id]={s:s,ss:ss};}""",
"""        if(m.type==='continue'){var s=toNum(r[m.col]),ss=toNum(r[m.col2]);if(!isFinite(s)||!isFinite(ss)||ss<0)errs.push(lab+' : '+p[1]+' : « '+m.name+' » invalide.');o.m[m.id]={s:s,ss:ss};}""")
rep("""      var r={};d.H.forEach(function(h,c){r[c]=rs.length===1?rs[0][c]:String(segSum(rs,c));});var n=toNum(r[d.cVis]),o={n:n,m:{}};""",
"""      var r={};d.H.forEach(function(h,c){r[c]=rs.length===1?rs[0][c]:String(segSum(rs,c));});var n=toNum(r[d.cVis]),o={n:n,m:{}};
      dsc.forEach(function(m){var sv=segSum(rs,m.col);if(isFinite(sv)&&sv>=0)o.m[m.did]={s:sv};});""")
rep("""  if(errs.length)return {errors:errs};
  inc.forEach(function(m){if(!m.id)m.id=uid();});""","""  if(errs.length)return {errors:errs};
  inc.forEach(function(m){if(!m.id)m.id=uid();});
  var dsc=d.metrics.filter(function(m){return m.na&&!m.ratio&&m.dinc&&!m.include;}).slice(0,MAX_METRICS);dsc.forEach(function(m){if(!m.did)m.did=uid();});""")
rep("""inc.forEach(function(m){a.m[m.id]=m.type==='continue'?{s:rs.length?segSum(rs,m.col):0,ss:rs.length?segSum(rs,m.col2):0}:{c:rs.length?segSum(rs,m.col):0};});o[p[0]]=a;""",
"""inc.forEach(function(m){a.m[m.id]=m.type==='continue'?{s:rs.length?segSum(rs,m.col):0,ss:rs.length?segSum(rs,m.col2):0}:{c:rs.length?segSum(rs,m.col):0};});o[p[0]]=a;""")
rep("""  return {weeks:all,metrics:inc.map(function(m){return {id:m.id,src:m.src,name:m.name.trim()||m.src,type:m.type,role:m.role,sens:m.sens,marge:m.marge};})};""",
"""  return {weeks:all,descr:dsc.map(function(m){return {id:m.did,src:m.src,name:m.name.trim()||m.src};}),metrics:inc.map(function(m){return {id:m.id,src:m.src,name:m.name.trim()||m.src,type:m.type,role:m.role,sens:m.sens,marge:m.marge};})};""")
rep("""  if(replace){state.metrics=res.metrics;""","""  if(replace)state.descr=res.descr;else{var kd=state.descr||[];res.descr.forEach(function(x){if(!kd.some(function(y){return y.id===x.id;}))kd.push(x);});state.descr=kd.slice(0,MAX_METRICS);}
  if(replace){state.metrics=res.metrics;""")
# --- état : nettoyage, partage, compte
rep("""  var arm=function(x){x=x&&typeof x==='object'?x:{};var r={n:num(x.n,NaN),m:{}}""",
"""  st.descr=(Array.isArray(o.descr)?o.descr:[]).slice(0,MAX_METRICS).filter(function(m){return m&&typeof m==='object'&&/^[A-Za-z0-9_-]{1,40}$/.test(m.id)&&!ids['#'+m.id];}).map(function(m){ids['#'+m.id]=m.id;return {id:m.id,src:str(m.src,160),name:str(m.name,120)||'Indicateur'};});
  var arm=function(x){x=x&&typeof x==='object'?x:{};var r={n:num(x.n,NaN),m:{}}""")
rep("""cleanState({name:j.name,plan:j.state.plan,metrics:j.state.metrics,labels:j.state.labels,weeks:j.state.weeks,map:j.state.map,sid:j.id})""","""cleanState({name:j.name,plan:j.state.plan,metrics:j.state.metrics,descr:j.state.descr,labels:j.state.labels,weeks:j.state.weeks,map:j.state.map,sid:j.id})""")
rep("""cleanState({name:o.n||'Test partagé',plan:o.p,metrics:o.m,labels:o.l,weeks:o.w,map:o.x,pres:o.r})""","""cleanState({name:o.n||'Test partagé',plan:o.p,metrics:o.m,descr:o.e,labels:o.l,weeks:o.w,map:o.x,pres:o.r})""")
rep("""cleanState({name:j.name,plan:j.state.plan,metrics:j.state.metrics,labels:j.state.labels,weeks:j.state.weeks,map:j.state.map,sid:j.id,pres:j.pres})""","""cleanState({name:j.name,plan:j.state.plan,metrics:j.state.metrics,descr:j.state.descr,labels:j.state.labels,weeks:j.state.weeks,map:j.state.map,sid:j.id,pres:j.pres})""")
rep("""m:state.metrics,l:state.labels,w:state.weeks,x:state.map||null,""","""m:state.metrics,e:state.descr&&state.descr.length?state.descr:undefined,l:state.labels,w:state.weeks,x:state.map||null,""")
rep("""state:{plan:state.plan,metrics:state.metrics,labels:state.labels,""","""state:{plan:state.plan,metrics:state.metrics,descr:state.descr||[],labels:state.labels,""")
rep("""metrics:[],labels:{A:'Contrôle',B:'Variante'},weeks:[],bounds:null,""","""metrics:[],descr:[],labels:{A:'Contrôle',B:'Variante'},weeks:[],bounds:null,""")
# --- import : lignes des indicateurs
cut("""if(m.na)return '<div class="dv-m off na"><input type="checkbox" disabled""","""
        return '<div class="dv-m'+(m.include&&m.role==='principale'?' on':'')""",
"""if(m.na&&m.ratio)return '<div class="dv-m off na"><input type="checkbox" disabled aria-label="'+esc(m.name)+' : non repris"><span class="dv-nn">'+esc(m.name)+'</span><span class="pill">Moyenne</span><span class="dv-na">Non repris : une moyenne déjà calculée ne s\\'additionne pas d\\'une ligne à l\\'autre. Importez plutôt le total correspondant, l\\'outil le ramène au visiteur.</span></div>';
        if(m.na)return '<div class="dv-m na'+(m.dinc?'':' off')+'"><input type="checkbox" data-dm="dinc" data-i="'+i+'"'+(m.dinc?' checked':'')+(locked?' disabled':'')+' aria-label="Afficher '+esc(m.name)+' par visiteur"><span class="dv-nn">'+esc(m.name)+'</span><span class="pill">Descriptif</span><span class="dv-na">Affiché par visiteur, sans test : '+(m.na==='montant'?'pour un montant, l\\'export ne donne que le total, pas la dispersion d\\'un visiteur à l\\'autre.':'ce total dépasse le nombre de visiteurs, ce n\\'est donc pas un nombre de visiteurs ayant fait l\\'action.')+'</span></div>';""")
rep("""<p class="hint" style="margin-top:12px"><b>Taux</b> : part des visiteurs ayant fait l\\'action. <b>Moyenne</b> : valeur moyenne par visiteur.""","""<p class="hint" style="margin-top:12px"><b>Taux</b> : part des visiteurs ayant fait l\\'action. <b>Moyenne</b> : valeur moyenne par visiteur. <b>Descriptif</b> : total ramené au visiteur, affiché sans test.""")
rep("""if(o&&!m.na&&!o.na){m.include=o.include;m.role=o.role;m.sens=o.sens;m.name=o.name;}});""","""if(o&&!m.na&&!o.na){m.include=o.include;m.role=o.role;m.sens=o.sens;m.name=o.name;}else if(o&&m.na&&o.na&&!m.ratio){m.dinc=o.dinc;m.did=o.did||m.did;}});""")
rep("""    if(m.na)return;if(g==='include')m.include=t.checked;else m[g]=t.value;""","""    if(g==='dinc'){if(m.na&&!m.ratio)m.dinc=t.checked;return later();}if(m.na)return;if(g==='include')m.include=t.checked;else m[g]=t.value;""")
# --- résultats : groupe descriptif
rep("""  var m=state.metrics.filter(function(x){return x.id===sel;})[0],mi=state.metrics.indexOf(m);""",
"""  var DS=(state.descr||[]).filter(function(x){return wk.A.m[x.id]&&wk.B.m[x.id]&&isFinite(wk.A.m[x.id].s)&&isFinite(wk.B.m[x.id].s);});
  if(DS.length){var fd=function(v){return v==null||!isFinite(v)?'—':nf(v,Math.abs(v)>=100?1:Math.abs(v)>=1?2:3);};
    h+='<div class="grp"><h3>Indicateurs descriptifs</h3><span class="hint">Par visiteur, sans test statistique : l\\'écart est donné à titre indicatif, rien ne dit s\\'il est fiable</span></div><div class="ml dsc">'
      +'<div class="mrw hd" aria-hidden="true"><span></span><span>Indicateur</span><span class="c-a">'+esc(state.labels.A)+'</span><span class="c-b">'+esc(state.labels.B)+'</span><span class="c-lift">Écart</span><div class="c-ci"></div><span class="c-st">Statut</span></div>'
      +DS.map(function(x){var a=wk.A.m[x.id].s/wk.A.n,b=wk.B.m[x.id].s/wk.B.n,l=a>0?b/a-1:null;return '<div class="mrw sub dsr"><span></span><div class="c-name"><div class="mn">'+esc(x.name)+'</div><div class="hint">par visiteur<span class="mob num"> · '+fd(a)+' → '+fd(b)+'</span></div></div><div class="c-a num">'+fd(a)+'</div><div class="c-b num">'+fd(b)+'</div><div class="c-lift"><span class="lift num">'+pct(l)+'</span></div><div class="c-ci"></div><div class="c-st"><span class="pill nc">Non testé</span></div></div>';}).join('')+'</div>';}
  var m=state.metrics.filter(function(x){return x.id===sel;})[0],mi=state.metrics.indexOf(m);""")
rep("""#gst-app .tpv{display:flex;""","""#gst-app .ml.dsc .mrw.dsr{border-top:1px solid var(--line);background:#fff}#gst-app .ml.dsc .mrw.dsr .mn{font-weight:700}#gst-app .ml.dsc .mrw.dsr .lift{color:var(--charcoal)}#gst-app .dv-m.na:not(.off) .dv-nn{color:var(--ink)}#gst-app .dv-m.na:not(.off) .pill{opacity:1}@media (max-width:760px){#gst-app .ml.dsc .mrw.dsr .c-lift{grid-column:1/3}}
#gst-app .tpv{display:flex;""")
assert s.count('v56.35')==1
s=s.replace('v56.35','v56.36')
open('repo/calculateur-sequentiel-v56-36.html','w',newline='').write(s);print(len(s))
