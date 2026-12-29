"""Documents 13, 16 à 20 et 22 à 24 (exécution et finalisation) — partie Word."""
from base_doc import Doc, GOLD2, MUT, NAVY
from contenu_a import bases_seuil, cover
from contexte import (CABINET, DATE_DOC, IDENTITE, LETTRE, LIVRAISONS, PH, Y, ZONES, clean,
                      fr, pctf, ref_doc, titre_doc)


def doc13(ctx):
    num = "13"
    titre = titre_doc(ctx, num)
    legal = ctx["k"] == "marriott"
    d = cover(ctx, num, "Correspondance professionnelle — ISA 510, règles de confraternité",
              dest=f"{ctx['nom']} — {('auditeur légal' if legal else 'commissaires aux comptes')}")
    d.p(CABINET, gras=True)
    d.p(IDENTITE["adresse"] + " · " + IDENTITE["ordre"], taille=9, couleur=MUT)
    d.space(8)
    d.p(f"Rabat, le {clean('20 décembre 2026')}")
    d.p(("À l'attention de " + ctx["comptes_ant"]), gras=True)
    d.rich([("Objet : ", True), (titre.lower() + " — dossier " + ref_doc(ctx, num))])
    d.p("Madame, Monsieur,", apres=8)
    d.p(f"Nous avons été désignés comme auditeurs contractuels {ctx['d_nom']} pour les "
        f"exercices clos du 31 décembre {Y[0]} au 31 décembre {Y[-1]}, la direction ayant décidé "
        + ("de nous confier une mission contractuelle portant sur ces exercices" if legal
           else "de ne pas renouveler vos mandats")
        + ". Nous vous informons de cette désignation et sollicitons votre accord pour consulter "
        "vos dossiers de travail.", align="j")
    d.h("1. Informations demandées", 2)
    d.ul([
        "Lettres de mission et avenants des exercices " + ", ".join(Y) + ".",
        "Rapports signés et, le cas échéant, lettres aux organes de gouvernance.",
        "Note de connaissance de l'entité, évaluation du contrôle interne et des risques.",
        "Seuils de signification retenus et leur justification.",
        "Programmes de travail et conclusions par domaine, y compris tests de dépréciation et "
        "évaluations d'actifs.",
        "Liste des anomalies relevées, corrigées ou non corrigées.",
        "Déclarations d'indépendance et correspondance avec la direction.",
        "Points soulevés avec le comité d'audit.",
    ])
    d.h("2. Engagement du cabinet", 2)
    d.p("Conformément aux règles professionnelles et à ISA 510, nous vous confirmons que : "
        "les informations obtenues resteront confidentielles et ne seront utilisées qu'aux fins "
        "de la présente mission ; nous n'en ferons pas état dans un rapport sans votre accord ; "
        "et notre responsabilité ne pourra être engagée à raison de la transmission de ces pièces.",
        align="j")
    d.h("3. Questions professionnelles", 2)
    d.p("Nous vous serions reconnaissants de bien vouloir nous signaler, dans la limite de vos "
        "obligations professionnelles et légales, tout élément de nature à nous éclairer sur : "
        "les opinions exprimées avec réserves ou réfutations, les désaccords avec la direction, "
        "les démissions ou révocations, les faits de fraude ou d'infraction constatés, et les "
        "difficultés rencontrées pour obtenir les informations.", align="j")
    d.h("4. Indépendance", 2)
    d.p("Nous vous confirmons que le cabinet ne se trouve dans aucune situation d'incompatibilité "
        "au regard des règles de l'Ordre des Experts-Comptables et du code IESBA pour les "
        "exercices considérés.", align="j")
    d.p("Nous vous remercions de l'accueil que vous réserverez à cette demande et restons à votre "
        "disposition pour tout échange, y compris une réunion commune.", apres=12)
    d.p("Nous vous prions d'agréer, Madame, Monsieur, l'expression de notre considération "
        "distinguée.", apres=16)
    d.p("Pour " + CABINET + ", " + ctx["associé"] + ", associée responsable", gras=True)
    d.sign([[ctx["nom"], "Accusé de réception et autorisation de communication", "Date et signature"],
            [CABINET, "Accord sur les conditions de consultation", "Date et signature"]])
    d.note("La consultation des dossiers antérieurs est une procédure normale de premier audit. "
           "En cas de refus ou de restriction, le cabinet en tire les conséquences sur l'étendue "
           "de ses travaux sur les soldes d'ouverture (ISA 510).", "Point d'attention")
    return d


