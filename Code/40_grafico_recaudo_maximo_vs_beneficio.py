"""Visa-R / 40: lo máximo que Cancillería podría recaudar con la tarifa frente al beneficio económico de la regularidad.
Recaudo máximo (cota superior): los 1.975.752 titulares de PPT (Migración Colombia) pagan USD 464 cada uno = USD 917 M,
  una sola vez, a medida que cumplen 5 años con PPT (81 % en 2027, 96 % en 2028, 99,6 % en 2029, 100 % desde 2030).
Beneficio económico (consumo de los hogares, mismos supuestos que Code/39; todo lo demás constante en 2025):
  - Con la visa, desde que la obtienen: +8,8 % de consumo por la residencia permanente (Code/35, escenario central).
  - Desde mayo de 2031 (vence el PPT): el consumo que se conserva porque siguen regulares; sin estatus regular consumirían
    1/1,48 de lo que consumen (Ibáñez et al., 2025, JEEA), es decir, 32 % menos.
  - Base: consumo de los regulares 23,87 billones (GEIH 2025, Code/34) x 1.975.752 / 1.990.196 (titulares de PPT entre los regulares).
    Es conservador: la GEIH capta menos migrantes que los registros de Migración Colombia.
Panel 1 desde 2021 (historia): consumo de los titulares de PPT en cada año = consumo de 2025 (USD 5.848 M)
  x participación venezolana en el consumo de ese año / la de 2025 (GEIH; 2021 usa la de 2022, porque la GEIH de 2021 casi no
  identifica a los venezolanos) x proporción de los titulares de hoy que ya tenían PPT ese año (EPM VIII-2025, año del PPT:
  28,9 % en 2021, 81,2 % en 2022, 96,3 % en 2023, 99,6 % en 2024, 100 % en 2025). Desde 2026 se mantiene el nivel de 2025.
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
ac_tot = np.cumsum(np.full(len(YRS), c_ppt))                           # aporte total: todo el consumo de los titulares de PPT como regulares
d = pd.DataFrame({"anio": YRS, "recaudo_USD_M": recaudo, "beneficio_residencia_USD_M": b_res, "beneficio_regularidad_USD_M": b_reg,
                  "beneficio_total_USD_M": benef, "recaudo_acumulado_USD_M": ac_rec, "beneficio_acumulado_USD_M": ac_ben,
                  "aporte_total_regulares_USD_M": c_ppt, "aporte_total_acumulado_USD_M": ac_tot}).round(1)
d.to_csv(TAB / "t40_recaudo_maximo_vs_beneficio.csv", index=False)
print(d.to_string())

# ---- historia 2021-2025 y aporte total desde 2021 (panel 1)
g = pd.read_pickle(ROOT / "Datos" / "geih_migracion_2021_2026.pkl")
g = g[(g.anio >= 2022) & (g.anio <= 2025)][["anio", "mes", "fex_c18", "pais_nac", "nacionalidad", "inglabo"]].apply(pd.to_numeric, errors="coerce")
s_cons = {}
for a_, gg in g.groupby("anio"):
    w = gg.fex_c18 / gg.mes.nunique(); ven = (gg.pais_nac == 862) & (gg.nacionalidad == 3)
    s_ = (gg.inglabo.fillna(0) * w)[ven].sum() / (gg.inglabo.fillna(0) * w).sum()
    s_cons[int(a_)] = 0.9 * s_ / (0.9 * s_ + 1 - s_)
s_cons[2021] = s_cons[2022]                                                 # la GEIH 2021 casi no identifica a los venezolanos
CON_PPT = {2021: 0.289, 2022: 0.812, 2023: 0.963, 2024: 0.996, 2025: 1.0}   # titulares de hoy que ya tenían PPT (EPM, año del PPT)
YH = np.arange(2021, 2037)
c_hist = np.array([c_ppt * s_cons[y] / s_cons[2025] * CON_PPT[y] if y <= 2025 else c_ppt for y in YH])
ac_hist = np.cumsum(c_hist)
ya = ac_hist[YH == 2025][0]
pd.DataFrame({"anio": YH, "participacion_consumo_pct": [100 * s_cons.get(y, s_cons[2025]) for y in YH],
              "titulares_con_PPT_pct": [100 * CON_PPT.get(y, 1.0) for y in YH], "consumo_titulares_PPT_USD_M": c_hist,
              "acumulado_desde_2021_USD_M": ac_hist}).round(2).to_csv(TAB / "t40b_aporte_desde_2021.csv", index=False)
print("historia", c_hist[:5].round(0), "acumulado 2025", round(ya), "2036", round(ac_hist[-1]))
cruce = YRS[np.argmax(ac_ben > ac_rec)]
veces = ac_ben[-1] / ac_rec[-1]
print("cruce", cruce, "veces", round(veces, 1))

# ======================= gráfico en dos paneles
# Panel 1 (fáctico, sin el +8,8 %): lo que hoy gastan los migrantes con PPT, acumulado; es lo que está en juego cuando vence el PPT.
# Panel 2: lo máximo que recibiría Cancillería frente a lo que gana el país con la Visa R (incluye el +8,8 % de la residencia).
GRIS, GRIS_T = "#9aa3ae", "#6f7986"
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.6, 5.9), gridspec_kw={"wspace": 0.2})
fig.subplots_adjust(left=0.07, right=0.98, top=0.76, bottom=0.11)


def estilo(ax, ymax, paso, x0=2027, cada=1):
    xs = np.arange(x0, 2037)
    ax.set_xticks(xs); ax.set_xticklabels([str(y) if (y - x0) % cada == 0 else "" for y in xs], fontsize=9.5)
    ax.set_xlim(x0 - 0.4, 2036.4); ax.set_ylim(0, ymax)
    ax.set_yticks(range(0, int(ymax) + 1, paso))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
    ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=9.5, colors="#444444", length=3)
    ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
    for s_ in ["top", "right"]:
        ax.spines[s_].set_visible(False)
    ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
    ax.axvline(2031, color=GRAY, lw=0.8, ls="--", zorder=1)
    ax.text(2030.9, ymax * 0.985, "Vence el PPT", fontsize=9.5, color=GRAY, ha="right", va="top")


# ---- panel 1
a1.fill_between(YH, 0, ac_hist, color=GRIS, alpha=0.15, lw=0, zorder=1)
a1.plot(YH, ac_hist, color=GRIS_T, lw=3.4, marker="o", ms=5, zorder=3)
for y_, v, ac in zip(YH, c_hist, ac_hist):
    if y_ <= 2025:
        a1.text(y_ - 0.12, ac + 1600, f"+{miles(v)}", color=GRIS_T, fontsize=10, fontweight="bold", ha="right", va="bottom")
a1.text(2020.8, 50000, "Cada número: lo que gastaron" + NL + "ese año (millones de USD)", color=GRIS_T, fontsize=9.5, ha="left", va="center", style="italic")
a1.text(2031.4, 32000, f"Desde 2026:" + NL + f"+USD {miles(c_ppt)} M" + NL + "cada año", color=GRIS_T, fontsize=12, fontweight="bold", ha="left", va="center")
a1.text(2036, ac_hist[-1] + 1800, f"USD {miles(ac_hist[-1])} M", color=GRIS_T, fontsize=13, fontweight="bold", ha="right", va="bottom")
estilo(a1, 100000, 20000, x0=2021, cada=3)
a1.set_ylabel("Millones de dólares, acumulado", fontsize=10, color=GRAY)
a1.set_title("1. Lo que está en juego: lo que gastan en Colombia" + NL + "los migrantes con PPT, desde 2021", loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=10)

# ---- panel 2
pad = np.zeros(len(YH) - len(YRS))                                            # 2021-2026: aún no hay diferencia entre cobrar y no cobrar
ben_h, rec_h = np.r_[pad, ac_ben], np.r_[pad, ac_rec]
a2.fill_between(YH, rec_h, ben_h, where=ben_h >= rec_h, interpolate=True, color=BLUE, alpha=0.12, lw=0, zorder=1)
a2.plot(YH, ben_h, color=BLUE, lw=3.4, marker="o", ms=5, zorder=3)
a2.plot(YH, rec_h, color=ORANGE, lw=3.4, marker="o", ms=5, zorder=4)
a2.text(2031.3, 16800, "Lo que el país pierde" + NL + "si quedan irregulares" + NL + f"USD {miles(ac_ben[-1])} M", color=BLUE, fontsize=12, fontweight="bold", ha="left", va="top")
a2.text(2021.1, 1300, "Lo máximo que recibiría" + NL + "Cancillería si todos pagaran" + NL + f"USD {miles(ac_rec[-1])} M", color=ORANGE, fontsize=11.5, fontweight="bold", ha="left", va="bottom")
a2.text(2036.1, 3400, f"{miles(np.floor(veces))} veces más", fontsize=17, fontweight="bold", color=NAVY, ha="right", va="center")
estilo(a2, 18500, 2500, x0=2021, cada=3)
a2.set_title("2. Lo que recibiría Cancillería frente a lo que el país" + NL + "pierde si la tarifa los deja en la irregularidad", loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=10)

fig.text(0.02, 0.965, "Aunque todos los migrantes con PPT pagaran la Visa R, Cancillería recibiría" + NL +
         f"{miles(np.floor(veces))} veces menos de lo que el país pierde si la tarifa los deja en la irregularidad",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.02, 0.02, "Fuente: cálculos propios con DANE (GEIH 2025, cuentas nacionales), EPM VIII-2025, Migración Colombia y Cancillería; Ibáñez et al. (2025), JEEA;"
         + " De Arcangelis y Joxhe (2015). Panel 2: incluye el aumento de 8,8 % en el consumo por la residencia permanente.", fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr25_recaudo_maximo_vs_beneficio.png", dpi=250, facecolor="white"); plt.close(fig)
