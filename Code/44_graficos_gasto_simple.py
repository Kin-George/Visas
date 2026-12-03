"""Visa-R / 44: versiones para público no economista.
pr27a: "de cada 100 dólares": parte de los venezolanos regulares en el gasto de los hogares de 2025 (3) frente a su parte en
       el gasto nuevo entre 2019 y 2025 (6,5). Cuadrículas de 100 cuadros. Datos: t43 (Code/43).
pr27b: gasto por persona al mes en 2025: venezolano regular frente a si fuera irregular (1/1,48; Ibáñez et al., 2025, JEEA).
       Datos: t42 (Code/42): consumo por regular = GEIH + cuentas nacionales; regulares de Migración Colombia.
Salidas: Outputs/Figures/pr27a_de_cada_100_dolares.png y pr27b_gasto_por_persona_mes.png"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, ORANGE, INK, GRAY, LGRAY = "#1f3b5c", "#2a79d6", "#eb6a35", "#222222", "#6b6b6b", "#dfe3e8"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10, "text.color": INK})
pc = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t43 = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv").set_index("anio")
t42 = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv").set_index("anio")
peso = 100 * t43.loc[2025, "venezolanos_regulares_USD_M"] / t43.loc[2025, "hogares_USD_M"]
aum = 100 * (t43.loc[2025, "venezolanos_regulares_USD_M"] - t43.loc[2019, "venezolanos_regulares_USD_M"]) / \
      (t43.loc[2025, "hogares_USD_M"] - t43.loc[2019, "hogares_USD_M"])
print("peso", round(peso, 2), "aumento", round(aum, 2))

# ======================= pr27a: dos cuadrículas de 100 dólares
fig = plt.figure(figsize=(9.6, 5.8))


def cuadricula(ax, n_azul, titulo, cifra, sub):
    k = 0
    for fila in range(10):
        for col in range(10):
            x, y = col, 9 - fila
            frac = min(max(n_azul - k, 0), 1)
            ax.add_patch(Rectangle((x + 0.06, y + 0.06), 0.88, 0.88, facecolor=LGRAY, edgecolor="none"))
            if frac > 0:
                ax.add_patch(Rectangle((x + 0.06, y + 0.06), 0.88 * frac, 0.88, facecolor=BLUE, edgecolor="none"))
            k += 1
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.text(0, 11.9, titulo, ha="left", va="bottom", fontsize=12, fontweight="bold", color=INK)
    ax.text(0, 10.25, cifra[0], ha="left", va="bottom", fontsize=26, fontweight="bold", color=BLUE)
    ax.text(cifra[2], 10.4, cifra[1], ha="left", va="bottom", fontsize=13, fontweight="bold", color=BLUE)
    ax.text(0, -0.5, sub, ha="left", va="top", fontsize=10, color=GRAY)


a1 = fig.add_axes([0.06, 0.13, 0.38, 0.5]); a2 = fig.add_axes([0.56, 0.13, 0.38, 0.5])
cuadricula(a1, peso, "De cada 100 dólares que gastan" + NL + "los hogares en Colombia (2025)",
           (pc(peso, 0), "los gasta un venezolano regular", 1.0), "Cada cuadro es un dólar.")
cuadricula(a2, aum, "De cada 100 dólares de gasto nuevo" + NL + "entre 2019 y 2025",
           (pc(aum, 1), "los puso un venezolano regular", 1.8), "Lo que creció el gasto de los hogares en esos seis años.")
fig.text(0.03, 0.965, "Los venezolanos regulares hacen 3 de cada 100 dólares de las compras de los hogares," + NL +
         f"pero pusieron {pc(aum, 1)} de cada 100 dólares de lo que esas compras crecieron desde 2019",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.035, "Regulares: con PPT, PEP, visa o cédula de extranjería, según Migración Colombia. Gasto de los hogares: DANE, cuentas nacionales;"
         + " gasto de los venezolanos: GEIH. Dólares de cada año.", fontsize=7.4, color=GRAY, ha="left")
fig.text(0.03, 0.014, "Fuente: cálculos propios con DANE, EPM VIII-2025, Migración Colombia y Banco de la República.", fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr27a_de_cada_100_dolares.png", dpi=250, facecolor="white"); plt.close(fig)

# ======================= pr27b: gasto por persona al mes, regular frente a irregular
c_reg_mes = t42.loc[2025, "consumo_por_regular_millones_COP"] * 1e6 / 12
c_irr_mes = c_reg_mes / 1.48
dif_mes = c_reg_mes - c_irr_mes
n_reg = t42.loc[2025, "regulares"]
tot_bill = dif_mes * 12 * n_reg / 1e12
print("mes", round(c_reg_mes), round(c_irr_mes), round(dif_mes), "total billones", round(tot_bill, 1))
fig, ax = plt.subplots(figsize=(9.6, 5.4)); fig.subplots_adjust(left=0.08, right=0.95, top=0.72, bottom=0.13)
xs = [0, 1]
ax.bar(0, c_reg_mes / 1e3, 0.52, color=BLUE, zorder=2)
ax.bar(1, c_irr_mes / 1e3, 0.52, color=ORANGE, zorder=2)
ax.bar(1, dif_mes / 1e3, 0.52, bottom=c_irr_mes / 1e3, facecolor="white", edgecolor=ORANGE, hatch="///", lw=1.2, zorder=2)
ax.text(0, c_reg_mes / 1e3 + 40, f"${pc(c_reg_mes / 1e6, 2)} millones", ha="center", va="bottom", fontsize=17, fontweight="bold", color=BLUE)
ax.text(1, c_irr_mes / 1e3 / 2, f"${pc(c_irr_mes / 1e6, 2)} millones", ha="center", va="center", fontsize=17, fontweight="bold", color="white")
ax.text(1.32, c_irr_mes / 1e3 + dif_mes / 2e3, f"${miles(dif_mes / 1e3)} mil menos" + NL + "al mes (un tercio)",
        ha="left", va="center", fontsize=12.5, fontweight="bold", color=ORANGE)
ax.set_xticks(xs); ax.set_xticklabels(["Con estatus regular", "Si fuera irregular"], fontsize=12.5)
ax.tick_params(axis="x", length=0)
ax.set_yticks([]); ax.set_xlim(-0.55, 2.0); ax.set_ylim(0, c_reg_mes / 1e3 * 1.2)
for s_ in ["top", "right", "left"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999")
fig.text(0.03, 0.965, f"Un venezolano regular gasta en Colombia unos ${pc(c_reg_mes / 1e6, 1)} millones de pesos al mes;" + NL +
         f"si fuera irregular gastaría un tercio menos", fontsize=15.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.82, f"Gasto promedio por persona al mes en 2025, en pesos. Por los {pc(n_reg / 1e6, 1)} millones de venezolanos regulares, esa diferencia"
         + NL + f"suma unos {pc(tot_bill, 0)} billones de pesos al año en compras en negocios colombianos.", fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.035, "Gasto por persona: DANE (GEIH y cuentas nacionales), incluye niños. Con permiso consumen 48 % más (Ibáñez et al., 2025, Journal of the European Economic Association).",
         fontsize=7.4, color=GRAY, ha="left")
fig.text(0.03, 0.014, "Regulares: con PPT, PEP, visa o cédula de extranjería, según Migración Colombia.", fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr27b_gasto_por_persona_mes.png", dpi=250, facecolor="white"); plt.close(fig)
