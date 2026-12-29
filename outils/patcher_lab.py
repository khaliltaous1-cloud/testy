#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remet le Lab Elyon et le questionnaire en état de marche hors de l'aperçu Claude.

- Assistant : moteur local (aucune clé requise) + mode génératif Anthropic / OpenAI
  compatible, la clé restant dans le navigateur du visiteur.
- Lecture à voix haute : SpeechSynthesis du navigateur.
- Questionnaire : scores conservés en localStorage.

Usage : python3 outils/patcher_lab.py
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(os.path.dirname(BASE), "index.html")
src = open(HTML, encoding="utf-8").read()
secs = []


def remplace(ancien, nouveau, titre):
    global src
    if ancien not in src:
        if nouveau in src:
            print("   déjà fait :", titre)
            return
        raise SystemExit(f"ÉCHEC — « {titre} » : motif absent\n  {ancien[:160]}")
    if src.count(ancien) != 1:
        raise SystemExit(f"ÉCHEC — « {titre} » : {src.count(ancien)} occurrences")
    if nouveau in src:
        print("   déjà fait :", titre)
        return
    src = src.replace(ancien, nouveau)
    secs.append(titre)


# ===================================================================== 1. gabarit
ANCIEN_NOTE = ('    <p class="small mut">Réponses générées par Claude, à vérifier dans les '
               'documents du dossier ; elles ne constituent ni un conseil en investissement ni '
               'une opinion d’audit. Chaque question utilise votre propre compte Claude, qui vous '
               'demande d’abord votre accord.</p>')
NOUVEAU_NOTE = '''    <p class="small mut">Réponses calculées à partir des données publiées du site : chiffres, seuils, risques, budgets, calendriers. Un assistant génératif est disponible si vous indiquez une clé d’API — la clé reste dans votre navigateur. Ces réponses ne constituent ni un conseil en investissement ni une opinion d’audit.</p>
    <div class="iac"><button type="button" class="chip" id="ia-oug" aria-expanded="false" aria-controls="ia-pan">⚙ Source des réponses : <b id="ia-src">locale</b></button>
      <div id="ia-pan" class="iapo" hidden>
        <label for="ia-prov">Source<select id="ia-prov"><option value="local">Locale — sans clé, fonctionne hors ligne</option><option value="anthropic">Anthropic (Claude)</option><option value="openai">OpenAI ou compatible</option></select></label>
        <label for="ia-mod">Modèle<input id="ia-mod" type="text" placeholder="claude-sonnet-4-5" autocomplete="off" spellcheck="false"></label>
        <label for="ia-key">Clé d’API<input id="ia-key" type="password" placeholder="collez la clé, jamais transmise au site" autocomplete="off" spellcheck="false"></label>
        <label for="ia-url">Point d’accès, facultatif<input id="ia-url" type="text" placeholder="https://api.openai.com/v1" autocomplete="off" spellcheck="false"></label>
        <div class="dlr"><button type="button" class="btn" id="ia-sav">Enregistrer</button> <button type="button" class="dl" id="ia-rst">Revenir au local</button></div>
        <p class="small mut" id="ia-et">Avec une clé, vos questions sont envoyées directement au fournisseur choisi depuis ce navigateur, sans transiter par GitHub Pages.</p>
      </div>
    </div>'''

# ===================================================================== 2. CSS
ANCIEN_CSS = '.lab h2{font-size:clamp(26px,3vw,34px)}'
NOUVEAU_CSS = '''.lab h2{font-size:clamp(26px,3vw,34px)}
.iac{margin-top:14px;display:grid;gap:10px}
.iapo{display:grid;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
.iapo label{display:grid;gap:4px;font-size:14px;font-weight:600}
.iapo input,.iapo select{min-height:42px;font:inherit;font-size:15.5px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.iapo .dlr{margin:2px 0 0}'''

# ===================================================================== 3. assistant
ANCIEN_SMP = ('let SMP;const smpP=(async()=>{try{return window.claude&&window.claude.use?'
              'await window.claude.use("sample"):null}catch(e){return null}})()'
              '.then(x=>SMP=x);')
