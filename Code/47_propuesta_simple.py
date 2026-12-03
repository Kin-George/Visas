"""Visa-R / 47: propuesta simple, dos gráficos con una sola idea cada uno. Datos: t46 (Code/46).
pr31a: dos futuros del gasto de los migrantes venezolanos: con tarifa y con Visa R gratis (2019-2025 reales, luego escenario).
pr31b: lo que gana Cancillería con la tarifa (USD 21 M en cinco años) frente a lo que el país deja de recibir cada año
       desde 2032 si se cobra (diferencia entre los dos escenarios).
Salidas: Outputs/Figures/pr31a_dos_futuros.png y pr31b_cancilleria_vs_pais.png"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, ORANGE, INK, GRAY, HIST = "#1f3b5c", "#2a79d6", "#eb6a35", "#222222", "#6b6b6b", "#4a4f57"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 11, "text.color": INK})
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t = pd.read_csv(TAB / "t46_escenarios_con_historia.csv")
Y = t.anio.values; real = t.dato.values == "real"
T, C = t.gasto_con_tarifa_USD_M.values, t.gasto_tarifa_cero_USD_M.values
i25 = list(Y).index(2025)
REC = (5_984 + 7_450 + 8_916 + 10_382 + 11_848) * 464 / 1e6
DIF = C[-1] - T[-1]

# ======================= pr31a: dos futuros
fig, ax = plt.subplots(figsize=(10, 5.8)); fig.subplots_adjust(left=0.05, right=0.8, top=0.8, bottom=0.1)
ax.plot(Y[:i25 + 1], T[:i25 + 1], color=HIST, lw=3.6, zorder=4)
ax.plot(Y[i25:], C[i25:], color=BLUE, lw=3.6, zorder=4)
ax.plot(Y[i25:], T[i25:], color=ORANGE, lw=3.6, zorder=4)
ax.fill_between(Y[i25:], T[i25:], C[i25:], color=BLUE, alpha=0.12, lw=0)
ax.scatter([2025], [T[i25]], s=70, color=HIST, zorder=5)
ax.text(2025, T[i25] + 700, "Hoy", ha="center", va="bottom", fontsize=12, fontweight="bold", color=HIST)
ax.text(2022, 3200, "Lo que han" + NL + "gastado", ha="center", va="center", fontsize=12, color=HIST)
ax.text(2036.3, C[-1], "Visa R gratis", ha="left", va="center", fontsize=13, fontweight="bold", color=BLUE)
ax.text(2036.3, T[-1], "Visa R a USD 464", ha="left", va="center", fontsize=13, fontweight="bold", color=ORANGE)
ax.annotate("", xy=(2032.6, C[-1] - 150), xytext=(2032.6, T[-1] + 150), arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.3))
ax.text(2032.85, (C[-1] + T[-1]) / 2, f"USD {miles(DIF)} M" + NL + "menos cada año", ha="left", va="center", fontsize=12.5, fontweight="bold", color=NAVY)
ax.axvline(2031, color="#b5bcc6", lw=1, ls="--", zorder=1)
ax.text(2031.15, 15_200, "2031: vence el PPT", fontsize=11, color=GRAY, va="top")
ax.set_xlim(2018.6, 2036.2); ax.set_ylim(0, 16_000)
ax.set_xticks([2019, 2022, 2025, 2028, 2031, 2034, 2036]); ax.tick_params(axis="x", length=0, labelsize=11.5)
ax.set_yticks([])
for s_ in ["top", "right", "left"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999")
fig.text(0.03, 0.96, "Si la Visa R sigue costando USD 464, desde 2031 los migrantes venezolanos" + NL +
         "gastarán mucho menos en Colombia. Si es gratis, su gasto se mantiene", fontsize=15.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.845, "Gasto de los migrantes venezolanos en Colombia al año.", fontsize=11, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, "Fuente: cálculos propios con DANE, Migración Colombia, EPM y Cancillería; Ibáñez et al. (2025).", fontsize=8, color=GRAY, ha="left")
fig.savefig(FIG / "pr31a_dos_futuros.png", dpi=250, facecolor="white"); plt.close(fig)

# ======================= pr31b: Cancillería frente al país
fig, ax = plt.subplots(figsize=(10, 5.6)); fig.subplots_adjust(left=0.05, right=0.95, top=0.74, bottom=0.22)
ax.bar(0, REC, 0.5, color=ORANGE, zorder=2)
ax.bar(1, DIF, 0.5, color=BLUE, zorder=2)
ax.text(0, REC + 80, f"USD {miles(REC)} M", ha="center", va="bottom", fontsize=20, fontweight="bold", color=ORANGE)
ax.text(1, DIF + 80, f"USD {miles(DIF)} M", ha="center", va="bottom", fontsize=20, fontweight="bold", color=BLUE)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Lo que recibe Cancillería" + NL + "si cobra la visa (en total)",
                                           "Lo que el país deja de recibir" + NL + "si la cobra (cada año)"], fontsize=12.5)
ax.tick_params(axis="x", length=0); ax.set_yticks([]); ax.set_xlim(-0.6, 1.6); ax.set_ylim(0, DIF * 1.2)
for s_ in ["top", "right", "left"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999")
fig.text(0.03, 0.95, f"Cobrar la Visa R le deja a Cancillería USD {miles(REC)} millones en total;" + NL +
         f"al país le cuesta USD {miles(DIF)} millones en gasto de los migrantes cada año", fontsize=15.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.025, "Cancillería: visas que se pagarían con la tarifa en 2027-2031. País: diferencia en el gasto de los migrantes entre cobrar y no cobrar, desde 2032."
         + NL + "Fuente: cálculos propios con DANE, Migración Colombia, EPM y Cancillería; Ibáñez et al. (2025).", fontsize=8, color=GRAY, ha="left")
fig.savefig(FIG / "pr31b_cancilleria_vs_pais.png", dpi=250, facecolor="white"); plt.close(fig)
print("REC", round(REC, 1), "DIF", round(DIF), "veces/año", round(DIF / REC))