def doc16(ctx):
    num = "16"
    titre = titre_doc(ctx, num)
    if ctx["k"] == "risma":
        d = cover(ctx, num, "Modèles de lettres — ISA 505, confirmations externes")
        d.h("1. Objet")
        d.p("Fixer les modèles et la stratégie de confirmation directe pour les postes "
            "significatifs du dossier RISMA : concours bancaires et obligataires, créances sur "
            "les opérateurs de marques, dépôts et cautionnements, litiges auprès des conseils.",
            align="j")
        d.h("2. Population et sélection")
        d.table([["Poste", "Source", "Sélection", "Type de demande"],
                 ["Dettes financières", "Balance bancaire et tableau des emprunts",
                  " exhaustivité des concours déclarés, 100 % des soldes supérieurs au seuil de "
                  "planification", "Positive"],
                 ["Comptes clients et redevances", "Grand livre auxiliaire",
                  "Échantillon stratifié par opérateur et par ancienneté", "Positive"],
                 ["Dépôts et cautionnements", "État des dépôts", "Soldes significatifs", "Positive"],
                 ["Assurances", "Police et courtier", "Couverture des risques majeurs", "Négative"],
                 ["Conseils juridiques", "Liste des litiges", "Litiges significatifs et situations "
                  "d'incertitude", "Négative"]], largeurs=(3.6, 4.4, 6.0, 2.8))
        d.h("3. Modèle — confirmation bancaire")
        d.note("« Pour répondre à la demande de notre auditeur, nous vous prions de bien vouloir "
               "confirmer directement auprès de lui, et non auprès de notre société, les "
               "informations suivantes au 31 décembre [exercice] : concours et lignes confirmées "
               "et non utilisées, soldes débiteurs et créditeurs, sûretés consenties, covenants "
               "et clauses d'exigibilité anticipée, encours de crédit-bail et d'affacturage. »",
               "Formule type")
        d.h("4. Modèle — confirmation de créance")
        d.note("« Nous vous remercions de bien vouloir confirmer le solde de votre compte chez "
               "[entité] au 31 décembre [exercice], soit [montant], ou nous indiquer toute "
               "difference. Merci d'adresser votre réponse directement au cabinet, à l'adresse "
               "ci-dessous. »", "Formule type")
        d.h("5. Contrôle de la procédure")
        d.ul(["Les demandes sont préparées par l'équipe, signées par la direction et envoyées "
              "par le cabinet.",
              "Les réponses sont reçues directement au cabinet ; aucun envoi ne transite par la "
              "direction du client.",
              "Relances à J+10 et J+20 ; à défaut de réponse, procédures de substitution : "
              "encaissements postérieurs, rapprochements bancaires, pièces contractuelles.",
              "Tableau de suivi des demandes, réponses et écarts joint au dossier."])
        return d
    d = cover(ctx, num, "Instructions ISA 600 révisée et confirmations")
    d.h("1. Périmètre")
    d.p(ctx["zones"] + ". Les présentes instructions précisent le travail attendu, les seuils à "
        "appliquer et les délais de remontée des constatations.", align="j")
    d.h("2. Instructions aux auditeurs des composantes")
    nz = max(1, len(ZONES[ctx["k"]]))
    d.table([["Zone", "Travaux attendus", f"Seuil de remontée ({ctx['dev']})",
              "Date de remise", "Revue du dossier"]]
            + [[z, "Audit de la composante selon les instructions du groupe",
                fr(ctx["plan"][4] * .05, 2), "Avant le lot de consolidation",
                "Revue écrite par l'équipe groupe"] for z in ZONES[ctx["k"]]],
            largeurs=(3.4, 5.4, 3.0, 2.6, 2.4))
    d.p("Nombre d'auditeurs des composantes coordonnés : " + str(nz) + ". " + ctx["zones"] + ".",
        couleur=MUT)
    d.h("3. Contenu type des instructions")
    d.ul(["Indépendance : confirmation écrite et déclaration de tout lien avec la composante.",
          "Étendue des travaux : nature des procédures, seuil de remontée, matériel comptable.",
          "Calendrier : dates de fin de travaux, transmission des rapports et des papiers de "
          "travail.",
          "Communication des anomalies : seuil de remontée " + fr(ctx["plan"][4] * .05, 2) + " "
          + ctx["dev"] + " et faits suspects de fraude, quel que soit leur montant.",
          "Documentation : format des papiers de travail, archivage, confidentialité.",
          "Réunions de coordination : une réunion de lancement et une réunion de clôture par lot."])
    d.h("4. Évaluation avant instruction")
    d.table([["Critère", "Vérification", "Conclusion"],
             ["Indépendance", "Déclaration écrite du réseau", "Requise avant toute instruction"],
             ["Compétence professionnelle", "Réseau, expériences sectorielles", "Vérifiée"],
             ["Environnement réglementaire", "Obligations locales de rapport", "Prises en compte"],
             ["Accès à la supervision", "Droit de consulter les dossiers", "Condition de la mission"],
             ["Réseau de qualité", "Appartenance et contrôles", "Appréciée"]],
            largeurs=(3.6, 6.6, 6.6))
    d.h("5. Confirmations directes")
    d.p("Les confirmations externes sur les composantes sont adressées par les auditeurs des "
        "composantes selon les modèles du cabinet ; l'équipe groupe contrôle le taux de réponse "
        "et les écarts, et procède elle-même aux relances en cas de non-réponse sur les soldes "
        "supérieurs au seuil de planification.", align="j")
    return d