NOUVEAU_SMP = r'''/* Assistant : local par défaut, génératif si une clé est enregistrée */
const IAK="elyon.ia";
const iaCfg=()=>{try{return JSON.parse(localStorage.getItem(IAK)||"null")}catch(e){return null}};
const iaSet=v=>{try{if(v&&v.key)localStorage.setItem(IAK,JSON.stringify(v));else localStorage.removeItem(IAK)}catch(e){}};
const iaNom=()=>{const c=iaCfg();if(!c||!c.key||c.provider==="local")return"locale";
 return (c.provider==="anthropic"?"Anthropic · ":"API · ")+(c.model||(c.provider==="anthropic"?"claude-sonnet-4-5":"modèle"))};
const PLAIN=t=>String(t).replace(/\s+/g," ").trim();
const STOPA=new Set("le la les un une des du au aux et ou a en pour avec sur dans par ce cet cette ces qui que quoi quel quelle quelles quand comment combien est sont etre je tu il nous vous ils leur leurs plus moins tout tous toute entre deux trois cinq notre nos votre vos aussi bien autre chaque ainsi donc mais or si non oui etre avoir fait faite faits depuis apres avant vers chez".split(" "));
const nrm=t=>String(t).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g," ");
const rcs=t=>nrm(t).split(" ").filter(w=>w.length>2&&!STOPA.has(w));
const PHR=BRIEF.split(/(?<=[.;:!?])\s|\n/).map(PLAIN).filter(s=>s.length>28)
 .map(s=>({t:s,w:[...new Set(rcs(s))]}));
const INDX=(()=>{const m={};PHR.forEach((p,i)=>p.w.forEach(w=>{(m[w]=m[w]||[]).push(i)}));return m})();
function chercher(q,n){n=n||3;const ws=rcs(q);if(!ws.length)return[];const sc={},hit={};
 ws.forEach(w=>{const cles=Object.keys(INDX).filter(k=>k===w||k.indexOf(w)===0||w.length>4&&w.indexOf(k)===0);
  const idf=Math.log(1+PHR.length/(cles.length||1));
  cles.forEach(k=>INDX[k].forEach(i=>{sc[i]=(sc[i]||0)+idf;(hit[i]=hit[i]||{})[w]=1}))});
 return Object.keys(sc).map(i=>({i:+i,s:sc[i],h:Object.keys(hit[i]).length}))
  .filter(x=>x.h>1).sort((a,b)=>b.s-a.s).slice(0,n).map(x=>PHR[x.i].t)}
const SOC=["risma","accor","marriott"];
const which=t=>{const x=nrm(t);for(const k of SOC)if(x.indexOf(k)>=0)return k;return null};
function localReponse(q){const t=nrm(q);const k=which(t);const c=k?C[k]:null;const d=c?c.dev:"";
 const A=[];const add=x=>{if(x)A.push(PLAIN(x))};
 if(c&&/seuil|signification|planification|remont/.test(t)){
  add("Seuil de signification "+c.nom+" ("+d+") : "+Y.map((y,i)=>y+" "+fr(c.seu[i],1)).join(" ; ")+".");
  add("Seuil de planification : "+Y.map((y,i)=>y+" "+fr(c.plan[i],1)).join(" ; ")+". "+c.pseu);
  add("Seuil de remontée "+Y[4]+" : "+fr(c.plan[4]*.05,2)+" "+d+", soit 5 % de la planification.");
 }else if(c&&/risque|fraude|important|attention/.test(t)){
  add("Risques retenus au dossier "+c.nom+" : "+c.risques.map(r=>r[0]+" ["+r[1]+"] — "+r[2]).join(" · ")+".");
 }else if(c&&/synthese|resume|parle|presente|dis-moi|qu est-ce/.test(t)){
  add(SUM[k]());
 }else if(c&&/budget|honorair|cout|heur/.test(t)){
  add("Budget "+c.nom+" : "+c.btot+". "+c.pbud);
  add("Répartition par exercice : "+Y.map((y,i)=>y+" "+fr(c.bud[i][0])+" h pour "+fr(c.bud[i][1])+" "+c.hdev).join(" ; ")+".");
 }else if(c&&/equipe|assoc|personne|intervenant|qui /.test(t)){
  add("Équipe "+c.nom+" : "+c.equipe.map(e=>e[0]+" — "+e[1]).join(" · ")+".");
  add(c.pequipe);
 }else if(c&&/calendrier|rapport|livr|quand|date|lot|archiv/.test(t)){
  add("Calendrier "+c.nom+" : "+c.lots.map(l=>l[0]+" du "+l[1]+" au "+l[2]).join(" · ")+".");
 }else if(c&&/chiffre|affaires|resultat|marge|rentabil|actif|propre|croiss|evolution|donnees|comptes/.test(t)){
  add(c.nom+" ("+d+") : "+c.rows.map(r=>r[0]+" "+(typeof r[1][0]==="number"?Y.map((y,i)=>y+" "+fr(r[1][i],c.dec)).join(" ; "):Y.map((y,i)=>y+" "+r[1][i]).join(" ; "))).join(" · ")+".");
  add("Source : "+c.src);
 }else if(c&&/fait|evenement|cmg|ennismore|citizen|acquisition|20\d\d/.test(t)){
  add("Faits marquants "+c.nom+" : "+c.faits.map(f=>f[0]+" — "+f[1]).join(" · ")+".");
 }else if(c&&/limit|reserve|prudence|fiabil/.test(t)){
  add("Limites des données "+c.nom+" : "+LIM[k].join(" "));
 }else if(/concurrent|independ|confident|deontol|iesba/.test(t)){
  add("Le cabinet applique le code IESBA et le référentiel ISQM 1. Trois clients concurrents (RISMA, Accor, Marriott) sont audités par des équipes séparées, avec cloisonnement documentaire et calendrier successif ; chaque intervenant signe une déclaration d’indépendance (réf. EAA-INST-03).");
 }else if(/methode|norme|isa|demarche|qualite|isqm/.test(t)){
  add("Méthode : mission en quatre phases — acceptation et contractualisation, planification, exécution, finalisation — soit 24 documents par dossier. Normes ISA, ISQM 1 et 2, code IESBA. Modèle du risque d’audit RA = RI × RC × RND, objectif RA 1 %.");
 }else if(/seuil|signification/.test(t)&&!c){
  const ca=x=>C[x].rows[0][1][4];
  add("Seuils de signification 2025 : RISMA "+fr(C.risma.seu[4],1)+" MMAD, Accor "+fr(C.accor.seu[4],1)+" M€, Marriott "+fr(C.marriott.seu[4],1)+" M$, soit respectivement "+pct(C.risma.seu[4]/ca("risma"),2)+", "+pct(C.accor.seu[4]/ca("accor"),2)+" et "+pct(C.marriott.seu[4]/ca("marriott"),2)+" du chiffre d’affaires audité.");
 }else if(/compar|meilleur|lequel|laquelle|difference|écart|ecart/.test(t)){
  add("Comparaison 2022-2025 (moyennes) : marge nette RISMA 16,6 %, Accor 10,2 %, Marriott 10,9 % ; rentabilité de l’actif 5,1 %, 4,5 %, 10,0 % ; autonomie financière 38,6 %, 44,9 %, −6,4 % ; indice du chiffre d’affaires base 100 en 2021 : 311, 256, 189.");
 }else{
  const h=chercher(q,3);
  if(h.length){add("D’après les données publiées du site :");h.forEach(x=>add("• "+x));}
  else{add("Je ne trouve pas cette information dans les données publiées du site. Le détail figure dans les documents de mission (page Documents) ; vous pouvez aussi contacter le cabinet pour une question précise.");}
  if(c)add("Sur "+c.nom+", je peux détailler les seuils, les risques, le budget, l’équipe ou le calendrier.");
 }
 return A.filter(Boolean).slice(0,6).join("\n\n")}
async function iaGenerer(question,historique,signal){const cfg=iaCfg();
 if(!cfg||!cfg.key||cfg.provider==="local")return{text:localReponse(question),local:true};
 const hist=(historique||[]).slice(-8).map(m=>({role:m.role==="assistant"?"assistant":"user",content:String(m.content)}));
 if(cfg.provider==="anthropic"){
  const r=await fetch("https://api.anthropic.com/v1/messages",{method:"POST",signal,
   headers:{"content-type":"application/json","x-api-key":cfg.key,"anthropic-version":"2023-06-01",
    "anthropic-dangerous-direct-browser-access":"true"},
   body:JSON.stringify({model:cfg.model||"claude-sonnet-4-5",max_tokens:700,system:IAR,
    messages:hist.concat([{role:"user",content:question}])})});
  const j=r.ok?await r.json():null;if(!r.ok)throw{code:"api",text:"Réponse du fournisseur refusée ("+r.status+")."};
  const txt=(j&&j.content||[]).map(x=>x.text||"").join("").trim();
  return{text:txt||"Le modèle n’a rien renvoyé.",local:false}}
 const base=(cfg.url||"https://api.openai.com/v1").replace(/\/+$/,"");
 const r=await fetch(base+"/chat/completions",{method:"POST",signal,
  headers:{"content-type":"application/json","authorization":"Bearer "+cfg.key},
  body:JSON.stringify({model:cfg.model||"gpt-4o-mini",temperature:.3,max_tokens:700,
   messages:[{role:"system",content:IAR}].concat(hist,[{role:"user",content:question}])})});
 const j=r.ok?await r.json():null;if(!r.ok)throw{code:"api",text:"Réponse du fournisseur refusée ("+r.status+")."};
 const txt=j&&j.choices&&j.choices[0]&&j.choices[0].message&&j.choices[0].message.content||"";
 return{text:String(txt).trim()||"Le modèle n’a rien renvoyé.",local:false}}'''

