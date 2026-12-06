"""Construction du panel sentiment / marché, pour comparer plusieurs scores de sentiment.

REPRISE EXACTE du calcul du notebook 2_panel_eda/03_Construction_Panel_1.ipynb
(cellules 3, 9, 11, 14, 19, 21, 23, 25, 27, 29, 31, 34), sans les graphiques ni les textes.
Seul le SCORE de chaque message change d'une version à l'autre ; tout le reste
(fuseau horaire, calendrier, fenêtres, coupure à 4 h, agrégations, variables dérivées)
est identique. Le notebook 10 vérifie que la version « hybride » redonne exactement
le panel PANEL_SENTIMENT_WINDOWS_2020_2022_v2.csv.

Ne pas modifier ce fichier sans modifier aussi le notebook 03.
"""
import numpy as np
import pandas as pd

TICKERS = ["AAPL", "AMZN", "META", "NVDA", "TSLA"]
DEBUT, FIN = "2020-01-02", "2022-03-04"
TZ_MARCHE = "America/New_York"
HEURE_COUPURE = 4.0


def preparer_messages(msg, p_pos, p_neg, tz_source=None):
    """Cellules 3 et 9 du notebook 03.

    msg   : DataFrame du corpus (colonnes Ticker, Jour, Heure_decimale), index = position dans le fichier
    p_pos : probabilité « positive » de chaque ligne de msg (NaN = message sans score, écarté)
    p_neg : probabilité « négative » de chaque ligne de msg
    """
    m = pd.DataFrame({
        "Ticker": msg["Ticker"].astype(str).str.upper().str.lstrip("$").str.strip(),
        "jour_src": pd.to_datetime(msg["Jour"], errors="coerce").dt.tz_localize(None).dt.normalize(),
        "heure_src": pd.to_numeric(msg["Heure_decimale"], errors="coerce"),
        "p_pos": pd.to_numeric(pd.Series(p_pos, index=msg.index), errors="coerce"),
        "p_neg": pd.to_numeric(pd.Series(p_neg, index=msg.index), errors="coerce"),
    })
    m["score"] = m["p_pos"] - m["p_neg"]
    m["Ticker"] = m["Ticker"].replace({"FB": "META", "AAPL.": "AAPL"})

    m = m.dropna(subset=["jour_src", "heure_src", "score", "Ticker"])
    m = m[(m["heure_src"] >= 0) & (m["heure_src"] < 24)]
    m = m[m["Ticker"].isin(TICKERS)]

    m["ts_src"] = m["jour_src"] + pd.to_timedelta(np.round(m["heure_src"] * 3600), unit="s")
    m["idx_src"] = m.index
    m = m.sort_values("ts_src").reset_index(drop=True)

    # Cellule 7 : diagnostic du fuseau (part des messages entre 9 h et 16 h si NY, 13 h et 21 h si UTC)
    if tz_source is None:
        profil = m.groupby(m["heure_src"].astype(int)).size().reindex(range(24), fill_value=0)
        part_ny = profil.loc[9:15].sum() / profil.sum()
        part_utc = profil.loc[13:20].sum() / profil.sum()
        tz_source = TZ_MARCHE if part_ny > part_utc + 0.05 else "UTC"

    # Cellule 9 : conversion vers l'heure de New York
    if tz_source == TZ_MARCHE:
        m["ts_ny"] = m["ts_src"]
    else:
        m["ts_ny"] = (m["ts_src"].dt.tz_localize(tz_source, ambiguous="NaT", nonexistent="NaT")
                      .dt.tz_convert(TZ_MARCHE).dt.tz_localize(None))
        m = m.dropna(subset=["ts_ny"])
    m["date_ny"] = m["ts_ny"].dt.normalize()
    m["heure"] = m["ts_ny"].dt.hour + m["ts_ny"].dt.minute / 60
    return m, tz_source


def charger_prix(chemin_finance):
    """Cellule 11 : prix et calendrier de bourse."""
    fin = pd.read_csv(chemin_finance)
    fin["Date"] = pd.to_datetime(fin["Date"]).dt.tz_localize(None).dt.normalize()
    fin["Ticker"] = fin["Ticker"].astype(str).str.upper()
    fin = fin[fin["Ticker"].isin(TICKERS)].sort_values(["Ticker", "Date"]).reset_index(drop=True)
    calendrier = np.array(sorted(fin["Date"].unique()), dtype="datetime64[ns]")
    return fin, calendrier


