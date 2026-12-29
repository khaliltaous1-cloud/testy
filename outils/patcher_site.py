#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Applique les correctifs à index.html.

1. Répare la balise <a> non fermée qui détruisait le bloc « Dernières mises à jour ».
2. Remplace la télémétrie de téléchargement propre à l'aperçu Claude (window.claude,
   /_blob/) par de vrais liens vers les fichiers statiques du dépôt.
3. Met à jour les tailles affichées (const MAN) d'après outils/manifeste.json.

Usage : python3 outils/patcher_site.py          # applique
        python3 outils/patcher_site.py --test   # affiche seulement l'état
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(BASE)
HTML = os.path.join(RACINE, "index.html")

src = open(HTML, encoding="utf-8").read()
original = src
man = json.load(open(os.path.join(BASE, "manifeste.json"), encoding="utf-8"))
donnees = json.load(open(os.path.join(BASE, "donnees_site.json"), encoding="utf-8"))
secs = []


def remplace(ancien, nouveau, titre):
    """Remplacement unique et idempotent (déjà appliqué = ignoré)."""
    global src
    if ancien not in src:
        print("   déjà fait :", titre) if nouveau in src else \
            (_ for _ in ()).throw(SystemExit(f"ÉCHEC — « {titre} » : motif absent\n"
                                             f"  {ancien[:140]}"))
        return
    if nouveau in src:
        print("   déjà fait :", titre)
        return
    if src.count(ancien) != 1:
        raise SystemExit(f"ÉCHEC — « {titre} » : {src.count(ancien)} occurrences attendues 1")
    src = src.replace(ancien, nouveau)
    secs.append(titre)


def coupe(debut, fin, titre):
    """Supprime le texte entre deux marqueurs inclus."""
    global src
    i = src.find(debut)
    if i < 0:
        print("   déjà fait :", titre)
        return
    j = src.find(fin, i)
    if j < 0:
        print("   déjà fait :", titre)
        return
    if j - i > 12000:
        raise SystemExit(f"ÉCHEC — « {titre} » : intervalle démesuré ({j - i} octets)")
    src = src[:i] + src[j + len(fin):]
    secs.append(titre)


# ============================================================ 1. balise <a> cassée
remplace(
    '<p><a class="btn" href=https://khaliltaous1-cloud.github.io/testy/'
    'EAA-INST-01_Plaquette_Presentation_Elyon.docx\n  <div class="upd" id="upd"></div>',
    '<p><a class="btn" href="fichiers/institutionnel/EAA-INST-01_Plaquette_Presentation_'
    'Elyon.docx" download>Plaquette du cabinet · DOCX ↓</a> <a class="btn o" '
    'style="color:var(--ink)" href="#documents">Voir tous les documents</a></p></div>\n'
    '  <div class="upd" id="upd"></div>',
    "Balise <a> non fermée (journal des mises à jour)")

# ============================================================ 2. téléchargements
remplace(
    'const dlBtn=(k,f,lab,cls="")=>{const it=(MAN[k]||[]).find(x=>x[0]===f);return '
    '`<button type="button" class="dl ${cls}" data-dl="${k}/${f}">${lab} '
    '<small>${f.split(".").pop().toUpperCase()} · ${it?fsz(it[1]):""}</small></button>`};',
    'const FIC="fichiers/";const dlHref=(k,f)=>encodeURI(FIC+k+"/"+f);\n'
    'const dlBtn=(k,f,lab,cls="")=>{const it=(MAN[k]||[]).find(x=>x[0]===f);return '
    '`<a class="dl ${cls}" href="${dlHref(k,f)}" download="${f}">${lab} '
    '<small>${f.split(".").pop().toUpperCase()} · ${it?fsz(it[1]):""}</small></a>`};',
    "dlBtn : bouton Claude -> lien statique")

remplace(
    'let DL;const dlP=(async()=>{try{DL=window.claude&&window.claude.use?'
    'await window.claude.use("downloads"):null}catch(e){DL=null}return DL})();',
    'function telecharger(nom,contenu,mime="text/csv;charset=utf-8"){'
    'const b=contenu instanceof Blob?contenu:new Blob([String(contenu)],{type:mime});'
    'const u=URL.createObjectURL(b),a=document.createElement("a");a.href=u;a.download=nom;'
    'document.body.appendChild(a);a.click();a.remove();'
    'setTimeout(()=>URL.revokeObjectURL(u),4000);return nom}',
    "Helper telecharger() (Blob navigateur)")

coupe('document.addEventListener("click",async e=>{const b=e.target.closest("[data-dl]");',
      'finally{b.disabled=false}});', "Gestionnaire data-dl (aperçu Claude)")

coupe("const ASSET={", "};\n", "const ASSET (empreintes de l'aperçu Claude)")

