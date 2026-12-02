# v56-39 : dispersion étalonnée. Un total « Sans test » devient une moyenne testée quand on saisit sa dispersion par visiteur (écart-type ÷ moyenne),
# mesurée une fois sur le site. Un seul export. Résultat marqué « fiabilité estimée ». La dispersion mesurée d'une métrique testée est affichée pour être réutilisée.
s=open('repo/calculateur-sequentiel-v56-38.html',newline='').read()
NL='\r\n' if '\r\n' in s else '\n'
def rep(a,b,n=1):
    global s
    a=a.replace('\n',NL);b=b.replace('\n',NL)
    assert s.count(a)==n,(a[:80],s.count(a));s=s.replace(a,b)

rep("""var ORD={aov:""","""/* Dispersion étalonnée : la métrique porte sa dispersion dans sa source (« @cv=1.35@Pages vues »), sans champ nouveau côté serveur.
   À l'import, la somme des carrés est reconstruite : variance par visiteur = (dispersion × moyenne de la variation)². */
function isCv(m){return !!m&&/^@cv=[0-9.]+@/.test(m.src||'');}
function cvOf(m){return isCv(m)?parseFloat(m.src.slice(4)):NaN;}
function cvCol(m){return String(m.src||'').replace(/^@cv=[0-9.]+@/,'');}
function cvVal(s,n,cv){return {s:s,ss:(n-1)*Math.pow(cv*s/n,2)+s*s/n};}
function cvTxt(v){return nf(v,Math.abs(v)>=10?1:2);}
/* Dispersion mesurée d'une moyenne testée (écart-type ÷ moyenne, variations réunies) : c'est le chiffre à réutiliser pour les tests suivants du site. */
function cvMeasured(m,wk){var a=wk.A.m[m.id],b=wk.B.m[m.id];if(!a||!b||a.ss==null||b.ss==null)return null;var nA=a.n!=null?a.n:wk.A.n,nB=b.n!=null?b.n:wk.B.n;if(!(nA>1)||!(nB>1))return null;
  var v=((a.ss-a.s*a.s/nA)+(b.ss-b.s*b.s/nB))/(nA+nB-2),mu=(a.s+b.s)/(nA+nB);return v>=0&&mu>0?Math.sqrt(v)/mu:null;}
var CV_KEY='gstCv_v1';
function cvMem(){try{var o=JSON.parse(localStorage.getItem(CV_KEY)||'{}');return o&&typeof o==='object'?o:{};}catch(e){return {};}}
function cvRemember(list,test){try{var o=cvMem();list.forEach(function(x){o[norm(x.col).slice(0,160)]={v:x.cv,t:String(test||'').slice(0,80)};});var ks=Object.keys(o);if(ks.length>60)ks.slice(0,ks.length-60).forEach(function(k){delete o[k];});localStorage.setItem(CV_KEY,JSON.stringify(o));}catch(e){}}
function cvHint(src){var x=cvMem()[norm(src).slice(0,160)];return x&&isFinite(Number(x.v))&&Number(x.v)>=0.05&&Number(x.v)<=50?{v:Number(x.v),t:String(x.t||'')}:null;}
var ORD={aov:""")

# --- analyse
rep("""    return {src:m.src,name:ex?ex.name:m.name,type:m.type,col:m.col,col2:m.col2,na:na,ratio:ratio,did:exD?exD.id:null,dinc:!!na&&!ratio&&(state.weeks.length&&d.mode!=='serie'&&state.metrics.length?!!exD:true),include:""",
"""    var exC=!ex?state.metrics.filter(function(x){return isCv(x)&&cvCol(x)===m.src;})[0]:null;
    return {src:m.src,name:ex?ex.name:(exC?exC.name:m.name),type:m.type,col:m.col,col2:m.col2,na:na,ratio:ratio,cv:exC?cvOf(exC):null,cvx:exC||null,did:exD?exD.id:null,dinc:!!na&&!ratio&&(state.weeks.length&&d.mode!=='serie'&&state.metrics.length?(!!exD||!!exC):true),include:""")
rep("""{m.dinc=o.dinc;m.did=o.did||m.did;}""","""{m.dinc=o.dinc;m.did=o.did||m.did;if(!m.cvx){m.cv=o.cv;m.cvRaw=o.cvRaw;m.cid=o.cid;}}""")
rep("""    if(g==='dinc'){""","""    if(g==='cv'){if(m.na&&!m.ratio&&!m.cvx&&!state.weeks.length){var cvn=Number(String(t.value).replace(/\\s/g,'').replace(',','.'));if(String(t.value).trim()==='')cvn=NaN;m.cv=isFinite(cvn)&&cvn>=0.05&&cvn<=50?Math.round(cvn*1000)/1000:null;m.cvRaw=String(t.value).trim().slice(0,12);}return later();}
    if(g==='dinc'){""")
