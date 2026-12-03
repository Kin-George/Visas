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

# ======================= pr34b: gasto total de cada grupo (millones de USD), con personas
t43 = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv")
RT = t43.venezolanos_regulares_USD_M.values
IT = t43.venezolanos_todos_USD_M.values - RT
NR = t.regulares.values; NI = t.venezolanos_total.values - NR
print(pd.DataFrame({"anio": Y, "gasto_regulares": RT.round(0), "gasto_irregulares": IT.round(0), "regulares": NR, "irregulares": NI}).to_string(index=False))
fig, ax = plt.subplots(figsize=(10.4, 6.6)); fig.subplots_adjust(left=0.13, right=0.97, top=0.78, bottom=0.2)
ax.bar(x - w / 2, RT, w, color=BLUE, zorder=2, label="Venezolanos regulares")
ax.bar(x + w / 2, IT, w, color=ORANGE, zorder=2, label="Venezolanos irregulares")
for xi, r, i in zip(x, RT, IT):
    ax.text(xi - w / 2, r + 120, miles(r), ha="center", va="bottom", fontsize=10, fontweight="bold", color=BLUE)
    ax.text(xi + w / 2, i + 120, miles(i), ha="center", va="bottom", fontsize=10, fontweight="bold", color=ORANGE)
ax.set_xticks(x); ax.set_xticklabels([str(y) for y in Y], fontsize=11.5)
ax.set_ylim(0, 12_000); ax.set_yticks(range(0, 12_001, 2_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=11, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
ax.legend(loc="upper left", frameon=False, fontsize=11.5, ncol=2)
trans = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
ax.text(-0.55, -0.11, "Personas (miles):", transform=trans, ha="right", va="center", fontsize=9.5, color=GRAY, style="italic")
for k_, (nom, serie, c_) in enumerate([("Regulares", NR, BLUE), ("Irregulares", NI, ORANGE)]):
    yy = -0.16 - 0.055 * k_
    ax.text(-0.55, yy, nom, transform=trans, ha="right", va="center", fontsize=10, fontweight="bold", color=c_)
    for xi, v in zip(x, serie):
        ax.text(xi, yy, miles(v / 1e3), transform=trans, ha="center", va="center", fontsize=10, color=c_)
fig.text(0.03, 0.965, f"Con la regularización, el gasto de los venezolanos regulares pasó de USD {miles(RT[0])} millones" + NL +
         f"en 2019 a USD {miles(RT[-1])} millones en 2025; el de los irregulares casi no cambió", fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.86, "Gasto total en Colombia de cada grupo, millones de dólares de cada año.", fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, "Personas: Migración Colombia (regulares: PPT, PEP, visa o cédula; 2021-2023 estimados; 2025 a junio). Gasto: DANE (GEIH y cuentas nacionales); un regular gasta"
         + " 48 % más (Ibáñez et al., 2025, JEEA).", fontsize=7.8, color=GRAY, ha="left")
fig.savefig(FIG / "pr34b_gasto_total_regular_irregular.png", dpi=250, facecolor="white"); plt.close(fig)
