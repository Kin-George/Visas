"""Visa-R / 43: consumo de los hogares en Colombia 2019-2025: colombianos (sin venezolanos) frente a venezolanos regulares,
y cuánto del consumo de los regulares se debe a su regularidad. Millones de USD (TRM promedio de cada año).
Datos: Outputs/tables/t42_consumo_venezolanos_2019_2025.csv (Code/42).
  - Venezolanos regulares (estrictos): regulares de Migración Colombia x consumo por regular (GEIH + cuentas nacionales).
  - Todos los venezolanos: consumo promedio por venezolano x total de Migración Colombia; consumo promedio =
    consumo por regular x (1 - r + 1,48 r) / 1,48, con r = proporción de regulares.
  - Colombianos (sin venezolanos) = consumo de los hogares (DANE) - consumo de todos los venezolanos.
  - Si los regulares hubieran sido irregulares: 1/1,48 de su consumo (Ibáñez et al., 2025, JEEA).
Salida: Outputs/Figures/pr26_consumo_regulares_2019_2025.png y Outputs/tables/t43_consumo_colombianos_venezolanos_USD.csv"""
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
usd = lambda billones: billones * 1e12 / t.TRM_promedio.values / 1e6
r = t.pct_regulares.values / 100
c_reg = t.consumo_por_regular_millones_COP.values * 1e6
c_prom = c_reg * (1 - r + 1.48 * r) / 1.48
ven_tot = usd(c_prom * t.venezolanos_total.values / 1e12)
reg = usd(t.consumo_regulares_billones_COP.values)
irr = reg / 1.48
delta = reg - irr
hog = usd(t.consumo_hogares_DANE_billones.values)
col = hog - ven_tot
est = t.dato_regulares.isin(["estimado", "suma de cortes"]).values

d = pd.DataFrame({"anio": Y, "hogares_USD_M": hog, "colombianos_sin_venezolanos_USD_M": col, "venezolanos_todos_USD_M": ven_tot,
                  "venezolanos_regulares_USD_M": reg, "regulares_si_fueran_irregulares_USD_M": irr, "aporte_regularidad_USD_M": delta,
                  "pct_regulares_en_consumo": 100 * reg / hog}).round(1)
d.to_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv", index=False)
print(d.to_string(index=False))
aum_hog, aum_reg, aum_col = hog[-1] - hog[0], reg[-1] - reg[0], col[-1] - col[0]
sh_aum = 100 * aum_reg / aum_hog
print("aumento hogares", round(aum_hog), "regulares", round(aum_reg), "pct", round(sh_aum, 1), "peso 2025", round(100 * reg[-1] / hog[-1], 1))

# ======================= gráfico: un solo panel, tres líneas de consumo de los hogares
#   Total (DANE) | sin los venezolanos regulares (total - regulares) | si los regulares hubieran sido irregulares (total - aporte de la regularidad)
sin_reg = hog - reg
si_irr = hog - delta
fig, ax = plt.subplots(figsize=(9.8, 6.4)); fig.subplots_adjust(left=0.1, right=0.77, top=0.8, bottom=0.11)
ax.fill_between(Y, sin_reg, hog, color=BLUE, alpha=0.2, lw=0, zorder=1)
ax.plot(Y, sin_reg, color=GRAY, lw=2.6, marker="o", ms=4.5, zorder=3)
ax.plot(Y, si_irr, color=ORANGE, lw=2.2, ls="--", zorder=3)
ax.plot(Y, hog, color=BLUE, lw=3.4, marker="o", ms=5.5, zorder=4)
for x_, v in zip(Y[:-1], hog[:-1]):
    if x_ == 2020:
        ax.text(x_, v - 6000, miles(v), ha="center", va="top", fontsize=10, fontweight="bold", color=BLUE)
    elif x_ == 2019:
        ax.text(x_, v + 4000, miles(v), ha="center", va="bottom", fontsize=10, fontweight="bold", color=BLUE)
    else:
        ax.text(x_ - 0.1, v + 3500, miles(v), ha="right", va="bottom", fontsize=10, fontweight="bold", color=BLUE)
