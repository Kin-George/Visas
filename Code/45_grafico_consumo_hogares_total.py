"""Visa-R / 45: consumo total de los hogares en Colombia, 2019-2025 (todos: colombianos y migrantes venezolanos).
Datos: t43 (Code/43): DANE, cuentas nacionales, enfoque del gasto, precios corrientes; millones de USD con la TRM promedio de cada año.
Salida: Outputs/Figures/pr28_consumo_hogares_total.png"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, INK, GRAY = "#1f3b5c", "#2a79d6", "#222222", "#6b6b6b"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10, "text.color": INK})
pc = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")
miles = lambda x: f"{x:,.0f}".replace(",", ".")

t = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv")
Y, H = t.anio.values, t.hogares_USD_M.values
crec = 100 * (H[-1] / H[0] - 1)

fig, ax = plt.subplots(figsize=(9.6, 5.8)); fig.subplots_adjust(left=0.1, right=0.95, top=0.8, bottom=0.11)
ax.plot(Y, H, color=BLUE, lw=3.4, marker="o", ms=6.5, zorder=3)
for x_, v in zip(Y, H):
    if x_ == 2020:
        ax.text(x_, v - 7000, miles(v), ha="center", va="top", fontsize=11, fontweight="bold", color=BLUE)
    else:
        ax.text(x_ - (0.08 if x_ > 2020 else 0), v + 5000, miles(v), ha="right" if x_ > 2020 else "center", va="bottom",
                fontsize=11, fontweight="bold", color=BLUE)
ax.set_ylim(150_000, 360_000); ax.set_yticks(range(150_000, 350_001, 50_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares al año", fontsize=10.5, color=GRAY)
ax.set_xticks(Y); ax.set_xlim(2018.6, 2025.4)
ax.tick_params(axis="x", length=0, labelsize=11); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, f"El gasto de los hogares en Colombia pasó de USD {miles(H[0])} millones en 2019" + NL +
         f"a USD {miles(H[-1])} millones en 2025: {pc(crec, 0)} % más", fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.855, "Consumo total de los hogares (todos: colombianos y migrantes venezolanos), millones de dólares al año.",
         fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.02, "Fuente: DANE, cuentas nacionales (enfoque del gasto, precios corrientes); convertido con la TRM promedio de cada año (Banco de la República).",
         fontsize=7.6, color=GRAY, ha="left")
fig.savefig(FIG / "pr28_consumo_hogares_total.png", dpi=250, facecolor="white"); plt.close(fig)
print(t[["anio", "hogares_USD_M"]].to_string(index=False), "crec", round(crec, 1))
