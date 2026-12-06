# Revue du projet Fintech — version 2 (après fine-tuning de FinBERT)

*Analyse du dossier `Fintech_project` au 6 décembre 2026 : README, notebooks `1_donnees` à `7_comparaison_sentiment`, résultats de `docs/` et `docs/comparaison_sentiment/`, modèle `models/finbert_stocktwits/`, jeux `data/processed/finbert/`, chapitre 8 et conclusion générale du mémoire LaTeX. Aucun notebook n'a été ré-exécuté : les chiffres viennent des fichiers de résultats.*

---

## 1. Ce qui a changé depuis la version 1

| Élément | Version 1 (septembre) | Version 2 (décembre) |
|---|---|---|
| Sentiment de la chaîne 05 à 09 | Hybride : étiquette de l'auteur (52 % des messages) + FinBERT-tone | **FinBERT-tone seul**, pour tous les messages. L'hybride est archivé dans `archive/resultats_hybride_2026-12-06/` |
| Organisation | Notebooks à plat | 7 dossiers numérotés, README à jour, `panel_lib.py` et `features_lib.py` |
| Fine-tuning | — | `ProsusAI/finbert` fine-tuné sur 200 000 messages StockTwits (2 classes, 2 époques) |
| Comparaison des mesures | — | Dossier 7 : finbert-tone / ProsusAI de base / ProsusAI fine-tuné, avec la même chaîne |
| Mémoire | Rapport Word/PDF | Mémoire LaTeX, 8 chapitres. Le chapitre 8 est consacré au fine-tuning |

## 2. Les résultats actuels (chaîne principale, FinBERT-tone)

| Résultat | Valeur | Source |
|---|---|---|
| AUC glissante, spécification A (16h-4h) | **0,533** | `06_comparaison_specifications.csv` |
| AUC glissante, spécification C (nuit complète) | 0,656 | idem |
| Variables de marché seules | 0,485 | idem |
| Part du pouvoir prédictif apparent venant du pré-marché | (0,656 − 0,533) / (0,656 − 0,5) = **79 %** | calcul |
| Corrélation sentiment–gap à 4h00 / à 9h30 | 0,144 / 0,212, soit **68 %** disponible à 4h00 | `03bis_courbe_coupures.csv` |
| AUC test (Logistique, tout) | 0,584 | `06_RESULTATS_TEST.csv` |
| Lag 0 / lag 1 (spéc. A, 10 bp) | Sharpe 2,18 / −0,20 ; AUC 0,530 / 0,482 | `08bis_tableau_2x2.csv` |
| VaR du gap, conditionnelle à l'attention | 4,69 % de dépassements, Kupiec p = 0,615 ; inconditionnelle rejetée (p = 0,005) | `07_VaR_GAP.csv` |

**Lecture :** avec FinBERT-tone seul, le signal anticipateur est plus faible que dans la version hybride (0,533 contre 0,595). La part due au pré-marché est plus forte (79 % contre 63 %). La contribution « pré-marché » en sort **renforcée**.

## 3. Le fine-tuning : évaluation

### 3.1 Ce qui est très bien fait

1. **Découpage aligné sur la chaîne financière**, avec les mêmes embargos de 5 jours. Le modèle de langue n'a vu aucun message postérieur au 30 juin 2021.
2. **Plafond de 500 messages par auteur** et **équilibrage 100 000 / 100 000**. Cela évite que quelques comptes ou la classe majoritaire dominent l'apprentissage.
3. **Masquage des tickers vérifié par un test** : un classifieur devine le titre à 99,9 % sur le texte brut, à 37,4 % sur le texte nettoyé (20 % = hasard). C'est une preuve chiffrée rare dans ce type de travail.
4. **Fonction de nettoyage figée** (`nettoyage_finbert.py`, emoji==2.16.0), identique à l'entraînement et à l'inférence.
5. **Seuil choisi sur la validation**, puis **une seule évaluation** sur le test.
6. **Résultat** : AUC de 0,644 (ProsusAI de base) à **0,892** (ProsusAI ajusté) et exactitude équilibrée de 0,592 à 0,802 (`resultats_test.csv`, 252 999 messages de test).

### 3.2 La comparaison en deux étapes : le meilleur apport scientifique de la version 2

