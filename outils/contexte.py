"""Contexte partagé par tous les documents d'un dossier de mission.

Toutes les valeurs proviennent des données publiées dans index.html (const C,
PLANS, LIM, ATT, CASES, SEUPCT, PROF, Y) : rien n'est inventé, tout est dérivé.
"""
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(BASE, "donnees_site.json"), encoding="utf-8"))

Y = DATA["Y"]
C = DATA["C"]
PH = DATA["PH"]
DOCS_BASE = DATA["DOCS_BASE"]
PLANS = DATA["PLANS"]
LIM = DATA["LIM"]
ATT = DATA["ATT"]
MAN = DATA["MAN"]
SEUPCT = DATA["SEUPCT"]
PROF = DATA["PROF"]
CASES = DATA["CASES"]
DTITLE = DATA["DTITLE"]
ORD = DATA["ORD"]

CABINET = "Elyon Audit & Advisory SARL"
ADRESSE = "25, avenue Fal Ould Oumeir, Agdal, Rabat"
DATE_DOC = "18 décembre 2026"

# Éléments repris du site (page Mission et mentions légales)
IDENTITE = {
    "nom": "Elyon Audit & Advisory SARL",
    "forme": "Société d'expertise comptable sous forme de SARL",
    "capital": "1 000 000 MAD",
    "constitution": "12 janvier 2018, Rabat",
    "ordre": "Inscrite au Tableau de l'Ordre des Experts-Comptables, n° 1 247",
    "rc": "RC Rabat 158 437",
    "if": "IF 52 836 914",
    "ice": "ICE 003284517000062",
    "adresse": ADRESSE,
    "associes": ["Imane Sabihi", "Sara Merimi", "Ihsane El Hajji", "Chaimae Lhamid",
                 "Abderrahmane Lahlou Nabil"],
    "reperentiels": "ISA, ISQM 1 et 2, IESBA, IFRS pour les PME, US GAAP, CGNC",
}

LETTRE = {  # date de la lettre de mission, telle qu'annoncée sur le site
    "risma": "15 décembre 2026",
    "accor": "4 janvier 2027",
    "marriott": "11 janvier 2027",
}
LIVRAISONS = {
    "risma": ["23 avril 2027 (exercices 2021-2022)", "11 juin 2027 (exercices 2023-2024)",
              "23 juillet 2027 (exercice 2025)"],
    "accor": ["17 décembre 2027 (exercices 2021-2022)", "17 mars 2028 (exercices 2023-2024)",
              "26 mai 2028 (exercice 2025)"],
    "marriott": ["15 décembre 2028 (exercices 2021-2022)", "15 mars 2029 (exercices 2023-2024)",
                 "25 mai 2029 (exercice 2025)"],
}
COMPTES_ANT = {
    "risma": "Fidaroc Grant Thornton et Deloitte (rapports 2020 à 2022), puis Fidaroc Grant "
             "Thornton et Mazars Audit et Conseil, devenu Forvis Mazars (rapports 2023 à 2025)",
    "accor": "PricewaterhouseCoopers Audit et Ernst & Young Audit (exercices 2021 à 2024), "
             "puis PricewaterhouseCoopers Audit et Deloitte & Associés (exercice 2025)",
    "marriott": "Ernst & Young LLP, auditeur légal depuis 2002",
}
ZONE = {"risma": "Aucun auditeur de composante : l'équipe Elyon couvre l'ensemble du groupe",
        "accor": "Six auditeurs des composantes : France, Europe, Moyen-Orient Afrique, "
                 "Asie-Pacifique, Amériques, Ennismore",
        "marriott": "Cinq auditeurs des composantes : États-Unis et Canada, EMEA, Asie-Pacifique, "
                    "Grande Chine, Caraïbes et Amérique latine"}

ZONES = {
    "risma": [],
    "accor": ["France", "Europe", "Moyen-Orient Afrique", "Asie-Pacifique", "Amériques", "Ennismore"],
    "marriott": ["\u00c9tats-Unis et Canada", "EMEA", "Asie-Pacifique", "Grande Chine",
                 "Cara\u00efbes et Am\u00e9rique latine"],
}

NOMS_FIC = {k: [f for f, _ in v] for k, v in MAN.items()}


