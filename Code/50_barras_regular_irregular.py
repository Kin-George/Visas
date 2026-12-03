"""Visa-R / 50: gasto por persona al año de un venezolano regular frente a uno irregular, 2019-2025 (USD de cada año).
Gasto por regular: t42 (Code/42; GEIH y cuentas nacionales); un irregular gasta 1/1,48 de eso (Ibáñez et al., 2025, JEEA).
2019-2021: gasto por persona estimado. Salida: Outputs/Figures/pr34_regular_vs_irregular.png"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
BLUE, ORANGE, INK, GRAY, NAVY = "#2a79d6", "#eb6a35", "#222222", "#6b6b6b", "#1f3b5c"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 11, "text.color": INK})
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv")
Y = t.anio.values
R = t.consumo_por_regular_USD.values.astype(float)
I = R / 1.48
print(pd.DataFrame({"anio": Y, "regular": R.round(0), "irregular": I.round(0), "diferencia": (R - I).round(0)}).to_string(index=False))

fig, ax = plt.subplots(figsize=(10.4, 6.0)); fig.subplots_adjust(left=0.09, right=0.97, top=0.78, bottom=0.12)
x = np.arange(len(Y)); w = 0.38
ax.bar(x - w / 2, R, w, color=BLUE, zorder=2, label="Venezolano regular")
ax.bar(x + w / 2, I, w, color=ORANGE, zorder=2, label="Venezolano irregular")
for xi, r, i in zip(x, R, I):
    ax.text(xi - w / 2, r + 60, miles(r), ha="center", va="bottom", fontsize=10, fontweight="bold", color=BLUE)
    ax.text(xi + w / 2, i + 60, miles(i), ha="center", va="bottom", fontsize=10, fontweight="bold", color=ORANGE)
ax.set_xticks(x); ax.set_xticklabels([str(y) for y in Y], fontsize=11.5)
ax.set_ylim(0, 6_000); ax.set_yticks(range(0, 6_001, 1_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Dólares por persona al año", fontsize=11, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
ax.legend(loc="upper left", frameon=False, fontsize=11.5, ncol=2)
fig.text(0.03, 0.965, "Cada año, un venezolano regular gasta en Colombia 48 % más que uno irregular:" + NL +
         f"en 2025, USD {miles(R[-1])} frente a USD {miles(I[-1])} por persona", fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.86, "Gasto promedio por persona al año en Colombia, dólares de cada año.", fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, "Regular: PPT, PEP, visa o cédula. Gasto por persona: DANE (GEIH y cuentas nacionales), incluye niños; 2019-2021 estimado. Con permiso gastan 48 % más"
         + " (Ibáñez et al., 2025, Journal of the European Economic Association).", fontsize=7.8, color=GRAY, ha="left")
fig.savefig(FIG / "pr34_regular_vs_irregular.png", dpi=250, facecolor="white"); plt.close(fig)
