"""Documents 01 à 12 du dossier type (acceptation, planification)."""
from base_doc import Doc, GOLD2, MUT, NAVY
from contexte import (CABINET, DATE_DOC, IDENTITE, PH, PLANS, Y, clean, fr, pctf,
                      ref_doc, titre_doc)


def cover(ctx, num, sous="", extra=None, dest="Cabinet — dossier de mission"):
    """Page de garde commune à tous les documents d'un dossier."""
    meta = [
        ["Référence", ref_doc(ctx, num)],
        ["Société auditée", f"{ctx['nom']} — {ctx['prof'].get('Siège', '')}"],
        ["Objet", f"Audit contractuel des exercices {Y[0]} à {Y[-1]} ({ctx['kicker']})"],
        ["Associé(e) responsable", ctx["associé"]],
        ["Phase de la mission", ctx["phases"].get(num, "Planification")],
        ["Date d'établissement", DATE_DOC],
        ["Statut du dossier", "Planification — aucun rapport d'audit signé, aucune opinion émise"],
    ]
    if extra:
        meta += extra
    doc = Doc(titre_doc(ctx, num), sous,
              f"Elyon Audit & Advisory · Dossier {ctx['court']}",
              ref_doc(ctx, num), meta, dest=dest)
    doc.num = num
    doc.ctx = ctx
    return doc


def bases_seuil(ctx=None):
    """Rappel de la méthode de seuil, en une phrase."""
    return ("Moyenne des bornes basses des bases pertinentes : résultat avant impôt (5 %), "
            "total actif (0,5 %), capitaux propres (1 %), chiffre d'affaires (0,5 %). "
            "Base négative ou non pertinente exclue ; ajustement par jugement les années "
            "de perte. Planification : 50 % du seuil quand le risque inhérent est élevé, "
            "75 % quand il est moyen. Seuil de remontée : 5 % de la planification.")


def doc01(ctx):
    d = cover(ctx, "01", "Note de procédure — ISA 210, ISQM 1, IESBA")
    d.h("1. Objet du document")
    d.p("Consigner les vérifications préalables à l'acceptation de la mission d'audit "
        f"contractuel des exercices {Y[0]} à {Y[-1]} {ctx['d_nom']}, et la décision motivée "
        "du cabinet. La mission est traitée comme un premier audit : les soldes d'ouverture "
        f"au 1er janvier {Y[0]} sont compris dans le périmètre (ISA 510).", align="j")
    d.h("2. Renseignements généraux")
    d.kv([["Entité", ctx["nom"]],
          ["Activité", clean(ctx["c"]["intro"])],
          ["Émetteur / cotation", ctx["prof"].get("Cotation", "")],
          ["Référentiel comptable", ctx["prof"].get("Référentiel", "")],
          ["Modèle économique", ctx["prof"].get("Modèle économique", "")],
          ["Dimension", ctx["meta"][0][0] + " — " + ctx["meta"][0][1]],
          ["Chiffre d'affaires " + Y[-1], fr(ctx["ca"][4], ctx["c"]["dec"]) + " " + ctx["dev"]],
          ["Commande attendue", ctx["btot"] + " HT"]])
    d.h("3. Vérifications effectuées")
    d.table([["Point vérifié", "Source", "Conclusion"],
             ["Capacité et ressources du cabinet", "Plan de charge 2027-2029, 77 984 h",
              "Suffisante, sous réserve des recrutements annoncés"],
             ["Compétences spécifiques", ctx["prof"].get("Référentiel", ""),
              "Couvertes : " + (", ".join([e[0] for e in ctx["equipe"][:4]]) if ctx["equipe"] else "")],
             ["Indépendance (IESBA)", "Base clients, déclarations écrites, rotation",
              "Aucune incompatibilité identifiée à ce stade"],
             ["Conflits d'intérêts / clients concurrents", "Cartographie des clients hôteliers",
              ctx["zones"]],
             ["Honoraires dépendants", "Part des honoraires dans le chiffre d'affaires audité",
              "Suivi et communication au comité d'audit prévus"],
             ["Intégrité de la direction", "Entretien préalable, références, presse, litiges",
              "Rien d'opposant relevé"],
             ["Contraintes de délais", "Calendrier de livraison des rapports",
              "Compatibles avec la période des travaux : " + ctx["periode"]]])
    d.h("4. Premiers éléments financiers")
    rows = [["Agrégat (" + ctx["dev"] + ")"] + Y
            + ["Variation " + Y[0] + "-" + Y[-1]]]
    for nom, vals in ctx["rows"]:
        if isinstance(vals[0], str):
            rows.append([nom] + [str(v) for v in vals] + ["—"])
        else:
            rows.append([nom] + [fr(v, ctx["c"]["dec"]) for v in vals]
                        + [("+ " if vals[4] / vals[0] >= 0 else "")
                           + pctf(vals[4] / vals[0] - 1, 0) if vals[0] else "n.s."])
    d.table(rows, largeurs=(4.4, 2.1, 2.1, 2.1, 2.1, 2.1, 3.1), align_num=(1, 2, 3, 4, 5, 6))
    d.h("5. Risques perçus avant acceptation")
    d.table([["Réf.", "Risque identifié", "Exercice concerné", "Première réponse envisagée"]]
            + [["", r[0], r[1], r[2]] for r in ctx["risques"][:6]],
            largeurs=(1.4, 5.2, 2.8, 7.0))
    d.h("6. Seuil préliminaire et appétence au risque")
    d.p(bases_seuil())
    d.table([["Exercice"] + Y,
             ["Seuil de signification (" + ctx["dev"] + ")"] + [fr(x, 1) for x in ctx["seu"]],
             ["Seuil de planification"] + [fr(x, 1) for x in ctx["plan"]],
             ["Risque inhérent"] + [("Élevé" if x == "E" else "Moyen") for x in ctx["ri"]],
             ["Seuil en % du chiffre d'affaires"] + [pctf(s, 2) for s in ctx["seupct"]]],
            largeurs=(5.6, 2.2, 2.2, 2.2, 2.2, 2.2), align_num=(1, 2, 3, 4, 5))
    d.p(ctx["pseu"], couleur=MUT)
    d.h("7. Décision")
    d.p(f"La mission est acceptée sous les conditions suivantes : lettre de mission signée "
        f"({ctx['lettre']}), accès obtenu aux dossiers des commissaires aux comptes sortants, "
        "confirmations d'indépendance signées par chaque intervenant, et revue indépendante "
        "de la qualité avant signature.", align="j")
    d.sign([[ctx["associé"], "Associé(e) responsable de la mission", ""],
            ["Revue qualité", "Abderrahmane Lahlou Nabil" if ctx["k"] != "marriott"
             else "Associé extérieur au cabinet", ""],
            ["Direction", "Directeur financier ou secrétaire général", ""]])
    d.note("Ce document établit une décision d'acceptation. Il ne préjuge pas de l'opinion "
           "qui sera exprimée à l'issue des travaux.", "Rappel")
    return d


