"""Rapport comparatif (EAA-COMP-02) — étude RISMA · Accor · Marriott."""
from base_doc import Doc, MUT
from contexte import (ATT, C, DATA, DATE_DOC, LIM, ORD, PROF, SEUPCT, Y, clean, fr, pctf)


def _serie(k):
    rows = C[k]["rows"]

    def get(pref, exact=False):
        for n, v in rows:
            if (exact and n == pref) or (not exact and str(n).startswith(pref)):
                return v
        raise KeyError(pref)
    return {"ca": get("Chiffre"), "rai": get("Résultat avant"), "rn": get("Résultat net"),
            "ta": get("Total actif", exact=True), "cp": get("Capitaux")}


def moy(vals):
    return sum(vals) / len(vals)


def doc_comparatif():
    titre = "Rapport comparatif RISMA · Accor · Marriott"
    meta = [["Référence", "EAA-COMP-02"],
            ["Objet", "Comparaison de trois modèles économiques hôteliers sur cinq exercices"],
            ["Exercices", f"{Y[0]} à {Y[-1]}"],
            ["Associé responsable", "Imane Sabihi"],
            ["Date d'établissement", DATE_DOC],
            ["Statut", "Étude interne — dossier au stade de la planification"]]
    d = Doc(titre, "Note d'analyse — trois référentiels, trois modèles",
            "Elyon Audit & Advisory · Étude comparative", "EAA-COMP-02", meta,
            dest="Cabinet — comité de pilotage")
    d.h("1. Objet et méthode", 1)
    d.p("Cette étude compare trois groupes hôteliers audités par le cabinet sur la même période, "
        "alors qu'ils relèvent de trois référentiels comptables et de trois modèles économiques "
        "distincts. L'objectif est double : calibrer la méthode de signification et l'affectation "
        "des moyens, et documenter les points d'attention propres à chaque modèle.", align="j")
    d.p("Les ratios sont calculés en moyenne sur les exercices 2022 à 2025, l'exercice 2021 étant "
        "hors norme pour RISMA et Accor (perte d'exploitation liée à la crise sanitaire). Les "
        "données sont celles publiées par les sociétés, sans retraitement.", align="j")
    d.h("2. Profils comparés", 1)
    rows = [["Critère", "RISMA S.A.", "Accor SA", "Marriott International"]]
    for r in PROF:
        rows.append([clean(str(x)) for x in r])
    d.table(rows, largeurs=(3.6, 4.6, 4.6, 4.6))
    d.h("3. Données financières publiées", 1)
    for k in ORD:
        c = C[k]
        d.h(f"{c['nom']} — {c['dev']}", 2)
        rr = [["Agrégat"] + Y + [f"Variation {Y[0]}-{Y[-1]}"]]
        for n, vals in [(clean(n), v) for n, v in c["rows"]]:
            if isinstance(vals[0], str):
                rr.append([n] + [str(v) for v in vals] + ["—"])
            else:
                rr.append([n] + [fr(v, c["dec"]) for v in vals]
                          + [pctf(vals[4] / vals[0] - 1, 0) if vals[0] else "n.s."])
        d.table(rr, largeurs=(4.2, 2.2, 2.2, 2.2, 2.2, 2.2, 2.6), align_num=(1, 2, 3, 4, 5, 6))
        d.p("Source : " + clean(c["src"]), couleur=MUT)
    d.h("4. Ratios comparés (moyenne 2022-2025)", 1)
    S = {k: _serie(k) for k in ORD}
    ratio_rows = [["Ratio"] + [C[k]["court"] for k in ORD] + ["Lecture"]]
    for nom, calc, fmt, lecture in [
        ("Marge avant impôt", lambda s: moy([b / a for a, b in zip(s["ca"], s["rai"])][1:]),
         "pct", "Rentabilité économique courante"),
        ("Marge nette", lambda s: moy([b / a for a, b in zip(s["ca"], s["rn"])][1:]),
         "pct", "Rentabilité finale"),
        ("Rotation de l'actif", lambda s: moy([a / b for a, b in zip(s["ca"], s["ta"])][1:]),
         "x", "Intensité d'actif : asset light très rotative"),
        ("Rentabilité de l'actif", lambda s: moy([b / a for a, b in zip(s["ta"], s["rn"])][1:]),
         "pct", "Marriott : modèle asset light avantagé"),
        ("Autonomie financière", lambda s: moy([b / a for a, b in zip(s["ta"], s["cp"])][1:]),
         "pct", "Marriott : fonds propres négatifs depuis 2023"),
        ("Indice du chiffre d'affaires (base 100 en 2021)",
         lambda s: s["ca"][4] / s["ca"][0] * 100, "n", "Croissance sur la période"),
    ]:
        vals = []
        for k in ORD:
            v = calc(S[k])
            vals.append(pctf(v) if fmt == "pct" else fr(v, 2 if fmt == "x" else 0))
        ratio_rows.append([nom] + vals + [lecture])
    ratio_rows.append(["Seuil de signification / chiffre d'affaires (2025)"]
                      + [pctf(SEUPCT[k][4], 2) for k in ORD]
                      + ["Méthode identique, bases disponibles différentes"])
    tot = {k: C[k]["bud"] for k in ORD}
    hrs = {k: sum(b[0] for b in tot[k]) for k in ORD}
    mot = {k: sum(b[1] for b in tot[k]) for k in ORD}
    ratio_rows.append(["Heures par exercice audité"]
                      + [fr(hrs[k] / 5) + " h" for k in ORD] + ["Effort de mission"])
    ratio_rows.append(["Intensité des honoraires (‰ du CA audité)"]
                      + [fr(mot[k] / (sum(C[k]["rows"][0][1]) * 1e6) * 1000, 2) + " ‰" for k in ORD]
                      + ["Coût relatif de l'audit"])
    d.table(ratio_rows, largeurs=(5.4, 2.4, 2.4, 2.6, 4.6), align_num=(1, 2, 3))
    d.h("5. Lecture par modèle économique", 1)
    d.ul([
        ("Propriétaire-exploitant (RISMA) : ", "un actif immobilisé très lourd (70 % de l'actif "
         "corporel), une sensibilité forte au taux d'occupation et aux coûts fixes. Les enjeux "
         "d'audit sont la valeur recouvrable des unités génératrices de trésorerie, le "
         "classement et les covenants de la dette, et l'intégration des acquisitions."),
        ("Gestionnaire-franchiseur (Accor) : ", "des revenus de gestion et de franchise, un "
         "portefeuille de contrats, des programmes de fidélité. Les enjeux portent sur la "
         "reconnaissance des revenus de services, les dettes de fidélité, la consolidation "
         "internationale et la coordination des auditeurs des composantes."),
        ("Franchiseur-asset light (Marriott) : ", "une rotation d'actif supérieure, une "
         "rentabilité des capitaux propres très élevée mécaniquement lorsque les fonds propres "
         "sont négatifs, et des remboursements de coûts qui gonflent le chiffre d'affaires. Les "
         "enjeux sont l'exhaustivité et le classement de ces remboursements, la dette liée aux "
         "programmes de fidélité et l'usage d'un référentiel américain."),
    ])
    d.h("6. Incidence sur la méthode d'audit", 1)
    d.table([["Enjeu", "Conséquence sur les travaux"],
             ["Base de signification volatile (résultat)", "Moyenne des bornes basses de quatre "
              "bases, ajustement par jugement les années de perte"],
             ["Capitaux propres négatifs", "Base écartée, seuil assis sur l'actif, le résultat et "
              "le chiffre d'affaires"],
             ["Remboursements de coûts inclus dans le CA", "Seuil rapporté à un chiffre "
              "d'affaires retraité lorsque nécessaire"],
             ["Trois référentiels comptables", "Compétences spécialistes : IFRS, US GAAP, CGNC"],
             ["Clients concurrents", "Équipes séparées, cloisonnement documentaire, calendrier "
              "successif des missions"],
             ["Auditeurs des composantes", "ISA 600 révisée : instructions, supervision, revue "
              "des dossiers"]], largeurs=(5.6, 11.2))
    d.h("7. Enseignements pour le cabinet", 1)
    d.ol(["Le même référentiel de seuils produit des pourcentages très différents selon le "
          "modèle : la cohérence de la méthode prime sur l'uniformité des pourcentages.",
          "L'effort d'audit n'est pas proportionnel à la taille : l'intensité des honoraires est "
          "environ seize fois plus élevée pour RISMA que pour Marriott.",
          "Les compétences critiques sont la valorisation d'actifs hôteliers, les revenus "
          "contractuels, l'actuariat des programmes de fidélité et l'US GAAP.",
          "La direction de missions de groupe (ISA 600) et la gestion des conflits entre clients "
          "concurrents sont des facteurs structurants du plan de charge."])
    d.h("8. Limites de l'étude", 1)
    for k in ORD:
        d.rich([(C[k]["court"] + " : ", True)])
        d.ul(LIM[k])
    d.h("9. Points d'attention par dossier", 1)
    for k in ORD:
        d.rich([(C[k]["nom"] + " — ", True)])
        d.ul(ATT[k])
    d.h("10. Sources", 1)
    d.ul(["RISMA : rapports financiers annuels et communiqués déposés auprès de l'AMMC.",
          "Accor : comptes consolidés et documents d'enregistrement universel déposés auprès de "
          "l'AMF.",
          "Marriott : rapports annuels 10-K déposés auprès de la SEC.",
          "Seuils, risques et budgets : dossiers de mission du cabinet ("
          + ", ".join(C[k]["ref"] for k in ORD) + ")."])
    d.sign([["Imane Sabihi", "Associée responsable de l'étude", ""],
            ["Abderrahmane Lahlou Nabil", "Revue qualité", ""]])
    return d
