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

# ======================= gráfico: dos paneles (escalas muy distintas)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(9.6, 8.4), sharex=True, gridspec_kw={"height_ratios": [1, 1.25], "hspace": 0.32})
fig.subplots_adjust(left=0.11, right=0.8, top=0.84, bottom=0.08)


def estilo(ax):
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
    ax.tick_params(axis="x", length=0, labelsize=10.5); ax.tick_params(axis="y", labelsize=9.5, colors="#444444", length=3)
    ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
    for s_ in ["top", "right"]:
        ax.spines[s_].set_visible(False)
    ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")


# ---- panel 1: colombianos
a1.plot(Y, col, color=GRAY, lw=3.2, marker="o", ms=5.5, zorder=3)
for x_, v in zip(Y, col):
    a1.text(x_, v + 9000, miles(v), ha="center", va="bottom", fontsize=10, fontweight="bold", color=GRAY)
a1.text(2025.25, col[-1], "Colombianos" + NL + "(sin venezolanos)", color=GRAY, fontsize=11.5, fontweight="bold", ha="left", va="center")
a1.set_ylim(150_000, 360_000); a1.set_yticks(range(150_000, 350_001, 50_000))
estilo(a1)
a1.set_title("Consumo de los hogares colombianos", loc="left", fontsize=12, fontweight="bold", color=INK, pad=8)

# ---- panel 2: venezolanos regulares y si hubieran sido irregulares
a2.fill_between(Y, irr, reg, color=BLUE, alpha=0.16, lw=0, zorder=1)
a2.plot(Y, irr, color=ORANGE, lw=2.4, ls="--", marker="o", ms=5, zorder=3)
a2.plot(Y, reg, color=BLUE, lw=3.4, marker="o", ms=6, zorder=4)
for x_, v in zip(Y, reg):
    a2.text(x_ - (0.1 if x_ == 2021 else 0), v + 300, miles(v), ha="right" if x_ == 2021 else "center", va="bottom",
            fontsize=10.5, fontweight="bold", color=BLUE)
for x_, lo, d_ in zip(Y, irr, delta):
    if d_ > 1500:
        a2.text(x_, lo + d_ / 2, f"+{miles(d_)}", ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
a2.text(2025.25, reg[-1], "Venezolanos" + NL + "regulares", color=BLUE, fontsize=11.5, fontweight="bold", ha="left", va="center")
a2.text(2025.25, irr[-1], "Si hubieran sido" + NL + "irregulares", color=ORANGE, fontsize=11.5, fontweight="bold", ha="left", va="center")
a2.text(2018.85, 7600, "La franja azul es lo que" + NL + "sumó la regularidad:" + NL + f"USD {miles(delta.sum())} M" + NL + "entre 2019 y 2025",
        fontsize=11, fontweight="bold", color=NAVY, ha="left", va="center")
a2.set_ylim(0, 12_000); a2.set_yticks(range(0, 12_001, 2_000))
estilo(a2)
a2.set_xticks(Y); a2.set_xticklabels([str(y) + ("*" if e else "") for y, e in zip(Y, est)])
a2.set_xlim(2018.6, 2025.2)
a2.set_title("Consumo de los venezolanos con estatus regular", loc="left", fontsize=12, fontweight="bold", color=INK, pad=8)
fig.text(0.025, 0.5, "Millones de dólares al año", rotation=90, va="center", ha="center", fontsize=10.5, color=GRAY)

fig.text(0.03, 0.975, f"Los venezolanos regulares son el {pc(100 * reg[-1] / hog[-1], 0)} % del consumo de los hogares, pero aportaron" + NL +
         f"el {pc(sh_aum, 0)} % de su aumento entre 2019 y 2025: USD {miles(aum_reg)} millones más al año",
         fontsize=14.5, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.895, "Millones de dólares al año (TRM promedio de cada año). Regulares: PPT, PEP, visa o cédula; sin los que están en proceso.",
         fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.03, "*2021: suma de cortes (ago. y dic.); 2022-2023: regulares estimados con los PPT autorizados y la EPM; 2025: junio. Colombianos: consumo de los hogares"
         + " menos el de todos los venezolanos.", fontsize=7.2, color=GRAY, ha="left")
fig.text(0.03, 0.012, "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Banco de la República; Ibáñez et al. (2025), JEEA: con permiso consumen 48 % más.",
         fontsize=7.2, color=GRAY, ha="left")
fig.savefig(FIG / "pr26_consumo_regulares_2019_2025.png", dpi=250, facecolor="white"); plt.close(fig)