def doc02(ctx):
    d = Doc("Lettre de proposition", "",
            f"Elyon Audit & Advisory · Dossier {ctx['court']}", ref_doc(ctx, "02"), None,
            dest=f"{ctx['nom']} — direction générale")
    d.p("Elyon Audit & Advisory SARL", gras=True)
    d.p(IDENTITE["adresse"] + " · " + IDENTITE["rc"] + " · " + IDENTITE["if"],
        taille=9, couleur=MUT)
    d.space(10)
    d.p(f"Rabat, le {DATE_DOC}", taille=10)
    d.p(f"À l'attention de la direction générale {ctx['d_nom']}", gras=True, apres=10)
    d.rich([("Objet : ", True), ("proposition d'audit contractuel des exercices "
            f"{Y[0]} à {Y[-1]} ({ref_doc(ctx, '02')})")])
    d.p("Madame, Monsieur,", apres=8)
    d.p("Vous avez engagé une réflexion sur l'audit de vos comptes pour une période de cinq "
        "exercices. Nous avons étudié votre dossier et examiné vos comptes publiés ; nous vous "
        "soumettons la proposition suivante.", align="j")
    d.h("1. Périmètre de la mission", 2)
    d.ul([
        f"Audit des états de synthèse {ctx['prof'].get('Référentiel', '')} des exercices "
        f"{Y[0]} à {Y[-1]}, selon les normes internationales d'audit (ISA).",
        f"Vérification des soldes d'ouverture au 1er janvier {Y[0]}, la mission constituant un "
        "premier audit (ISA 510).",
        "Rapport sur les conventions réglementées sur demande, selon ISRS 4400 (constatations "
        "factuelles, sans opinion).",
        "Lettre de recommandations sur le contrôle interne à l'issue de chaque lot de travaux.",
    ])
    d.h("2. Moyens et organisation", 2)
    d.p(f"L'équipe placée sous la responsabilité de {ctx['associé']} sera composée d'environ "
        f"{len(ctx['equipe'])} à 8 collaborateurs spécialisés. {ctx['pequipe']}", align="j")
    d.table([["Intervenant", "Rôle"]] + ctx["equipe"], largeurs=(5.2, 11.8))
    d.h("3. Calendrier proposé", 2)
    d.p(ctx["hcal"] + " :", gras=True)
    d.table([["Lot de travaux", "Début", "Fin"]]
            + [[l[0], l[1], l[2]] for l in ctx["lots"]], largeurs=(8.0, 4.5, 4.5))
    d.h("4. Honoraires", 2)
    d.p(f"Nos honoraires sont arrêtés à {ctx['btot']}, {ctx['pbud']}", align="j")
    d.table([["Exercice audité"] + Y + ["Total"],
             ["Heures planifiées"] + [fr(b[0]) for b in ctx["bud"]] + [fr(ctx["heures"])],
             ["Honoraires (" + ctx["hdev"] + ")"]
             + [fr(b[1]) for b in ctx["bud"]] + [fr(ctx["montants"])]],
            largeurs=(4.6, 2.6, 2.6, 2.6, 2.6, 2.6, 2.8), align_num=(1, 2, 3, 4, 5, 6))
    d.h("5. Conditions", 2)
    d.ol(["La présente proposition est valable quatre-vingt-dix jours.",
          "Elle ne vaut engagement qu'après signature de la lettre de mission.",
          "Sont exclus : les attestations réglementées ponctuelles, les évaluations d'actifs "
          "isolées, les travaux d'alerte et toute mission incompatible avec l'audit.",
          "Les frais et débours sont inclus dans le forfait annoncé."])
    d.p("Nous restons à votre disposition pour présenter cette proposition au comité d'audit.",
        avant=8)
    d.p("Nous vous prions d'agréer, Madame, Monsieur, l'expression de nos sincères salutations.",
        apres=14)
    d.p("Pour " + CABINET + ",", gras=True)
    d.p(ctx["associé"] + ", associée responsable", couleur=MUT)
    d.sign([[ctx["nom"] + " — accord de principe", "Nom et qualité", "Date et signature"]])
    return d