def doc17(ctx):
    d = cover(ctx, "17", "Lettre sur les constats relatifs au contrôle interne — ISA 265")
    d.p(CABINET, gras=True)
    d.p(IDENTITE["adresse"], taille=9, couleur=MUT)
    d.space(8)
    d.p("Rabat, le [date de remise du dernier lot de rapports]")
    d.p(f"À l'attention du comité d'audit {ctx['d_nom']}", gras=True, apres=10)
    d.rich([("Objet : ", True), ("lettre de recommandations — " + ref_doc(ctx, "17"))])
    d.p("Madame, Monsieur,", apres=8)
    d.p("Dans le cadre de l'audit des exercices " + Y[0] + " à " + Y[-1] + ", nous avons examiné "
        "le contrôle interne pertinent pour l'établissement des comptes. Nos travaux ne constituent "
        "pas une attestation sur l'efficacité du contrôle interne ; nous relevons ci-dessous les "
        "faiblesses que nous avons identifiées et nos recommandations.", align="j")
    d.h("1. Constats significatifs devant être communiqués à la gouvernance", 2)
    d.table([["Réf.", "Constat", "Risque", "Recommandation", "Priorité"],
             ["C-1", "Documentation des contrôles clés incomplète sur les cycles revenus et "
              "achats", "Anomalie non détectée", "Cartographie et référentiel de contrôles à jour",
              "Haute"],
             ["C-2", "Séparation des tâches insuffisante sur les encaissements et les écritures "
              "manuelles", "Détournement, erreur", "Matrice des habilitations revue annuellement",
              "Haute"],
             ["C-3", "Absence de revue formelle des hypothèses de dépréciation par le comité "
              "d'audit", "Estimation non fiable", "Revue documentée à chaque arrêté", "Haute"],
             ["C-4", "Suivi des covenants bancaires trimestriel sans seuil d'alerte",
              "Exigibilité anticipée", "Tableau de bord et seuils d'alerte", "Moyenne"],
             ["C-5", "Rapprochements bancaires et intercos validés avec retard", "Cut-off",
              "Calendrier de clôture et responsables nommés", "Moyenne"]],
            largeurs=(1.4, 5.2, 3.0, 4.8, 2.4))
    d.h("2. Recommandations complémentaires", 2)
    d.ul(["Formaliser la revue des écritures inhabituelles et conserver la preuve des validations.",
          "Outiller le suivi des conventions réglementées et des parties liées.",
          "Renforcer les contrôles applicatifs sur les systèmes de billetterie et de revenue "
          "management.",
          "Documenter les tests de continuité et les sauvegardes des systèmes comptables.",
          "Mettre en place un plan de formation annuel pour les équipes comptables sur les "
          "référentiels applicables."])
    d.h("3. Suites données par la direction", 2)
    d.table([["Constat", "Action décidée", "Responsable", "Échéance"]]
            + [["C-" + str(i + 1), "", "", ""] for i in range(5)], largeurs=(2.4, 8.0, 3.6, 2.8))
    d.p("Nous restons à la disposition du comité d'audit pour présenter ces constats et "
        "vérifier, sur demande, la mise en œuvre des actions.", avant=8, apres=14)
    d.p("Nous vous prions d'agréer, Madame, Monsieur, l'expression de nos salutations distinguées.",
        apres=16)
    d.p("Pour " + CABINET + ", " + ctx["associé"] + ", associée responsable", gras=True)
    return d