def fr(v, d=0):
    if v is None:
        return "n.s."
    s = f"{abs(v):,.{d}f}".replace(",", " ").replace(".", ",")
    return ("-" if v < 0 else "") + s


def pctf(v, d=1):
    return "n.s." if v is None else fr(v * 100, d) + " %"


def ecart(a, b, d=1):
    if a is None or b is None or a == 0:
        return "n.s."
    return ("+" if b / a - 1 >= 0 else "") + pctf(b / a - 1, d)


def clean(txt):
    """Remplace les caractères typographiques du site par des équivalents simples."""
    return (str(txt).replace("’", "'").replace("‘", "'")
            .replace("“", '"').replace("”", '"').replace("…", "...")
            .replace(" ", " ").replace("–", "-").replace("—", "-"))


def num_of(fichier):
    m = re.match(r"^(\d\d)_", fichier)
    return m.group(1) if m else ""


def phases_par_doc():
    out = {}
    for titre, ids in PH:
        for n in ids:
            out[n] = titre
    return out


PHASES = phases_par_doc()
IDX_PROF = {"risma": 1, "accor": 2, "marriott": 3}


def build(k):
    """Construit le contexte d'un dossier : RISMA, Accor ou Marriott."""
    c = C[k]
    heures = sum(b[0] for b in c["bud"])
    montants = sum(b[1] for b in c["bud"])
    ca = c["rows"][0][1]
    rn = next(r[1] for r in c["rows"] if str(r[0]).startswith("Résultat net"))
    ta = next(r[1] for r in c["rows"] if r[0] == "Total actif")
    cp = next(r[1] for r in c["rows"] if str(r[0]).startswith("Capitaux propres"))
    rai = next(r[1] for r in c["rows"] if str(r[0]).startswith("Résultat avant"))
    ctx = {
        "k": k,
        "c": c,
        "nom": c["nom"],
        "court": c["court"],
        "dev": c["dev"],
        "hdev": c["hdev"],
        "ref": c["ref"],
        "intro": clean(c["intro"]),
        "kicker": clean(c["kicker"]),
        "titre_etude": clean(c["title"]),
        "src": clean(c["src"]),
        "pch": clean(c["pch"]),
        "seu": c["seu"], "plan": c["plan"], "ri": c["ri"],
        "seupct": SEUPCT[k],
        "pseu": clean(c["pseu"]),
        "rows": [[clean(r[0]), r[1]] for r in c["rows"]],
        "faits": [[f[0], clean(f[1])] for f in c["faits"]],
        "risques": [[clean(a), b, clean(t)] for a, b, t in c["risques"]],
        "bud": c["bud"], "heures": heures, "montants": montants,
        "btot": clean(c["btot"]), "pbud": clean(c["pbud"]),
        "hcal": clean(c["hcal"]), "hr": clean(c["hr"]),
        "lots": c["lots"], "equipe": [[n, clean(r)] for n, r in c["equipe"]],
        "pequipe": clean(c["pequipe"]),
        "meta": [[clean(a), clean(b)] for a, b in c["meta"]],
        "limites": [clean(x) for x in LIM[k]],
        "attention": [clean(x) for x in ATT[k]],
        "anomalies": [[a[1], clean(a[2]), a[3]] for a in CASES if a[0] == k],
        "associé": c["meta"][1][0],
        "periode": c["meta"][2][0],
        "lettre": LETTRE[k],
        "livraisons": LIVRAISONS[k],
        "comptes_ant": COMPTES_ANT[k],
        "zones": ZONE[k],
        "ca": ca, "rn": rn, "ta": ta, "cp": cp, "rai": rai,
        "prof": {row[0]: clean(row[IDX_PROF[k]]) for row in PROF},
        "phases": PHASES,
        "fichiers": NOMS_FIC[k],
        "Y": Y,
    }
    ctx["taux"] = round(montants / heures, 1)
    ctx["d_nom"] = ("d'" if ctx["nom"][0].lower() in "aeiou" else "de ") + ctx["nom"]
    return ctx


def PH_TITLE(n):
    for titre, ids in PH:
        if n in ids:
            return titre
    return "Hors phase"


def titre_doc(ctx, num):
    return clean(ctx["c"].get("d", {}).get(num) or DOCS_BASE.get(num) or f"Document {num}")


def ref_doc(ctx, num):
    return f"{ctx['ref']}-{num}"
