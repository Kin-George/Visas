"""Visa-R / 48: consumo de los hogares en Colombia con y sin los venezolanos regulares (contrafactual), 2019-2025.
Datos: t43 (Code/43). Con: consumo de los hogares (DANE). Sin: consumo de los hogares menos el de los venezolanos regulares
(regulares en firme de Migración Colombia x gasto por regular de GEIH y cuentas nacionales). Millones de USD, TRM de cada año.
Salida: Outputs/Figures/pr32_contrafactual_regulares.png"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, INK, GRAY, GRAY2 = "#1f3b5c", "#2a79d6", "#222222", "#6b6b6b", "#6f7986"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 11, "text.color": INK})
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv")
Y, H, R = t.anio.values, t.hogares_USD_M.values, t.venezolanos_regulares_USD_M.values
S = H - R

fig, ax = plt.subplots(figsize=(10, 6.6)); fig.subplots_adjust(left=0.13, right=0.78, top=0.82, bottom=0.2)
ax.fill_between(Y, S, H, color=BLUE, alpha=0.18, lw=0, zorder=1)
ax.plot(Y, H, color=BLUE, lw=3.4, marker="o", ms=6, zorder=4)
ax.plot(Y, S, color=GRAY2, lw=2.8, ls="--", marker="o", ms=5, zorder=3)
ax.text(2025.15, H[-1] + 15000, "Consumo real" + NL + f"del país: {miles(H[-1])}", color=BLUE, fontsize=12, fontweight="bold", ha="left", va="center")
ax.text(2025.15, S[-1] - 22000, "Si no estuvieran los" + NL + "venezolanos regulares:" + NL + f"{miles(S[-1])}", color=GRAY2, fontsize=12, fontweight="bold", ha="left", va="center")
ax.text(2025.15, (H[-1] + S[-1]) / 2 - 800, f"Su aporte: {miles(R[-1])}", color=NAVY, fontsize=12, fontweight="bold", ha="left", va="center")
# años de la entrega masiva del PPT gratuito (ETPV: creado en 2021; la mayoría de los PPT se entregaron en 2022-2023)
for x_ in (2021, 2023):
    ax.axvline(x_, color=GRAY, lw=1.1, ls=":", zorder=2)
ax.text(2022, 352_000, "Entrega masiva del" + NL + "PPT gratuito", ha="center", va="top", fontsize=10.5, color=GRAY, style="italic")
# personas regulares cada año (Migración Colombia)
t42 = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv")
trans = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
ax.text(2018.55, -0.115, "Venezolanos" + NL + "regulares (miles)", transform=trans, ha="right", va="center", fontsize=10, fontweight="bold", color=BLUE)
for x_, v in zip(t42.anio.values, t42.regulares.values):
    ax.text(x_, -0.115, miles(v / 1e3), transform=trans, ha="center", va="center", fontsize=11, color=BLUE)
ax.set_ylim(150_000, 360_000); ax.set_yticks(range(150_000, 350_001, 50_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=11, color=GRAY)
ax.set_xticks(Y); ax.set_xlim(2018.7, 2025.1)
ax.tick_params(axis="x", length=0, labelsize=11.5); ax.tick_params(axis="y", labelsize=10.5, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, "Sin los venezolanos regulares, el consumo de los hogares en Colombia" + NL +
         f"habría sido USD {miles(R[-1])} millones menor en 2025", fontsize=15.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.865, "Consumo de los hogares en Colombia, millones de dólares al año. La franja azul es lo que gastan los venezolanos regulares.",
         fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, "Regulares: PPT, PEP, visa o cédula (Migración Colombia; 2021-2023 estimados). Fuente: cálculos propios con DANE (cuentas nacionales, GEIH), Migración Colombia y Banco de la República.",
         fontsize=8, color=GRAY, ha="left")
fig.savefig(FIG / "pr32_contrafactual_regulares.png", dpi=250, facecolor="white"); plt.close(fig)
print(pd.DataFrame({"anio": Y, "con": H, "sin": S, "regulares": R}).round(0).to_string(index=False))
