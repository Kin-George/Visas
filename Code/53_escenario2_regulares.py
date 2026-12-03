"""Visa-R / 53: escenario 2 (Visa R gratis desde 2027) solo con los venezolanos regulares, con datos reales 2019-2025.
Historia (t42, t43): gasto de los venezolanos regulares en firme (Migración Colombia x gasto por regular de GEIH y cuentas
nacionales), USD de cada año.
Escenario 2026-2036 (precios de 2025): regulares = 86.413 con otro estatus + titulares de PPT mientras el PPT esté vigente
+ quienes obtienen la Visa R (80 % de los titulares de PPT que quieren quedarse, 89,6 %, según cumplen 5 años con PPT).
Con Visa R gastan 8,8 % más (Code/35). En mayo de 2031 vence el PPT: quien no tiene visa deja de ser regular (7/12 de 2031).
Salida: Outputs/Figures/pr37_escenario2_regulares.png"""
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

t42 = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv")
t43 = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv")
YH, GH, NH = t42.anio.values, t43.venezolanos_regulares_USD_M.values, t42.regulares.values
REG0, PPT, BONO, BASE = NH[-1], 1_947_552, 0.0883, 8_440
OTROS = REG0 - PPT
c_r = GH[-1] / REG0
YP = np.arange(2026, 2037)
ELIG = {2027: 0.8118, 2028: 0.9634, 2029: 0.9956}
vis = np.array([BASE if y < 2027 else 0.80 * 0.896 * PPT * ELIG.get(y, 1.0) for y in YP])
f = np.array([1.0 if y < 2031 else (7 / 12 if y == 2031 else 0.0) for y in YP])
GP = c_r * (REG0 + vis * BONO)          # con la Visa R gratis siguen regulares; quienes la obtienen gastan 8,8 % más
HOY = GH[-1]
sube = GP[-1] - HOY
print("hoy", round(HOY), "2036", round(GP[-1]), "sube", round(sube))

Y = np.r_[YH, YP]
fig, ax = plt.subplots(figsize=(10.6, 6.2)); fig.subplots_adjust(left=0.1, right=0.97, top=0.8, bottom=0.12)
ax.fill_between(YP, HOY, GP, color=BLUE, alpha=0.18, lw=0, zorder=1)
ax.hlines(HOY, 2025, 2036.3, color=GRAY, lw=1, ls=":", zorder=2)
ax.plot(YH, GH, color=HIST, lw=3.4, marker="o", ms=5.5, zorder=4)
ax.plot(np.r_[2025, YP], np.r_[HOY, GP], color=BLUE, lw=3.4, marker="o", ms=5.5, zorder=4)
for x_, v in zip(YH, GH):
    ax.text(x_ - (0.12 if x_ in (2022, 2023, 2024) else 0), v + 350 if x_ != 2021 else v - 400, miles(v), ha="right" if x_ in (2022, 2023, 2024) else "center",
            va="bottom" if x_ != 2021 else "top", fontsize=10, fontweight="bold", color=HIST)
ax.text(2036, GP[-1] + 350, miles(GP[-1]), ha="center", va="bottom", fontsize=12, fontweight="bold", color=BLUE)
ax.axvline(2025.5, color="#b5bcc6", lw=0.8, zorder=1)
ax.text(2030.5, 12_400, f"Visa R gratis desde 2027: +{miles(sube)} al año," + NL + "con residencia permanente gastan 8,8 % más",
        fontsize=11, color=BLUE, ha="center", va="bottom", fontweight="bold")
ax.set_xticks(Y); ax.set_xticklabels([str(y) for y in Y], fontsize=9.5)
ax.set_xlim(2018.5, 2036.5); ax.set_ylim(0, 14_000); ax.set_yticks(range(0, 14_001, 2_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=10.5, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, f"Los venezolanos regulares ya gastan USD {miles(HOY)} millones al año en Colombia;" + NL +
         "con la Visa R gratis desde 2027, ese gasto se mantiene y crece",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.86, "Gasto de los venezolanos regulares en Colombia, millones de dólares al año. 2019-2025: datos reales; 2026-2036: escenario a precios de 2025.",
         fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.015, "Regulares: PPT, PEP, visa o cédula (Migración Colombia; 2021-2023 estimados; 2025 a junio). Escenario: con la Visa R gratis siguen regulares; el 80 % de quienes quieren quedarse obtiene la visa."
         + NL + "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Cancillería; Ibáñez et al. (2025), JEEA; De Arcangelis y Joxhe (2015).",
         fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr37_escenario2_regulares.png", dpi=250, facecolor="white"); plt.close(fig)
