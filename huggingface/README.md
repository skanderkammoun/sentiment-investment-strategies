---
language: en
license: apache-2.0
library_name: transformers
pipeline_tag: text-classification
base_model: ProsusAI/finbert
tags:
  - finbert
  - finance
  - sentiment-analysis
  - stocktwits
  - tweets
  - stock-market
metrics:
  - roc_auc
  - accuracy
  - f1
  - precision
  - recall
model-index:
  - name: SK-finbert-tweets-sentiment
    results:
      - task:
          type: text-classification
          name: Bullish / bearish sentiment of stock tweets
        dataset:
          type: stocktwits
          name: StockTwits messages (AAPL, AMZN, META/FB, NVDA, TSLA), Dec 2021 – Mar 2022
        metrics:
          - type: roc_auc
            value: 0.892
          - type: accuracy
            value: 0.800
          - type: f1
            name: F1 macro
            value: 0.777
---

# SK-finbert-tweets-sentiment

**SK-finbert-tweets-sentiment** is a FinBERT model fine-tuned on **200,000 stock tweets** from StockTwits to tell whether a message is **bullish** (`positive`) or **bearish** (`negative`).

It starts from [ProsusAI/finbert](https://huggingface.co/ProsusAI/finbert), which was trained on news and financial reports, and adapts it to the short, informal language of investors on social media (slang, emojis, cashtags such as `$TSLA`).

The model was built by **Skander Kammoun** for a master's thesis in actuarial science and data science (ESPRIT, Tunis – Institut du Risque et de l'Assurance, Le Mans Université, 2025–2026): *"Stratégies d'investissement basées sur l'analyse de sentiment des réseaux sociaux"*.

## Results

Evaluated on **252,999 tweets** that the model never saw during training. They were posted later in time (6 December 2021 – 5 March 2022). The decision threshold is 0.5.

| Metric | SK-finbert-tweets-sentiment | ProsusAI/finbert (original) |
|---|---|---|
| **AUC** | **0.892** | 0.644 |
| Accuracy | 0.800 | – |
| Balanced accuracy | 0.802 | – |
| F1 macro | 0.777 | – |

Detail by class (test set, threshold 0.5):

| Class | Precision | Recall | F1 | Tweets |
|---|---|---|---|---|
| `negative` (bearish) | 0.627 | 0.805 | 0.705 | 75,027 |
| `positive` (bullish) | 0.907 | 0.798 | 0.849 | 177,972 |

The test set is unbalanced: 70% of the tweets are bullish. The precision for `negative` is therefore lower, even though the model finds 80% of bearish tweets.

Results by stock (test set):

| Stock | Tweets | AUC | Balanced accuracy | F1 macro |
|---|---|---|---|---|
| TSLA | 108,826 | 0.887 | 0.779 | 0.792 |
| AAPL | 43,536 | 0.899 | 0.788 | 0.800 |
| META (FB) | 37,261 | 0.873 | 0.760 | 0.764 |
| NVDA | 26,541 | 0.905 | 0.801 | 0.793 |
| AMZN | 25,163 | 0.901 | 0.789 | 0.801 |
| Several stocks | 11,672 | 0.902 | 0.790 | 0.796 |

## Training data