# ===================================================================== 4. TTS
ANCIEN_TTS = ('let TTS;const ttsP=(async()=>{try{return window.claude&&window.claude.use?'
              'await window.claude.use("tts"):null}catch(e){return null}})().then(x=>TTS=x);')
NOUVEAU_TTS = r'''/* Lecture à voix haute : synthèse vocale du navigateur */
const TTS=(()=>{try{if(!("speechSynthesis" in window)||typeof SpeechSynthesisUtterance!=="function")return null;
 let cb=null;const et=s=>{try{cb&&cb({state:s})}catch(e){}};
 const voix=()=>{try{return (speechSynthesis.getVoices()||[]).filter(v=>/^fr/i.test(v.lang||""))[0]}catch(e){return null}};
 return{onState:f=>{cb=f},
  speak:(texte,o)=>new Promise((res,rej)=>{try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(String(texte));
   const v=voix();if(v)u.voice=v;u.lang=(v&&v.lang)||((o&&o.language)||"fr")+"-FR";u.rate=1.02;u.pitch=1;
   u.onstart=()=>et("playing");u.onend=()=>{et("idle");res({stopped:false})};
   u.onerror=ev=>{et("idle");rej({code:ev&&ev.error==="interrupted"?"stopped":"fetch"})};
   speechSynthesis.speak(u);setTimeout(()=>{if(speechSynthesis.speaking)et("playing")},120)}
  catch(e){et("idle");rej({code:"fetch"})}}),
  stop:()=>{try{speechSynthesis.cancel()}catch(e){}et("idle");return Promise.resolve()}}}
 catch(e){return null}})();'''