def doc03(ctx):
    d = cover(ctx, "03", "Note de connaissance de l'entité — ISA 315 (révisée)")
    d.h("1. Présentation de l'entité")
    d.kv(list(ctx["prof"].items()))
    d.h("2. Environnement sectoriel et réglementaire")
    d.ul([
        "Secteur hôtelier : activité sensible aux cycles touristiques, à la capacité hôtelière "
        "et aux coûts de main-d'œuvre ; reprise complète de la fréquentation sur la période.",
        "Réglementation boursière de la place de cotation : publication des résultats, "
        "communication permanente, conventions réglementées.",
        "Référentiels comptables mobilisés : " + ctx["prof"].get("Référentiel", "") + ".",
        "Normes applicables aux travaux : ISA, ISQM 1 et 2, code de déontologie IESBA.",
    ])
    d.h("3. Objectif, stratégie et risques commerciaux")
    d.p(ctx["pch"], align="j")
    d.table([["Exercice", "Fait marquant", "Incidence attendue sur l'audit"]]
            + [[f[0], f[1], ""] for f in ctx["faits"]], largeurs=(1.8, 8.6, 6.6))
    d.h("4. Structure de l'organisation et du groupe")
    d.kv([["Dimension", ctx["meta"][0][0] + " — " + ctx["meta"][0][1]],
          ["Périmètre consolidé", ctx["zones"]],
          ["Organisation de la fonction financière", "Direction financière groupe, consolidation, "
           "trésorerie, contrôle de gestion, systèmes d'information"],
          ["Contrôle interne", "Dispositif documenté par cycles ; audit interne le cas échéant"]])
    d.h("5. Comptabilité et information financière")
    d.ul([
        "Référentiel applicable : " + ctx["prof"].get("Référentiel", "") + ".",
        "Processus d'arrêté : consolidation par intégration globale des entités opérationnelles, "
        "élimination des intercos, ajustements de première application pour les entrées de périmètre.",
        "Estimations comptables dominantes : valeur recouvrable des actifs hôteliers et des "
        "écarts d'acquisition, produits contractuels et fidélité, impôts différés, engagements "
        "de retraite.",
        "Système d'information : outils de gestion hôtelière (PMS), entrepôt de revenus, "
        "progiciel de consolidation ; contrôles applicatifs à documenter.",
    ])
    d.h("6. Mesures de la performance suivies par la direction")
    d.table([["Indicateur"] + Y,
             ["Chiffre d'affaires (" + ctx["dev"] + ")"] + [fr(v, ctx["c"]["dec"]) for v in ctx["ca"]],
             ["Résultat net (" + ctx["dev"] + ")"] + [fr(v, ctx["c"]["dec"]) for v in ctx["rn"]],
             ["Marge nette"] + [pctf(b / a) if a else "n.s." for a, b in zip(ctx["ca"], ctx["rn"])],
             ["Rentabilité des fonds propres"] + [pctf(b / a) if a > 0 else "n.s."
                                                  for a, b in zip(ctx["cp"], ctx["rn"])]],
            largeurs=(6.0, 2.2, 2.2, 2.2, 2.2, 2.2), align_num=(1, 2, 3, 4, 5))
    d.h("7. Conclusion sur la connaissance acquise")
    d.p("La connaissance obtenue est jugée suffisante pour identifier les domaines significatifs "
        "et évaluer les risques d'anomalies significatives. Les zones restant à documenter sont "
        "reportées dans le plan de mission (" + ref_doc(ctx, "10") + ").", align="j")
    return d