def affecter_fenetres(m, CALENDRIER):
    """Cellule 14 : jour de bourse et fenêtre de chaque message."""
    d = m["date_ny"].values.astype("datetime64[ns]")
    apres_cloture = (m["heure"] >= 16.0).values
    i_gauche = np.searchsorted(CALENDRIER, d, side="left")
    i_droite = np.searchsorted(CALENDRIER, d, side="right")
    i_nuit = np.where(apres_cloture, i_droite, i_gauche)
    valide = i_nuit < len(CALENDRIER)

    m["jour_nuit"] = pd.NaT
    m.loc[valide, "jour_nuit"] = CALENDRIER[i_nuit[valide]]
    m["jour_nuit"] = pd.to_datetime(m["jour_nuit"])

    avant_minuit = m["date_ny"] < m["jour_nuit"]
    dans_pre = (m["date_ny"] == m["jour_nuit"]) & (m["heure"] < 9.5)
    m["fen_nuit"] = np.where(avant_minuit, "overnight", np.where(dans_pre, "pre", None))

    est_jour_bourse = np.isin(d, CALENDRIER)
    h = m["heure"].values
    m["fen_jour"] = np.where(~est_jour_bourse, None,
                     np.where(h < 9.5, "pre",
                     np.where(h < 10.0, "open30",
                     np.where(h < 16.0, "mkt", "post"))))

    _ouv = CALENDRIER + np.timedelta64(9 * 60 + 30, "m")
    _idx = np.searchsorted(_ouv, m["ts_ny"].values.astype("datetime64[ns]"), side="right")
    _ok = _idx < len(CALENDRIER)
    m["_date_cible"] = pd.NaT
    m.loc[_ok, "_date_cible"] = CALENDRIER[_idx[_ok]]
    m["h_rel"] = (m["ts_ny"] - m["_date_cible"]).dt.total_seconds() / 3600.0

    msk_nuit = m["fen_nuit"].notna()
    m["fen_nuit2"] = pd.Series(np.nan, index=m.index, dtype=object)   # colonne texte (évite un avertissement pandas)
    m.loc[msk_nuit & (m["h_rel"] <= HEURE_COUPURE), "fen_nuit2"] = "night_safe"
    m.loc[msk_nuit & (m["h_rel"] > HEURE_COUPURE), "fen_nuit2"] = "premkt"
    assert m["fen_nuit2"].notna().sum() == msk_nuit.sum()
    return m


def agreger(sous_ensemble, cle_jour, nom_fenetre):
    """Cellule 19 : 7 statistiques par (Ticker, jour)."""
    if len(sous_ensemble) == 0:
        return pd.DataFrame()
    g = (sous_ensemble.groupby(["Ticker", cle_jour])
         .agg(n=("score", "size"),
              mu=("score", "mean"),
              sd=("score", "std"),
              p10=("score", lambda s: s.quantile(0.10)),
              p90=("score", lambda s: s.quantile(0.90)),
              pos=("p_pos", "mean"),
              neg=("p_neg", "mean"))
         .reset_index()
         .rename(columns={cle_jour: "Date"}))
    g.columns = ["Ticker", "Date"] + [f"{c_}_{nom_fenetre}" for c_ in
                                      ["n", "mu", "sd", "p10", "p90", "pos", "neg"]]
    return g


def zscore_causal(s, fenetre=20, minp=20):
    mu = s.shift(1).rolling(fenetre, min_periods=minp).mean()
    sd = s.shift(1).rolling(fenetre, min_periods=minp).std()
    return (s - mu) / sd.replace(0, np.nan)