# ===================================================================== 5. lab()
ANCIEN_SUB = r'''  const s=SMP!==undefined?SMP:await Promise.race([smpP,new Promise(r=>setTimeout(()=>r(null),2000))]);
  add("u",t);q.value="";if(!s){add("a","L’assistant n’est pas disponible sur cet affichage : ouvrez le site dans Claude, ou consultez la page Mission et les documents.");return}
  turns.push({role:"user",content:t});while(turns.length>12)turns.splice(0,2);
  const out=add("a","Réflexion…");ctl=new AbortController();btn.textContent="Arrêter";
  try{const r=await s([{role:"user",content:IAR},{role:"assistant",content:"Compris. Je réponds uniquement à partir de ces données, en français."},...turns],{cache:false,signal:ctl.signal,onText:({text})=>{out.textContent=text;box.scrollTop=box.scrollHeight}});turns.push({role:"assistant",content:r.text})}
  catch(err){const c=err&&err.code;turns.pop();out.textContent=err&&err.text?err.text:"";if(c!=="cancelled")add("a",c==="not_granted"||c==="sampling_disabled"?"L’assistant n’a pas été autorisé sur cet affichage.":c==="rate_limited"?"Trop de questions pour l’instant : réessayez dans un moment.":"La réponse n’a pas pu aboutir. Réessayez.");if(!out.textContent)out.remove()}
  finally{ctl=null;btn.textContent="Envoyer"}});'''
