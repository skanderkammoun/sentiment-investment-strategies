# État de l'art — bibliographie commentée (PFE sentiment & stratégies)

Principales références vérifiées en ligne (septembre 2026). Avant impression du mémoire, contrôler les pages exactes sur Google Scholar. Classement selon les 3 axes de la problématique : prédictivité, horizon, robustesse.

## Axe 1 — Prédictivité : le sentiment annonce-t-il les rendements ?

- **Antweiler, W. & Frank, M. Z. (2004).** Is All That Talk Just Noise? The Information Content of Internet Stock Message Boards. *Journal of Finance*, 59(3), 1259–1294.
  Messages de forums boursiers : effet sur les rendements statistiquement significatif mais économiquement faible ; le volume de messages aide à prédire la volatilité ; le désaccord est associé au volume échangé.
- **Sprenger, T. O., Tumasjan, A., Sandner, P. G. & Welpe, I. M. (2014).** Tweets and Trades: the Information Content of Stock Microblogs. *European Financial Management*, 20(5), 926–957.
  ~250 000 tweets : sentiment ↔ rendements, volume de messages ↔ volume échangé, désaccord ↔ volatilité.
- **Gu, C. & Kurov, A. (2020).** Informational role of social media: Evidence from Twitter sentiment. *Journal of Banking & Finance*, 121, 105969.
  Le sentiment Twitter par entreprise prédit les rendements sans retournement ultérieur ; environ un tiers de ce pouvoir vient d'informations nouvelles (analystes, résultats).
- **Kim, S.-H. & Kim, D. (2014).** Investor sentiment from internet message postings and the predictability of stock returns. *Journal of Economic Behavior & Organization*, 107(B), 708–729.
  32 millions de messages Yahoo! Finance (2005–2010, 91 firmes) : aucune prédiction des rendements ; c'est le sentiment qui suit les prix passés.
- **Cookson, J. A. & Niessner, M. (2020).** Why Don't We Agree? Evidence from a Social Network of Investors. *Journal of Finance*, 75(1).
  StockTwits : le désaccord entre investisseurs (informations différentes) génère fortement le volume échangé. Utile pour défendre la variable « désaccord » (écart-type du sentiment).

## Axe 2 — Horizon : à quel moment le signal agit-il ?

- **Berkman, H., Koch, P. D., Tuttle, L. & Zhang, Y. J. (2012).** Paying Attention: Overnight Returns and the Hidden Cost of Buying at the Open. *Journal of Financial and Quantitative Analysis*, 47(4), 715–741.
  Rendements de nuit positifs puis retournement en séance ; concentrés sur les titres qui attirent l'attention des particuliers ; prix d'ouverture gonflé.
- **Lou, D., Polk, C. & Skouras, S. (2019).** A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics*, 134(1), 192–213.
  Les primes de rendement de nuit et de séance obéissent à des logiques différentes (clientèles différentes).
- **Renault, T. (2017).** Intraday online investor sentiment and return patterns in the U.S. stock market. *Journal of Banking & Finance*, 84, 25–40.
  StockTwits : la variation du sentiment de la première demi-heure prédit le rendement de la dernière demi-heure (ETF S&P 500) ; effet porté par les investisseurs novices.

## Axe 3 — Robustesse : le signal survit-il au hors-échantillon et aux coûts ?

- **Bollen, J., Mao, H. & Zeng, X. (2011).** Twitter mood predicts the stock market. *Journal of Computational Science*, 2(1), 1–8.
- **Lachanski, M. & Pav, S. (2017).** Shy of the Character Limit: "Twitter Mood Predicts the Stock Market" Revisited. *Econ Journal Watch*, 14(3).
  La réplication ne retrouve pas l'effet hors de l'échantillon d'origine (cohérent avec du data snooping) ; le fonds Derwent Capital fondé sur cette idée a fermé début 2012.
- **Behrendt, S. & Schmidt, A. (2018).** The Twitter myth revisited: Intraday investor sentiment, Twitter activity and individual-level stock return volatility. *Journal of Banking & Finance*, 96, 355–367.
  Co-mouvements significatifs entre tweets et volatilité intrajournalière, mais d'ampleur économique négligeable ; pas d'amélioration des prévisions hors échantillon.
- **Audrino, F., Sigrist, F. & Ballinari, D. (2020).** The impact of sentiment and attention measures on stock market volatility. *International Journal of Forecasting*, 36(2), 334–357.
  Attention (Google, volume StockTwits) et sentiment améliorent significativement la prévision de volatilité, mais le gain économique est faible. Appui direct pour M3 et la VaR conditionnelle.
- **Lopez-Lira, A. & Tang, Y. (2026).** Can ChatGPT forecast stock price movements? Return predictability and large language models. *Journal of Financial Economics*, 184, 104335.
  Prédictibilité réelle à partir de titres d'actualité, mais qui s'érode : Sharpe annualisé de 6,54 (fin 2021) à 1,22 (début 2024), à mesure que les LLM se diffusent.

## Cadre théorique et méthode (déjà cités dans la présentation)

- Fama, E. F. (1970). Efficient Capital Markets: A Review of Theory and Empirical Work. *Journal of Finance*, 25(2), 383–417.
- Jensen, M. C. (1978). Some anomalous evidence regarding market efficiency. *Journal of Financial Economics*, 6(2–3), 95–101.
- Hutto, C. J. & Gilbert, E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text. *ICWSM*.
- Araci, D. (2019). FinBERT: Financial Sentiment Analysis with Pre-trained Language Models. arXiv:1908.10063.
- López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley.
- Lo, A. W. (2002). The Statistics of Sharpe Ratios. *Financial Analysts Journal*, 58(4), 36–52.

## Positionnement du mémoire (à dire à l'oral)

1. La littérature est partagée : prédiction trouvée (Sprenger, Gu & Kurov) ou non (Kim & Kim, réplication de Bollen). Le mémoire tranche en séparant la nuit (prévisible) de la séance (non prévisible).
2. Beaucoup d'études s'arrêtent à la significativité statistique. Le mémoire va jusqu'au test économique : décalage d'un jour, coûts de transaction, correction pour tests multiples. Le résultat rejoint Behrendt & Schmidt et Audrino et al. : réel mais économiquement faible.
3. Apport actuariel : utiliser l'attention nocturne dans un modèle de risque (VaR conditionnelle), dans la lignée d'Audrino et al. (2020).