def doc18(ctx):
    d = cover(ctx, "18", "Déclarations de la direction — ISA 580",
              dest=f"{ctx['nom']} — direction générale")
    d.p("À " + CABINET + ", " + IDENTITE["adresse"], gras=True)
    d.space(6)
    d.p("Rabat, le [date de signature du rapport]", taille=10)
    d.rich([("Objet : ", True), ("lettre d'affirmation — audit des exercices " + Y[0] + " à "
            + Y[-1] + " (" + ref_doc(ctx, "18") + ")")])
    d.p("La présente lettre est établie en réponse à votre demande et constitue l'affirmation de "
        "la direction et, le cas échéant, des organes de gouvernance. Elle ne modifie ni ne "
        "limite nos autres demandes.", align="j")
    groupes = [
        ("États financiers", [
            "Nous avons rempli notre responsabilité d'établissement des états financiers "
            "conformément au référentiel applicable, et ceux-ci sont exempts d'anomalies "
            "significatives.",
            "Nous vous avons communiqué la liste complète des informations pertinentes et l'accès "
            "aux personnes nécessaires.",
            "Toutes les opérations ont été comptabilisées et reflétées dans les états financiers.",
            "Les méthodes comptables appliquées sont appropriées, cohérentes, et les estimations "
            "sont raisonnables.",
        ]),
        ("Contrôle interne et fraudes", [
            "Nous sommes responsables de la conception, de la mise en œuvre et du maintien d'un "
            "contrôle interne pertinent.",
            "Nous n'avons pas connaissance de fraudes ou de suspicions de fraudes impliquant la "
            "direction, des employés ayant un rôle significatif dans le contrôle interne, ou des "
            "tiers.",
            "Nous vous avons communiqué les résultats de notre appréciation du risque de fraude.",
            "Nous n'avons pas connaissance d'allégations de fraude concernant les états "
            "financiers.",
        ]),
        ("Legal et conformité", [
            "Nous sommes en conformité avec les lois et réglementations dont l'effet significatif "
            "est généralement admis sur les états financiers.",
            "Nous vous avons communiqué les litiges et contentieux, ainsi que nos évaluations de "
            "leurs incidences.",
            "Nous vous avons signalé toutes les enquêtes ou sanctions potentielles des "
            "régulateurs.",
        ]),
        ("Parties liées", [
            "Nous vous avons communiqué la liste complète des parties liées, des transactions "
            "réalisées avec elles, et des soldes en cours.",
            "Toutes les transactions avec les parties liées ont été dûment autorisées, "
            "comptabilisées et divulguées.",
            "Nous n'avons pas connaissance d'accords non consignés pouvant affecter les états "
            "financiers.",
        ]),
        ("Événements postérieurs et continuité", [
            "Tous les événements postérieurs à la date de clôture ayant un effet sur les états "
            "financiers ont été pris en compte ou mentionnés.",
            "Les prévisions de trésorerie à douze mois sont favorables ; nous n'avons connaissance "
            "d'aucun événement de nature à remettre en cause la continuité d'exploitation.",
            "Les hypothèses retenues pour les tests de dépréciation sont documentées et "
            "approuvées.",
        ]),
        ("Honoraires, obligations légales et divers", [
            "Les conventions réglementées ont été déclarées et autorisées conformément au droit "
            "applicable.",
            "Les informations relatives aux rémunérations des dirigeants sont complètes.",
            "Les actifs et passifs hors bilan sont exhaustivement décrits.",
            "Le plan et les résultats des tests d'impairment, ainsi que les sensibilités, vous "
            "ont été communiqués.",
        ]),
    ]
    for t, items in groupes:
        d.h(t, 2)
        d.ol(items)
    d.p("Cette lettre couvre les exercices " + Y[0] + " à " + Y[-1] + " et reste valable tant que "
        "les rapports correspondants ne sont pas signés. Elle sera mise à jour pour chaque lot de "
        "livrables.", avant=8, align="j")
    d.sign([[ctx["nom"], "Directeur général ou président du directoire", "Date et signature"],
            [ctx["nom"], "Directeur financier", "Date et signature"],
            [ctx["nom"], "Secrétaire général", "Date et signature"]])
    d.note("En cas de refus de la direction de fournir une affirmation écrite requise, le cabinet "
           "ne peut pas obtenir l'assurance suffisante : la limitation est appréciée au regard de "
           "ISA 705.", "Conséquence d'un refus", )
    return d