NOUVEAU_SUB = r'''  add("u",t);turns.push({role:"user",content:t});while(turns.length>12)turns.splice(0,2);
  q.value="";const out=add("a",iaCfg()&&iaCfg().key?"Réflexion…":"Consultation des dossiers…");
  ctl=new AbortController();btn.textContent="Arrêter";
  const ecrire=(el,txt)=>new Promise(ok=>{let i=0;const pas=Math.max(3,Math.ceil(txt.length/90));
   const t2=setInterval(()=>{i+=pas;el.textContent=txt.slice(0,i);box.scrollTop=box.scrollHeight;
    if(i>=txt.length){clearInterval(t2);el.textContent=txt;ok()}},24)});
  try{const r=await iaGenerer(t,turns.slice(0,-1),ctl.signal);
   if(r.local)await ecrire(out,r.text);else out.textContent=r.text;
   box.scrollTop=box.scrollHeight;turns.push({role:"assistant",content:r.text});
   if(r.local&&!out.textContent)out.textContent=r.text}
  catch(err){const c=err&&err.code;turns.pop();if(c==="AbortError"||(err&&err.name==="AbortError")){out.textContent="Question interrompue."}
   else{out.textContent=(err&&err.text)||"";add("a",c==="api"?"La réponse générative a été refusée : vérifiez la clé et le modèle dans « Source des réponses ».":"La réponse n’a pas pu aboutir. Vérifiez votre connexion, ou repassez en source locale.")}
   if(!out.textContent)out.remove()}
  finally{ctl=null;btn.textContent="Envoyer"}});
 /* réglages de l'assistant */
 const cf=iaCfg()||{provider:"local",model:"",url:""};
 $("ia-prov").value=cf.provider||"local";$("ia-mod").value=cf.model||"";$("ia-url").value=cf.url||"";
 $("ia-src").textContent=iaNom();
 $("ia-oug").addEventListener("click",()=>{const o=$("ia-pan").hidden;$("ia-pan").hidden=!o;
  $("ia-oug").setAttribute("aria-expanded",o?"true":"false")});
 $("ia-prov").addEventListener("change",e=>{const v=e.target.value;
  $("ia-mod").value=v==="anthropic"?"claude-sonnet-4-5":v==="openai"?"gpt-4o-mini":""});
 $("ia-sav").addEventListener("click",()=>{const p=$("ia-prov").value,et=$("ia-et");
  if(p==="local"){iaSet(null);$("ia-src").textContent="locale";
   et.textContent="Assistant local : réponses calculées sur les données publiées du site, sans envoi réseau.";return}
  const kk=$("ia-key").value.trim();
  if(!kk){et.textContent="Indiquez une clé d’API, ou choisissez la source « Locale ».";return}
  iaSet({provider:p,model:$("ia-mod").value.trim(),key:kk,url:$("ia-url").value.trim()});
  $("ia-key").value="";$("ia-src").textContent=iaNom();
  et.textContent="Clé enregistrée dans ce navigateur. Les questions sont envoyées au fournisseur choisi."});
 $("ia-rst").addEventListener("click",()=>{iaSet(null);$("ia-prov").value="local";$("ia-mod").value="";
  $("ia-key").value="";$("ia-url").value="";$("ia-src").textContent="locale";
  $("ia-et").textContent="Retour à la source locale."});'''

ANCIEN_AUDIO = r''' (async()=>{const t=await ttsP;if(!t){$("au-p").disabled=true;$("au-n").textContent="La lecture à voix haute n’est pas disponible sur cet affichage (navigateur ou application non compatible) ; le texte reste lisible ci-dessous.";return}
  t.onState(({state})=>{if(!$("au-x").isConnected)return;$("au-x").hidden=state==="idle";$("au-p").textContent=state==="idle"?"▶ Écouter":"Lecture en cours…"})})();'''