def construire_panel(m, fin, CALENDRIER):
    """Cellules 19 à 34 : agrégation, format large, variables de marché, attention, dérivées, cibles."""
    m = affecter_fenetres(m, CALENDRIER)

    blocs = {}
    blocs["overnight"] = agreger(m[m["fen_nuit"] == "overnight"], "jour_nuit", "overnight")
    blocs["pre"] = agreger(m[m["fen_nuit"] == "pre"], "jour_nuit", "pre")
    blocs["night_full"] = agreger(m[m["fen_nuit"].notna()], "jour_nuit", "night_full")
    blocs["night_safe"] = agreger(m[m["fen_nuit2"] == "night_safe"], "jour_nuit", "night_safe")
    blocs["premkt"] = agreger(m[m["fen_nuit2"] == "premkt"], "jour_nuit", "premkt")
    for f in ["open30", "mkt", "post"]:
        blocs[f] = agreger(m[m["fen_jour"] == f], "date_ny", f)

    # Cellule 21 : squelette action x jour de bourse
    cal = pd.Series(CALENDRIER, name="Date")
    cal = cal[(cal >= DEBUT) & (cal <= FIN)]
    panel = pd.MultiIndex.from_product([TICKERS, cal], names=["Ticker", "Date"]).to_frame(index=False)
    for nom, b in blocs.items():
        if len(b):
            panel = panel.merge(b, on=["Ticker", "Date"], how="left")
    for f in ["overnight", "pre", "night_full", "night_safe", "premkt", "open30", "mkt", "post"]:
        if f"n_{f}" in panel.columns:
            panel[f"n_{f}"] = panel[f"n_{f}"].fillna(0.0)

    # Cellule 23 : variables de marché
    fin = fin.sort_values(["Ticker", "Date"]).reset_index(drop=True)
    g = fin.groupby("Ticker")
    fin["prev_close"] = g["Close"].shift(1)
    fin["prev_volume"] = g["Volume"].shift(1)
    fin["gap"] = fin["Open"] / fin["prev_close"] - 1
    fin["ret_oc"] = fin["Close"] / fin["Open"] - 1
    fin["ret_cc"] = fin["Close"] / fin["prev_close"] - 1
    fin["prev_ret_cc"] = fin.groupby("Ticker")["ret_cc"].shift(1)
    fin["vol_20d"] = fin.groupby("Ticker")["ret_cc"].transform(
        lambda s: s.shift(1).rolling(20, min_periods=10).std())

    # Cellule 25 : fusion texte / marché
    COLS_FIN = ["Date", "Ticker", "Open", "High", "Low", "Close", "Volume",
                "prev_close", "gap", "ret_oc", "ret_cc", "prev_ret_cc", "prev_volume", "vol_20d"]
    pan = (fin[COLS_FIN].merge(panel, on=["Ticker", "Date"], how="left")
           .query("@DEBUT <= Date <= @FIN")
           .sort_values(["Ticker", "Date"]).reset_index(drop=True))

    # Cellule 27 : attention
    for f in ["night_full", "night_safe", "premkt", "open30", "mkt", "post"]:
        if f"n_{f}" not in pan.columns:
            continue
        pan[f"nlog_{f}"] = np.log1p(pan[f"n_{f}"])
        pan[f"nabn_{f}"] = pan[f"nlog_{f}"] - pan.groupby("Ticker")[f"nlog_{f}"].transform(
            lambda s: s.shift(1).rolling(20, min_periods=10).mean())
        if f"p90_{f}" in pan.columns:
            pan[f"disp_{f}"] = pan[f"p90_{f}"] - pan[f"p10_{f}"]

    # Cellule 29 : dérivées nocturnes
    gt = pan.groupby("Ticker")["mu_night_full"]
    pan["dmu_night"] = gt.diff()
    pan["mu_night_ma3"] = gt.transform(lambda s: s.rolling(3, min_periods=2).mean())
    pan["mu_night_z20"] = gt.transform(zscore_causal)
    _g = pan.sort_values(["Ticker", "Date"]).groupby("Ticker")
    pan["dmu_safe"] = pan["mu_night_safe"] - _g["mu_night_safe"].shift(1)
    pan["mu_safe_ma3"] = _g["mu_night_safe"].transform(lambda s: s.rolling(3, min_periods=2).mean())
    pan["mu_safe_z20"] = _g["mu_night_safe"].transform(
        lambda s: (s - s.rolling(20, min_periods=10).mean().shift(1))
                  / s.rolling(20, min_periods=10).std().shift(1))

    # Cellule 31 : décalages et cibles
    for f in ["mkt", "post"]:
        for stat in ["mu", "nlog", "sd"]:
            src = f"{stat}_{f}"
            if src in pan.columns:
                pan[f"{src}_lag1"] = pan.groupby("Ticker")[src].shift(1)
    for cible, source in [("y_gap", "gap"), ("y_oc", "ret_oc"), ("y_cc", "ret_cc")]:
        pan[cible] = (pan[source] > 0).astype("Int64")
        pan.loc[pan[source].isna(), cible] = pd.NA
    seuil = 15 / 10_000
    pan["y_gap_net"] = np.where(pan["gap"] > seuil, 1, np.where(pan["gap"] < -seuil, 0, np.nan))

    # Cellule 34 : ordre des colonnes
    ORDRE = (["Date", "Open", "High", "Low", "Close", "Volume", "Ticker", "prev_close",
              "gap", "ret_oc", "ret_cc", "prev_ret_cc", "prev_volume", "vol_20d"]
             + [f"{k}_{f}" for f in ["overnight", "pre", "night_full", "night_safe",
                                     "premkt", "open30", "mkt", "post"]
                for k in ["n", "mu", "sd", "p10", "p90", "pos", "neg"]]
             + [f"{k}_{f}" for f in ["night_full", "night_safe", "premkt", "open30", "mkt", "post"]
                for k in ["nlog", "nabn", "disp"]]
             + ["dmu_night", "mu_night_ma3", "mu_night_z20"]
             + ["dmu_safe", "mu_safe_ma3", "mu_safe_z20"]
             + [f"{k}_{f}_lag1" for f in ["mkt", "post"] for k in ["mu", "nlog", "sd"]]
             + ["y_gap", "y_oc", "y_cc", "y_gap_net"])
    ORDRE = [c_ for c_ in ORDRE if c_ in pan.columns]
    return pan[ORDRE].copy()