def doc19(ctx):
    d = cover(ctx, "19", "Note de synthèse à l'attention du comité d'audit — ISA 260")
    d.h("1. Synthèse de la mission")
    d.kv([["Périmètre", f"Audit contractuel des exercices {Y[0]} à {Y[-1]}"],
          ["Associée responsable", ctx["associé"]],
          ["Heures réalisées / prévues", fr(ctx["heures"]) + " h"],
          ["Honoraires", ctx["btot"]],
          ["Seuil de signification " + Y[-1], fr(ctx["seu"][4], 1) + " " + ctx["dev"]],
          ["Seuil de planification " + Y[-1], fr(ctx["plan"][4], 1) + " " + ctx["dev"]],
          ["Livraisons", " ; ".join(ctx["livraisons"])]])
    d.h("2. Points clés et réponses apportées")
    d.table([["Risque", "Exercice", "Travaux", "Conclusion provisoire"]]
            + [[r[0], r[1], r[2], "Travaux planifiés, non encore achevés"] for r in ctx["risques"]],
            largeurs=(4.2, 2.0, 6.0, 4.6))
    d.h("3. Anomalies potentielles identifiées à ce stade")
    if ctx["anomalies"]:
        d.table([["Exercice", "Description", "Montant relatif au seuil de planification",
                  "Traitement envisagé"]]
                + [[a[0], a[1], fr(a[2], 2) + " × seuil", "À cumuler et faire corriger"]
                   for a in ctx["anomalies"]], largeurs=(2.0, 8.0, 3.4, 3.4))
    else:
        d.p("Aucune anomalie recensée à ce stade.")
    d.p("Les montants sont exprimés en multiple du seuil de planification de l'exercice concerné. "
        "Le cumul des anomalies non corrigées sera présenté avec le projet de rapport.",
        couleur=MUT)
    d.h("4. Méthodes comptables et estimations")
    d.ul(["Référentiel appliqué : " + ctx["prof"].get("Référentiel", "") + ".",
          "Estimations les plus sensibles : valeur recouvrable des unités génératrices de "
          "trésorerie, dettes de fidélité, impôts différés, provisions pour litiges.",
          "Changements de méthode : " + clean("néant sauf mention au plan de mission") + "."])
    d.h("5. Indépendance et difficultés")
    d.ul([
        "Aucune atteinte à l'indépendance n'a été identifiée ; déclarations individuelles au "
        + ref_doc(ctx, "11") + ".",
        "Difficultés rencontrées : obtention des données systèmes pour l'analyse des populations, "
        "disponibilité des interlocuteurs opérationnels.",
        ("Coordination avec " + ctx["zones"].lower() + "."),
    ])
    d.h("6. Conclusions et prochaines étapes")
    d.p("Les travaux de planification sont achevés. Les prochaines étapes sont : achèvement des "
        "tests de contrôles, exécution des procédures sur les montants, revue des événements "
        "postérieurs, assemblage du dossier et revue indépendante de la qualité avant signature.",
        align="j")
    return d


def doc20(ctx):
    legal = ctx["k"] == "marriott"
    d = cover(ctx, "20", "Projet non signé — ISA 700, 701, 705, 706")
    d.note("Document en projet : les mentions entre crochets sont à compléter après achèvement "
           "des travaux. Aucune opinion n'est exprimée à ce stade.", "Statut")
    d.h("1. Rapport sur les " + ("comptes consolidés" if ctx["k"] != "risma" else "états de synthèse"), 1)
    d.p("À l'attention des organes de " + ("gouvernance " + ctx["d_nom"] if not legal
        else "direction et des actionnaires " + ctx["d_nom"]), gras=True)
    d.h("Opinion", 2)
    d.p("Nous avons audité les [états de synthèse / états financiers consolidés] " + ctx["d_nom"]
        + ", arrêtés au 31 décembre [exercice], composés notamment du bilan, du compte de "
        "résultat, de l'état des variations des capitaux propres, du tableau des flux de "
        "trésorerie et des notes, incluant la description des méthodes comptables significatives. "
        "À notre avis, ces états donnent, [dans tous leurs aspects significatifs / dans tous "
        "les aspects significatifs de l'image fidèle], une image fidèle du résultat des opérations "
        "de l'exercice écoulé ainsi que de la situation financière et du patrimoine, conformément "
        "au référentiel comptable applicable.", align="j")
    d.h("Fondement de l'opinion", 2)
    d.p("Nous avons réalisé notre mission conformément aux normes d'exercice professionnel "
        "applicable et aux normes internationales d'audit (ISA). Nous nous sommes acquittés des "
        "responsabilités qui nous incombent en vertu de ces normes. Nous sommes indépendants de "
        "la société conformément aux règles de déontologie qui nous sont applicables, et nous "
        "avons rempli nos autres obligations déontologiques. Nous estimons avoir obtenu des "
        "éléments probants suffisants et appropriés pour fonder notre opinion.", align="j")
    d.h("2. Points clés de l'audit (ISA 701)", 1)
    d.p("Les points clés décrits ci-après sont ceux qui, à notre jugement, ont présenté le risque "
        "d'anomalies significatives le plus important pour l'audit de l'exercice. Ils ont été "
        "traités dans le contexte de l'audit des prises dans leur ensemble, et nous n'exprimons "
        "pas d'opinion séparée sur ces points.", align="j")
    for i, r in enumerate(ctx["risques"][:4], 1):
        d.h(f"Point clé {i} — {r[0]}", 2)
        d.rich([("Pourquoi est-ce un point clé : ", True),
                (f"poste matériel ({r[1]}) impliquant des estimations et des jugements "
                 "significatifs de la direction.")])
        d.rich([("Procédures mises en œuvre : ", True), (r[2] + ", revue des hypothèses, tests "
                "de sensibilité, entretiens avec la direction et le comité d'audit, et contrôle "
                "des informations fournies.")])
    d.h("3. Autres obligations (ISA 706)", 1)
    d.ul(["Vérification des informations données dans le rapport de gestion [ou le document "
          "d'enregistrement universel].",
          "Vérification de la conformité des conventions réglementées, le cas échéant.",
          "Attestation sur les données extra-financières si une mission distincte est confiée."])
    d.h("4. Responsabilités", 1)
    d.p("La direction est responsable de l'établissement et de la présentation des états "
        "financiers, du contrôle interne et des procédés de préparation. Notre responsabilité est "
        "d'exprimer une opinion sur ces états sur la base de notre audit.", align="j")
    if legal:
        d.h("5. Mentions spécifiques du référentiel américain", 1)
        d.ul(["Formulation de l'opinion selon les normes PCAOB (PCAOB AS 3101).",
              "Désignation de l'auditeur légal précédent, Ernst & Young LLP, pour les exercices "
              "antérieurs, et mention de la période de dépendance.",
              "Référence à l'impossibilité d'utiliser les capitaux propres comme base de "
              "signification en cas de fonds propres négatifs."])
    d.h(("6. Déclarations" if legal else "5. Déclarations"), 1)
    d.p("En cas d'opinion avec réserve, d'impossibilité de formuler une opinion ou de réserves "
        "sur la continuité d'exploitation, la section « Fondement de l'opinion » sera modifiée "
        "selon ISA 705, et les incidences chiffrées seront présentées dans une note annexe.",
        align="j")
    d.sign([[ctx["nom"], "Organe de gouvernance destinataire", ""],
            [CABINET, ctx["associé"] + ", associée", "Date et signature du rapport"]])
    return d