def doc04(ctx):
    d = cover(ctx, "04", "Feuille de calcul commentée — ISA 320")
    d.h("1. Méthode retenue")
    d.p(bases_seuil(), align="j")
    d.h("2. Calcul par exercice")
    for i, y in enumerate(Y):
        d.h(f"{y} — {ctx['nom']}", 2)
        ca, rai, ta, cp = ctx["ca"][i], ctx["rai"][i], ctx["ta"][i], ctx["cp"][i]
        bases = [
            ["Résultat avant impôt", 5.0, rai, (rai * .05 if rai > 0 else None)],
            ["Total actif", 0.5, ta, ta * .005],
            ["Capitaux propres", 1.0, cp, (cp * .01 if cp > 0 else None)],
            ["Chiffre d'affaires", 0.5, ca, ca * .005],
        ]
        rows = [["Base", "Taux retenu", f"Montant ({ctx['dev']})", f" borne basse ({ctx['dev']})"],
                ] + [[b[0], f"{b[1]} %", fr(b[2], ctx["c"]["dec"]),
                      (fr(b[3], 1) if b[3] is not None else "exclue (base négative)")]
                     for b in bases]
        d.table(rows, largeurs=(4.6, 2.6, 3.6, 4.2), align_num=(2, 3))
        retenues = [b[3] for b in bases if b[3] is not None]
        calc = sum(retenues) / len(retenues)
        d.kv([["Moyenne des bornes basses retenues", fr(calc, 1) + " " + ctx["dev"]],
              ["Seuil de signification retenu", fr(ctx["seu"][i], 1) + " " + ctx["dev"]],
              ["Risque inhérent de l'exercice", "Élevé" if ctx["ri"][i] == "E" else "Moyen"],
              ["Taux de planification appliqué", "50 %" if ctx["ri"][i] == "E" else "75 %"],
              ["Seuil de planification", fr(ctx["plan"][i], 1) + " " + ctx["dev"]],
              ["Seuil de remontée des anomalies", fr(ctx["plan"][i] * .05, 2) + " " + ctx["dev"]],
              ["Seuil en % du chiffre d'affaires", pctf(ctx["seupct"][i], 2)]])
        if abs(calc - ctx["seu"][i]) > 0.06:
            d.p("Écart entre le calcul mécanique et le seuil retenu : ajustement par jugement de "
                "l'associé responsable, tracé au dossier.", couleur=MUT)
    d.h("3. Seuil particulier")
    d.p("Un seuil particulier est retenu pour les éléments pour lesquels une anomalie d'un "
        "montant inférieur au seuil de signification serait raisonnablement susceptible "
        "d'influencer les décisions des utilisateurs : provisions pour litiges fiscaux, "
        "rémunérations des dirigeants et des associés, conventions réglementées, et dettes "
        "contractées auprès des établissements liés.", align="j")
    d.h("4. Qualitatif")
    d.ul(["Sont réputées significatives par nature : les opérations avec les parties liées, "
          "les changements de méthodes comptables, les engagements hors bilan, et les "
          "corrélations avec les objectifs de rémunération variable.",
          "Le seuil est réexaminé si l'information disponible change, notamment après "
          "l'arrêté des comptes de l'exercice concerné."])
    return d


def doc05(ctx):
    d = cover(ctx, "05", "Matrice des risques — ISA 315, ISA 330")
    d.h("1. Modèle appliqué")
    d.p("Risque d'audit RA = RI × RC × RND, avec un objectif de risque d'audit fixé à 1 %. "
        "Le risque inhérent (RI) résulte de la nature des postes et des estimations ; le risque "
        "lié au contrôle (RC) de l'efficacité attendue du dispositif de contrôle interne ; le "
        "risque de non-détection (RND) du niveau des procédures sur les montants.", align="j")
    d.h("2. Évaluation par domaine")
    doms = [
        ["Immobilisations corporelles et goodwill", "Élevé", "Moyen", "Faible",
         "Tests de dépréciation, hypothèses, sensibilités"],
        ["Chiffre d'affaires et redevances", "Élevé", "Moyen", "Faible",
         "Présomption de fraude, contrôles de facturation, analytique"],
        ["Dettes financières et instruments", "Élevé", "Faible", "Moyen",
         "Confirmations, covenants, classement"],
        ["Fidélité et programmes de rewards", "Élevé", "Moyen", "Moyen",
         "Dettes de fidélité, déferrement, cartes co-brandées"],
        ["Impôts différés et positions fiscales", "Moyen", "Moyen", "Moyen",
         "Revue des positions, scenarii, recouvrement"],
        ["Consolidation et périmètre", "Élevé", "Moyen", "Moyen",
         "Regroupements, prises de contrôle, mise en équivalence"],
        ["Trésorerie et créances", "Moyen", "Faible", "Élevé",
         "Confirmations, cut-off, dépréciation"],
        ["Rémunérations des dirigeants et parties liées", "Moyen", "Moyen", "Élevé",
         "Exhaustivité, autorisations, publication"],
    ]
    rows = [["Domaine", "RI", "RC", "RND", "RA", "Réponse principale"]]
    for nom, ri, rc, rnd, rep in doms:
        v = {"Élevé": .9, "Moyen": .6, "Faible": .3}
        ra = v[ri] * v[rc] * v[rnd]
        rows.append([nom, ri, rc, rnd, f"{ra:.3f}", rep])
    d.table(rows, largeurs=(4.3, 1.5, 1.5, 1.5, 1.5, 6.7), align_num=(4,))
    d.h("3. Risques identifiés dans le dossier")
    d.table([["Réf.", "Risque", "Exercice", "Procédures prévues"]]
            + [["", r[0], r[1], r[2]] for r in ctx["risques"]], largeurs=(1.3, 5.0, 2.6, 8.1))
    d.h("4. Niveau de confiance attendu sur les contrôles")
    d.p("Le cabinet vise un niveau de confiance de 88,9 % sur l'efficacité des contrôles "
        "testés, ce qui conditionne la réduction des procédures sur les montants. À défaut, "
        "les tests de détail sont étendus (voir " + ref_doc(ctx, "14") + ").", align="j")
    d.h("5. Point de vigilance")
    d.table([["Réf.", "Point d'attention relevé"]] + [["", a] for a in ctx["attention"]],
            largeurs=(1.4, 15.6))
    return d


