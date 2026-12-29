# Réparation du site — documents et Lab

Le site (`index.html`, servi par GitHub Pages depuis la branche `main`) avait été
conçu dans l'aperçu Claude. Trois choses cassaient une fois hébergé sur GitHub.

## 1. Ce qui était cassé

| Symptôme | Cause | Correction |
| --- | --- | --- |
| La page d'accueil et le journal « Dernières mises à jour » étaient vides, et une partie des animations ne démarrait pas | Balise `<a>` jamais fermée (gabarit `t-accueil`) : le navigateur avalait le `<div id="upd">` suivant, le script levait une `TypeError` et s'arrêtait | Balise réparée (`outils/patcher_site.py`) |
| Aucun document ne se téléchargeait (« Le téléchargement n'est pas disponible sur cet affichage ») | Les 87 boutons passaient par `window.claude.use("downloads")` puis `fetch("/_blob/<empreinte>")`, API qui n'existe que dans l'aperçu Claude | Liens statiques réels `fichiers/<dossier>/<fichier>` + attribut `download` |
| 80 fichiers sur 87 n'existaient pas dans le dépôt | Seuls les 5 documents institutionnels et les 2 documents juridiques avaient été poussés | Les 80 manquants sont générés (voir §2) |
| Lab : assistant et synthèse vocale muets | Assistant branché sur `window.claude.use("sample")`, lecture sur `window.claude.use("tts")` | Assistant local sans clé + mode génératif sur clé API ; voix via `SpeechSynthesis` du navigateur (`outils/patcher_lab.py`) |
| Questionnaire : scores et statistiques indisponibles | Base distant `window.claude.use("db")` | Enregistrement en `localStorage`, statistiques calculées localement |
| L'animation « Rejouer 2021 → 2025 » plantait après un changement de page | `setInterval` survivait à la destruction du DOM | Garde d'arrêt dans `show()` |

## 2. Régénérer les documents

```bash
node outils/extraire_donnees.js      # index.html  ->  outils/donnees_site.json
python3 outils/generer_documents.py  #               ->  fichiers/ (87 fichiers)
python3 outils/patcher_site.py       # tailles réelles + liens de téléchargement
python3 outils/patcher_lab.py        # Lab + questionnaire
```

Les scripts de correction sont idempotents : relancer ne duplique rien.
`outils/patcher_site.py` peut être rejoué après une modification d'`index.html`
(il échoue bruyamment si un motif n'est plus trouvé, plutôt que de patcher à l'aveugle).

Contenu des documents : **uniquement** les données déjà publiées dans `index.html`
(sociétés, agrégats 2021-2025, seuils, risques, budgets, calendriers, équipes,
plans de mission, limites). Aucun chiffre n'est inventé ; les documents portent la
mention « planification — aucune opinion émise ». Les 7 documents déjà présents à
la racine du dépôt sont recopiés dans `fichiers/` pour ne casser aucune URL existante.

Dépendances : `python-docx` et `openpyxl` (`pip install python-docx openpyxl`).

## 3. Assistant du Lab

Par défaut, l'assistant répond **sans réseau** : il interroge le corpus de données
du site (mots-clés + intention : seuils, risques, budget, équipe, calendrier, ratios,
comparaison, déontologie, méthode) et dit explicitement quand il ne sait pas.

Pour un assistant génératif, le visiteur ouvre « ⚙ Source des réponses » dans le Lab et
choisit Anthropic ou OpenAI (ou toute API compatible, avec point d'accès personnalisé).
La clé est stockée dans le `localStorage` **de ce navigateur** ; les questions partent
directement du navigateur vers le fournisseur, jamais par GitHub Pages.

⚠️ Ne jamais coller une clé dans `index.html` : le dépôt est public et la clé serait
lisible par tout le monde. Chaque visiteur utilise sa propre clé, ou s'en passe.

## 4. Vérifications automatiques

```bash
npm install jsdom          # hors du dépôt, par exemple dans /tmp
JSDOM=/chemin/vers/jsdom node outils/test_dom.js   # navigation, 87 liens, vues
JSDOM=/chemin/vers/jsdom node outils/test_lab.js   # assistant, voix, questionnaire
```

`test_dom.js` échoue si une erreur JavaScript est levée, si un lien pointe un fichier
absent du disque, ou si une vue ne s'affiche pas.

## 5. Reste à faire de votre côté

- Les identifiants légaux du cabinet sont fictifs (Ordre n° 1 247, RC 158 437,
  IF, ICE) : à remplacer par les réels avant publication, comme le rappelle la
  page Mission.
- Aucun e-mail de contact n'est encore affiché pour « demander un document non
  publié » : dites-moi l'adresse à mettre, je l'ajoute aux boutons concernés.
- La bibliothèque annonce 87 fichiers : les archives ZIP de `fichiers/archives/`
  contiennent exactement ces fichiers, régénérés en même temps.