def doc22(ctx):
    d = cover(ctx, "22", "Note de cadrage normatif et scientifique")
    d.h("1. Objet")
    d.p("Rassembler les fondements théoriques et normatifs appliqués au dossier, afin que chaque "
        "choix méthodologique soit rattaché à une exigence identifiable.", align="j")
    d.h("2. Référentiels d'audit mobilisés")
    d.table([["Référence", "Objet", "Application au dossier"],
             ["ISA 200", "Objectifs globaux, assurance raisonnable, scepticisme",
              "Niveau d'assurance attendu et jugement professionnel"],
             ["ISA 220 / ISQM 1 et 2", "Management de la qualité, revue de la qualité de la "
              "mission", "Revue indépendante avant signature, "
              + ("associé extérieur pour ce dossier" if ctx["k"] == "marriott" else "contrôle interne")],
             ["ISA 230", "Documentation", "Dossier verrouillé dans les 60 jours"],
             ["ISA 240", "Fraude", "Présomption sur le chiffre d'affaires, tests d'écritures"],
             ["ISA 260 / 265", "Communication avec la gouvernance, deficiencies",
              "Note de synthèse (" + ref_doc(ctx, "19") + ") et lettre de recommandations ("
              + ref_doc(ctx, "17") + ")"],
             ["ISA 300 / 315", "Planification, identification des risques",
              "Plan de mission (" + ref_doc(ctx, "10") + "), matrice des risques ("
              + ref_doc(ctx, "05") + ")"],
             ["ISA 320", "Signification", "Calcul des seuils (" + ref_doc(ctx, "04") + ")"],
             ["ISA 330", "Procédures en réponse", "Programmes de contrôle (" + ref_doc(ctx, "15") + ")"],
             ["ISA 450 / 500 / 505", "Anomalies, éléments probants, confirmations",
              "Suivi des anomalies, programme de confirmations"],
             ["ISA 510", "Premier audit, soldes d'ouverture",
              "Travaux dédiés sur le 1er janvier " + Y[0]],
             ["ISA 520 / 540 / 550 / 560 / 570 / 580", "Procédures analytiques, estimations, "
              "parties liées, événements postérieurs, continuité, affirmations",
              "Programme de finalisation (" + ref_doc(ctx, "21") + ") et lettre d'affirmation ("
              + ref_doc(ctx, "18") + ")"],
             ["ISA 600 (révisée)", "Audit de groupe", "Instructions aux composantes ("
              + ref_doc(ctx, "16") + ")"],
             ["ISA 700 / 701 / 705 / 706", "Forms of opinions et points clés",
              "Projet de rapport (" + ref_doc(ctx, "20") + ")"],
             ["ISRS 4400", "Missions de constatations factuelles",
              "Rapport sur les conventions réglementées (" + ref_doc(ctx, "23") + ")"],
             ["IESBA", "Indépendance et déontologie", "Déclarations (" + ref_doc(ctx, "11") + ")"]],
            largeurs=(2.6, 5.4, 8.8))
    d.h("3. Fondement théorique de la méthode de seuil")
    d.p("Le seuil de signification repose sur la notion d'utilisateur pertinent : une anomalie "
        "est significative si elle est raisonnablement susceptible d'influencer les décisions "
        "économiques des utilisateurs. En l'absence d'information sur les besoins spécifiques des "
        "utilisateurs, la pratique retient un pourcentage appliqué à une base reflétant "
        "l'activité et la structure financière. Le choix de la moyenne des bornes basses de "
        "plusieurs bases, retenu par le cabinet, a pour objet de limiter la sensibilité du seuil "
        "à la volatilité d'une base unique, notamment en période de retour à meilleure fortune.",
        align="j")
    d.p(bases_seuil(ctx), couleur=MUT)
    d.h("4. Modèle du risque d'audit")
    d.p("RA = RI × RC × RND. Le modèle exprime que la réduction du risque de non-détection, "
        "seule variable sous la maîtrise directe de l'auditeur, dépend du niveau de risque "
        "résultant de l'entité et de son contrôle interne. L'objectif de RA fixé à 1 % implique, "
        "pour un risque inhérent et un risque lié au contrôle élevés, une réduction du RND par "
        "l'extension des tests de détail et le relèvement du niveau des procédures analytiques.",
        align="j")
    d.h("5. Référentiels comptables")
    d.kv([["Entité", ctx["prof"].get("Référentiel", "")],
          ["Normes mobilisées", "IFRS (IAS 36, IFRS 15, IFRS 16, IAS 12), US GAAP (ASC 350, "
           "ASC 606) et CGNC selon le référentiel applicable à l'entité"],
          ["Cadre juridique", "Droit des sociétés de la place de cotation, obligations "
           "réglementées d'information financière"]])
    d.h("6. Limites assumées des données du dossier")
    d.ul(ctx["limites"])
    return d