def doc06(ctx):
    d = cover(ctx, "06", "Note de stratégie d'audit — ISA 300")
    d.h("1. Orientation générale")
    d.p(f"La mission porte sur {len(Y)} exercices, avec un traitement de premier audit. "
        "L'orientation retenue est celle d'un audit mixte : confiance dans le contrôle interne "
        "lorsque les tests le permettent, complétée par des procédures analytiques et de détail "
        "sur les domaines à risque élevé. Le seuil de planification est fixé à "
        + ("50 % " if ctx["ri"][4] == "E" else "75 % ")
        + "du seuil de signification compte tenu du risque inhérent.", align="j")
    d.h("2. Conséquences sur la nature, le calendrier et l'étendue des travaux")
    d.table([["Domaine", "Nature des travaux", "Calendrier", "Étendue"],
             ["Ventes et redevances", "Tests de contrôles + analytique détaillée + contrôles "
              "substanciels sur échantillon", "Lot courant", "Échantillon stratifié par marque "
              "et par région"],
             ["Immobilisations et goodwill", "Revue des modèles de flux, tests de sensibilité, "
              "inspection physique", "Lot courant + revue par l'associé", "100 % des unités "
              "materialistes"],
             ["Dettes financières", "Confirmations directes, revue des covenants et du classement",
              "Lot courant", "Exhaustivité des concours déclarés"],
             ["Consolidation", "Revue des retraitements, contrôle du périmètre, tests de "
              "l'ensemble de consolidation", "Lot courant", "Recalcul et revue des écritures"],
             ["Parties liées", "Procédures ISRS 4400 sur demande", "Après arrêté", "Exhaustivité"]])
    d.h("3. Travail en équipe et supervision")
    d.p(f"Responsable de mission : {ctx['associé']}. Répartition détaillée des rôles en annexe "
        "du plan de mission. Revue hiérarchique à trois niveaux (chef de mission, associé, revue "
        "indépendante de la qualité).", align="j")
    d.h("4. Audit de groupe" if ctx["k"] != "risma" else "4. Absence d'auditeurs de composantes")
    if ctx["k"] == "risma":
        d.p("Le groupe étant exploité par des tiers et détenu directement, aucun auditeur de "
            "composante n'intervient : l'équipe d'Elyon couvre l'ensemble des unités. Les "
            "conventions de gestion et de franchise avec les opérateurs sont examinées au titre "
            "des parties liées.", align="j")
    else:
        d.p("Conformément à ISA 600 révisée, le cabinet dirige, supervise et exécute les travaux "
            "sur les composantes auditées par des réseaux tiers. Le processus comprend : "
            "évaluation de l'indépendance et de la compétence des auditeurs des composantes, "
            "instructions écrites (" + ref_doc(ctx, "16") + "), revue de leurs dossiers, et "
            "appréciation du caractère suffisant des travaux pour l'opinion sur le groupe.",
            align="j")
        d.p(ctx["zones"], gras=True)
    d.h("5. Matérialité et seuil particulier")
    d.table([["Exercice"] + Y,
             ["Seuil de signification (" + ctx["dev"] + ")"] + [fr(x, 1) for x in ctx["seu"]],
             ["Planification (" + ctx["dev"] + ")"] + [fr(x, 1) for x in ctx["plan"]],
             ["Remontée (" + ctx["dev"] + ")"] + [fr(x * .05, 2) for x in ctx["plan"]],
             ["Risque inhérent"] + [("Élevé" if x == "E" else "Moyen") for x in ctx["ri"]]],
            largeurs=(5.0, 2.4, 2.4, 2.4, 2.4, 2.4), align_num=(1, 2, 3, 4, 5))
    d.h("6. Technologies et données")
    d.ul(["Extraction des grands livres et des journaux de ventes pour analyse complète de la "
          "population (procedures assistées par ordinateur).",
          "Recherche d'écritures inhabituelles : écritures de clôture, week-ends, montants ronds, "
          "utilisateurs inhabituels.",
          "Conservation du dossier en version électronique, verrouillé dans les 60 jours "
          "suivant la signature (ISA 230)."])
    return d


def doc07(ctx):
    d = cover(ctx, "07", "Feuille de budget — ISA 300")
    d.h("1. Hypothèses générales")
    d.kv([["Honoraires totaux", ctx["btot"]],
          ["Heures totales", fr(ctx["heures"]) + " h"],
          ["Taux moyen implicite", fr(ctx["taux"], 1) + " " + ctx["hdev"] + " / heure"],
          ["Organisation", ctx["pequipe"]],
          ["Compléments", ctx["pbud"]]])
    d.h("2. Ventilation par exercice audité")
    d.table([["Exercice"] + Y + ["Total"],
             ["Heures"] + [fr(b[0]) for b in ctx["bud"]] + [fr(ctx["heures"])],
             ["Honoraires (" + ctx["hdev"] + ")"] + [fr(b[1]) for b in ctx["bud"]]
             + [fr(ctx["montants"])],
             ["Taux horaire moyen"] + [fr(b[1] / b[0], 0) for b in ctx["bud"]]
             + [fr(ctx["taux"], 0)],
             ["Évolution du chiffre d'affaires audité"]
             + [pctf(ctx["ca"][i] / ctx["ca"][i - 1] - 1, 1) if i else "—" for i in range(5)]])
    d.h("3. Répartition par phase")
    total = ctx["montants"]
    parts = [("Acceptation et contractualisation", .07), ("Planification", .31),
             ("Exécution", .45), ("Finalisation et livrables", .17)]
    d.table([["Phase", "Documents", "Part", "Heures", "Montant (" + ctx["hdev"] + ")"]]
            + [[t, ", ".join(ids), pctf(p, 0), fr(round(ctx["heures"] * p)), fr(round(total * p))]
               for t, ids, p in [(x[0], [i for tt, ii in PH if tt == x[0] for i in ii], x[1])
                                 for x in parts]],
            largeurs=(4.6, 4.4, 1.9, 2.2, 3.5), align_num=(2, 3, 4))
    d.h("4. Charges spécifiques")
    d.ul([
        "Soldes d'ouverture au 1er janvier " + Y[0] + " : travaux dédiés (ISA 510), intégrés au "
        "lot de démarrage.",
        "Consultation des dossiers des auditeurs précédents : " + ctx["comptes_ant"] + ".",
        ("Auditeurs des composantes : " + ctx["zones"] + ".") if ctx["k"] != "risma"
        else "Aucun auditeur de composante.",
        "Spécialistes : évaluation d'actifs, actuariat des programmes de fidélité, fiscalité "
        "internationale selon les exercices.",
        "Revue indépendante de la qualité (ISQM 2) : "
        + ("associé extérieur au cabinet" if ctx["k"] == "marriott"
           else "Abderrahmane Lahlou Nabil") + ".",
    ])
    return d


