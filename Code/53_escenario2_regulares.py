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
GP = c_r * (OTROS + vis * (1 + BONO) + (PPT - vis) * f)
NP = OTROS + vis + np.where(YP < 2031, PPT - vis, 0)
HOY = GH[-1]
sube = (GP - HOY)[(YP >= 2027) & (YP <= 2030)].max()
cae = HOY - GP[-1]
sin_visa = 100 * (PPT - vis[-1]) / REG0
print("hoy", round(HOY), "max", round(GP.max()), "2036", round(GP[-1]), "sube", round(sube), "cae", round(cae), "sin visa %", round(sin_visa, 1))

Y = np.r_[YH, YP]
fig, ax = plt.subplots(figsize=(10.6, 6.8)); fig.subplots_adjust(left=0.15, right=0.97, top=0.8, bottom=0.24)
ax.fill_between(YP, HOY, GP, where=GP >= HOY - 1, interpolate=True, color=BLUE, alpha=0.18, lw=0, zorder=1)
ax.fill_between(YP, HOY, GP, where=GP <= HOY + 1, interpolate=True, color=ORANGE, alpha=0.18, lw=0, zorder=1)
ax.hlines(HOY, 2025, 2036.3, color=GRAY, lw=1, ls=":", zorder=2)
ax.plot(YH, GH, color=HIST, lw=3.4, marker="o", ms=5.5, zorder=4)
ax.plot(np.r_[2025, YP], np.r_[HOY, GP], color=BLUE, lw=3.4, marker="o", ms=5.5, zorder=4)
for x_, v in zip(YH, GH):
    ax.text(x_ - (0.12 if x_ in (2022, 2023, 2024) else 0), v + 350 if x_ != 2021 else v - 400, miles(v), ha="right" if x_ in (2022, 2023, 2024) else "center",
            va="bottom" if x_ != 2021 else "top", fontsize=10, fontweight="bold", color=HIST)
ax.text(2036, GP[-1] - 400, miles(GP[-1]), ha="center", va="top", fontsize=12, fontweight="bold", color=BLUE)
ax.axvline(2025.5, color="#b5bcc6", lw=0.8, zorder=1)
ax.text(2022, 13_800, "Lo que ya gastaron (datos reales)", fontsize=10.5, color=HIST, ha="center", va="top", style="italic")
ax.text(2031, 13_800, "Escenario: Visa R gratis desde 2027", fontsize=10.5, color=BLUE, ha="center", va="top", style="italic")
ax.vlines(2031, 0, 12_600, color=GRAY, lw=0.8, ls="--", zorder=1)
ax.text(2031.1, 600, "Mayo de 2031:" + NL + "vence el PPT", fontsize=10, color=GRAY, va="bottom")
ax.text(2028.4, 12_150, f"+{miles(sube)} al año: con residencia" + NL + "permanente gastan 8,8 % más", fontsize=10.5, color=BLUE,
        ha="center", va="bottom", fontweight="bold")
ax.text(2033.8, 5_600, f"−{miles(cae)} frente a hoy: el {miles(sin_visa)} %" + NL + "no obtiene la visa y deja" + NL + "de ser regular",
        fontsize=10.5, color=ORANGE, ha="center", va="center", fontweight="bold")
ax.text(2018.9, 9_200, "Cancillería no recauda" + NL + "por la tarifa", fontsize=10.5, color=NAVY, va="center", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=NAVY, lw=0.8))
ax.set_xticks(Y); ax.set_xticklabels([str(y) for y in Y], fontsize=9.5)
ax.set_xlim(2018.5, 2036.5); ax.set_ylim(0, 14_000); ax.set_yticks(range(0, 14_001, 2_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=10.5, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
trans = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
ax.text(2018.4, -0.11, "Personas, en miles:", transform=trans, ha="right", va="center", fontsize=9, color=GRAY, style="italic")
filas = [("Con Visa R", ["–"] * (len(YH) - 1) + [miles(BASE / 1e3)] + [miles(v / 1e3) for v in vis], NAVY),
         ("Regulares", [miles(v / 1e3) for v in np.r_[NH, NP]], BLUE)]
for k_, (nom, row, c_) in enumerate(filas):
    yy = -0.165 - 0.06 * k_
    ax.text(2018.4, yy, nom, transform=trans, ha="right", va="center", fontsize=10, fontweight="bold", color=c_)
    for x_, txt in zip(Y, row):
        ax.text(x_, yy, txt, transform=trans, ha="center", va="center", fontsize=8.6, color=c_)
fig.text(0.03, 0.965, f"Los venezolanos regulares ya gastan USD {miles(HOY)} millones al año en Colombia;" + NL +
         "con la Visa R gratis desde 2027, la mayor parte de ese gasto se mantiene después de 2031",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.86, "Gasto de los venezolanos regulares en Colombia, millones de dólares al año. 2019-2025: datos reales; 2026-2036: escenario a precios de 2025.",
         fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.04, "Regulares: PPT, PEP, visa o cédula (Migración Colombia; 2021-2023 estimados; 2025 a junio). Visa R gratis: la obtiene el 80 % de los titulares de PPT que quieren quedarse."
         + NL + "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Cancillería; Ibáñez et al. (2025), JEEA; De Arcangelis y Joxhe (2015).",
         fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr37_escenario2_regulares.png", dpi=250, facecolor="white"); plt.close(fig)
