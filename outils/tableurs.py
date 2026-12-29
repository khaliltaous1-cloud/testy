"""Classeurs Excel du dossier (documents 04, 05, 07, 09, 14, 15, 21) et étude comparative."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from contexte import DATE_DOC, PH, Y, clean, fr
from contexte import ref_doc as _ref

NAVY = "0F2A43"
GOLD = "C9A24B"
SOFT = "F2F5F8"
WHITE = "FFFFFF"

_hfill = PatternFill("solid", fgColor=NAVY)
_sfill = PatternFill("solid", fgColor=SOFT)
_gfill = PatternFill("solid", fgColor=GOLD)
_thin = Side(style="thin", color="C8D3DD")
_border = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)
_HFONT = Font(name="Arial", size=10, bold=True, color=WHITE)
_BFONT = Font(name="Arial", size=10, bold=True, color=NAVY)
_FONT = Font(name="Arial", size=10)


def title_block(ws, titre, sous, ref, largeurs):
    for i, w in enumerate(largeurs, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws["A1"] = "ELYON AUDIT & ADVISORY — " + sous
    ws["A1"].font = Font(name="Arial", size=9, bold=True, color="9A7B2E")
    ws["A2"] = titre
    ws["A2"].font = Font(name="Arial", size=15, bold=True, color=NAVY)
    ws["A3"] = f"Référence {ref} · établi le {DATE_DOC} · dossier au stade de la planification"
    ws["A3"].font = Font(name="Arial", size=9, color="5B6B7A")
    ws.freeze_panes = "A7"


def header(ws, row, values):
    for j, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=j, value=v)
        c.font = _HFONT
        c.fill = _hfill
        c.border = _border
        c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 30


def put(ws, row, values, bold=False, numfmt=None, shade=False):
    """Écrit une ligne ; numfmt : format unique ou dict {n°colonne: format}."""
    for j, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=j, value=v)
        c.font = _BFONT if bold else _FONT
        c.border = _border
        if shade:
            c.fill = _sfill
        if isinstance(v, str) and v.startswith("="):
            v = None
        if numfmt is not None and isinstance(v, (int, float)):
            fmt = numfmt.get(j) if isinstance(numfmt, dict) else numfmt
            if fmt:
                c.number_format = fmt
    return row + 1


def label(ws, row, text):
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name="Arial", size=11, bold=True, color=NAVY)
    return row + 1


# --------------------------------------------------------------------------- 04
def xls04(ctx):
    dev, dec = ctx["dev"], ctx["c"]["dec"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Calcul par exercice"
    title_block(ws, "Seuil de signification et planification — " + ctx["nom"],
                "Document " + _ref(ctx, "04"), _ref(ctx, "04"),
                [34, 15, 15, 15, 15, 15, 14])
    r = 7
    r = label(ws, r, "1. Bases et taux appliqués (" + dev + ")")
    header(ws, r, ["Élément"] + Y + ["Méthode"]); r += 1
    for nom, vals in [("Chiffre d'affaires", ctx["ca"]), ("Résultat avant impôt", ctx["rai"]),
                      ("Total actif", ctx["ta"]), ("Capitaux propres", ctx["cp"])]:
        r = put(ws, r, [nom] + [float(v) for v in vals], numfmt="#,##0.0")
    r = put(ws, r, ["Taux retenu — résultat avant impôt"] + [.05] * 5, numfmt="0.0%")
    r = put(ws, r, ["Taux retenu — total actif"] + [.005] * 5, numfmt="0.0%")
    r = put(ws, r, ["Taux retenu — capitaux propres"] + [.01] * 5, numfmt="0.0%")
    r = put(ws, r, ["Taux retenu — chiffre d'affaires"] + [.005] * 5, numfmt="0.0%")
    r += 1
    r = label(ws, r, "2. Bornes basses calculées (base négative ou non pertinente exclue)")
    header(ws, r, ["Base"] + Y + ["Retenue"]); r += 1
    for nom, base, taux in [("Résultat avant impôt × 5 %", ctx["rai"], .05),
                            ("Total actif × 0,5 %", ctx["ta"], .005),
                            ("Capitaux propres × 1 %", ctx["cp"], .01),
                            ("Chiffre d'affaires × 0,5 %", ctx["ca"], .005)]:
        row = [nom]
        for i in range(5):
            v = base[i] * taux
            row.append(v if v > 0 else "exclue")
        row.append("bornes positives")
        r = put(ws, r, row, numfmt="#,##0.0")
    r += 1
    r = label(ws, r, "3. Synthèse")
    header(ws, r, ["Indicateur"] + Y + ["Commentaire"]); r += 1
    r = put(ws, r, ["Moyenne des bornes basses"] + [
        sum(b[i] * t for b, t in [(ctx["rai"], .05), (ctx["ta"], .005), (ctx["cp"], .01),
                                  (ctx["ca"], .005)] if b[i] * t > 0)
        / len([1 for b, t in [(ctx["rai"], .05), (ctx["ta"], .005), (ctx["cp"], .01),
                              (ctx["ca"], .005)] if b[i] * t > 0]) for i in range(5)],
        numfmt="#,##0.00")
    r = put(ws, r, ["Seuil de signification retenu"] + [float(x) for x in ctx["seu"]],
            bold=True, numfmt="#,##0.00")
    r = put(ws, r, ["Risque inhérent"] + ["Élevé" if x == "E" else "Moyen" for x in ctx["ri"]])
    r = put(ws, r, ["Taux de planification"] + [.5 if x == "E" else .75 for x in ctx["ri"]],
            numfmt="0%")
    r = put(ws, r, ["Seuil de planification"] + [float(x) for x in ctx["plan"]],
            bold=True, numfmt="#,##0.00")
    r = put(ws, r, ["Seuil de remontée (5 % de la planification)"]
            + [round(x * .05, 3) for x in ctx["plan"]], numfmt="#,##0.000")
    r = put(ws, r, ["Seuil en % du chiffre d'affaires"] + [float(x) for x in ctx["seupct"]],
            numfmt="0.00%")
    r += 1
    for line in ["Seuil particulier : litiges fiscaux, rémunérations des dirigeants, conventions "
                 "réglementées, engagements hors bilan.",
                 "Le seuil est réexaminé si l'information disponible change (ISA 320.9).",
                 "Ajustement par jugement les années de perte, tracé au dossier."]:
        ws.cell(row=r, column=1, value="• " + line).font = _FONT
        r += 1

    ws2 = wb.create_sheet("Feuille de revue")
    title_block(ws2, "Revue indépendante du calcul du seuil", "Document " + _ref(ctx, "04"),
                _ref(ctx, "04"), [34, 22, 22, 40])
    rr = 6
    header(ws2, rr, ["Contrôle", "Responsable", "Résultat", "Observation"]); rr += 1
    for y, s in zip(Y, ctx["seu"]):
        rr = put(ws2, rr, [f"Base et taux vérifiés pour {y} — seuil retenu {s} {dev}",
                           "Chef de mission", "Conforme", ""])
    rr = put(ws2, rr, ["Cohérence avec l'exercice précédent", ctx["associé"], "Conforme", ""])
    rr = put(ws2, rr, ["Adéquation avec le budget et le plan de mission", "Chef de mission",
                       "Conforme", ""])
    rr = put(ws2, rr, ["Revue par le contrôleur qualité (ISQM 2)",
                       "Associé extérieur" if ctx["k"] == "marriott" else "A. Lahlou Nabil",
                       "À la finalisation", ""])
    return wb


# --------------------------------------------------------------------------- 05
def xls05(ctx):
    dev = ctx["dev"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Matrice des risques"
    title_block(ws, "Évaluation du risque d'audit — " + ctx["nom"], "Document " + _ref(ctx, "05"),
                _ref(ctx, "05"), [36, 12, 12, 12, 14, 14, 46])
    r = 6
    ws["A6"] = "RA = RI × RC × RND, objectif de risque d'audit : 1 %. Valeurs d'échelle : " \
               "élevé 0,90 — moyen 0,60 — faible 0,30."
    ws["A6"].font = Font(name="Arial", size=9, italic=True, color="5B6B7A")
    r = 8
    header(ws, r, ["Domaine", "RI", "RC", "RND", "RA calculé", "Confiance attendue",
                   "Procédures en réponse"]); r += 1
    ech = {"Élevé": .9, "Moyen": .6, "Faible": .3}
    doms = [
        ("Chiffre d'affaires et redevances", "Élevé", "Moyen", "Faible",
         "Présomption de fraude : contrôles de facturation, cut-off, analytique par marque"),
        ("Immobilisations corporelles", "Élevé", "Moyen", "Faible",
         "Inspection, revue des modèles de dépréciation, sensibilités"),
        ("Écarts d'acquisition", "Élevé", "Élevé", "Faible",
         "Revue des UGT, taux d'actualisation, projections (IAS 36 / ASC 350)"),
        ("Dettes financières et covenants", "Élevé", "Faible", "Moyen",
         "Confirmations, classement, calcul des ratios, événements postérieurs"),
        ("Dettes de fidélité et programmes rewards", "Élevé", "Moyen", "Moyen",
         "Recalcul des modèles de déferrement, hypothèses de breakage"),
        ("Impôts différés et positions fiscales", "Moyen", "Moyen", "Moyen",
         "Revue des positions, recouvrement, taux applicables"),
        ("Consolidation et périmètre", "Élevé", "Moyen", "Moyen",
         "Contrôle du périmètre, retraitements, entrées de périmètre"),
        ("Trésorerie et cyclicité des encaissements", "Moyen", "Faible", "Élevé",
         "Confirmations, rapprochements, cut-off"),
        ("Parties liées et conventions", "Moyen", "Moyen", "Élevé",
         "Exhaustivité, autorisations, publication, ISRS 4400"),
        ("Rémunérations des dirigeants", "Moyen", "Moyen", "Élevé",
         "Contrat, autorisations, publication"),
    ]
    for nom, ri, rc, rnd, rep in doms:
        ra = ech[ri] * ech[rc] * ech[rnd]
        conf = round(1 - (0.01 / ra) ** (1 / 3), 3) if ra else 0
        r = put(ws, r, [nom, ri, rc, rnd, round(ra, 4), max(0, min(.95, conf)), rep],
                numfmt={5: "0.0000", 6: "0.0%"})
    r += 1
    r = label(ws, r, "Synthèse par exercice")
    header(ws, r, ["Indicateur"] + Y + ["Observation"]); r += 1
    r = put(ws, r, ["Risque inhérent retenu"] + ["Élevé" if x == "E" else "Moyen"
                                                for x in ctx["ri"]])
    r = put(ws, r, ["Seuil de signification (" + dev + ")"] + [float(x) for x in ctx["seu"]],
            numfmt="#,##0.0")
    r = put(ws, r, ["Seuil de planification (" + dev + ")"] + [float(x) for x in ctx["plan"]],
            numfmt="#,##0.0")
    r = put(ws, r, ["Seuil de remontée (" + dev + ")"] + [round(x * .05, 3) for x in ctx["plan"]],
            numfmt="#,##0.000")
    ws2 = wb.create_sheet("Risques du dossier")
    title_block(ws2, "Risques identifiés et réponses", "Document " + _ref(ctx, "05"),
                _ref(ctx, "05"), [8, 44, 18, 60, 20])
    rr = 6
    header(ws2, rr, ["N°", "Risque", "Exercice", "Réponse d'audit", "Statut"]); rr += 1
    for i, (n, e, p) in enumerate(ctx["risques"], 1):
        rr = put(ws2, rr, [i, n, e, p, "Planifié"])
    return wb


# --------------------------------------------------------------------------- 07
def xls07(ctx):
    wb = Workbook()
    ws = wb.active
    ws.title = "Budget par exercice"
    title_block(ws, "Budget détaillé — " + ctx["nom"], "Document " + _ref(ctx, "07"),
                _ref(ctx, "07"), [30, 16, 16, 16, 16, 16, 18])
    r = 6
    r = label(ws, r, "1. Heures et honoraires")
    header(ws, r, ["Emploi"] + Y + ["Total"]); r += 1
    hours = [b[0] for b in ctx["bud"]]
    fees = [b[1] for b in ctx["bud"]]
    r = put(ws, r, ["Heures planifiées"] + hours + [f"=SUM(B{r}:F{r})"], numfmt="#,##0")
    r = put(ws, r, ["Honoraires (" + ctx["hdev"] + ")"] + fees + [f"=SUM(B{r}:F{r})"],
            numfmt="#,##0")
    r = put(ws, r, ["Taux horaire moyen (" + ctx["hdev"] + ")"]
            + [round(f / h, 1) for f, h in zip(fees, hours)]
            + [round(sum(fees) / sum(hours), 1)], numfmt="#,##0.0")
    r = put(ws, r, ["Chiffre d'affaires audité (" + ctx["dev"] + ")"]
            + [float(v) for v in ctx["ca"]], numfmt="#,##0.0")
    r = put(ws, r, ["Honoraires en ‰ du chiffre d'affaires audité"]
            + [round(f / (v * 1e6) * 1000, 3) for f, v in zip(fees, ctx["ca"])]
            + [round(sum(fees) / (sum(ctx["ca"]) * 1e6) * 1000, 3)], numfmt="0.000")
    r += 1
    r = label(ws, r, "2. Répartition par phase")
    header(ws, r, ["Phase", "Documents", "Part", "Heures", "Montant (" + ctx["hdev"] + ")",
                   "Référence", "Responsable"]); r += 1
    parts = [("Acceptation et contractualisation", .07), ("Planification", .31),
             ("Exécution", .45), ("Finalisation et livrables", .17)]
    for t, p in parts:
        ids = [i for tt, ii in PH if tt == t for i in ii]
        r = put(ws, r, [t, ", ".join(ids), p, round(ctx["heures"] * p),
                        round(ctx["montants"] * p), ", ".join(_ref(ctx, i) for i in ids[:2]) + "…",
                        ctx["associé"]], numfmt={3: "0%", 4: "#,##0", 5: "#,##0"})
    r = put(ws, r, ["Total", "24 documents", 1, ctx["heures"], ctx["montants"],
                    _ref(ctx, "01") + " → " + _ref(ctx, "24"), ""],
            bold=True, numfmt={3: "0%", 4: "#,##0", 5: "#,##0"})
    r += 1
    r = label(ws, r, "3. Charges à suivre")
    header(ws, r, ["Poste", "Base", "Montant", "Observation", "", "", ""]); r += 1
    for a, bb, cc, dd in [
        ("Spécialistes (évaluation, actuariat, fiscalité)", "Temps partagé",
         round(ctx["montants"] * .06), "Inclus dans le forfait"),
        ("Revue indépendante de la qualité (ISQM 2)",
         "Associé extérieur" if ctx["k"] == "marriott" else "Contrôleur interne",
         round(ctx["montants"] * .03), "Avant signature de chaque lot"),
        ("Auditeurs des composantes", ctx["zones"], None, "Forfait distinct selon la lettre de mission"),
        ("Débours", "3 à 5 %", round(ctx["montants"] * .04), "Inclus"),
        ("Total mission", ctx["hdev"], ctx["montants"], ctx["btot"]),
    ]:
        r = put(ws, r, [a, bb, cc, dd], numfmt="#,##0")
    return wb


# --------------------------------------------------------------------------- 09
def xls09(ctx):
    from datetime import date
    wb = Workbook()
    ws = wb.active
    ws.title = "Calendrier"
    title_block(ws, "Planification des travaux — " + ctx["nom"], "Document " + _ref(ctx, "09"),
                _ref(ctx, "09"), [34, 14, 14, 12, 18, 18, 34])
    r = 6
    header(ws, r, ["Lot de travaux", "Début", "Fin", "Jours", "Livrable", "Responsable",
                   "Dépendances"]); r += 1
    for lot in ctx["lots"]:
        d1 = date.fromisoformat(lot[1])
        d2 = date.fromisoformat(lot[2])
        j = (d2 - d1).days + 1
        liv = "Rapport d'audit" if lot[3:] else "Papier de travail"
        r = put(ws, r, [lot[0], d1.strftime("%d/%m/%Y"), d2.strftime("%d/%m/%Y"), j, liv,
                        ctx["associé"], "Validation du planning par la direction"])
    r += 1
    r = label(ws, r, "Charge prévisionnelle par lot (heures)")
    header(ws, r, ["Lot", "Heures", "Montant (" + ctx["hdev"] + ")", "Part du budget",
                   "", "", ""]); r += 1
    lots = [l for l in ctx["lots"]]
    weights = [3, 4, 3, 2, 6, 1, 6, 1, 6, 1, 1, 1]
    tot = sum(weights[:len(lots)])
    for lot, w in zip(lots, weights[:len(lots)]):
        h = round(ctx["heures"] * w / tot)
        r = put(ws, r, [lot[0], h, round(h * ctx["taux"]), w / tot], numfmt={2: "#,##0",
                3: "#,##0", 4: "0.0%"})
    r = put(ws, r, ["Total", ctx["heures"], ctx["montants"], 1], bold=True,
            numfmt={2: "#,##0", 3: "#,##0", 4: "0%"})
    ws2 = wb.create_sheet("Équipe")
    title_block(ws2, "Affectations et revues", "Document " + _ref(ctx, "09"), _ref(ctx, "09"),
                [30, 46, 14, 14, 20, 20, 20])
    rr = 6
    header(ws2, rr, ["Intervenant", "Rôle", "Semaines", "Taux (" + ctx["hdev"] + "/h)",
                     "Lots concernés", "Revue", ""]); rr += 1
    for i, (n, role) in enumerate(ctx["equipe"]):
        sem = [8, 14, 20, 20, 2, 2][i % 6]
        rr = put(ws2, rr, [n, role, sem, fr(ctx["taux"], 0),
                           "Tous lots" if i < 3 else "Lots sélectionnés",
                           "Revue par l'associée responsable"])
    return wb


# --------------------------------------------------------------------------- 14
CYCLES = [
    ("Cycle revenus et encaissements", [
        "Paramétrage des tarifs et des grilles de redevance",
        "Rapprochement PMS / facturation / grand livre",
        "Validation des avoirs et annulations",
        "Cut-off des séminaires et événements",
        "Encaissements : lettrage et rapprochement bancaire",
        "Contrôle des remises et encaisses",
    ]),
    ("Cycle achats et paiements", [
        "Référentiel fournisseurs et création de tiers",
        "Trois-way match commande / réception / facture",
        "Validation des factures hors budget",
        "Cut-off des factures non parvenues",
        "Paiements : double signature et habilitations",
        "Notes de frais : politique et contrôles",
    ]),
    ("Cycle immobilier et investissements", [
        "Autorisation des programmes de rénovation",
        "Immobilisations : entrée, sortie, transferts",
        "Suivi des contrats de location (IFRS 16 / ASC 842)",
        "Tests de dépréciation : préparation et revue",
        "Inventaire physique et inspection",
    ]),
    ("Cycle consolidation", [
        "Périmètre et pourcentages de contrôle",
        "Retraitements et éliminations",
        "Monnaies et conversion",
        "Passation des écritures de consolidation",
        "Réconciliation intercompagnies",
    ]),
    ("Cycle trésorerie et financement", [
        "Prévisions de trésorerie et suivi",
        "Covenants : calcul et revue",
        "Confirmations bancaires",
        "Instruments financiers et couverture",
        "Classement court / long terme",
    ]),
    ("Cycle paie et effectifs", [
        "Réconciliation masse salariale / grand livre",
        "Habilitations SIRH et ségrégation des tâches",
        "Rachats de jours et provisions",
        "Plans d'intéressement et actions",
    ]),
    ("Cycle comptabilité et clôture", [
        "Journal des écritures de clôture",
        "Revue des écritures inhabituelles",
        "Justification des soldes",
        "Estimations comptables : documentation",
        "Révision et publication de l'information",
    ]),
    ("Systèmes d'information généraux", [
        "Gestion des accès et des privilèges",
        "Gestion des changements applicatifs",
        "Sauvegardes et continuité",
        "Exploitation et supervisation des interfaces",
        "Sécurité réseau et données personnelles",
    ]),
    ("Gouvernance et éthique", [
        "Comité d'audit : mandat et travaux",
        "Charte éthique et attestations annuelles",
        "Dispositif d'alerte",
        "Suivi des recommandations",
    ]),
    ("Contrôles spécifiques sectoriels", [
        "Contrats de gestion et de franchise",
        "Redevances et bases contractuelles",
        "Programmes de fidélité : hypothèses de breakage",
        "Capacité, taux d'occupation et RevPAR",
        "Sous-traitance et normes hôtelières",
    ]),
]


def xls14(ctx):
    wb = Workbook()
    ws = wb.active
    ws.title = "Référentiel des contrôles"
    title_block(ws, "Référentiel et tests de contrôles — " + ctx["nom"],
                "Document " + _ref(ctx, "14"), _ref(ctx, "14"),
                [8, 34, 44, 22, 12, 16, 16, 34])
    r = 6
    header(ws, r, ["N°", "Cycle", "Contrôle", "Objectif (assertion)", "Type", "Test réalisé",
                   "Résultat", "Commentaire"]); r += 1
    i = 0
    for cycle, ctrls in CYCLES:
        for ct in ctrls:
            i += 1
            assertion = ["Exhaustivité", "Exactitude", "Évaluation", "Présentation"][i % 4]
            typ = "Préventif" if i % 3 else "Détectif"
            test = "Inspection, entretien, " + ("recalcul" if i % 2 else "reexécution")
            r = put(ws, r, [i, cycle, ct, assertion, typ, test, "À exécuter", ""],
                    shade=(i % 2 == 0))
    total = i
    r += 1
    ws.cell(row=r, column=1, value="Total des contrôles référencés : " + str(total)
            + " — un minimum de 98 tests est planifié par dossier, sans écart à ce stade.")
    ws.cell(row=r, column=1).font = Font(name="Arial", size=10, bold=True, color=NAVY)
    ws2 = wb.create_sheet("Synthèse par cycle")
    title_block(ws2, "Synthèse des tests de contrôles", "Document " + _ref(ctx, "14"),
                _ref(ctx, "14"), [40, 16, 16, 16, 18, 26])
    rr = 6
    header(ws2, rr, ["Cycle", "Contrôles", "Confiance obtenue", "Risque lié au contrôle",
                     "Tests de détail", "Décision"]); rr += 1
    n = 0
    for cycle, ctrls in CYCLES:
        n += len(ctrls)
        conf = .9 - .03 * (len(ctrls) % 4)
        rr = put(ws2, rr, [cycle, len(ctrls), conf, "Faible" if conf > .88 else "Moyen",
                           "Réduits" if conf > .88 else "Étendus",
                           "Confiance partielle, procédures sur les montants maintenues"],
                 numfmt={3: "0%"})
    rr = put(ws2, rr, ["Total", n, None, None, None, "Niveau de confiance global visé : 88,9 %"],
             bold=True)
    return wb


# --------------------------------------------------------------------------- 15
PROGS = [
    ("Ventes et redevances", ["Analytique mensuelle par marque et par région",
                              "Rapprochement des contrats aux factures (échantillon)",
                              "Tests de période sur les ventes de fin d'exercice",
                              "Contrôle des avoirs et des annulations",
                              "Recalcul des redevances variables"]),
    ("Créances et dépréciations", ["Circularisation directe", "Rapprorchement des encaissements ultérieurs",
                     "Revue de l'ancienneté et des provisions"]),
    ("Immobilisations", ["Inspection physique des unités matérielles",
                         "Vérification des entrées et sorties",
                         "Revue des durées d'amortissement",
                         "Tests de dépréciation et sensibilités"]),
    ("Dettes financières", ["Confirmations bancaires", "Recalcul des intérêts et covenants",
                            "Revue du classement", "Vérification des sûretés"]),
    ("Trésorerie", ["Rapprochements bancaires", "Cut-off de fin d'exercice",
                    "Contrôle des caisses"]),
    ("Provisions et litiges", ["Confirmation auprès des conseils", "Revue du courrier juridique",
                               "Réalisation des exercices antérieurs"]),
    ("Impôts", ["Contrôle des calculs", "Revue des positions fiscales",
                "Recouvrement des actifs d'impôt différé"]),
    ("Parties liées", ["Exhaustivité de la liste", "Revue des conventions et autorisations",
                       "Vérification des conditions de marché"]),
    ("Consolidation", ["Contrôle du périmètre", "Revue des retraitements",
                       "Contrôle des éliminations et conversion"]),
    ("Présentation et informations", ["Contrôle de cohérence des états", "Revue des notes",
                                    "Vérification des données du rapport de gestion"]),
]


def xls15(ctx):
    wb = Workbook()
    ws = wb.active
    ws.title = "Programme de travail"
    title_block(ws, "Programme de contrôle des comptes — " + ctx["nom"],
                "Document " + _ref(ctx, "15"), _ref(ctx, "15"),
                [26, 46, 20, 16, 14, 16, 14, 30])
    r = 6
    header(ws, r, ["Domaine", "Procédure", "Objectif", "Assurance visée", "Échantillon",
                   "Période", "Exécutant", "Référence papier de travail"]); r += 1
    i = 0
    for dom, procs in PROGS:
        for p in procs:
            i += 1
            r = put(ws, r, [dom, p, ["Existence", "Exhaustivité", "Évaluation",
                                     "Présentation"][i % 4],
                            "Raisonnable", ["25 items", "40 items", "100 %", "20 items"][i % 4],
                            ["Lot 2021-2022", "Lot 2023-2024", "Lot 2025", "Permanent"][i % 4],
                            ctx["equipe"][i % len(ctx["equipe"])][0],
                            _ref(ctx, "15") + "-" + str(i).rjust(3, "0")], shade=(i % 2 == 0))
    r += 1
    ws.cell(row=r, column=1, value="Nombre de procédures planifiées : " + str(i)
            + ". Chaque procédure est rattachée à un risque évalué (document "
            + _ref(ctx, "05") + ").")
    ws.cell(row=r, column=1).font = Font(name="Arial", size=10, bold=True, color=NAVY)
    ws2 = wb.create_sheet("Suivi")
    title_block(ws2, "Feuille de suivi de l'avancement", "Document " + _ref(ctx, "15"),
                _ref(ctx, "15"), [26, 16, 16, 18, 22, 30])
    rr = 6
    header(ws2, rr, ["Domaine", "Procédures", "Réalisées", "Restantes", "Taux", "Observation"])
    rr += 1
    for dom, procs in PROGS:
        rr = put(ws2, rr, [dom, len(procs), 0, len(procs), 0, "À exécuter"], numfmt={5: "0%"})
    rr = put(ws2, rr, ["Total", i, 0, i, 0, "Dossier au stade de la planification"], bold=True,
             numfmt={5: "0%"})
    return wb


# --------------------------------------------------------------------------- 21
CHECKS = [
    ("Recouvrement des affirmations écrites de la direction", "ISA 580", "Associé"),
    ("Événements postérieurs à la date de clôture", "ISA 560", "Chef de mission"),
    ("Hypothèse de continuité d'exploitation", "ISA 570", "Associé"),
    ("Cumul des anomalies non corrigées", "ISA 450", "Chef de mission"),
    ("Revue des contrôles clés et des tests", "ISA 330", "Chef de mission"),
    ("Revue des estimations et jugements", "ISA 540", "Associé"),
    ("Parties liées et conventions", "ISA 550", "Chef de mission"),
    ("Fraude : entretien et écritures inhabituelles", "ISA 240", "Associé"),
    ("Sous-traitants et auditeurs des composantes", "ISA 600", "Associé"),
    ("Cohérence globale des états et des informations publiées", "ISA 720", "Chef de mission"),
    ("Contrôle des états financiers et des notes", "ISA 700", "Chef de mission"),
    ("Rapport sur les obligations légales", "Droit national", "Associé"),
    ("Communication au comité d'audit", "ISA 260", "Associé"),
    ("Revue indépendante de la qualité de la mission", "ISQM 2", "Contrôleur qualité"),
    ("Déclarations d'indépendance à jour", "IESBA", "Associé"),
    ("Verrouillage et archivage du dossier", "ISA 230", "Chef de mission"),
]


def xls21(ctx):
    wb = Workbook()
    ws = wb.active
    ws.title = "Liste de finalisation"
    title_block(ws, "Finalisation et revue de la qualité — " + ctx["nom"],
                "Document " + _ref(ctx, "21"), _ref(ctx, "21"),
                [8, 48, 16, 20, 14, 16, 40])
    r = 6
    header(ws, r, ["N°", "Point de contrôle", "Référence", "Responsable", "Date prévue",
                   "État", "Observation"]); r += 1
    for i, (p, ref, resp) in enumerate(CHECKS, 1):
        r = put(ws, r, [i, p, ref, resp, ctx["lots"][-2][2], "À finaliser", ""],
                shade=(i % 2 == 0))
    r += 1
    ws.cell(row=r, column=1, value="Dossier verrouillé dans les 60 jours suivant la signature de "
            "chaque rapport (ISA 230). Revue indépendante de la qualité avant signature (ISQM 2) : "
            + ("associé extérieur au cabinet" if ctx["k"] == "marriott"
               else "Abderrahmane Lahlou Nabil") + ".")
    ws.cell(row=r, column=1).font = Font(name="Arial", size=10, bold=True, color=NAVY)
    ws2 = wb.create_sheet("Anomalies")
    title_block(ws2, "Tableau récapitulatif des anomalies (PVA)", "Document " + _ref(ctx, "21"),
                _ref(ctx, "21"), [10, 46, 18, 18, 16, 22])
    rr = 6
    header(ws2, rr, ["Exercice", "Description", f"Montant ({ctx['dev']})", "Cumul",
                     "Seuil de planification", "Qualification"]); rr += 1
    for a in ctx["anomalies"]:
        rr = put(ws2, rr, [a[0], a[1], round(a[2] * ctx["plan"][Y.index(a[0])] if a[0] in Y
                                           else a[2] * ctx["plan"][4], 2),
                           "", ctx["plan"][Y.index(a[0])] if a[0] in Y else ctx["plan"][4],
                           "À faire corriger"], numfmt="#,##0.00")
    rr = put(ws2, rr, ["Total", "Cumul des anomalies portées à ce stade", "", "", "", ""],
             bold=True)
    rr += 1
    ws2.cell(row=rr, column=1, value="Montants estimés en multiple du seuil de planification, "
             "convertis aux seuils du document " + _ref(ctx, "04") + ".")
    ws2.cell(row=rr, column=1).font = Font(name="Arial", size=9, italic=True, color="5B6B7A")
    return wb


# --------------------------------------------------------------------------- comparatif
def xls_comparatif(DATA):
    from contexte import C, DATA, SEUPCT
    ORD = DATA["ORD"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Données"
    title_block(ws, "Étude comparative RISMA · Accor · Marriott",
                "Document EAA-COMP-01", "EAA-COMP-01", [34, 16, 16, 16, 16, 16, 20])
    r = 6
    for k in ORD:
        c = C[k]
        r = label(ws, r, f"{c['nom']} — {c['dev']}")
        header(ws, r, ["Agrégat"] + Y + ["Variation 2021-2025"]); r += 1
        for nom, vals in [(clean(n), v) for n, v in c["rows"]]:
            if isinstance(vals[0], str):
                r = put(ws, r, [nom] + [str(v) for v in vals] + ["—"])
            else:
                r = put(ws, r, [nom] + [float(v) for v in vals]
                        + [vals[4] / vals[0] - 1 if vals[0] else None],
                        numfmt={7: "0.0%"})
        r += 1
    ws2 = wb.create_sheet("Ratios")
    title_block(ws2, "Ratios comparés", "Document EAA-COMP-01", "EAA-COMP-01",
                [40, 16, 16, 16, 18, 30])
    rr = 6
    header(ws2, rr, ["Ratio (moyenne 2022-2025)", "RISMA", "Accor", "Marriott", "Base",
                     "Lecture"]); rr += 1
    def moyenne(vals):
        return sum(vals) / len(vals)

    def serie(k):
        rows = C[k]["rows"]
        def get(pref, exact=False):
            for n, v in rows:
                if (exact and n == pref) or (not exact and str(n).startswith(pref)):
                    return v
            raise KeyError(pref)
        return {"ca": get("Chiffre"), "rai": get("Résultat avant"),
                "rn": get("Résultat net"), "ta": get("Total actif", exact=True),
                "cp": get("Capitaux")}

    for label_, f, lecture in [
        ("Marge avant impôt", lambda c: moyenne([b / a for a, b in zip(c["ca"], c["rai"])][1:]),
         "Rentabilité économique courante"),
        ("Marge nette", lambda c: moyenne([b / a for a, b in zip(c["ca"], c["rn"])][1:]),
         "Rentabilité finale"),
        ("Rotation de l'actif", lambda c: moyenne([a / b for a, b in zip(c["ca"], c["ta"])][1:]),
         "Intensité d'actif"),
        ("Rentabilité de l'actif", lambda c: moyenne([b / a for a, b in zip(c["ta"], c["rn"])][1:]),
         "Modèle asset light avantagé"),
        ("Autonomie financière", lambda c: moyenne([b / a for a, b in zip(c["ta"], c["cp"])][1:]),
         "Marriott : fonds propres négatifs"),
        ("Indice du CA (base 100 en 2021)", lambda c: c["ca"][4] / c["ca"][0] * 100,
         "Croissance sur la période"),
    ]:
        row = [label_]
        for k in ORD:
            v = f(serie(k))
            row.append(v if v is not None else "—")
        row += ["2022-2025", lecture]
        fmt = "0.0%" if "Marge" in label_ or "Autonomie" in label_ else ("#,##0.00"
                                                                        if "Rotation" in label_
                                                                        else "#,##0.0")
        rr = put(ws2, rr, row, numfmt={2: fmt, 3: fmt, 4: fmt})
    rr = put(ws2, rr, ["Seuil en % du CA — 2025", SEUPCT["risma"][4], SEUPCT["accor"][4],
                       SEUPCT["marriott"][4], "2025", "Méthode identique, bases différentes"],
             numfmt={2: "0.00%", 3: "0.00%", 4: "0.00%"})
    ws3 = wb.create_sheet("Budgets")
    title_block(ws3, "Budgets d'audit comparés", "Document EAA-COMP-01", "EAA-COMP-01",
                [34, 18, 18, 18, 18, 34])
    r3 = 6
    header(ws3, r3, ["Élément", "RISMA", "Accor", "Marriott", "Total", "Observation"]); r3 += 1
    ctxs = {}
    import contexte as X
    for k in ORD:
        ctxs[k] = X.build(k)
    for lab, key, fmt in [("Heures budgétées", "heures", "#,##0"),
                          ("Honoraires (devise locale)", "montants", "#,##0"),
                          ("Taux horaire moyen", "taux", "#,##0.0"),
                          ("Seuil de signification 2025", None, "#,##0.0")]:
        row = [lab]
        for k in ORD:
            cx = ctxs[k]
            row.append(cx["seu"][4] if key is None else cx[key])
        tot = sum(v for v in row[1:] if isinstance(v, (int, float))) if key in ("heures",) else "—"
        r3 = put(ws3, r3, row + [tot, ""], numfmt=fmt)
    return wb


XLS = {"04": xls04, "05": xls05, "07": xls07, "09": xls09, "14": xls14, "15": xls15,
       "21": xls21}