def doc08(ctx):
    d = Doc("Lettre de mission", "", f"Elyon Audit & Advisory · Dossier {ctx['court']}",
            ref_doc(ctx, "08"), None, dest=f"{ctx['nom']} — direction générale")
    d.p(CABINET, gras=True)
    d.p(IDENTITE["adresse"], taille=9, couleur=MUT)
    d.p(IDENTITE["ordre"] + " · " + IDENTITE["rc"] + " · " + IDENTITE["if"],
        taille=9, couleur=MUT)
    d.space(10)
    d.p(f"Rabat, le {ctx['lettre']}")
    d.p(f"À " + ctx["nom"], gras=True, apres=10)
    d.rich([("Objet : ", True), ("audit contractuel des exercices " + Y[0] + " à " + Y[-1]
            + " — lettre de mission " + ref_doc(ctx, "08"))])
    d.p("Madame, Monsieur,", apres=8)
    d.p("La présente lettre a pour objet de préciser les termes de notre mission, conformément "
        "à la norme ISA 210. Elle annule et remplace toute proposition antérieure.", align="j")
    arts = [
        ("1. Nature et objectif de la mission",
         f"Nous réalisons un audit des états de synthèse {ctx['prof'].get('Référentiel', '')} des "
         f"exercices clos {Y[0]}, {Y[1]}, {Y[2]}, {Y[3]} et {Y[-1]}, conformément aux normes "
         "internationales d'audit (ISA). Notre objectif est d'exprimer une opinion sur la "
         "régularité, la sincérité et l'image fidèle de ces états, prise en leur ensemble."),
        ("2. Premier audit et soldes d'ouverture",
         f"La mission constituant un premier audit, nous vérifions que les soldes d'ouverture ne "
         f"contiennent pas d'anomalies significatives affectant les exercices audités, conformément "
         f"à ISA 510, et que les méthodes comptables appliquées depuis le 1er janvier {Y[0]} sont "
         "cohérentes avec celles des exercices ultérieurs."),
        ("3. Responsabilités de la direction",
         "La direction est responsable de l'établissement et de la présentation des états "
         "financiers, du contrôle interne qu'elle juge nécessaire pour permettre l'établissement "
         "d'états financiers exempts d'anomalies significatives, qu'elles résultent de fraudes ou "
         "d'erreurs, et de la conservation des pièces justificatives. Elle nous communiquera "
         "l'ensemble des informations et l'accès aux personnes nécessaires à nos travaux."),
        ("4. Responsabilités du cabinet",
         "Nous exerçons notre jugement professionnel et faisons preuve de scepticisme. Une audit "
         "réalisé conformément aux ISA ne donne pas l'assurance que toutes les anomalies, "
         "notamment les fraudes, seront détectées. Nous évaluerons les risques d'anomalies "
         "significatives, concevrons et mettrons en œuvre des procédures adaptées, et "
         "apprécierons le caractère approprié des méthodes comptables et du caractère raisonnable "
         "des estimations."),
        ("5. Limites de la mission",
         "Ne constituent pas l'objet de la mission : l'appréciation de la stratégie, la "
         "performance future, la détection de l'ensemble des fraudes, ni l'attestation de "
         "l'existence physique de tous les actifs. Toute mission complémentaire fait l'objet "
         "d'une lettre distincte."),
        ("6. Indépendance et déontologie",
         "Nous appliquons les exigences d'indépendance du code de déontologie IESBA et les "
         "règles de l'Ordre des Experts-Comptables. Nos déclarations d'indépendance sont "
         "conservées au dossier (" + ref_doc(ctx, "11") + ")."),
        ("7. Information du comité d'audit",
         "Nous communiquons au comité d'audit le plan d'audit et son calendrier, les difficultés "
         "rencontrées, les anomalies significatives non corrigées, les faiblesses du contrôle "
         "interne, ainsi que les déclarations d'indépendance."),
        ("8. Livrables et calendrier",
         "Nous remettrons nos rapports par lots : " + " ; ".join(ctx["livraisons"])
         + ". Chaque rapport comporte l'opinion, les points clés s'il y a lieu, et le rapport "
         "sur les obligations légales. Une lettre de recommandations accompagne chaque lot."),
        ("9. Honoraires",
         f"Nos honoraires sont forfaitaires : {ctx['btot']}. {ctx['pbud']} Ils couvrent les "
         "travaux décrits à l'article 1. Toute mission supplémentaire fera l'objet d'un devis "
         "distinct."),
        ("10. Archivage et confidentialité",
         "Le dossier est verrouillé dans les soixante jours suivant la signature de chaque "
         "rapport et conservé conformément à ISA 230. Les informations obtenues sont couvertes "
         "par le secret professionnel."),
        ("11. Droit applicable et litiges",
         "La présente lettre est régie par le droit marocain. À défaut d'accord amiable, tout "
         "litige relève des juridictions de Rabat."),
    ]
    for t, txt in arts:
        d.h(t, 2)
        d.p(txt, align="j")
    d.p("Nous vous remercions de bien vouloir nous retourner un exemplaire de la présente lettre "
        "portant votre accord.", avant=8)
    d.sign([[ctx["nom"] + " — direction générale", "Nom, qualité", "Date et signature"],
            [CABINET, ctx["associé"] + ", associée", "Date et signature"]])
    return d