def doc23(ctx):
    parties = ctx["k"] == "marriott"
    d = cover(ctx, "23", "Rapport de constatations factuelles — ISRS 4400 (révisé)")
    d.note("Mission de constatations factuelles : aucun niveau d'assurance n'est exprimé, aucune "
           "opinion n'est formulée. Le rapport est destiné uniquement aux personnes indiquées "
           "ci-dessous.", "Nature de la mission")
    d.h("1. Destinataires et objet", 1)
    d.p(f"Le présent rapport est établi à l'attention du comité d'audit {ctx['d_nom']}. Il "
        f"présente les constatations factuelles résultant des procédures convenues relatives "
        f"{'aux conventions et engagements réglementés' if ctx['k'] == 'risma' else ('aux parties liées' if parties else 'aux conventions réglementées et aux transactions avec les parties liées')}"
        " pour les exercices " + Y[0] + " à " + Y[-1] + ".", align="j")
    d.h("2. Procédures convenues", 1)
    d.table([["N°", "Procédure", "Sources utilisées"],
             ["P-1", "Rapprochement de la liste des parties liées communiquée par la direction "
              "avec nos propres recherches (registres, organigrammes, déclarations)",
              "Registre des parts et actions, déclarations annuelles, grands livres auxiliaires"],
             ["P-2", "Contrôle de l'inscription des conventions et transactions dans le "
              "registre obligatoire et de leur autorisation", "Registre des conventions, "
              "procès-verbaux des organes"],
             ["P-3", "Comparaison des montants comptabilisés aux pièces contractuelles",
              "Contrats, factures, conventions de gestion et de franchise"],
             ["P-4", "Vérification de la publication et de l'information des organes de "
              "gouvernance", "Rapports annuels, ordres du jour et comptes rendus"],
             ["P-5", "Rapprochement des soldes courants avec les confirmations obtenues",
              "Confirmations directes, situations intermédiaires"]], largeurs=(1.4, 9.4, 6.0))
    d.h("3. Constatations", 1)
    d.table([["N°", "Constatation factuelle", "Exercice concerné"]]
            + [["P-" + str(i + 1), "À compléter après exécution des procédures convenues", ""]
               for i in range(5)], largeurs=(1.6, 11.6, 3.6))
    d.h("4. Restrictions d'utilisation et responsabilités", 1)
    d.ul(["Nos travaux ne constituent ni un audit ni un examen limité ; aucune opinion ni aucune "
          "assurance n'est exprimée.",
          "Le rapport ne doit être utilisé que par les destinataires mentionnés au paragraphe 1.",
          "Nous n'avons pas effectué de procédures destinées à détecter des anomalies, des "
          "fraudes ou des irrégularités au-delà des procédures convenues.",
          "Si d'autres procédures avaient été convenues ou réalisées, d'autres constatations "
          "auraient pu être rapportées."])
    d.sign([[CABINET, ctx["associé"] + ", associée", "Date et signature"],
            [ctx["nom"] + " — direction", "Liste des parties liées communiquée", "Date et signature"]])
    return d


