"""Variables de modélisation : copie exacte de la logique du notebook 05 (cellules 7, 9, 11, 13 et 15).

Utilisé par le notebook 11 pour construire, à partir d'un panel de sentiment
(notebook 10), le même jeu de variables que DATASET_MODELISATION_2020_2022.csv.
La cellule de contrôle du notebook 11 vérifie que, appliqué au panel actuel du
mémoire, ce code redonne exactement le fichier du notebook 05.
"""
import numpy as np
import pandas as pd

# --- Notebook 05, cellule 7 : normalisation intra-ticker ---
FENETRE_Z = 60      # ~3 mois de bourse
MIN_OBS = 20        # au moins 1 mois avant de produire une valeur


def zscore_glissant(s, fenetre=FENETRE_Z, minp=MIN_OBS):
    """z-score causal : n'utilise QUE le passé strict (d'où le .shift(1))."""
    mu = s.rolling(fenetre, min_periods=minp).mean().shift(1)
    sd = s.rolling(fenetre, min_periods=minp).std().shift(1)
    return (s - mu) / sd.replace(0, np.nan)


def rang_glissant(s, fenetre=252, minp=60):
    """Rang percentile du jour J parmi les `fenetre` jours précédents (0 à 1)."""
    return s.rolling(fenetre, min_periods=minp).apply(
        lambda w: (w[:-1] < w[-1]).mean(), raw=True)


# Spécification A (stricte) du notebook 05 : fenêtres fermées avant 4 h, aucun marché ouvert
A_NORMALISER = ["mu_night_safe", "sd_night_safe", "nlog_night_safe", "nabn_night_safe",
                "pos_night_safe", "neg_night_safe", "dmu_safe", "mu_safe_ma3",
                "mu_overnight", "sd_overnight"]
A_RANG = ["mu_night_safe", "nabn_night_safe"]

# --- Notebook 05, cellule 13 : découpage ---
FIN_TRAIN = pd.Timestamp("2021-06-30")
FIN_VALID = pd.Timestamp("2021-11-30")
PURGE_JOURS = 5


def assigner_bloc(d):
    if d <= FIN_TRAIN:                                    return "train"
    if d <= FIN_TRAIN + pd.Timedelta(days=PURGE_JOURS):   return "purge_1"
    if d <= FIN_VALID:                                    return "valid"
    if d <= FIN_VALID + pd.Timedelta(days=PURGE_JOURS):   return "purge_2"
    return "test"


def jeux_comparaison(dossier, versions=("origine", "ft")):
    """Charge les panels du notebook 10 et construit le jeu de modélisation de chaque version.

    Les variables d'ATTENTION (n_, nlog_, nabn_, disp_) ne dépendent pas du modèle NLP :
    celles du panel 'origine' sont recopiées dans les autres versions, pour que seul le
    SENTIMENT diffère (avant avril 2021 le panel 'ft' n'a pas de tweets notés).
    """
    import os
    panels = {v: pd.read_csv(os.path.join(dossier, f"panel_{v}.csv")).sort_values(["Ticker", "Date"]).reset_index(drop=True)
              for v in versions}
    ref = panels[versions[0]]
    attention = [c for c in ref.columns if c.startswith(("n_", "nlog_", "nabn_", "disp_"))]
    for v in versions[1:]:
        assert (panels[v]["Date"].values == ref["Date"].values).all()
        panels[v][attention] = ref[attention].values
    return {v: construire_features(p) for v, p in panels.items()}


def construire_features(panel):
    """Panel (notebook 10) -> jeu de modélisation (logique du notebook 05)."""
    df = panel.drop(columns=["bloc"], errors="ignore").copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

    # Cellule 7 : z-scores et rangs glissants, par action
    for col in A_NORMALISER:
        df[f"z_{col}"] = df.groupby("Ticker")[col].transform(zscore_glissant)
    for col in A_RANG:
        df[f"rk_{col}"] = df.groupby("Ticker")[col].transform(rang_glissant)

    # Cellule 9 : contrôles de marché (ne dépendent pas du sentiment)
    g = df.groupby("Ticker")
    df["ret_oc_lag1"] = g["ret_oc"].shift(1)
    df["gap_lag1"] = g["gap"].shift(1)
    df["gap_lag2"] = g["gap"].shift(2)
    df["vol_20"] = g["ret_cc"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).std())
    df["amplitude"] = (df["High"] - df["Low"]) / df["Open"]
    df["ampl_lag1"] = g["amplitude"].shift(1)
    df["ampl_ma5"] = g["amplitude"].transform(lambda s: s.shift(1).rolling(5, min_periods=3).mean())
    df["vol_dollar"] = df["Volume"] * df["Close"]
    df["vol_dollar_l1"] = g["vol_dollar"].shift(1)
    df["vol_dollar_z"] = df.groupby("Ticker")["vol_dollar_l1"].transform(
        lambda s: (s - s.rolling(60, min_periods=20).mean()) / s.rolling(60, min_periods=20).std())
    df["dow"] = df["Date"].dt.dayofweek

    # Cellule 13 : blocs
    df["bloc"] = df["Date"].apply(assigner_bloc)
    return df