def doc09(ctx):
    d = cover(ctx, "09", "Tableau de planification — ISA 300")
    d.h("1. Jalons de la mission")
    d.table([["Jalon", "Date", "Livrable associé"]]
            + [["Lettre de mission signée", ctx["lettre"], ref_doc(ctx, "08")],
               ["Plan de mission arrêté", "Décembre 2026 — janvier 2027", ref_doc(ctx, "10")],
               ["Démarrage sur site", ctx["lots"][0][1], "Note de démarrage"],
               ["Premier lot de rapports", ctx["livraisons"][0], ref_doc(ctx, "20")],
               ["Dernier lot de rapports", ctx["livraisons"][-1], ref_doc(ctx, "20")],
               ["Lettre de recommandations finale", ctx["lots"][-2][2], ref_doc(ctx, "17")],
               ["Verrouillage du dossier", "60 jours après signature", "ISA 230"],
               ["Archivage", ctx["lots"][-1][2], "Dossier définitif"]],
            largeurs=(5.6, 5.6, 5.8))
    d.h("2. Charge par période")
    d.table([["Exercice audité", "Heures", "Honoraires (" + ctx["hdev"] + ")",
              "Taux horaire", "Seuil de planification (" + ctx["dev"] + ")"]]
            + [[Y[i], fr(ctx["bud"][i][0]), fr(ctx["bud"][i][1]),
                fr(ctx["bud"][i][1] / ctx["bud"][i][0], 0), fr(ctx["plan"][i], 1)]
               for i in range(5)]
            + [["Total", fr(ctx["heures"]), fr(ctx["montants"]), fr(ctx["taux"], 0), "—"]],
            largeurs=(3.6, 2.6, 3.8, 3.0, 4.0), align_num=(1, 2, 3, 4))
    d.h("3. Affectation des intervenants")
    d.table([["Intervenant", "Rôle", "Domaines principaux", "Temps estimé"]]
            + [[e[0], e[1], "", ""] for e in ctx["equipe"]], largeurs=(4.0, 6.0, 4.5, 2.5))
    d.h("4. Contraintes et dépendances")
    d.ul([
        "Accès aux dossiers des auditeurs précédents, à obtenir avant le lot de soldes "
        "d'ouverture : " + ctx["comptes_ant"] + ".",
        "Disponibilité des données systèmes (PMS, entrepôt revenus) pour les analyses de "
        "population.",
        "Validation du périmètre de consolidation et des entrées de périmètre de l'exercice "
        + Y[-1] + ".",
        ("Coordination avec les auditeurs des composantes : " + ctx["zones"] + ".")
        if ctx["k"] != "risma" else "Aucune coordination externe de composantes.",
    ])
    return d


def doc10(ctx):
    d = cover(ctx, "10", "Document approuvé par l'associé responsable")
    items = PLANS[ctx["k"]]
    n_sec = 0
    for typ, x in items:
        if typ == "p":
            d.p(clean(x), align="j")
        elif typ == "h":
            n_sec += 1
            d.h(clean(x), 1)
        elif typ == "h2":
            d.h(clean(x), 2)
        elif typ == "li":
            d.ul([clean(x)])
        elif typ == "t":
            rows = [[clean(str(y)) for y in row] for row in x]
            ncol = len(rows[0])
            if ncol == 2:
                d.table(rows, largeurs=(4.6, 12.4))
            elif ncol == 6:
                d.table(rows, largeurs=(4.4, 2.5, 2.5, 2.5, 2.5, 2.6),
                        align_num=tuple(range(1, 6)))
            else:
                d.table(rows, largeurs=tuple([16.8 / ncol] * ncol))
    d.h("Validation", 1)
    d.sign([[ctx["associé"], "Associé(e) responsable", ""],
            ["Revue qualité", "Abderrahmane Lahlou Nabil" if ctx["k"] != "marriott"
             else "Associé extérieur au cabinet", ""]])
    return d