| Étape | Effet sur l'AUC de M1 (test, sentiment + contrôles) | IC 95 % | Lecture |
|---|---|---|---|
| 1. finbert-tone → ProsusAI de base | **+0,062** | [+0,015 ; +0,112] | Significatif |
| 2. ProsusAI de base → fine-tuné | +0,004 | [−0,041 ; +0,048] | Non détectable |
| Total | +0,066 | [+0,004 ; +0,127] | Significatif de justesse |

La décomposition « changer de modèle » contre « fine-tuner » par **bootstrap apparié** est rigoureuse. Peu d'articles la font.

### 3.3 L'analyse du plafond : l'idée la plus originale

Corrélation avec le gap (test) : opinion déclarée des auteurs **0,293** ; ProsusAI 0,266 ; fine-tuné 0,266 ; finbert-tone 0,196. Le fine-tuning rapproche fortement le score nocturne de l'opinion des auteurs (corrélation 0,72 → 0,86), sans rapprocher le score du gap.

**Message :** *une bien meilleure mesure de l'opinion ne donne pas une bien meilleure prévision, car l'opinion elle-même n'est que modérément liée au gap.* C'est publiable.

## 4. Les points à corriger ou nuancer

### P1 — [Important] Le « plafond » n'est pas une borne supérieure stricte

L'opinion déclarée est calculée **uniquement sur les messages étiquetés** (environ 52 %). Les modèles notent **tous** les messages. Un modèle peut donc dépasser ce « plafond », pour trois raisons :

- il moyenne plus de messages, donc avec moins de bruit ;
- les messages sans étiquette peuvent contenir de l'information ;
- le texte contient une **intensité** que l'étiquette binaire ne capture pas.

**À écrire :** « référence fondée sur l'opinion déclarée », et non « valeur maximale qu'un modèle parfait pourrait atteindre ». **À ajouter :** l'intervalle de confiance de l'écart 0,293 − 0,266. Sur 305 observations, il contient très probablement zéro : on ne peut pas affirmer que les modèles sont « à 91 % » d'un plafond distinct.

### P2 — [Important] « Le fine-tuning n'apporte rien » = absence de preuve, pas preuve d'absence

M1 est **appris sur la validation seulement** (520 lignes titre-jour), puis évalué sur 310 lignes (62 jours). C'était obligatoire : les scores fine-tunés de la période d'entraînement sont « en échantillon » pour le modèle de langue. Mais la puissance est faible (IC de ±0,04 à ±0,08).

**Formulation :** « gain non détectable avec 62 jours de test », et non « aucun gain ».

**La correction qui changerait l'article : le *cross-fitting* temporel du modèle de langue.**
1. Découper 2020-2022 en K blocs, par exemple des trimestres.
2. Pour chaque bloc, fine-tuner FinBERT sur les **autres blocs antérieurs**, ou sur tous les autres avec un embargo.
3. Scorer le bloc mis de côté.

On obtient des scores fine-tunés hors échantillon sur **toute** la période. La validation glissante complète (4 plis, 548 jours) devient possible avec la meilleure mesure. Le chapitre 8 cite cette piste en perspective ; pour un article, c'est **l'analyse manquante la plus utile**.

### P3 — [Important] La chaîne principale utilise la mesure la plus faible

