"""Figures du chapitre 7 du mémoire (rendement net selon le coût, coût de rentabilité nulle).

Elles sont recalculées à partir des résultats exportés par le notebook
4_backtest/09_Backtest_Strategies_Lag1.ipynb (décalage d'un jour, FinBERT de base).
Le rendement moyen d'une stratégie diminue linéairement avec le coût :
    r(c) = r(0) - c x rotation quotidienne,
donc deux niveaux de coût (5 et 10 bp) suffisent à tracer la droite exacte.

Usage : python figures_memoire_ch7.py
Sortie : memoire/redaction/media/08_fig_rendement_vs_cout.png et 08_fig_breakeven.png
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PROJET = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.path.join(PROJET, "data", "processed")
SORTIE = os.path.join(PROJET, "memoire", "redaction", "media")
os.makedirs(SORTIE, exist_ok=True)

NOMS = {
    "long_only_055": "Achat seul, p > 0,55",
    "long_only_extreme": "Achat seul, p > 0,60",
    "extreme_ls_060": "Achat–vente extrême (0,60 / 0,40)",
    "proportional_ls": "Achat–vente proportionnelle",
    "risk_scaled_ls": "Achat–vente ajustée au risque",
}
COULEURS = ["#2a78d6", "#e8663a", "#1aa67a", "#eaa000", "#e57aa6"]

strat = pd.read_csv(os.path.join(DATA, "BACKTEST_STRATEGIES_LAG1_RESULTS.csv"))
bh = pd.read_csv(os.path.join(DATA, "BACKTEST_BENCHMARKS_RESULTS.csv"))
spy = pd.read_csv(os.path.join(DATA, "BACKTEST_SPY_BENCHMARK_RESULTS.csv"))

couts = np.linspace(0, 20, 201)
droites, breakeven = {}, {}
for s in NOMS:
    g = strat[strat["strategy"] == s].set_index("cost_bp")
    r5, r10 = g.loc[5, "mean_daily_pnl"], g.loc[10, "mean_daily_pnl"]
    pente = (r10 - r5) / 5            # variation du rendement quotidien par bp
    r0 = r5 - 5 * pente
    droites[s] = 252 * 100 * (r0 + pente * couts)
    breakeven[s] = -r0 / pente

def ref(df):
    g = df.set_index("cost_bp")["annual_return"] * 100
    return np.interp(couts, g.index.values, g.values)

plt.rcParams.update({"font.size": 11})

# ---- Figure 1 : rendement annualisé net selon le coût
fig, ax = plt.subplots(figsize=(10, 5.5))
for (s, nom), c in zip(NOMS.items(), COULEURS):
    ax.plot(couts, droites[s], color=c, lw=2.2, label=nom)
ax.plot(couts, ref(bh), "k--", lw=2.2, label="Buy & Hold équipondéré (gap)")
ax.plot(couts, ref(spy), ":", color="#555555", lw=2.2, label="SPY (gap)")
ax.axhline(0, color="black", lw=0.8)
ax.set_xlim(0, 20)
ax.set_xlabel("Coût de transaction (points de base par unité échangée)")
ax.set_ylabel("Rendement annualisé net (%)")
ax.set_title("Rendement net des stratégies au décalage d'un jour selon le coût de transaction",
             loc="left", fontweight="bold")
ax.grid(color="#e5e5e5")
for cote in ["top", "right"]:
    ax.spines[cote].set_visible(False)
ax.legend(loc="lower left", frameon=False, fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(SORTIE, "08_fig_rendement_vs_cout.png"), dpi=200)
plt.close(fig)

# ---- Figure 2 : coût de rentabilité nulle
ordre = sorted(NOMS, key=lambda s: breakeven[s])
fig, ax = plt.subplots(figsize=(10, 4.2))
y = np.arange(len(ordre))
ax.barh(y, [breakeven[s] for s in ordre], color="#2a78d6", height=0.55)
for yi, s in zip(y, ordre):
    ax.text(breakeven[s] + 0.2, yi, f"{breakeven[s]:.1f} bp".replace(".", ","),
            va="center", fontweight="bold")
ax.set_yticks(y)
ax.set_yticklabels([NOMS[s] for s in ordre])
for x in (5, 10, 20):
    ax.axvline(x, color="#666666", ls="--", lw=1.2)
    ax.text(x + 0.15, -0.75, f"{x} bp", color="#666666", fontsize=9)
ax.set_xlim(0, 22)
ax.set_ylim(-0.95, len(ordre) - 0.5)
ax.set_xlabel("Coût de transaction au-delà duquel le rendement moyen devient négatif (bp)")
ax.set_title("Coût de rentabilité nulle (break-even) de chaque stratégie",
             loc="left", fontweight="bold")
ax.grid(axis="x", color="#e5e5e5")
ax.set_axisbelow(True)
for cote in ["top", "right"]:
    ax.spines[cote].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(SORTIE, "08_fig_breakeven.png"), dpi=200)
plt.close(fig)

for s in ordre:
    print(f"{NOMS[s]:40s} break-even {breakeven[s]:5.1f} bp")
print("Figures écrites dans", SORTIE)
