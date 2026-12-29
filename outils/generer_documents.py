"""Génère les 87 fichiers du dossier de mission sous fichiers/.

Usage :
    node outils/extraire_donnees.js
    python3 outils/generer_documents.py

Sortie : fichiers/<dossier>/<nom>, archives dans fichiers/archives/, et le
manifeste outils/manifeste.json (tailles + empreintes) utilisé pour mettre
jour index.html.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(BASE)
DEST = os.path.join(RACINE, "fichiers")
sys.path.insert(0, BASE)

import contexte as X            # noqa: E402
import contenu_a                # noqa: E402
import contenu_b                # noqa: E402
import contenu_c                # noqa: E402
import tableurs                 # noqa: E402

GROUPES = ["risma", "accor", "marriott"]
EXISTANTS = {
    "institutionnel": ["EAA-INST-01_Plaquette_Presentation_Elyon.docx",
                       "EAA-INST-02_Rapport_Transparence_2026_Elyon.docx",
                       "EAA-INST-03_Charte_Deontologie_Independance_Elyon.docx",
                       "EAA-INST-04_Manuel_Methodologie_Audit_Elyon.docx",
                       "EAA-INST-05_Organigramme_Fiches_Fonctions_Elyon.docx"],
    "cabinet": ["PV_Constitution_Elyon_Audit_Advisory.docx",
                "Statuts_Elyon_Audit_Advisory.docx"],
}
ARCHIVES = {
    "Documents_Institutionnels_Elyon.zip": ["institutionnel/" + f for f in
                                            EXISTANTS["institutionnel"]],
    "Documents_Juridiques_Elyon.zip": ["cabinet/" + f for f in EXISTANTS["cabinet"]],
    "Dossier_RISMA_Elyon.zip": ["risma/" + n for n, _ in X.MAN["risma"]],
    "Dossier_Accor_Elyon.zip": ["accor/" + n for n, _ in X.MAN["accor"]],
    "Dossier_Marriott_Elyon.zip": ["marriott/" + n for n, _ in X.MAN["marriott"]],
    "Etude_Comparative_Elyon.zip": ["comparatif/" + n for n, _ in X.MAN["comparatif"]],
}


def ecrire(wb, path):
    wb.save(path)


def generer_dossier(k):
    ctx = X.build(k)
    out = os.path.join(DEST, k)
    os.makedirs(out, exist_ok=True)
    for nom, _ in X.MAN[k]:
        num = nom[:2]
        chemin = os.path.join(out, nom)
        if nom.endswith(".xlsx"):
            ecrire(tableurs.XLS[num](ctx), chemin)
        elif num in contenu_a.BUILD:
            contenu_a.BUILD[num](ctx).save(chemin, titre_doc=nom.replace("_", " ").replace(".docx", ""))
        elif num in contenu_b.BUILD:
            contenu_b.BUILD[num](ctx).save(chemin, titre_doc=nom.replace("_", " ").replace(".docx", ""))
        else:
            raise SystemExit("Aucun modèle pour " + nom)
    return len(X.MAN[k])


def copier_existants():
    n = 0
    for grp, noms in EXISTANTS.items():
        d = os.path.join(DEST, grp)
        os.makedirs(d, exist_ok=True)
        for f in noms:
            src = os.path.join(RACINE, f)
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(d, f))
                n += 1
            else:
                print("  ! manquant à la racine :", f)
    return n


def generer_comparatif():
    out = os.path.join(DEST, "comparatif")
    os.makedirs(out, exist_ok=True)
    ecrire(tableurs.xls_comparatif(X.DATA),
           os.path.join(out, "01_Etude_Comparative_RISMA_Accor_Marriott.xlsx"))
    contenu_c.doc_comparatif().save(
        os.path.join(out, "02_Rapport_Comparatif_RISMA_Accor_Marriott.docx"),
        titre_doc="Rapport comparatif RISMA · Accor · Marriott")
    return 2


def generer_archives():
    out = os.path.join(DEST, "archives")
    os.makedirs(out, exist_ok=True)
    for zipname, membres in ARCHIVES.items():
        with zipfile.ZipFile(os.path.join(out, zipname), "w", zipfile.ZIP_DEFLATED) as z:
            for m in membres:
                p = os.path.join(DEST, m)
                if os.path.exists(p):
                    z.write(p, m)
                else:
                    print("  ! absent de l'archive", zipname, ":", m)
    return len(ARCHIVES)


def manifeste():
    data = {}
    for racine, _dirs, fichiers in os.walk(DEST):
        for f in fichiers:
            p = os.path.join(racine, f)
            rel = os.path.relpath(p, DEST).replace(os.sep, "/")
            data[rel] = {"octets": os.path.getsize(p),
                         "md5": hashlib.md5(open(p, "rb").read()).hexdigest()}
    json.dump(data, open(os.path.join(BASE, "manifeste.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, sort_keys=True)
    return data


def main():
    if not os.path.exists(os.path.join(BASE, "donnees_site.json")):
        subprocess.run(["node", os.path.join(BASE, "extraire_donnees.js")], check=True)
    if os.path.exists(DEST):
        shutil.rmtree(DEST)
    os.makedirs(DEST, exist_ok=True)
    total = 0
    for k in GROUPES:
        n = generer_dossier(k)
        print(f"  {k:9s} : {n} documents")
        total += n
    n = copier_existants()
    print(f"  cabinet   : {n} documents existants copiés")
    total += n
    c = generer_comparatif()
    print(f"  comparatif: {c} fichiers")
    total += c
    a = generer_archives()
    print(f"  archives  : {a} archives ZIP")
    total += a
    m = manifeste()
    poids = sum(v["octets"] for v in m.values())
    attendus = sum(len(v) for k, v in X.MAN.items() if k != "archives")
    print(f"\n{len(m)} fichiers générés (attendus hors archives : {attendus}) — "
          f"{poids / 1048576:.2f} Mo au total")
    manquants = [k for k, v in X.MAN.items() for n, _ in v if f"{k}/{n}" not in m]
    if manquants:
        print("MANQUANTS :", manquants[:10], "…" if len(manquants) > 10 else "")
    else:
        print("Tous les fichiers référencés par MAN sont présents.")


if __name__ == "__main__":
    main()
