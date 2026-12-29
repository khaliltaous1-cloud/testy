#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Allège le Lab : retire le panneau « Source des réponses » (clé d'API).

L'assistant redevient purement visible en mode local : il répond à partir des
données publiées du site, sans clé et sans appel réseau. Le mode génératif reste
présent dans `iaGenerer()` (il ne s'activerait que si une clé était présente dans
le localStorage du navigateur) mais plus aucune interface n'en parle aux visiteurs.

À lancer après patcher_site.py et patcher_lab.py.
Usage : python3 outils/patcher_alleger_lab.py [--test]
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(os.path.dirname(BASE), "index.html")
src = open(HTML, encoding="utf-8").read()
secs = []


def remplace(ancien, nouveau, titre):
    """Un seul motif, ignoré s'il a déjà disparu (script rejouable)."""
    global src
    if ancien not in src:
        print("   déjà fait :", titre)
        return
    if src.count(ancien) != 1:
        raise SystemExit(f"ÉCHEC — « {titre} » : {src.count(ancien)} occurrences attendues 1")
    src = src.replace(ancien, nouveau)
    secs.append(titre)


def tranche(debut, fin, titre):
    """Supprime du marqueur de début jusqu'au marqueur de fin inclus."""
    global src
    i = src.find(debut)
    if i < 0:
        print("   déjà fait :", titre)
        return
    j = src.find(fin, i)
    if j < 0:
        raise SystemExit(f"ÉCHEC — « {titre} » : fin introuvable après le début")
    if j - i > 6000:
        raise SystemExit(f"ÉCHEC — « {titre} » : intervalle suspect ({j - i} octets)")
    src = src[:i] + src[j + len(fin):]
    secs.append(titre)


# ---------------------------------------------------------------- 1. note
remplace(
    'Réponses calculées à partir des données publiées du site : chiffres, seuils, risques, '
    'budgets, calendriers. Un assistant génératif est disponible si vous indiquez une clé '
    'd’API — la clé reste dans votre navigateur. Ces réponses ne constituent ni un conseil '
    'en investissement ni une opinion d’audit.',
    'Réponses calculées à partir des données publiées du site : chiffres, seuils, risques, '
    'budgets, calendriers et équipes des trois dossiers. Rien n’est envoyé ailleurs. Ces '
    'réponses ne constituent ni un conseil en investissement ni une opinion d’audit.',
    "Note de l'assistant")

# ---------------------------------------------------------------- 2. panneau (gabarit)
tranche('\n    <div class="iac"><button type="button" class="chip" id="ia-oug"',
        'sans transiter par GitHub Pages.</p>\n      </div>\n    </div>',
        "Panneau « Source des réponses » (gabarit du Lab)")

# ---------------------------------------------------------------- 3. CSS
remplace(
    '.iac{margin-top:14px;display:grid;gap:10px}\n'
    '.iapo{display:grid;gap:10px;background:var(--card);border:1px solid var(--line);'
    'border-radius:12px;padding:14px}\n'
    '.iapo label{display:grid;gap:4px;font-size:14px;font-weight:600}\n'
    '.iapo input,.iapo select{min-height:42px;font:inherit;font-size:15.5px;padding:0 10px;'
    'border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}\n'
    '.iapo .dlr{margin:2px 0 0}\n',
    '',
    "CSS .iac / .iapo")

# ---------------------------------------------------------------- 4. câblage JS
tranche('\n /* réglages de l\'assistant */',
        '$("ia-et").textContent="Retour à la source locale."});',
        "Câblage JS du panneau (dans lab())")

# ---------------------------------------------------------------- 5. textes résiduels
remplace('const out=add("a",iaCfg()&&iaCfg().key?"Réflexion…":"Consultation des dossiers…");',
         'const out=add("a","Consultation des dossiers…");',
         "Message d'attente de l'assistant")

remplace('add("a",c==="api"?"La réponse générative a été refusée : vérifiez la clé et le '
         'modèle dans « Source des réponses ».":"La réponse n’a pas pu aboutir. Vérifiez '
         'votre connexion, ou repassez en source locale.")',
         'add("a","La réponse n’a pas pu aboutir. Réessayez ou reformulez votre question.")',
         "Message d'erreur de l'assistant")

# ---------------------------------------------------------------- 6. arrêt de la frappe
ANCIEN_ECRIRE = (' const ecrire=(el,txt)=>new Promise(ok=>{let i=0;const pas=Math.max(3,'
                'Math.ceil(txt.length/90));\n'
                '   const t2=setInterval(()=>{i+=pas;el.textContent=txt.slice(0,i);'
                'box.scrollTop=box.scrollHeight;\n'
                '    if(i>=txt.length){clearInterval(t2);el.textContent=txt;ok()}},24)});')
NOUVEAU_ECRIRE = (' const ecrire=(el,txt)=>new Promise(ok=>{let i=0;const pas=Math.max(3,'
                  'Math.ceil(txt.length/90));\n'
                  '   const t2=setInterval(()=>{if(ctl&&ctl.signal.aborted){clearInterval(t2);'
                  'el.textContent=txt;return ok()}\n'
                  '    i+=pas;el.textContent=txt.slice(0,i);box.scrollTop=box.scrollHeight;\n'
                  '    if(i>=txt.length){clearInterval(t2);el.textContent=txt;ok()}},24)});')
remplace(ANCIEN_ECRIRE, NOUVEAU_ECRIRE, "Frappe interrompue par le bouton Arrêter")

if "--test" in sys.argv:
    print("(mode --test : aucune écriture)")
else:
    open(HTML, "w", encoding="utf-8").write(src)
    print(f"{len(secs)} allègements appliqués → {len(src)} octets")
    for s in secs:
        print("   ✓", s)
