# Étude : structure de l'article scientifique et choix des revues

*Projet : sentiment StockTwits, gap d'ouverture, FinBERT ajusté — décembre 2026*

---

## 1. Le message central de l'article

Un article se construit autour d'**une seule idée**, que le lecteur doit retenir en une phrase. Pour ce projet :

> « Une grande partie du pouvoir prédictif apparent du sentiment nocturne vient de messages publiés pendant le pré-marché, quand le prix d'ouverture se forme déjà. Après correction, le signal est faible. Une meilleure mesure du sentiment (FinBERT adapté) le renforce, mais l'opinion des investisseurs elle-même n'est que faiblement liée au gap. Le signal n'est pas exploitable au moment où la décision doit être prise. »

**Titre proposé :** *Better Measurement, Same Market: Overnight Social-Media Sentiment, Pre-Market Contamination, and the Limits of Fine-Tuned Language Models*

**Codes JEL :** G14 (efficience, information), G17 (prévision financière), G41 (finance comportementale), C45 (réseaux de neurones), C53 (prévision).

---

## 2. Le travail le plus proche, à citer absolument

**Gan et al. (2024), *Journal of Financial Research*, « Tweets versus broadsheets: Sentiment impact on stock markets around the world », DOI 10.1111/jfir.12380** (résumé vérifié). Sur 14 marchés internationaux, ils montrent que le sentiment des réseaux sociaux de la nuit est lié au rendement d'ouverture, et que **la plus grande partie de la variabilité est expliquée par le sentiment des 3 heures avant l'ouverture**. Leur résumé précise aussi que seul le marché américain réagit fortement aux réseaux sociaux, ce qui rend votre échantillon (5 titres américains) directement comparable.

C'est exactement la fenêtre que votre projet identifie comme « contaminée » : entre 6h30 et 9h30, le pré-marché est ouvert et le prix se forme déjà. Votre article peut donc se positionner ainsi : *« ce que la littérature interprète comme une prévision est en grande partie une information contemporaine du prix »*. C'est votre contribution la plus forte.

---

## 3. Structure proposée (format revue de finance, environ 9 000 mots)

| Section | Contenu | Source dans le mémoire |
|---|---|---|
| **Résumé** (150 mots max) | Question, données, 3 résultats chiffrés, conclusion | Résumé de la 4e de couverture, raccourci |
| **1. Introduction** (2-3 pages) | Question ; pourquoi c'est important ; 3 résultats ; 3 contributions ; plan | Introduction + conclusion générale |
| **2. Littérature** (1,5 page) | 3 axes : prédictivité (Antweiler-Frank, Sprenger, Gu-Kurov), horizon nuit/séance (Berkman, Lou, Renault, **Gan et al. 2024**), mesure par modèles de langue (Araci, Huang et al., Lopez-Lira-Tang) | Chapitre 1 (tableau 1.1) |
| **3. Données** | Corpus StockTwits (3,7 M messages, 5 titres, 2020-2022), prix, conversion horaire New York, étiquettes des auteurs (52 % des messages) | Chapitres 2-3 |
| **4. Mesurer le sentiment** | 3 mesures : finbert-tone, ProsusAI, ProsusAI ajusté (masquage des tickers, découpage temporel). Validation par les étiquettes des auteurs (AUC 0,62 → 0,89) | Chapitres 4 et 8 |
| **5. Chronologie de l'information** | Filtration ; fenêtres A/B/C ; coupure à 4h00 ; part du pré-marché (79 %) | Chapitre 1.6 + chapitre 5 |
| **6. Prévisibilité** | M1 (gap) et M2 (séance) ; validation glissante ; placebo ; contrôle positif et puissance | Chapitre 6 |
| **7. Une meilleure mesure aide-t-elle ?** | **Cœur de l'article.** Décomposition en 2 étapes (+0,062 significatif, puis +0,004 non détectable) ; référence « opinion déclarée » avec son intervalle de confiance | Chapitre 8 |
| **8. Valeur économique** | Lag 0 contre lag 1 ; coûts ; seuil de rentabilité ; délais 2 à 5 jours | Chapitre 7 + chapitre 8 |
| **9. Application au risque** (courte) | VaR du gap (Kupiec, Christoffersen) | Chapitre 6.8 |
| **10. Robustesse** | Par titre, par régime, titre jamais vu, cible « gap excédentaire » | Chapitres 5-6 |
| **11. Conclusion** | 3 messages + limites + pistes | Conclusion générale |
| **Annexes** | Détails du fine-tuning ; journal des accès au test ; hyperparamètres ; disponibilité du code | Chapitre 8, `JOURNAL_TEST.txt` |

