"""Visa-R / 43: lo que ya consumieron los venezolanos regulares en 2019-2025 y cuánto de eso se debe a su regularidad.
Datos: Outputs/tables/t42_consumo_venezolanos_2019_2025.csv (Code/42; regulares estrictos de Migración Colombia x consumo
por regular de GEIH + cuentas nacionales).
Si esas mismas personas hubieran sido irregulares, habrían consumido 1/1,48 de lo que consumieron (Ibáñez et al., 2025, JEEA):
la diferencia (32 % de su consumo) es el aporte de la regularidad.
Billones de pesos corrientes de cada año. Salida: Outputs/Figures/pr26_consumo_regulares_2019_2025.png"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, ORANGE, INK, GRAY = "#1f3b5c", "#2a79d6", "#eb6a35", "#222222", "#6b6b6b"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10, "text.color": INK})
pc = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv")
Y = t.anio.values
reg = t.consumo_regulares_billones_COP.values
irr = reg / 1.48
delta = reg - irr
est = t.dato_regulares.isin(["estimado", "suma de cortes"]).values
print(pd.DataFrame({"anio": Y, "consumo": reg, "si_irregulares": irr, "delta": delta}).round(2).to_string(index=False))
print("delta acumulado", round(delta.sum(), 1))

fig, ax = plt.subplots(figsize=(9.6, 6.6)); fig.subplots_adjust(left=0.16, right=0.97, top=0.79, bottom=0.27)
ax.fill_between(Y, irr, reg, color=BLUE, alpha=0.16, lw=0, zorder=1)
ax.plot(Y, irr, color=ORANGE, lw=2.4, ls="--", marker="o", ms=5, zorder=3)
ax.plot(Y, reg, color=BLUE, lw=3.4, marker="o", ms=6, zorder=4)
for x_, v, e in zip(Y, reg, est):
    ax.text(x_ - (0.1 if x_ == 2021 else 0), v + 1.2, pc(v), ha="right" if x_ == 2021 else "center", va="bottom", fontsize=11.5, fontweight="bold", color=BLUE)
for x_, d_ in zip(Y, delta):
    if d_ > 3:
        ax.text(x_, irr[list(Y).index(x_)] + d_ / 2, f"+{pc(d_)}", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
ax.text(2025.3, reg[-1], "Lo que consumieron" + NL + "los regulares", color=BLUE, fontsize=11, fontweight="bold", ha="left", va="center")
ax.text(2025.3, irr[-1], "Si hubieran sido" + NL + "irregulares", color=ORANGE, fontsize=11, fontweight="bold", ha="left", va="center")
ax.text(2018.9, 24, "La franja azul es lo que" + NL + "sumó la regularidad:" + NL + f"{pc(delta.sum(), 0)} billones de pesos" + NL + "entre 2019 y 2025",
        fontsize=11.5, fontweight="bold", color=NAVY, ha="left", va="center")
ax.set_xticks(Y); ax.set_xticklabels([str(y) + ("*" if e else "") for y, e in zip(Y, est)], fontsize=10.5)
ax.set_xlim(2018.6, 2026.6); ax.set_ylim(0, 48)
ax.set_yticks(range(0, 46, 10))
ax.set_ylabel("Billones de pesos de cada año", fontsize=10, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")

# tabla de personas
trans = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
filas = [("Regulares", t.regulares.values, BLUE), ("Total de venezolanos", t.venezolanos_total.values, GRAY)]
ax.text(2018.45, -0.115, "Personas, en miles:", transform=trans, ha="right", va="center", fontsize=9.5, color=GRAY, style="italic")
for k_, (nom, serie, c_) in enumerate(filas):
    yy = -0.17 - 0.06 * k_
    ax.text(2018.45, yy, nom, transform=trans, ha="right", va="center", fontsize=10, fontweight="bold", color=c_)
    for x_, v in zip(Y, serie):
        ax.text(x_, yy, miles(v / 1e3), transform=trans, ha="center", va="center", fontsize=10, color=c_)

fig.text(0.03, 0.965, f"Los venezolanos regulares ya gastan {pc(reg[-1], 0)} billones de pesos al año en Colombia;" + NL +
         f"de eso, {pc(delta[-1], 0)} billones se deben a que tienen estatus regular", fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.865, "Consumo de los migrantes venezolanos con estatus regular (PPT, PEP, visa o cédula; sin los que están en proceso).",
         fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.045, "Personas: Migración Colombia. *2021: suma de cortes (ago. y dic.); 2022-2023: estimados con los PPT autorizados y la EPM. 2025: junio."
         + " Consumo por regular: GEIH y cuentas nacionales.", fontsize=7.4, color=GRAY, ha="left")
fig.text(0.03, 0.02, "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025 y Migración Colombia; Ibáñez et al. (2025), JEEA: con permiso consumen 48 % más.",
         fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr26_consumo_regulares_2019_2025.png", dpi=250, facecolor="white"); plt.close(fig)