def doc11(ctx):
    d = cover(ctx, "11", "Formulaires et déclarations — IESBA, ISQM 1")
    d.h("1. Exigences applicables")
    d.p("Chaque intervenant déclare sur l'honneur qu'il ne se trouve dans aucune situation "
        "d'atteinte à l'indépendance au sens du code de déontologie IESBA et des règles de "
        "l'Ordre des Experts-Comptables, pour la période du " + Y[0] + "-01-01 au " + Y[-1]
        + "-12-31, ainsi que pour la période d'audit.", align="j")
    d.h("2. Menaces identifiées et mesures de sauvegarde")
    d.table([["Menace", "Situation", "Mesure de sauvegarde", "Constat"],
             ["Intérêt", "Rémunération liée au résultat du cabinet", "Contrôle qualité, absence "
              "de rémunération conditionnée au résultat de la mission", "Maîtrisée"],
             ["Auto-révision", "Conseil ayant pu précéder l'audit", "Périmètre limité à l'audit, "
              "revue par un associé non intervenant", "Maîtrisée"],
             ["Dépendance économique", "Part des honoraires dans le chiffre d'affaires du client",
              "Suivi annuel, information du comité d'audit", "Suivie"],
             ["Familiarité", "Relations personnelles ou anciennes fonctions", "Rotation des "
              "équipes, déclarations individuelles", "Maîtrisée"],
             ["Intimidation", "Pression sur les conclusions", "Accès direct du comité d'audit à "
              "l'associé et au contrôleur qualité", "Maîtrisée"],
             ["Conflit entre clients", "Clients concurrents du même secteur",
              "Séparation des équipes et cloisonnement documentaire", ctx["zones"]]])
    d.h("3. Déclarations individuelles")
    d.table([["Intervenant", "Qualité", "Période couverte", "Déclaration", "Date"]]
            + [[e[0], e[1].split(" : ")[0], Y[0] + "-" + Y[-1],
                "Indépendant, sans intérêt dans l'entité" if "Non intervenante" not in e[1]
                else "Non intervenant sur la mission", DATE_DOC] for e in ctx["equipe"]],
            largeurs=(4.0, 4.6, 2.4, 4.2, 2.6))
    d.h("4. Prestations interdites ou encadrées")
    d.ul(["Tenue de la comptabilité, conception et mise en œuvre du contrôle interne : interdites.",
          "Évaluation d'actifs pour l'audit : interdite, sauf cas très limités et encadrés.",
          "Recrutement de dirigeants : soumis à autorisation et à sauvegardes.",
          "Conseil fiscal et social : possible s'il ne porte pas sur des positions agressives et "
          "s'il n'existe pas d'effet direct et matériel sur les états financiers."])
    d.note("En cas de modification de situation, l'intervenant doit informer l'associé "
           "responsable dans les trois jours.", "Obligation de signalement")
    return d


def doc12(ctx):
    d = cover(ctx, "12", "Procédures — ISA 240, ISA 315")
    d.h("1. Présumés risques de fraude")
    d.ul(["Présomption de fraude dans la comptabilisation du chiffre d'affaires : les procédures "
          "couvrent la reconnaissance, la période (cut-off) et l'exactitude des facturations.",
          "Risque de surévaluation des actifs (immobilisations, écarts d'acquisition) en "
          "contexte de reprise, et de sous-évaluation des provisions.",
          "Risque de manipulation des écritures de clôture et d'ajustements de consolidation.",
          "Risque lié aux parties liées et aux conventions non déclarées."])
    d.h("2. Procédures obligatoires")
    d.table([["Procédure", "Référence", "Mise en œuvre au dossier", "Constat"],
             ["Entretien de l'équipe sur le risque de fraude", "ISA 240.24",
              "Réunion d'équipe brainstorming, compte rendu joint", "À réaliser au démarrage"],
             ["Identification des occasions, incitations et rationalisations", "ISA 240.26",
              "Analyse des indicateurs de pression sur les objectifs", "Repris en section 3"],
             ["Test des écritures inhabituelles", "ISA 240.32",
              "Extraction du grand livre, filtres : clôtures, week-ends, montants ronds, "
              "utilisateurs, contreparties inhabituelles", "Programmé"],
             ["Procédures sur le chiffre d'affaires", "ISA 240.33",
              "Rapprochement contrats / déclarations / factures, analytique par marque, tests de "
              "période", "Programmé"],
             ["Estimations : revue des jugements", "ISA 240.34",
              "Revue rétrospective des hypothèses des exercices antérieurs", "Programmé"],
             ["Évaluations inhabituelles", "ISA 240.36", "Revue indépendante des modèles",
              "Selon besoin"]], largeurs=(4.6, 2.2, 6.6, 3.4))
    d.h("3. Indicateurs de risque relevés sur le dossier")
    d.table([["Exercice concerné", "Poste ou risque", "Procédures envisagées"]]
            + [[r[1], r[0], r[2]] for r in ctx["risques"]], largeurs=(2.6, 6.0, 8.2))
    d.h("4. Risques spécifiques retenus")
    d.p("Les risques spécifiques sont ceux qui nécessitent des procédures supplémentaires du "
        "fait de leur nature, de leur étendue ou de leur complexité. Ils couvrent notamment : "
        + "; ".join([r[0] for r in ctx["risques"][:4]]) + ".", align="j")
    d.h("5. Réponses")
    d.table([["Risque", "Réponse", "Responsable", "Période"]]
            + [[r[0], r[2], ctx["associé"], "Lot courant"] for r in ctx["risques"]],
            largeurs=(4.4, 8.2, 2.6, 2.6))
    d.note("En l'absence de correction par la direction, les anomalies résultant de fraudes sont "
           "communiquées au comité d'audit, et, si elles sont avérées et extérieures au "
           "cabinet, envisagées pour une déclaration conformément à la réglementation.",
           "Conséquence")
    return d


BUILD = {f"{i:02d}": globals()[f"doc{i:02d}"] for i in range(1, 13)}