def doc24(ctx):
    legal = ctx["k"] == "marriott"
    d = cover(ctx, "24", "Modèles de rapports — ISA 700 à 706")
    d.p("Trois modèles sont tenus à jour dans le dossier permanent, adaptés au référentiel et à "
        "l'obligation légale applicable. Ils sont révisés avant chaque signature.", align="j")
    modeles = [
        ("Modèle A — opinion sans réserve",
         "À notre avis, les [états] donnent une image fidèle du résultat des opérations de "
         "l'exercice écoulé ainsi que de la situation financière et du patrimoine, conformément "
         "au référentiel applicable. Fondement de l'opinion, responsabilités de la direction et "
         "responsabilités de l'auditeur, et points clés lorsqu'un rapport complet est requis."),
        ("Modèle B — opinion avec réserve",
         "Excepté les effets du (des) point(s) décrit(s) à la section « Fondement de l'opinion "
         "avec réserve », les [états] donnent une image fidèle. La section décrit précisément le "
         "point, en chiffre son incidence lorsqu'elle est déterminable, et rappelle les "
         "procédures non possibles."),
        ("Modèle C — opinion contradictoire, impossibilité ou observations",
         "Réserves motivées sur des désaccords ; impossibilité de formuler une opinion lorsque "
         "les éléments probants sont manquants et pervasifs ; ou paragraphe d'observation (ISA "
         "706) sur un point présenté dans les notes, sans modifier l'opinion."),
    ]
    for t, txt in modeles:
        d.h(t, 2)
        d.p(txt, align="j")
    d.h("1. Mentions particulières au dossier " + ctx["court"], 1)
    d.kv([["Référentiel de l'entité", ctx["prof"].get("Référentiel", "")],
          ["Rapports concernés", " ; ".join(ctx["livraisons"])],
          ["Auditeur légal en fonction", ctx["comptes_ant"]],
          ["Seuil de signification retenu " + Y[-1], fr(ctx["seu"][4], 1) + " " + ctx["dev"]],
          ["Revue indépendante de la qualité",
           "Associé extérieur au cabinet" if legal else "Abderrahmane Lahlou Nabil"]])
    if legal:
        d.h("2. Adaptation au référentiel américain", 2)
        d.ul(["Mention de la période durant laquelle l'auditeur précédent a audité les comptes.",
              "Formulation selon PCAOB AS 3101 et référence à l'indépendance vis-à-vis de la "
              "société.",
              "Absence d'attestation sur le contrôle interne des sociétés privées, la mission "
              "étant contractuelle.",
              "Référence à l'impossibilité d'utiliser la base des capitaux propres lorsque les "
              "fonds propres sont négatifs depuis " + "2023" + "."])
    else:
        d.h("2. Obligations légales", 2)
        d.ul(["Rapport spécial sur les conventions réglementées, lorsqu'il est dû.",
              "Signalement au président du tribunal de commerce des faits délictueux, si "
              "l'obligation est applicable.",
              "Déclaration des difficultés en cas de compromission de la continuité "
              "d'exploitation.",
              "Communication au comité d'audit des informations prévues par ISA 260."])
    d.h("3. Contrôles avant signature", 2)
    d.table([["Contrôle", "Responsable", "Preuve"],
             ["Relecture croisée du rapport et des états", "Chef de mission", "Cachet de revue"],
             ["Concordance des chiffres cités avec le dossier", "Associé", "Liste de contrôle"],
             ["Vérification des mentions légales obligatoires", "Associé", "Liste de contrôle"],
             ["Revue indépendante de la qualité", "Contrôleur qualité", "Attestation ISQM 2"],
             ["Signature et diffusion", "Associé", "Original signé"]], largeurs=(6.6, 4.0, 6.2))
    return d


BUILD = {n: globals()["doc" + n] for n in ["13", "16", "17", "18", "19", "20",
                                           "22", "23", "24"]}