**Ce qu'on retire par rapport au mémoire :**
- la méthode Scrum et les « sprints » ;
- VADER et TextBlob ;
- les 8 pages de théorie (Black-Scholes, Itô) : une demi-page sur la filtration suffit ;
- les explications de base (qu'est-ce que BERT, qu'est-ce qu'une AUC).

---

## 4. Ce qu'il faut faire AVANT de soumettre

| Priorité | Travail | Pourquoi un relecteur le demandera |
|---|---|---|
| 1 | **Cross-fitting temporel du modèle ajusté**, puis validation glissante complète 2020-2022 avec les 3 mesures | Aujourd'hui, la comparaison des 3 modèles repose sur 62 jours de test seulement. C'est la critique n°1 attendue. |
| 2 | IC de l'écart à la référence « opinion déclarée » (cellule 6b ajoutée) | Sans IC, « 91 % » n'est pas une preuve. |
| 3 | Spécifications A et C × 3 mesures | Montre si une meilleure mesure renforce surtout la partie contaminée (pré-marché). |
| 4 | Test d'une exécution à 4h00 (pré-marché) avec coûts réalistes | Sinon un relecteur dira : « vous avez testé la mauvaise stratégie ». |
| 5 | Déclarer les 3 accès au test | Transparence (déjà fait dans le mémoire). |
| 6 | Mettre le code (et les identifiants des messages) sur GitHub/Zenodo | Beaucoup de revues demandent une déclaration de disponibilité des données. |

---

## 5. Les trois façons de publier « gratuitement »

| Modèle | Qui paie ? | Pour vous |
|---|---|---|
| **Revue par abonnement (ou « hybride »)**, en choisissant la voie « abonnement » | Les bibliothèques | **Publication gratuite.** Attention : certaines revues font payer des **frais de soumission** (100-200 $), même en cas de refus. |
| **Accès ouvert « diamant »** | Une université ou une association | **Gratuit pour tout le monde.** Revues souvent moins connues. |
| **Accès ouvert « gold »** | L'auteur (APC de 1 500 à 4 000 $) | **À éviter** sans financement. |

**Règle simple :** dans une revue hybride, on ne coche **pas** l'option « open access » après acceptation. L'article est publié sans frais, et vous pouvez quand même déposer gratuitement votre version auteur sur SSRN/arXiv (selon la politique de la revue).

**Attention aux revues prédatrices** (« publication en 2 semaines », « Q1 garanti », APC bas) : vérifiez toujours que la revue est indexée dans Scopus ou Web of Science, et pour une revue en accès ouvert, qu'elle est dans le DOAJ.

---

## 6. Revues et conférences adaptées

Les frais ci-dessous ont été vérifiés sur les pages des revues ou d'agrégateurs en décembre 2026. **Revérifiez juste avant de soumettre**, les politiques changent (par exemple, le *Journal of Behavioral Finance* a introduit des frais en octobre 2026).

### 6.1 Revues de finance

| Revue | Éditeur | Frais de soumission | Publication (voie abonnement) | Adéquation | Niveau |
|---|---|---|---|---|---|
| **Journal of Forecasting** | Wiley | **Aucun** | **Gratuite** (APC 3 750 $ seulement si accès ouvert) | Très bonne : prévision du gap, VaR | Moyen (taux d'acceptation 12 %) |
| **Digital Finance** | Springer | Non indiqué : **à vérifier** | Gratuite (revue hybride) | Très bonne : machine learning, sentiment (a publié Renault 2020 sur 1 million de messages) | Moyen |
| **Review of Behavioral Finance** | Emerald | **Aucun** | **Gratuite** | Bonne : finance comportementale | Moyen |
| **Finance Research Letters** | Elsevier | 200 $ | Gratuite | Très bonne, format court (lettre) | Bon (Q1) |
| **Journal of Behavioral and Experimental Finance** | Elsevier | 140 $ | Gratuite | Bonne | Bon |
| **Journal of Behavioral Finance** | Taylor & Francis | 100 $ (depuis octobre 2026) | Gratuite | Bonne | Moyen |
| **International Review of Financial Analysis** | Elsevier | 175 $ | Gratuite | Bonne | Élevé (difficile) |

### 6.2 Revues en accès ouvert sans aucun frais (diamant)

| Revue | Frais | Remarque |
|---|---|---|
| **Journal of Banking and Financial Economics** (Université de Varsovie) | **Aucun** (ni soumission, ni publication) | Diamant, licence CC BY, double aveugle. Visibilité plus modeste. |
| **Financial Innovation** (SpringerOpen) | **À vérifier** | Informations contradictoires : une ancienne page disait les frais couverts par l'université SWUFE, la page actuelle de Springer indique un APC de 1 750 $. Écrire à la revue avant de soumettre. |

### 6.3 Conférences et ateliers en NLP financier (pour la partie fine-tuning)

| Atelier | Format | Frais | Remarque |
|---|---|---|---|
| **FinNLP** (atelier de l'ACL SIG-FinTech, avec EMNLP) | Article long de 8 pages | Pas de frais de publication, mais **inscription à la conférence obligatoire** pour présenter | Publié dans l'ACL Anthology. Échéance 2026 passée (11 août 2026) : viser l'édition 2027. |
| **FNP** (Financial Narrative Processing, avec LREC) | Long 8 pages / court 4 pages | Même principe (inscription) | **Accepte explicitement les résultats négatifs**, ce qui convient à « le fine-tuning n'aide pas à prévoir le gap ». |

### 6.4 Prépublication (gratuite, à faire en premier)

- **SSRN** (lu par les financiers) et **arXiv**, catégorie q-fin.ST (statistical finance) : gratuits, immédiats, et ils vous donnent une date de priorité sur l'idée.

---

## 7. Stratégie recommandée

1. **Terminer le cross-fitting** (priorité 1 du §4) : sans cela, le cœur de l'article (section 7) repose sur 62 jours.
2. **Déposer la prépublication** sur SSRN et arXiv (gratuit).
3. **Première soumission** : *Journal of Forecasting* (gratuit, sans frais de soumission, bonne adéquation). Si vous avez un budget de 200 $ : *Finance Research Letters*, en version courte.
4. **En parallèle**, la partie fine-tuning (masquage des tickers, référence « opinion déclarée ») peut devenir un **article d'atelier** pour FinNLP 2027 ou FNP. Ce n'est pas la même contribution : l'article de finance porte sur le marché, l'atelier sur la mesure. Ne pas publier deux fois les mêmes résultats sans le déclarer.
5. **Solutions de repli gratuites** : *Review of Behavioral Finance*, *Digital Finance*, *Journal of Banking and Financial Economics*.

**Conseil pratique :** demandez à votre encadrante (Amel Hedhli) d'être co-autrice. Cela aide beaucoup pour une première soumission, et l'Institut du Risque et de l'Assurance (Le Mans) a peut-être un accord avec Elsevier, Wiley ou Springer qui couvre l'accès ouvert : posez la question à la bibliothèque universitaire.