- **Source:** StockTwits messages about five US technology stocks (AAPL, AMZN, META/FB, NVDA, TSLA), from the public Kaggle dataset [StockTwits_2020_2022_Raw](https://www.kaggle.com/datasets/frankcaoyun/stocktwits-2020-2022-raw) by Frank Cao Yun.
- **Labels:** the "Bullish" or "Bearish" tag that the **authors themselves** attached to their message on StockTwits. No manual annotation.
- **Time-based split**, so the model is always tested on messages posted after the ones it learned from:

| Set | Period | Tweets | Bullish |
|---|---|---|---|
| Training | 1 Jan 2020 – 30 Jun 2021 | 200,000 (balanced) | 50% |
| Validation | 6 Jul 2021 – 30 Nov 2021 | 347,250 | 77% |
| Test | 6 Dec 2021 – 5 Mar 2022 | 252,999 | 70% |

- The 200,000 training tweets were sampled at 100,000 bullish and 100,000 bearish, with at most 500 tweets per author, so that a few very active users do not dominate.
- The tweets themselves are **not** distributed with this model.

## Text preparation

Each tweet is cleaned before it is given to the model. Use **exactly the same cleaning** for predictions. It is in the file `nettoyage_finbert.py` of this repository (function `nettoyer`; requires `emoji==2.16.0`).

- Cashtags and tickers (`$TSLA`, `AAPL`…) → special token `[TICKER]`
- Company, CEO and product names (Tesla, Elon Musk, iPhone…) → special token `[COMPANY]`
- Links → `url`, mentions → `@user`, `#` removed
- Emojis and emoticons → words (🚀 → `rocket`, `:)` → `smile`)
- Long repetitions shortened (`soooooo` → `sooo`, `!!!!!!` → `!!!`)

Masking the names forces the model to learn the **opinion** ("going to the moon", "dumping") rather than the stock being discussed. `[TICKER]` and `[COMPANY]` were added to the vocabulary (30,522 → 30,524 tokens).

## How to use

Quick start:

```python
from transformers import pipeline

classifier = pipeline("text-classification", model="USERNAME/SK-finbert-tweets-sentiment")
print(classifier("[TICKER] crushed earnings!!! rocket rocket to the moon"))
# [{'label': 'positive', 'score': ...}]   positive = bullish, negative = bearish
```

Recommended: apply the same cleaning as during training (cashtags → `[TICKER]`, emojis → words). It gives better results on raw tweets:

```python
import torch
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import importlib.util

repo = "USERNAME/SK-finbert-tweets-sentiment"

# Same cleaning as during training (pip install emoji==2.16.0)
chemin = hf_hub_download(repo, "nettoyage_finbert.py")
spec = importlib.util.spec_from_file_location("nettoyage_finbert", chemin)
nettoyage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nettoyage)

tokenizer = AutoTokenizer.from_pretrained(repo)
model = AutoModelForSequenceClassification.from_pretrained(repo).eval()

tweets = [
    "$TSLA crushed earnings!!! 🚀🚀 to $1000",
    "$AAPL loaded on puts before close, this is going down hard",
]
textes = [nettoyage.nettoyer(t) for t in tweets]
enc = tokenizer(textes, truncation=True, max_length=128, padding=True, return_tensors="pt")
with torch.no_grad():
    p_bullish = torch.softmax(model(**enc).logits, dim=-1)[:, 1]

for t, p in zip(tweets, p_bullish):
    print(f"{p:.3f}  {'bullish' if p >= 0.5 else 'bearish'}  {t}")
```

The model returns two probabilities: `negative` (bearish, label 0) and `positive` (bullish, label 1). A sentiment score between −1 and +1 can be obtained with `score = 2 × P(bullish) − 1`.

## Training procedure

| Setting | Value |
|---|---|
| Base model | ProsusAI/finbert (BERT-base, 109.5 M parameters) |
| Classification head | new, 2 classes (replaces the original 3-class head) |
| Loss | cross-entropy |
| Learning rate | 2e-5, 30 warm-up steps, then linear decay |
| Weight decay | 0.01 |
| Batch size | 32 |
| Epochs | 2 (12,500 steps), best checkpoint kept on validation AUC |
| Maximum length | 128 tokens (99% of tweets are shorter) |
| Precision | fp16 |
| Seed | 42 |
| Hardware | 1 × NVIDIA RTX 3070 Ti Laptop (8 GB), 53 minutes |

Best validation AUC (20,000 validation tweets): **0.905**.

## Limitations

- **English only**, social-media style. Trained on five large US technology stocks between 2020 and 2022. Results may be lower on other stocks, other periods or other platforms.
- **Two classes only:** every message is classified as bullish or bearish. There is no "neutral" class. A probability close to 0.5 means the model is unsure.
- The labels are the **authors' own opinions**. The model reads what investors think; it does **not** predict stock prices. It is not investment advice.
- The training data comes from StockTwits users. Their opinions can be biased (for example, mostly bullish), and the model can reproduce these biases.

## Citation

If you use this model, please cite:

```bibtex
@mastersthesis{kammoun2026skfinbert,
  author = {Kammoun, Skander},
  title  = {Stratégies d'investissement basées sur l'analyse de sentiment des réseaux sociaux},
  school = {ESPRIT (Tunis) et Institut du Risque et de l'Assurance, Le Mans Université},
  year   = {2026},
  note   = {Model: SK-finbert-tweets-sentiment}
}
```

Base model: Araci, D. (2019). *FinBERT: Financial Sentiment Analysis with Pre-trained Language Models*. arXiv:1908.10063.

Data: Cao Yun, F. (2022). *StockTwits_2020_2022_Raw*. Kaggle dataset.
