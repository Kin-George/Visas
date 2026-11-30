"""Visa-R / 40: lo máximo que Cancillería podría recaudar con la tarifa frente al beneficio económico de la regularidad.
Recaudo máximo (cota superior): los 1.975.752 titulares de PPT (Migración Colombia) pagan USD 464 cada uno = USD 917 M,
  una sola vez, a medida que cumplen 5 años con PPT (81 % en 2027, 96 % en 2028, 99,6 % en 2029, 100 % desde 2030).
Beneficio económico (consumo de los hogares, mismos supuestos que Code/39; todo lo demás constante en 2025):
  - Con la visa, desde que la obtienen: +8,8 % de consumo por la residencia permanente (Code/35, escenario central).
  - Desde mayo de 2031 (vence el PPT): el consumo que se conserva porque siguen regulares; sin estatus regular consumirían
    1/1,48 de lo que consumen (Ibáñez et al., 2025, JEEA), es decir, 32 % menos.
  - Base: consumo de los regulares 23,87 billones (GEIH 2025, Code/34) x 1.975.752 / 1.990.196 (titulares de PPT entre los regulares).
    Es conservador: la GEIH capta menos migrantes que los registros de Migración Colombia.
Valores acumulados, millones de USD de 2025 (TRM 4.052,86). Salida: Outputs/Figures/pr25_recaudo_maximo_vs_beneficio.png y t40."""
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
miles = lambda x: f"{x:,.0f}".replace(",", ".")
pc = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")

t34 = pd.read_csv(TAB / "t34_consumo_venezolanos.csv").set_index("concepto")["valor"]
t35 = pd.read_csv(TAB / "t35_consumo_residencia.csv").set_index("escenario")
C_REG = t34["  regulares (billones)"]
BONO = t35.loc["Central", "aumento_pct"] / 100
TRM, TARIFA, PPT, REG_MIG = 4052.86, 464, 1_975_752, 1_990_196
EF_CONS = 1.48

YRS = np.arange(2027, 2037)
elig = np.array([{2027: 0.8118, 2028: 0.9634, 2029: 0.9956}.get(y, 1.0) for y in YRS])
nuevos = np.diff(np.r_[0, elig])
ppt_vig = np.array([1.0 if y < 2031 else (7 / 12 if y == 2031 else 0.0) for y in YRS])
c_ppt = C_REG * PPT / REG_MIG * 1e12 / TRM / 1e6                       # USD M al año: consumo de los titulares de PPT como regulares

recaudo = nuevos * PPT * TARIFA / 1e6
b_res = c_ppt * elig * BONO                                             # +8,8 % por la residencia
b_reg = c_ppt * (1 - 1 / EF_CONS) * (1 - ppt_vig)                       # consumo que se conserva al seguir regulares
benef = b_res + b_reg
ac_rec, ac_ben = np.cumsum(recaudo), np.cumsum(benef)
d = pd.DataFrame({"anio": YRS, "recaudo_USD_M": recaudo, "beneficio_residencia_USD_M": b_res, "beneficio_regularidad_USD_M": b_reg,
                  "beneficio_total_USD_M": benef, "recaudo_acumulado_USD_M": ac_rec, "beneficio_acumulado_USD_M": ac_ben}).round(1)
d.to_csv(TAB / "t40_recaudo_maximo_vs_beneficio.csv", index=False)
print(d.to_string())
cruce = YRS[np.argmax(ac_ben > ac_rec)]
veces = ac_ben[-1] / ac_rec[-1]
print("cruce", cruce, "veces", round(veces, 1))

# ======================= gráfico
fig, ax = plt.subplots(figsize=(9.6, 5.9)); fig.subplots_adjust(left=0.1, right=0.83, top=0.77, bottom=0.11)
ax.fill_between(YRS, ac_rec, ac_ben, where=ac_ben >= ac_rec, interpolate=True, color=BLUE, alpha=0.14, lw=0, zorder=1)
ax.plot(YRS, ac_ben, color=BLUE, lw=3.4, marker="o", ms=6, zorder=3)
ax.plot(YRS, ac_rec, color=ORANGE, lw=3.4, marker="o", ms=6, zorder=3)
ax.text(2036.3, ac_ben[-1], f"USD {miles(ac_ben[-1])} M" + NL + "beneficio económico" + NL + "de la regularidad",
        color=BLUE, fontsize=11.5, fontweight="bold", va="center")
ax.text(2036.3, ac_rec[-1] + 250, f"USD {miles(ac_rec[-1])} M" + NL + "lo máximo que" + NL + "recauda Cancillería",
        color=ORANGE, fontsize=11.5, fontweight="bold", va="center")
# cruce
i = list(YRS).index(cruce)
ax.annotate(f"En {cruce} el beneficio ya supera" + NL + "todo lo que la tarifa podría recaudar", xy=(cruce, ac_ben[i]), xytext=(2027.3, 5200),
            fontsize=10.5, color=NAVY, fontweight="bold", arrowprops=dict(arrowstyle="-", color=NAVY, lw=0.9))
ax.text(2035.2, 5000, f"{miles(np.floor(veces))} veces más" + NL + "a 2036", fontsize=17, fontweight="bold", color=NAVY, ha="right", va="center", linespacing=1.1)
ax.axvline(2031, color=GRAY, lw=0.8, ls="--", zorder=1)
ax.text(2031.1, ax_top := 16500, "Mayo de 2031: vence el PPT." + NL + "Con la visa siguen regulares", fontsize=9.5, color=GRAY, va="top")
ax.set_xticks(YRS); ax.set_xticklabels([str(y) for y in YRS], fontsize=10.5)
ax.set_xlim(2026.6, 2036.2); ax.set_ylim(0, 17000)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares, acumulado desde 2027", fontsize=10, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, f"Aun si los 2 millones de titulares de PPT pagaran la Visa R, Cancillería recaudaría" + NL +
         f"USD {miles(ac_rec[-1])} millones una sola vez; perder su regularidad le costaría al país {miles(np.floor(veces))} veces más",
         fontsize=14.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.845, f"Recaudo: {pc(PPT / 1e6, 2)} millones de titulares de PPT x USD 464, a medida que cumplen 5 años con PPT. Beneficio: consumo de los hogares"
         + NL + "venezolanos que se gana con la residencia (+8,8 %) y que se conserva al seguir regulares (+48 %). Todo lo demás constante en 2025.",
         fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, "Fuente: cálculos propios con DANE (GEIH 2025, cuentas nacionales), EPM VIII-2025, Migración Colombia y Cancillería; Ibáñez et al. (2025), JEEA;"
         + " De Arcangelis y Joxhe (2015).", fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr25_recaudo_maximo_vs_beneficio.png", dpi=250, facecolor="white"); plt.close(fig)