Le chapitre 8 montre que ProsusAI de base fait significativement mieux que finbert-tone (+0,06 d'AUC). Les chapitres 5 à 7 restent pourtant fondés sur finbert-tone. Le mémoire assume ce choix (« borne basse »), ce qui est acceptable. **Pour l'article**, il vaut mieux prendre ProsusAI (ou le fine-tuné cross-fitté) comme mesure principale, et finbert-tone comme référence.

### P4 — [Important] Une affirmation fausse dans la conclusion générale (VaR du rendement quotidien)

La conclusion dit : « Pour le rendement quotidien, la VaR conditionnelle à l'attention immobilise moins de capital (4,14 % contre 4,52 %), elle est dépassée moins souvent, et les pertes au-delà de la VaR sont réduites de 16,1 % ».

Or `07_M3_backtest_VaR.csv` indique :

| VaR 5 % (rendement quotidien) | Dépassements | Taux | Kupiec p |
|---|---|---|---|
| Inconditionnelle | 40 | 3,35 % | **0,005 (rejetée)** |
| Conditionnelle (attention) | 37 | 3,10 % | **0,001 (rejetée)** |

- **Les deux VaR sont rejetées** : elles sont trop prudentes (3,1 % au lieu de 5 %).
- « Dépassée moins souvent » n'est **pas** une qualité ici : cela éloigne encore du taux cible.
- La comparaison des ES (−5,28 % contre −6,30 %) porte sur des seuils différents.

**Correction :** retirer l'argument « rendement quotidien », ou le présenter comme un échec de calibration. Le résultat solide est celui du **gap**.

### P5 — [Moyen] VaR du gap : nuance par titre

Le test conjoint de Christoffersen passe pour les 5 titres (p_cc ≥ 0,0695), ce qui est conforme à la conclusion. Mais pour **AMZN, le test d'indépendance échoue** (p_ind = 0,034) et le test conjoint est limite (0,0695). Pour NVDA, l'indépendance est limite (p_ind = 0,051). À mentionner.

De plus, le chapitre 8 montre que sur le bloc de test de 2022, ajouter le sentiment **dégrade** la prévision de volatilité (R² de 0,658 à 0,59-0,60 ; QLIKE de 0,51 à 0,66-0,70). La VaR avec sentiment ProsusAI y est rejetée (p = 0,040). L'apport actuariel est donc **dépendant du régime** : le mémoire le dit, l'article devra aussi le dire.

### P6 — [Moyen] Plusieurs valeurs pour la même AUC

La même comparaison « qualité de reconnaissance de l'opinion » apparaît avec des chiffres différents selon l'échantillon :

| Où | finbert-tone | ProsusAI de base | Fine-tuné | Échantillon |
|---|---|---|---|---|
| Mémoire p. 48 et p. 113 | 0,634 | 0,666 | — | 5 000 messages étiquetés |
| Mémoire p. 111 (tableau 8.1), test | 0,617 | 0,636 | 0,883 | messages étiquetés du test |
| Mémoire p. 115, README, `resultats_test.csv` | — | **0,644** (« FinBERT d'origine » = ProsusAI) | 0,892 | jeu de test du fine-tuning (252 999 messages nettoyés) |

Attention : dans le README, « FinBERT d'origine 0,644 → 0,892 » désigne **ProsusAI de base**, pas finbert-tone. Il faut choisir **un seul échantillon d'évaluation de référence** (le plus naturel : le jeu de test du fine-tuning), y calculer les trois modèles, et citer ces trois valeurs partout. Les autres échantillons passent en annexe, avec leur définition.

Même problème pour la part de messages « neutres » : 81 % (classe neutre majoritaire, p. 49 et 52), 76 % (neutre à plus de 90 %), 77,1 % (|s| < 0,1, p. 111), 83,7 % (5 000 messages, p. 113), « 80 % » (p. 93 et 109). Ce sont des définitions différentes : en garder une, et la définir.

### P7 — [Retiré] Pas de fuite entre train et test du fine-tuning

Vérification : **0 identifiant commun** entre `train.csv` et `test.csv` ; aucun message du test n'est dans le train. Les 3,5 % signalés dans une version précédente de cette revue sont des messages **différents**, écrits à d'autres dates, dont le texte nettoyé est identique par hasard (2 738 phrases courtes et banales : « [TICKER] rocket », « [TICKER] lol », « [TICKER] bullish » ; longueur médiane 18 caractères). Ce n'est **pas une fuite** : ces phrases reviennent naturellement sur StockTwits. Aucune correction n'est nécessaire. Optionnel : citer en annexe l'AUC sur les 96,5 % de textes uniques, si un relecteur pose la question.

### P8 — [À déclarer] Le bloc de test a été consulté plusieurs fois

`JOURNAL_TEST.txt` compte **3 accès** (10/09, 22/09, 06/12). Les notebooks 11 à 13 évaluent en plus 3 mesures sur ce même test. Ce n'est pas une faute, car les modèles n'ont pas été réglés sur le test. Mais l'article doit le dire. Pour un résultat vraiment en aveugle, il faudrait une nouvelle période (après mars 2022).

### P9 — [Mineur] Cohérence des chiffres de la conclusion générale

- « 68 % disponibles à 4h00 » et « 79 % du pouvoir prédictif apparent » : **vérifiés**, cohérents avec les CSV.
- « Seuils de rentabilité de 9,3 à 13,9 bp » et « Sharpe Buy & Hold 2,07 » : bloc de validation 2021 (179 jours). Le chapitre 8 donne des seuils de **0 bp** sur le test de 2022 (aucune stratégie rentable, même sans coût). Préciser chaque fois la période.
- Le cadre « adaptation de l'intégrale d'Itô » reste un habillage. Une définition de la filtration suffit.

## 5. Ce que devient l'article

### Les contributions, réévaluées

| # | Contribution | Force après la v2 |
|---|---|---|
| C1 | **Contamination par le pré-marché** : 79 % du signal apparent (finbert-tone) | **Renforcée** |
| C2 | **Qualité de la mesure et prévision** : changer de modèle aide (+0,06), fine-tuner n'aide pas de façon détectable, et l'opinion déclarée elle-même n'est liée au gap qu'à 0,2-0,3 | **Nouvelle, originale** (à consolider avec P1 et P2) |
| C3 | **Nullité économique robuste à la mesure** : au lag 1, aucune stratégie rentable, quel que soit le modèle de langue | Renforcée |
| C4 | **VaR du gap par l'attention** | Maintenue pour le gap, à retirer pour le rendement quotidien (P4), dépendante du régime |
| C5 | **Protocole anti-fuite**, y compris pour le modèle de langue (découpage aligné, test du ticker masqué) | Renforcée |

### Deux analyses qui feraient passer l'article d'un niveau

1. **Cross-fitting temporel du fine-tuning (P2).** Il donne des scores fine-tunés hors échantillon sur 2020-2022, donc une validation glissante complète.
2. **Croiser la mesure et l'horloge.** Calculer l'AUC des spécifications A **et C** avec chacune des trois mesures. Hypothèse : un meilleur modèle de langue augmente surtout C (l'information contemporaine). Si c'est confirmé, le message de l'article devient : *« mieux mesurer le sentiment améliore surtout la description du prix déjà en formation, pas sa prévision »*. Les panels `panel_{origine,prosus,ft}.csv` contiennent déjà les fenêtres nécessaires : c'est un calcul de quelques heures.

### Titre proposé

*Better Measurement, Same Market: Overnight Social-Media Sentiment, Pre-Market Contamination, and the Limits of Fine-Tuned Language Models*

## 6. Liste d'actions, par priorité

| Priorité | Action | Effort |
|---|---|---|
| 1 | Corriger la phrase sur la VaR du rendement quotidien (P4) | 10 min |
| 2 | Reformuler « plafond » et « aucun gain » (P1, P2), avec l'IC de l'écart opinion déclarée − modèle | 1 h |
| 3 | Harmoniser les AUC ProsusAI de base 0,644/0,636 et ajusté 0,892/0,883, puis la part de « neutres » (P6) | 30 min |
| 4 | (retiré — pas de fuite train/test, voir P7) | — |
| 5 | Déclarer les accès multiples au test (P8) | 10 min |
| 6 | AUC spécifications A et C × 3 mesures (analyse 2 du §5) | ½ journée |
| 7 | Cross-fitting temporel du fine-tuning, puis validation glissante complète (P2) | 2-4 jours GPU |

---

## 7. Analyse du mémoire (`memoire_complet.pdf`, 130 pages)

### 7.1 Structure

| Pages | Partie | Avis |
|---|---|---|
| 13-29 | Introduction, état de l'art, cadre théorique (Black-Scholes, martingales, filtrations, Itô), proposition | État de l'art clair, organisé en 3 axes (prédictivité, horizon, robustesse) avec un tableau de synthèse. Le cadre théorique (environ 8 pages) est long pour ce qu'il sert dans la suite. |
| 30-50 | Sprints 1-3 : collecte, traitement, NLP | Bien documenté. Le choix VADER/TextBlob → FinBERT est justifié. Le nettoyage minimal pour FinBERT (p. 44) est correct. |
| 51-71 | Sprint 4 : analyse exploratoire | Solide : courbe des coupures, quintiles, lags, régimes. |
| 72-93 | Sprint 5 : modélisation M1/M2/M3, VaR | Solide et honnête (placebo p = 0,065 signalé). Un point faux sur la VaR quotidienne (P4). |
| 94-108 | Sprint 6 : backtest | Très bon : lag 0 / lag 1, coûts, Bonferroni, IC du Sharpe (Lo 2002), test des délais 2 à 5 jours. |
| 109-121 | Sprint 7 : fine-tuning et comparaison | La meilleure partie scientifique de la version 2 (voir §3). |
| 122-126 | Conclusion générale | Bien écrite, mais certaines phrases sont plus fortes que les résultats (voir 7.3). |

### 7.2 Les points forts du mémoire

1. **Honnêteté méthodologique rare.** Le placebo à p = 0,065 (« sur la seule validation, le signal n'est pas distinguable du hasard », p. 76), l'IC de l'AUC de test qui exclut 0,5 « de justesse » (p. 85), le test des délais de 2 à 5 jours qui montre que les gains de stratégie viennent de la tendance (p. 106), la limite du choix de finbert-tone fondé sur un seul exemple (p. 48).
2. **Fil conducteur clair** : localiser l'information dans le temps (nuit, pré-marché, séance), puis tester son exploitabilité.
3. **Le chapitre 8 répond à la question restée ouverte** au chapitre 6 (outil ou marché ?), avec une décomposition propre.
4. **Lien explicite avec la théorie** : sur-martingale, efficience au sens de Jensen.

### 7.3 Les corrections à faire dans le mémoire

| # | Page(s) | Problème | Correction |
|---|---|---|---|
| M1 | 19 (tableau 1.1) | « Notre étude : le gap est prévisible (AUC ≈ 0,60) » | Valeur de la version hybride. Avec la chaîne actuelle : **0,53-0,55** en validation glissante, 0,58 sur le test. |
| M2 | 90, 124 | VaR du rendement quotidien présentée comme un succès (« immobilise moins de capital », « dépassée moins souvent », ES −16,1 %). P. 90 : le rejet par Kupiec est bien mentionné, mais le paragraphe précédent dit « domine sur trois critères » (contradiction). P. 124 : le rejet n'est pas mentionné du tout. | Les deux VaR sont **rejetées** par Kupiec (3,35 % et 3,10 %, p = 0,005 et 0,001). Voir P4. |
| M3 | 48, 49, 52, 93, 109, 111, 113, 115 | Plusieurs AUC et plusieurs « % neutres » pour la même mesure | Voir P6 : un échantillon de référence, une définition. |
| M4 | 118-121, 125 | « Plafond », « valeur maximale qu'un modèle parfait pourrait atteindre » | Voir P1 : c'est une référence, pas une borne. Ajouter l'IC de l'écart. |
| M5 | 118, 121 | « Le fine-tuning n'apporte rien / presque rien » | Voir P2 : « gain non détectable sur 62 jours » ; M1 appris sur 520 observations. |
| M6 | 123 | « Le signal est faible mais robuste… résiste aux tests de falsification » | À tempérer : placebo p = 0,065 en validation ; IC du test [0,503 ; 0,667]. Écrire « faible, à la limite de la significativité, mais cohérent entre titres et entre plis ». |
| M7 | 123 | « Le marché est efficient, au sens de Jensen » | Le test au lag 1 mesure la **persistance** du signal. La preuve d'efficience la plus directe est l'absence de signal sur la **séance** (M2), plus le fait que l'information est absorbée à l'ouverture. Le test d'une exécution à 4h00 (pré-marché) reste à faire : le dire. |
| M8 | 122-125 | Chiffres de 2021 (9,3-13,9 bp, Sharpe B&H 2,07, 179 jours) et de 2022 (0 bp, test) dans les mêmes paragraphes | Préciser à chaque fois la période. |
| M9 | 21-28 | Cadre théorique de 8 pages, peu mobilisé ensuite | Acceptable pour un mémoire d'actuariat. Pour l'article : une définition de la filtration et de la condition de mesurabilité suffit. |
| M10 | — | Le test a été consulté plusieurs fois | Le dire dans la section sur le protocole (voir P8). |

### 7.4 Verdict sur le mémoire

C'est un **bon mémoire, au-dessus de la moyenne** d'un PFE de master. Il est rigoureux sur la chronologie de l'information, honnête sur les résultats négatifs, et le chapitre 8 ajoute une contribution originale. Les corrections M1 à M8 sont toutes **rédactionnelles** (aucun calcul à refaire, sauf l'IC de l'écart au plafond) et prennent une demi-journée. La seule erreur de fond est **M2 (VaR quotidienne)**.