rep("""  else if(name==='ordx'){""","""  else if(name==='cvuse'){var cm=ui.draft&&ui.draft.metrics[+v],ch=cm?cvHint(cm.src):null;if(cm&&ch&&cm.na&&!cm.ratio&&!cm.cvx&&!state.weeks.length){cm.cv=ch.v;cm.cvRaw=null;cm.dinc=true;}}
  else if(name==='ordx'){""")

# --- construction des lectures
rep("""  var dsc=d.metrics.filter(function(m){return m.na&&!m.ratio&&m.dinc&&!m.include;}).slice(0,MAX_METRICS);dsc.forEach(function(m){if(!m.did)m.did=uid();});""",
"""  var cvm=d.metrics.filter(function(m){return m.na&&!m.ratio&&m.dinc&&!m.include&&m.cv>0;});cvm.forEach(function(m){m.cid=m.cvx?m.cvx.id:(m.cid||uid());});
  if(inc.length+cvm.length>MAX_METRICS)return {errors:['Maximum '+MAX_METRICS+' métriques testées ('+(inc.length+cvm.length)+' avec les moyennes estimées).']};
  var dsc=d.metrics.filter(function(m){return m.na&&!m.ratio&&m.dinc&&!m.include&&!(m.cv>0);}).slice(0,MAX_METRICS);dsc.forEach(function(m){if(!m.did)m.did=uid();});""")
rep("""      dsc.forEach(function(m){var sv=segSum(rs,m.col);if(isFinite(sv)&&sv>=0)o.m[m.did]={s:sv};});""","""      dsc.forEach(function(m){var sv=segSum(rs,m.col);if(isFinite(sv)&&sv>=0)o.m[m.did]={s:sv};});
      cvm.forEach(function(m){var sv=segSum(rs,m.col);if(isFinite(sv)&&sv>=0&&n>1)o.m[m.cid]=cvVal(sv,n,m.cv);else errs.push(lab+' : '+p[1]+' : « '+m.name+' » invalide.');});""")
rep(""":{c:rs.length?segSum(rs,m.col):0};});o[p[0]]=a;""",""":{c:rs.length?segSum(rs,m.col):0};});cvm.forEach(function(m){var sv=rs.length?segSum(rs,m.col):NaN;if(isFinite(sv)&&sv>=0&&a.n>1)a.m[m.cid]=cvVal(sv,a.n,m.cv);});o[p[0]]=a;""")
rep("""state.metrics.forEach(function(m){if(!isOrd(m)&&!inc.some(function(x){return x.src===m.src;}))errs.push(""","""state.metrics.forEach(function(m){if(isCv(m)&&!d.metrics.some(function(x){return x.src===cvCol(m)&&x.na&&!x.ratio&&x.cv>0&&x.dinc;}))errs.push('Métrique « '+m.name+' » absente du fichier (colonne « '+cvCol(m)+' »).');});
    state.metrics.forEach(function(m){if(!isOrd(m)&&!isCv(m)&&!inc.some(function(x){return x.src===m.src;}))errs.push(""")
rep("""metrics:inc.map(function(m){return {id:m.id,src:m.src,name:m.name.trim()||m.src,type:m.type,role:m.role,sens:m.sens,marge:m.marge};})};""",
"""cvs:cvm.filter(function(m){return !m.cvx;}).map(function(m){return {col:m.src,cv:m.cv};}),metrics:inc.map(function(m){return {id:m.id,src:m.src,name:m.name.trim()||m.src,type:m.type,role:m.role,sens:m.sens,marge:m.marge};}).concat(cvm.map(function(m){var x=m.cvx;return {id:m.cid,src:'@cv='+m.cv+'@'+m.src,name:(x?x.name:m.name).trim()||m.src,type:'continue',role:x?x.role:'secondaire',sens:x?x.sens:(/rebond|bounce|erreur|abandon/.test(norm(m.src))?'baisse':'hausse'),marge:x?x.marge:1};}))};""")
rep("""  state.weeks=res.weeks;state.name=(d.name||'').trim()||state.name;""","""  state.weeks=res.weeks;state.name=(d.name||'').trim()||state.name;if(res.cvs&&res.cvs.length)cvRemember(res.cvs,state.name);""")
rep("""state.metrics.every(function(m){return d.metrics.some(function(x){return x.src===m.src&&x.include;});})""","""state.metrics.every(function(m){return d.metrics.some(function(x){return (x.src===m.src&&x.include)||(isCv(m)&&x.src===cvCol(m)&&x.cv>0&&x.dinc);});})""")