NOUVEAU_AUDIO = r''' if(!TTS){$("au-p").disabled=true;$("au-n").textContent="La synthèse vocale n’est pas disponible dans ce navigateur ; le texte reste lisible ci-dessous."}
 else{$("au-p").disabled=false;TTS.onState(({state})=>{if(!$("au-p").isConnected)return;
  $("au-x").hidden=state==="idle";$("au-p").textContent=state==="idle"?"▶ Écouter":"■ Lecture…";
  $("au-n").textContent=state==="playing"?"Lecture en cours avec la voix du navigateur.":""})}'''

ANCIEN_AU_P = ('$("au-p").addEventListener("click",async()=>{const t=TTS;if(!t)return;'
               'try{await t.speak(SUM[ak](),{language:"fr"})}catch(e){const c=e&&e.code;'
               'if(c&&c!=="stopped")$("au-n").textContent=c==="not_granted"?'
               '"La lecture à voix haute a été désactivée pour ce site.":'
               'c==="rate_limited"?"Trop de lectures pour l’instant : réessayez plus tard.":'
               '"La lecture n’a pas pu démarrer."}});')
NOUVEAU_AU_P = ('$("au-p").addEventListener("click",async()=>{const t=TTS;if(!t)return;'
                'try{await t.speak(SUM[ak](),{language:"fr"})}catch(e){const c=e&&e.code;'
                'if(c&&c!=="stopped")$("au-n").textContent="La lecture n’a pas pu démarrer : '
                'autorisez la synthèse vocale dans les réglages du navigateur, ou réessayez."}});')

# ===================================================================== 6. questionnaire
ANCIEN_QDB = ('let QDB;const qdbP=(async()=>{try{if(!(window.claude&&window.claude.use))'
              'return null;const [db,u]=await Promise.all([window.claude.use("db"),'
              'window.claude.use("user")]);if(!db||!u)return null;return{db,uid:await u.id()}}'
              'catch(e){return null}})().then(x=>QDB=x);')
NOUVEAU_QDB = r'''/* Scores du questionnaire : conservés dans ce navigateur */
const QK="elyon.quiz";
const QDB={save:rec=>{try{const a=QDB.liste();a.push(rec);localStorage.setItem(QK,JSON.stringify(a.slice(-300)))}catch(e){}},
 liste:()=>{try{return JSON.parse(localStorage.getItem(QK)||"[]").filter(r=>r&&Array.isArray(r.answers))}catch(e){return[]}}};'''

ANCIEN_QSAVE = r'''  const q=QDB!==undefined?QDB:await Promise.race([qdbP,new Promise(r=>setTimeout(()=>r(null),3000))]);
  if(!q){$("q-save").textContent="Votre score s’affiche ici, mais vos réponses ne peuvent pas être enregistrées sur cet affichage.";return}
  try{await q.db.doc("quiz/"+q.uid).set({score:sc,total:10,answers:a,name:($("q-name").value||"").trim().slice(0,60),at:Date.now()});$("q-save").textContent="Vos réponses ont été transmises au cabinet."}catch(e){$("q-save").textContent="Vos réponses n’ont pas pu être enregistrées."}'''
NOUVEAU_QSAVE = r'''  try{QDB.save({score:sc,total:10,answers:a,name:($("q-name").value||"").trim().slice(0,60),at:Date.now()});
   $("q-save").textContent="Vos réponses sont conservées dans ce navigateur et alimentent les statistiques locales.";stats()}
  catch(e){$("q-save").textContent="Vos réponses n’ont pas pu être enregistrées dans ce navigateur."}'''

ANCIEN_QSTATS = r''' (async()=>{const st=$("q-st");const t=setTimeout(()=>{if(st.isConnected&&st.dataset.ok!=="1")st.innerHTML=`<p class="small mut">Statistiques indisponibles sur cet affichage.</p>`},10000);
  const q=await qdbP;if(!q){clearTimeout(t);st.innerHTML=`<p class="small mut">Statistiques indisponibles sur cet affichage.</p>`;return}
  try{const un=q.db.collection("quiz").onSnapshot(snap=>{if(!st.isConnected){un&&un();return}clearTimeout(t);st.dataset.ok="1";const rows=snap.docs.map(d=>d.data()).filter(r=>r&&Array.isArray(r.answers));'''