remplace(
    '${f?`<button type="button" class="dli" data-dl="${k}/${f[0]}" '
    'aria-label="Télécharger ${c.d[i]||DOCS_BASE[i]}">${XL.includes(i)?"XLSX":"DOCX"} '
    '↓</button>`:""}',
    '${f?`<a class="dli" href="${dlHref(k,f[0])}" download="${f[0]}" '
    'aria-label="Télécharger ${c.d[i]||DOCS_BASE[i]}">${XL.includes(i)?"XLSX":"DOCX"} '
    '↓</a>`:""}',
    "Colonne téléchargement du tableau des documents")

remplace(
    '.dli:hover{border-color:var(--gold)}',
    '.dli:hover{border-color:var(--gold)}\n'
    'a.dl,a.dli{text-decoration:none}\na.dli{display:inline-flex;align-items:center}',
    "CSS des liens de téléchargement")

remplace(
    '$("ef-csv").addEventListener("click",async()=>{const d=DL!==undefined?DL:'
    'await Promise.race([dlP,new Promise(r=>setTimeout(()=>r(null),1500))]);'
    'if(!d){toast("Le téléchargement n’est pas disponible sur cet affichage.");return}\n'
    '  try{await d.save({filename:`Etats_financiers_${C[efk].court}_2021_2025.csv`,'
    'data:"\\ufeff"+v._csv()});toast("Fichier CSV enregistré.")}'
    'catch(err){toast(err&&err.code==="declined"?"Téléchargement annulé.":'
    '"Le fichier n’a pas pu être enregistré.")}});',
    '$("ef-csv").addEventListener("click",()=>{try{'
    'telecharger(`Etats_financiers_${C[efk].court}_2021_2025.csv`,"\\ufeff"+v._csv());'
    'toast("Fichier CSV téléchargé.")}catch(e){toast("Le fichier n’a pas pu être '
    'téléchargé.")}});',
    "Export CSV des états financiers")

remplace(
    '<td><button type="button" class="dl" data-dl="${d.k}/${d.f}">Télécharger</button></td>',
    '<td><a class="dl" href="${dlHref(d.k,d.f)}" download="${d.f}">Télécharger</a></td>',
    "Tableau de la bibliothèque : colonne Télécharger")

remplace(
    '<button type="button" class="dl" data-dl="institutionnel/${f}">Télécharger</button>',
    '<a class="dl" href="${dlHref("institutionnel",f)}" download="${f}">Télécharger</a>',
    "Documents institutionnels de la page Cabinet")

remplace(
    '<button type="button" class="dl" data-dl="institutionnel/'
    'EAA-INST-02_Rapport_Transparence_2026_Elyon.docx">Rapport de transparence 2026</button>',
    '<a class="dl" href="${dlHref("institutionnel",'
    '"EAA-INST-02_Rapport_Transparence_2026_Elyon.docx")}" '
    'download="EAA-INST-02_Rapport_Transparence_2026_Elyon.docx">'
    'Rapport de transparence 2026</a>',
    "Rapport de transparence (roue ISQM 1)")

remplace(
    '<button type="button" class="dl" data-dl="institutionnel/'
    'EAA-INST-04_Manuel_Methodologie_Audit_Elyon.docx">Télécharger le manuel de méthodologie'
    '</button>',
    '<a class="dl" href="${dlHref("institutionnel",'
    '"EAA-INST-04_Manuel_Methodologie_Audit_Elyon.docx")}" '
    'download="EAA-INST-04_Manuel_Methodologie_Audit_Elyon.docx">'
    'Télécharger le manuel de méthodologie</a>',
    "Manuel de méthodologie (page Cabinet)")

# ============================================================ 3. tailles réelles
m = re.search(r"const MAN=\{", src)
if not m:
    print("   déjà fait : const MAN")
if not m:
    raise SystemExit("ÉCHEC — const MAN introuvable")
debut = m.start()
fin = src.index("};\n", debut) + 3
groupes = []
perdu = []
for g in donnees["MAN"]:
    items = []
    for nom, _ in donnees["MAN"][g]:
        cle = f"{g}/{nom}"
        if cle not in man:
            perdu.append(cle)
        items.append(f'["{nom}", {man.get(cle, {}).get("octets", 0)}]')
    groupes.append(f'"{g}": [{", ".join(items)}]')
nouveau_man = "const MAN={" + ", ".join(groupes) + "};\n"
src = src[:debut] + nouveau_man + src[fin:]
secs.append("Tailles affichées (const MAN)")
if perdu:
    print("   ! fichiers absents du manifeste :", perdu[:6])

# ============================================================ résultat
if "--test" in sys.argv:
    print("(mode --test : aucune écriture)")
    print("\n".join("   ok  " + s for s in secs))
else:
    open(HTML, "w", encoding="utf-8").write(src)
    print(f"{len(secs)} correctifs appliqués à index.html "
          f"({len(original)} -> {len(src)} octets)")
    for s in secs:
        print("   ✓", s)
