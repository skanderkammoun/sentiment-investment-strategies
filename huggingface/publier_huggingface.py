"""Publie le modèle SK-finbert-tweets-sentiment sur Hugging Face.

Ce qui est envoyé (rien d'autre) :
  - le modèle et le tokenizer de models/finbert_stocktwits/best/ (sans training_args.bin)
  - la fiche du modèle README.md (dans ce dossier)
  - nettoyage_finbert.py (le nettoyage des tweets, indispensable pour bien utiliser le modèle)
Aucun tweet, aucune donnée StockTwits n'est envoyé.

Avant la première fois :
  1. Créer un compte sur https://huggingface.co
  2. Créer une clé d'accès (Settings > Access Tokens > « Write »)
  3. Dans le terminal :  venv\\Scripts\\hf auth login   (coller la clé ; ne jamais la mettre dans un fichier)

Usage (depuis la racine du projet) :
  venv\\Scripts\\python huggingface\\publier_huggingface.py --utilisateur TON_NOM_HF --essai
      -> affiche seulement ce qui serait envoyé, n'envoie rien
  venv\\Scripts\\python huggingface\\publier_huggingface.py --utilisateur TON_NOM_HF --prive
      -> envoie en privé (visible par toi seul) pour vérifier la page
  venv\\Scripts\\python huggingface\\publier_huggingface.py --utilisateur TON_NOM_HF
      -> envoie en public
  venv\\Scripts\\python huggingface\\publier_huggingface.py --utilisateur TON_NOM_HF --tester
      -> télécharge le modèle depuis Hugging Face et le teste sur 3 tweets
"""
import argparse
import os
import shutil
import sys
import tempfile

NOM_MODELE = "SK-finbert-tweets-sentiment"
ICI = os.path.dirname(os.path.abspath(__file__))
PROJET = os.path.dirname(ICI)
DOSSIER_MODELE = os.path.join(PROJET, "models", "finbert_stocktwits", "best")
NETTOYAGE = os.path.join(PROJET, "src", "notebooks", "5_finbert_finetune", "nettoyage_finbert.py")
FICHE = os.path.join(ICI, "README.md")

FICHIERS_MODELE = ["config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
                   "special_tokens_map.json", "added_tokens.json", "vocab.txt"]

TWEETS_TEST = [
    ("$TSLA crushed earnings!!! 🚀🚀 to $1000", "bullish"),
    ("$AAPL loaded on puts before close, this is going down hard", "bearish"),
    ("$NVDA buying more on this dip, long term hold 💎🙌", "bullish"),
]


def preparer(dossier, depot):
    """Copie dans un dossier temporaire exactement ce qui sera publié."""
    for f in FICHIERS_MODELE:
        src = os.path.join(DOSSIER_MODELE, f)
        if not os.path.exists(src):
            sys.exit(f"Fichier manquant : {src}")
        shutil.copy2(src, dossier)
    shutil.copy2(NETTOYAGE, dossier)
    with open(FICHE, encoding="utf-8") as f:
        fiche = f.read().replace("USERNAME/SK-finbert-tweets-sentiment", depot)
    with open(os.path.join(dossier, "README.md"), "w", encoding="utf-8") as f:
        f.write(fiche)


def tester(depot):
    import importlib.util
    import torch
    from huggingface_hub import hf_hub_download
    from transformers import AutoTokenizer, AutoModelForSequenceClassification

    chemin = hf_hub_download(depot, "nettoyage_finbert.py")
    spec = importlib.util.spec_from_file_location("nettoyage_finbert", chemin)
    nettoyage = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nettoyage)

    tok = AutoTokenizer.from_pretrained(depot)
    modele = AutoModelForSequenceClassification.from_pretrained(depot).eval()
    textes = [nettoyage.nettoyer(t) for t, _ in TWEETS_TEST]
    enc = tok(textes, truncation=True, max_length=128, padding=True, return_tensors="pt")
    with torch.no_grad():
        p = torch.softmax(modele(**enc).logits, dim=-1)[:, 1]
    ok = 0
    for (t, attendu), pi in zip(TWEETS_TEST, p.tolist()):
        predit = "bullish" if pi >= 0.5 else "bearish"
        ok += predit == attendu
        print(f"P(bullish) = {pi:.3f} -> {predit:8s} (attendu : {attendu})  {t}")
    print(f"{ok}/{len(TWEETS_TEST)} corrects")


def main():
    ap = argparse.ArgumentParser(description="Publie SK-finbert-tweets-sentiment sur Hugging Face")
    ap.add_argument("--utilisateur", default="skander55", help="nom d'utilisateur Hugging Face (par défaut : skander55)")
    ap.add_argument("--essai", action="store_true", help="n'envoie rien, affiche ce qui serait envoyé")
    ap.add_argument("--prive", action="store_true", help="crée le dépôt en privé")
    ap.add_argument("--tester", action="store_true", help="teste le modèle déjà publié")
    args = ap.parse_args()
    depot = f"{args.utilisateur}/{NOM_MODELE}"

    if args.tester:
        tester(depot)
        return

    with tempfile.TemporaryDirectory() as dossier:
        preparer(dossier, depot)
        print(f"Dépôt : https://huggingface.co/{depot}  ({'privé' if args.prive else 'PUBLIC'})")
        print("Fichiers envoyés :")
        for f in sorted(os.listdir(dossier)):
            print(f"  {f:28s} {os.path.getsize(os.path.join(dossier, f)) / 1e6:8.2f} Mo")
        if args.essai:
            print("Mode essai : rien n'a été envoyé.")
            return

        from huggingface_hub import HfApi
        api = HfApi()
        try:
            print("Connecté en tant que :", api.whoami()["name"])
        except Exception:
            sys.exit("Pas connecté. Lance d'abord :  venv\\Scripts\\hf auth login")
        api.create_repo(depot, repo_type="model", private=args.prive, exist_ok=True)
        api.upload_folder(folder_path=dossier, repo_id=depot, repo_type="model",
                          commit_message="SK-finbert-tweets-sentiment : modèle, tokenizer, fiche et nettoyage")
        print(f"Terminé : https://huggingface.co/{depot}")


if __name__ == "__main__":
    main()