NOUVEAU_QSTATS = r''' const stats=()=>{const st=$("q-st");if(!st||!st.isConnected)return;const rows=QDB.liste();'''

# ===================================================================== 7. robustesse
# L'animation « Rejouer 2021 → 2025 » de l'éditeur continuait après changement de vue
# et levait une TypeError (element détruit), interrompant le script.
ANCIEN_JEU = 'const show=()=>{$("yb").innerHTML='
NOUVEAU_JEU = ('const show=()=>{const yb=$("yb");if(!yb){if(timer){clearInterval(timer);'
               'timer=null}return}yb.innerHTML=')

if __name__ == "__main__":
    remplace(ANCIEN_NOTE, NOUVEAU_NOTE, "Gabarit Lab : note + réglages de l’assistant")
    remplace(ANCIEN_CSS, NOUVEAU_CSS, "CSS du panneau de réglages")
    remplace(ANCIEN_SMP, NOUVEAU_SMP, "Assistant : moteur local + API")
    remplace(ANCIEN_TTS, NOUVEAU_TTS, "Lecture à voix haute : SpeechSynthesis")
    remplace(ANCIEN_SUB, NOUVEAU_SUB, "lab() : envoi des questions + réglages")
    remplace(ANCIEN_AUDIO, NOUVEAU_AUDIO, "lab() : état de la synthèse vocale")
    remplace(ANCIEN_AU_P, NOUVEAU_AU_P, "lab() : erreurs de lecture")
    remplace(ANCIEN_QDB, NOUVEAU_QDB, "Questionnaire : magasin local")
    remplace(ANCIEN_QSAVE, NOUVEAU_QSAVE, "Questionnaire : enregistrement")
    remplace(ANCIEN_QSTATS, NOUVEAU_QSTATS, "Questionnaire : statistiques")

    # la fin du bloc statistiques fermait deux accolades de trop / pas assez
    ANCIEN_QFIN = r'''   st.innerHTML=`<p><b>${fr(rows.length)}</b> participant${rows.length>1?"s":""} · score moyen <b>${fr(avg,1)} / 10</b></p>`+QZ.map((qq,i)=>{const ok=rows.filter(r=>r.answers[i]===qq[2]).length/rows.length;return `<div class="stat"><span>Question ${i+1}</span><div class="tr"><i style="width:${ok*100}%"></i></div><b>${pct(ok,0)}</b></div>`}).join("")+`<p class="small mut">Part de bonnes réponses par question.</p>`},()=>{clearTimeout(t);st.innerHTML=`<p class="small mut">Statistiques indisponibles sur cet affichage.</p>`})}catch(e){clearTimeout(t);st.innerHTML=`<p class="small mut">Statistiques indisponibles sur cet affichage.</p>`}})();'''
    NOUVEAU_QFIN = r'''   st.innerHTML=`<p><b>${fr(rows.length)}</b> participation${rows.length>1?"s":""} enregistrée${rows.length>1?"s":""} dans ce navigateur · score moyen <b>${fr(avg,1)} / 10</b></p>`+QZ.map((qq,i)=>{const ok=rows.filter(r=>r.answers[i]===qq[2]).length/rows.length;return `<div class="stat"><span>Question ${i+1}</span><div class="tr"><i style="width:${ok*100}%"></i></div><b>${pct(ok,0)}</b></div>`}).join("")+`<p class="small mut">Part de bonnes réponses par question, sur vos participations locales.</p>`};
  stats();'''
    remplace(ANCIEN_QFIN, NOUVEAU_QFIN, "Questionnaire : rendu des statistiques")
    remplace(ANCIEN_JEU, NOUVEAU_JEU, "Jeu : arrêt de l'animation au changement de vue")

    if "--test" in sys.argv:
        print("(test)")
    else:
        open(HTML, "w", encoding="utf-8").write(src)
        print(f"{len(secs)} correctifs Lab appliqués → {len(src)} octets")
        for s in secs:
            print("   ✓", s)
