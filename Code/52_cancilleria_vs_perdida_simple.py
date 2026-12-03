"""Visa-R / 52: versión refinada del gráfico Cancillería frente a lo que pierde el país (un solo panel, pérdida en negativo).
  - Arriba (positivo): lo máximo que recibiría Cancillería si TODOS los titulares de PPT pagaran la Visa R: 1.947.552
    (Migración Colombia, jun-2025) x USD 464, a medida que cumplen 5 años con PPT (81 % en 2027, 96 % en 2028, 99,6 % en 2029,
    100 % desde 2030). Acumulado.
  - Abajo (negativo): lo que pierde el país si la tarifa los deja en la irregularidad: desde mayo de 2031, cuando vence el PPT,
    gastarían 32 % menos (Ibáñez et al., 2025, JEEA). Gasto de los titulares de PPT: USD 9.687 M al año (Code/46: gasto por
    regular x titulares de PPT). Acumulado. No incluye el +8,8 % por residencia (supuesto conservador).
Millones de USD de 2025. Salida: Outputs/Figures/pr36_cancilleria_vs_perdida.png"""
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
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 11, "text.color": INK})
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t42 = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv").set_index("anio")
t43 = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv").set_index("anio")
PPT, TARIFA = 1_947_552, 464
c_r = t43.loc[2025, "venezolanos_regulares_USD_M"] / t42.loc[2025, "regulares"]      # USD M por regular
GASTO_PPT = c_r * PPT

Y = np.arange(2026, 2037)
el = np.array([0 if y < 2027 else {2027: 0.8118, 2028: 0.9634, 2029: 0.9956}.get(y, 1.0) for y in Y])
rec = np.cumsum(np.diff(np.r_[0, el]) * PPT * TARIFA / 1e6)
frac = np.array([0 if y < 2031 else (5 / 12 if y == 2031 else 1.0) for y in Y])
per = -np.cumsum(GASTO_PPT * (1 - 1 / 1.48) * frac)
veces = -per[-1] / rec[-1]
print("gasto PPT", round(GASTO_PPT), "recaudo", round(rec[-1]), "perdida", round(per[-1]), "veces", round(veces, 1))

fig, ax = plt.subplots(figsize=(10, 6.2)); fig.subplots_adjust(left=0.11, right=0.96, top=0.8, bottom=0.1)
ax.fill_between(Y, 0, rec, color=ORANGE, alpha=0.3, lw=0, zorder=1)
ax.fill_between(Y, 0, per, color=BLUE, alpha=0.15, lw=0, zorder=1)
ax.plot(Y, rec, color=ORANGE, lw=3.4, marker="o", ms=5.5, zorder=4)
ax.plot(Y, per, color=BLUE, lw=3.4, marker="o", ms=5.5, zorder=4)
ax.axhline(0, color="#444444", lw=1, zorder=3)
ax.vlines(2031, -20_500, 0, color=GRAY, lw=0.9, ls="--", zorder=2)
ax.text(2031.1, -19_300, "Mayo de 2031:" + NL + "vence el PPT", fontsize=10.5, color=GRAY, va="bottom")
ax.text(2026.1, rec[-1] + 700, f"Lo que recibiría Cancillería si todos pagaran la visa: +USD {miles(rec[-1])} M",
        color=ORANGE, fontsize=12.5, fontweight="bold", ha="left", va="bottom")
ax.text(2035.9, per[-1] - 600, f"Lo que pierde el país: −USD {miles(-per[-1])} M", color=BLUE, fontsize=12.5, fontweight="bold", ha="right", va="top")
ax.text(2028.6, -9_000, f"El país pierde {miles(np.floor(veces))} veces más" + NL + "de lo que recibiría Cancillería", color=NAVY,
        fontsize=14, fontweight="bold", ha="center", va="center")
ax.set_xticks(Y); ax.set_xlim(2025.7, 2036.3); ax.set_ylim(-20_500, 3_000)
ax.set_yticks(range(-20_000, 2_001, 5_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("+" if v > 0 else "") + miles(v).replace("-", "−")))
ax.set_ylabel("Millones de dólares, acumulado", fontsize=11, color=GRAY)
ax.tick_params(axis="x", length=0, labelsize=11); ax.tick_params(axis="y", labelsize=10.5, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right", "bottom"]:
    ax.spines[s_].set_visible(False)
ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, "Aunque todos los migrantes con PPT pagaran la Visa R, Cancillería recibiría" + NL +
         f"{miles(np.floor(veces))} veces menos de lo que el país pierde si la tarifa los deja en la irregularidad",
         fontsize=15.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.855, "Millones de dólares, acumulados desde 2026. Arriba lo que gana Cancillería; abajo lo que pierde el país en gasto de los hogares.",
         fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, f"Cancillería: {miles(PPT)} titulares de PPT (Migración Colombia, 2025) x USD 464. País: sin estatus regular gastarían 32 % menos (Ibáñez et al., 2025, JEEA)."
         + " Fuente: cálculos propios con DANE y Migración Colombia.", fontsize=7.8, color=GRAY, ha="left")
fig.savefig(FIG / "pr36_cancilleria_vs_perdida.png", dpi=250, facecolor="white"); plt.close(fig)
