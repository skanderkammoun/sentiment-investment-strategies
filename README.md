# Stratégies d'investissement fondées sur le sentiment StockTwits

> Projet de Fin d'Études — Mastère en Actuariat & Finance Quantitative — Kammoun Skander

## Question de recherche

Le sentiment exprimé **la nuit** sur StockTwits permet-il de prévoir le marché du lendemain (gap d'ouverture, séance, risque), et peut-on en tirer une stratégie rentable **après coûts de transaction** ?

**Univers :** 5 actions (AAPL, AMZN, META, NVDA, TSLA), du 1er janvier 2020 au 4 mars 2022, environ 3,7 millions de messages StockTwits.

**Découpage temporel (anti-fuite) :**

| Bloc | Période |
|---|---|
| train | jusqu'au 30/06/2021 |
| purge | 5 jours |
| valid | jusqu'au 30/11/2021 |
| purge | 5 jours |
| test | 06/12/2021 → 04/03/2022 (évalué une seule fois) |

La fenêtre « nuit » va de 16 h 00 (clôture de la veille) à 04 h 00 (ouverture du pré-marché) : voir le notebook `03bis`.

---

## Organisation du dossier

```
Fintech_project/
├── README.md                ce fichier
├── requirements.txt
├── data/                    données (versionnées avec DVC, pas avec git)
│   ├── raw/                 tweets bruts StockTwits, prix
│   └── processed/           fichiers produits par les notebooks (panel, dataset, résultats de backtest)
│       └── finbert/         jeux train / valid / test du fine-tuning + scores du modèle fine-tuné
├── models/                  modèle FinBERT fine-tuné (ignoré par git)
│   └── finbert_stocktwits/best/
├── docs/                    figures et tableaux produits par les notebooks (repris dans le mémoire)
├── src/
│   ├── collecte/            scripts de collecte des prix
│   └── notebooks/           LA CHAÎNE D'ANALYSE (voir ci-dessous)
├── memoire/
│   ├── redaction/           rapport LaTeX, PDF, présentations
│   └── documents_pfe/       proposition de stage, articles de référence
├── tools/                   petits outils pour inspecter les notebooks
└── archive/                 versions anciennes, conservées pour mémoire (ne servent plus)
```

---

## La chaîne d'analyse : ordre d'exécution

Chaque notebook commence par `PROJET = r"C:\Users\semy4\OneDrive\Bureau\Fintech_project"`. C'est la seule ligne à changer sur une autre machine. Les fichiers sont lus et écrits dans `data/processed/` et `docs/`.

### 1. Données — `src/notebooks/1_donnees/`

| Notebook | Rôle | Produit |
|---|---|---|
| `02_traitement_stocktwits_2020_2022` | fusion et nettoyage des tweets bruts | `StockTwits_2020_2022_cleaned_final.csv` |
| `03_inference_finbert_stocktweets_2020_2022` | score de chaque tweet par FinBERT **d'origine** | `02_StockTwits_SCORED_2020_2022.csv` |
| `02bis_Reconstruction_StockTwits_Ground_Truth` | ajoute l'étiquette native Bullish/Bearish ; remplace le score FinBERT par l'étiquette quand elle existe (52 % des tweets) | `..._GROUND_TRUTH_CORRECTED_v1.csv` |
| `Comparaison_Inference_StockTwits_Ground_Truth` | compare FinBERT d'origine aux étiquettes natives | `FINBERT_VS_STOCKTWITS_*.csv` |
| `traitement_données_financiers` | nettoyage des prix quotidiens (valeurs manquantes) | `finance_2020_2022_5T_clean.csv` |
| `extract_all_raw_columns.py` | extrait toutes les colonnes brutes des tweets (dont `native_label`, `user`) | `StockTwits_ALL_RAW_COLUMNS_2020_2022.csv` |

### 2. Panel et exploration — `src/notebooks/2_panel_eda/`

| Notebook | Rôle | Produit |
|---|---|---|
| `03_Construction_Panel_1` | fuseau horaire, calendrier de bourse, affectation de chaque message à une fenêtre, agrégation par (action, jour) | `MESSAGES_HORODATES.parquet`, `PANEL_SENTIMENT_WINDOWS_2020_2022_v2.csv` |
| `03bis_Decoupage_Horaire` | justifie la coupure de la nuit à 4 h | figures `docs/03bis_*` |
| `04_EDA_Sentiment_Market` | analyse croisée sentiment / marché (corrélations, quintiles, bootstrap, régimes) | figures `docs/04_*` |

### 3. Modélisation — `src/notebooks/3_modelisation/`

| Notebook | Rôle | Produit |
|---|---|---|
| `05_Features_et_Split` | variables z-score causales, découpage train/valid/test avec purge, tests anti-fuite | `DATASET_MODELISATION_2020_2022.csv`, `config_modelisation.json` |
| `06_Modeling_M1_Gap` | **M1** : prévoir le signe du gap d'ouverture (logistique, arbres, walk-forward, ablations) | `PREDICTIONS_M1_TEST.csv`, `docs/06_*` |
| `07_Modeling_M2_M3` | **M2** : la séance ; **M3** : le risque (VaR conditionnelle, Kupiec, Christoffersen) | `docs/07_*` |

### 4. Backtest — `src/notebooks/4_backtest/`

| Notebook | Rôle | Produit |
|---|---|---|
| `08_Backtest` | première version du backtest, sensibilité aux coûts | `docs/08_*` |
| `08_Backtest_Lag1` | version défendable (signal décalé d'un jour), coût de break-even | `BACKTEST_LAG1_RESULTS.csv` |
| `09_Backtest_Strategies_Lag1` | comparaison de stratégies, benchmarks (SPY, buy & hold), robustesse | `BACKTEST_STRATEGIES_*.csv`, `BACKTEST_*_RESULTS.csv` |

### 5. Fine-tuning de FinBERT — `src/notebooks/5_finbert_finetune/`

| Notebook | Rôle | Produit |
|---|---|---|
| `preparation_data` | dédoublonnage, découpage aligné sur le 05, plafond par auteur, 100 000 positifs / 100 000 négatifs, nettoyage (`[TICKER]`, `[COMPANY]`, emojis → mots) | `data/processed/finbert/{train,valid,test}.csv` |
| `fituning` | fine-tuning de `ProsusAI/finbert` (2 classes, 2 epochs), choix du seuil sur la validation, évaluation unique sur le test | `models/finbert_stocktwits/best/`, `predictions_{valid,test}.csv` |

Résultat sur le test (252 999 tweets jamais vus) : **AUC 0,644 → 0,892**, accuracy équilibrée **0,592 → 0,802** (FinBERT d'origine → FinBERT fine-tuné).

### 6. Synthèse — `src/notebooks/6_synthese/`

`09_Synthese_Memoire` rassemble les tableaux de `docs/` pour la rédaction.

---

### 7. Comparaison des modèles FinBERT — `src/notebooks/7_comparaison_sentiment/`

Aucune étiquette d'auteur : on compare trois modèles NLP, avec exactement la même chaîne (seul le score de chaque tweet change).

| Version | Modèle |
|---|---|
| `origine` | `yiyanghkust/finbert-tone` de base (modèle de la chaîne 04 à 09) |
| `prosus` | `ProsusAI/finbert` de base, point de départ du fine-tuning (scores : `5_finbert_finetune/inference_finbert_prosus_base`) |
| `ft` | `ProsusAI/finbert` fine-tuné sur StockTwits |

Le gain total est décomposé en deux étapes : (1) changer de modèle de base (`origine` → `prosus`), (2) le fine-tuning seul (`prosus` → `ft`).

| Fichier | Rôle | Produit |
|---|---|---|
| `panel_lib.py` | copie exacte du notebook 03 (vérifiée) | — |
| `features_lib.py` | copie exacte des variables du notebook 05 (vérifiée) | — |
| `10_panel_comparaison` | un panel par modèle | `comparaison_sentiment/panel_{origine,prosus,ft}.csv` |
| `11_M1_comparaison` | M1 (signe du gap), appris sur valid, évalué une fois sur test, bootstrap apparié | `PREDICTIONS_M1_TEST_{origine,prosus,ft}.csv`, `docs/comparaison_sentiment/11_*` |
| `12_M2_M3_comparaison` | M2 (séance) et M3 (risque, VaR 5 %), même protocole | `docs/comparaison_sentiment/12_*` |
| `13_Backtest_comparaison` | stratégies du notebook 09, lag 0 (plafond) et lag 1 (réalisable) | `docs/comparaison_sentiment/13_*` |

## Source du sentiment (décision du 6 décembre 2026)

Toute la chaîne (notebooks 05 à 09) utilise le sentiment du **FinBERT de base seul** (`yiyanghkust/finbert-tone`), sans les étiquettes Bullish/Bearish des auteurs (`data/processed/comparaison_sentiment/panel_origine.csv`). Le dossier 7 compare ce modèle à ProsusAI de base et au ProsusAI fine-tuné. Les anciens résultats, avec le sentiment hybride (étiquettes + FinBERT), sont conservés dans `archive/resultats_hybride_2026-12-06/`.

## Archive (`archive/`)

| Dossier | Contenu |
|---|---|
| `piste_2023_2026/` | première piste abandonnée : actualités, Reddit, 9 actions, période 2023-2026 |
| `panel_v1/` | ancienne construction du panel (remplacée par le notebook 03, version v2) |
| `archive_v1/` | copie des notebooks 03 à 09 et de leurs résultats au 9 septembre 2026 |
| `notes/` | anciennes notes de travail et ancien mode d'emploi |