ax.text(2025.2, hog[-1] + 5000, f"Total: {miles(hog[-1])}", color=BLUE, fontsize=11, fontweight="bold", ha="left", va="center")
ax.text(2025.2, si_irr[-1] - 500, f"Si los regulares fueran" + NL + f"irregulares: {miles(si_irr[-1])}", color=ORANGE, fontsize=10, fontweight="bold", ha="left", va="center")
ax.text(2025.2, sin_reg[-1] - 8500, f"Sin los venezolanos" + NL + f"regulares: {miles(sin_reg[-1])}", color=GRAY, fontsize=11, fontweight="bold", ha="left", va="center")
ax.text(2023.5, 236_000, "La franja azul es lo que" + NL + "consumen los venezolanos" + NL + f"regulares: USD {miles(reg[-1])} M" + NL + "en 2025",
        fontsize=11, fontweight="bold", color=NAVY, ha="center", va="top")
ax.annotate("", xy=(2023.5, 278_500), xytext=(2023.5, 237_500), arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))
ax.set_ylim(170_000, 350_000); ax.set_yticks(range(175_000, 350_001, 25_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=10.5, color=GRAY)
ax.set_xticks(Y); ax.set_xticklabels([str(y) + ("*" if e else "") for y, e in zip(Y, est)])
ax.set_xlim(2018.6, 2025.15)
ax.tick_params(axis="x", length=0, labelsize=10.5); ax.tick_params(axis="y", labelsize=9.5, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")

fig.text(0.03, 0.97, f"Los venezolanos regulares son el {pc(100 * reg[-1] / hog[-1], 0)} % del consumo de los hogares, pero aportaron" + NL +
         f"el {pc(sh_aum, 1)} % de su aumento entre 2019 y 2025: USD {miles(aum_reg)} millones más al año",
         fontsize=14.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.865, "Consumo de los hogares en Colombia, millones de dólares al año (TRM promedio de cada año)."
         + NL + "Regulares: PPT, PEP, visa o cédula; sin los que están en proceso.", fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.035, "*2021: suma de cortes (ago. y dic.); 2022-2023: regulares estimados con los PPT autorizados y la EPM; 2025: junio. Si fueran irregulares: consumirían 32 % menos.",
         fontsize=7.2, color=GRAY, ha="left")
fig.text(0.03, 0.014, "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Banco de la República; Ibáñez et al. (2025), JEEA.",
         fontsize=7.2, color=GRAY, ha="left")
fig.savefig(FIG / "pr26_consumo_regulares_2019_2025.png", dpi=250, facecolor="white"); plt.close(fig)

# ======================= pr26a: barras, peso en el consumo frente a aporte al aumento (2019-2025)
LBLUE, LGRAY = "#9fc0ea", "#d9dde3"
peso, aporte = 100 * reg[-1] / hog[-1], sh_aum
fig, ax = plt.subplots(figsize=(9.6, 4.6)); fig.subplots_adjust(left=0.27, right=0.95, top=0.7, bottom=0.14)
filas = [("Consumo de los hogares" + NL + "en 2025", peso, f"USD {miles(reg[-1])} M de USD {miles(hog[-1])} M"),
         ("Aumento del consumo" + NL + "entre 2019 y 2025", aporte, f"USD {miles(aum_reg)} M de USD {miles(aum_hog)} M")]
for k_, (nom, v, det) in enumerate(filas):
    y_ = -k_
    ax.barh(y_, v, 0.56, color=BLUE, zorder=2)
    ax.barh(y_, 100 - v, 0.56, left=v, color=LGRAY, zorder=2)
    ax.text(v + 1.2, y_, f"{pc(v, 1)} %", ha="left", va="center", fontsize=17, fontweight="bold", color=BLUE, zorder=3)
    ax.text(99, y_, "Resto de los hogares", ha="right", va="center", fontsize=10.5, color="#5b6573", zorder=3)
    ax.text(0, y_ - 0.38, det, ha="left", va="top", fontsize=9.5, color=GRAY)
ax.set_yticks([0, -1]); ax.set_yticklabels([f[0] for f in filas], fontsize=11.5); ax.tick_params(axis="y", length=0)
ax.set_xticks([]); ax.set_xlim(0, 100); ax.set_ylim(-1.75, 0.45)
for s_ in ax.spines.values():
    s_.set_visible(False)
ax.text(0, 0.38, "Venezolanos regulares", ha="left", va="bottom", fontsize=11, fontweight="bold", color=BLUE)
fig.text(0.03, 0.96, f"Los venezolanos regulares son el {pc(peso, 0)} % del consumo de los hogares," + NL +
         f"pero explican el {pc(aporte, 1)} % de lo que creció entre 2019 y 2025: más del doble de su peso",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.78, "Consumo de los hogares en Colombia, millones de dólares (TRM promedio de cada año). Regulares: PPT, PEP, visa o cédula.",
         fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.025, "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Banco de la República.",
         fontsize=7.4, color=GRAY, ha="left")
fig.savefig(FIG / "pr26a_aporte_al_aumento_consumo.png", dpi=250, facecolor="white"); plt.close(fig)

# ======================= pr26b: solo venezolanos regulares; un tercio de lo que gastan se debe a la regularidad
fig, ax = plt.subplots(figsize=(9.6, 6.0)); fig.subplots_adjust(left=0.1, right=0.78, top=0.8, bottom=0.11)
ax.fill_between(Y, irr, reg, color=BLUE, alpha=0.16, lw=0, zorder=1)
ax.plot(Y, irr, color=ORANGE, lw=2.4, ls="--", marker="o", ms=5, zorder=3)
ax.plot(Y, reg, color=BLUE, lw=3.4, marker="o", ms=6, zorder=4)
for x_, v in zip(Y, reg):
    ax.text(x_ - (0.1 if x_ == 2021 else 0), v + 300, miles(v), ha="right" if x_ == 2021 else "center", va="bottom",
            fontsize=10.5, fontweight="bold", color=BLUE)
for x_, lo, d_ in zip(Y, irr, delta):
    if d_ > 1500:
        ax.text(x_, lo + d_ / 2, f"+{miles(d_)}", ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
ax.text(2025.25, reg[-1], "Lo que gastan" + NL + "los regulares", color=BLUE, fontsize=11.5, fontweight="bold", ha="left", va="center")
ax.text(2025.25, irr[-1], "Lo que gastarían" + NL + "si fueran irregulares", color=ORANGE, fontsize=11.5, fontweight="bold", ha="left", va="center")
ax.text(2018.85, 8200, "La franja azul es lo que" + NL + "gastan de más por ser" + NL + f"regulares: USD {miles(delta[-1])} M" + NL + "en 2025",
        fontsize=11.5, fontweight="bold", color=NAVY, ha="left", va="center")
ax.set_ylim(0, 12_000); ax.set_yticks(range(0, 12_001, 2_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=10.5, color=GRAY)
ax.set_xticks(Y); ax.set_xticklabels([str(y) + ("*" if e else "") for y, e in zip(Y, est)])
ax.set_xlim(2018.6, 2025.2)
ax.tick_params(axis="x", length=0, labelsize=10.5); ax.tick_params(axis="y", labelsize=9.5, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.97, f"Un tercio de lo que gastan los venezolanos regulares se debe a que son regulares:" + NL +
         f"USD {miles(delta[-1])} millones en 2025 y USD {miles(delta.sum())} millones entre 2019 y 2025",
         fontsize=14.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.865, "Consumo de los venezolanos con estatus regular (PPT, PEP, visa o cédula), millones de dólares al año."
         + NL + "Con permiso consumen 48 % más; sin él gastarían 32 % menos.", fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.035, "*2021: suma de cortes (ago. y dic.); 2022-2023: regulares estimados con los PPT autorizados y la EPM; 2025: junio. TRM promedio de cada año.",
         fontsize=7.2, color=GRAY, ha="left")
fig.text(0.03, 0.014, "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Banco de la República; Ibáñez et al. (2025), JEEA.",
         fontsize=7.2, color=GRAY, ha="left")
fig.savefig(FIG / "pr26b_regularidad_un_tercio.png", dpi=250, facecolor="white"); plt.close(fig)