# --- import : champ « Dispersion » sur les totaux
rep("""<span class="dv-nn">'+esc(m.name)+'</span><span class="pill">Sans test</span><span class="dv-na">Secondaire, affichée par visiteur sans test : '+(m.na==='montant'?'pour un montant, l\\'export ne donne que le total, pas la dispersion d\\'un visiteur à l\\'autre. Le fichier des commandes permet de la tester.':'ce total compte des événements, pas des visiteurs ayant fait l\\'action.')+'</span></div>';""",
"""<span class="dv-nn">'+esc(m.name)+'</span><span class="pill">'+(m.cv>0&&m.dinc?'Estimée':'Sans test')+'</span><span class="dv-na">'+(m.cv>0&&m.dinc?'Secondaire, testée par visiteur avec une dispersion de <b class="num">'+cvTxt(m.cv)+'</b> : intervalle et p-value estimés, en supposant la même répartition entre visiteurs dans les deux variations.':'Secondaire, affichée par visiteur sans test : '+(m.na==='montant'?'pour un montant, l\\'export ne donne que le total, pas la dispersion d\\'un visiteur à l\\'autre.':'ce total compte des événements, pas des visiteurs ayant fait l\\'action.'))
          +(function(){var lockC=!!state.weeks.length||!!m.cvx,hx=!lockC&&!(m.cv>0)?cvHint(m.src):null,raw=m.cvRaw!=null?m.cvRaw:(m.cv>0?String(m.cv).replace('.',','):''),bad=!lockC&&m.cvRaw&&!(m.cv>0);if(lockC&&!(m.cv>0))return '';
            return '<span class="dv-cv"><label><span>Dispersion par visiteur</span><input type="text" inputmode="decimal" data-dm="cv" data-i="'+i+'" value="'+esc(raw)+'" placeholder="ex. 1,4"'+(lockC?' disabled':'')+' aria-label="Dispersion par visiteur de '+esc(m.name)+' (écart-type divisé par la moyenne)"></label>'
              +(hx?'<button type="button" class="link" data-act="cvuse" data-v="'+i+'">Reprendre '+cvTxt(hx.v)+(hx.t?' (test « '+esc(hx.t)+' »)':'')+'</button>':'')
              +(bad?'<span class="dv-cve">Valeur attendue entre 0,05 et 50.</span>':(lockC?'':'<span class="dv-cvh">Facultatif. Écart-type ÷ moyenne, mesuré une fois sur ce site : la métrique est alors testée.</span>'))+'</span>';})()
          +'</span></div>';""")
rep("""<b>Sans test</b> : total ramené au visiteur, affiché parmi les secondaires sans intervalle ni p-value, faute de dispersion dans l\\'export.""","""<b>Sans test</b> : total ramené au visiteur, affiché parmi les secondaires sans intervalle ni p-value, faute de dispersion dans l\\'export. <b>Estimée</b> : même total, testé grâce à une dispersion saisie.""")

# --- résultats et plan
rep("""if(st&&isOrd(m))tags.push(ordKind(m)==='rpv'?'par visiteur, depuis le fichier des commandes':'par commande');else if(st&&cont)""","""if(st&&isOrd(m))tags.push((ordKind(m)==='rpv'?'par visiteur, depuis le fichier des commandes':'par commande')+(cvMeasured(m,wk)!=null?' · dispersion mesurée '+cvTxt(cvMeasured(m,wk)):''));else if(st&&isCv(m))tags.push('par visiteur · fiabilité estimée, dispersion '+cvTxt(cvOf(m)));else if(st&&cont)""")
rep("""    +(seg?'':'<div class="hint num">Z '+(st.zAdj!=null?""","""    +(isCv(m)?'<div class="hint">Intervalle et p-value estimés : dispersion par visiteur de '+cvTxt(cvOf(m))+' saisie à l\\'import, supposée identique dans les deux variations.</div>':(cont&&!seg&&cvMeasured(m,wk)!=null?'<div class="hint num">Dispersion mesurée (écart-type ÷ moyenne) : '+cvTxt(cvMeasured(m,wk))+'</div>':''))
    +(seg?'':'<div class="hint num">Z '+(st.zAdj!=null?""")
rep(""".filter(function(o){return !(isOrd(m)&&o[0]==='principale');}))""",""".filter(function(o){return !((isOrd(m)||isCv(m))&&o[0]==='principale');}))""")
rep("""<span class="hint">'+(m.type==='continue'?'Moyenne':'Taux')+'</span>'""","""<span class="hint">'+(isCv(m)?'Moyenne estimée':m.type==='continue'?'Moyenne':'Taux')+'</span>'""")

rep("""#gst-app .dv-same{display:flex;""","""#gst-app .dv-cv{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;margin-top:8px}#gst-app .dv-cv label{display:flex;align-items:center;gap:8px;font-weight:600;color:var(--ink)}#gst-app .dv-cv input{width:96px;opacity:1}#gst-app .dv-cv .link{min-height:44px;padding:0 2px;font-size:13px}#gst-app .dv-cvh{flex:1 1 220px;color:var(--charcoal)}#gst-app .dv-cve{color:#B3392B;font-weight:600}
#gst-app .dv-same{display:flex;""")
assert s.count('v56.38')==1
s=s.replace('v56.38','v56.39')
open('repo/calculateur-sequentiel-v56-39.html','w',newline='').write(s);print(len(s))
