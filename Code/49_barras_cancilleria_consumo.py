"""Visa-R / 49: tres barras en millones de USD.
  1. Ingreso de Cancillería con la tarifa al ritmo tendencial: visas nuevas 2027-2031 (5.984 + 7.450 + 8.916 + 10.382 + 11.848) x USD 464.
  2. Ingreso de Cancillería si absolutamente todos los titulares de PPT compraran la visa: 1.947.552 (Migración Colombia;
     jun-2025: PPT, PEP, visa o cédula) x USD 464, una sola vez.
  3. Aporte al consumo de los venezolanos regulares en 2025 (t43, Code/43), cada año.
Salida: Outputs/Figures/pr33_cancilleria_vs_consumo.png"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, ORANGE, LORANGE, INK, GRAY = "#1f3b5c", "#2a79d6", "#eb6a35", "#f2a27e", "#222222", "#6b6b6b"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 11, "text.color": INK})
miles = lambda x: f"{x:,.0f}".replace(",", ".")

TARIFA = 464
tend = (5_984 + 7_450 + 8_916 + 10_382 + 11_848) * TARIFA / 1e6
PPT = 1_947_552                                   # solo los titulares de PPT necesitan la Visa R (los demás ya tienen visa o cédula)
todos = PPT * TARIFA / 1e6
consumo = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv").set_index("anio").loc[2025, "venezolanos_regulares_USD_M"]
print("tendencial", round(tend, 1), "todos", round(todos, 1), "consumo", round(consumo), "veces", round(consumo / todos, 1), round(consumo / tend))

barras = [("Cancillería con la tarifa" + NL + "al ritmo de hoy" + NL + "(total 2027-2031)", tend, LORANGE),
          ("Cancillería si todos los" + NL + "titulares de PPT" + NL + "compraran la visa (una vez)", todos, ORANGE),
          ("Lo que gastan en Colombia" + NL + "los venezolanos regulares" + NL + "(cada año)", consumo, BLUE)]
fig, ax = plt.subplots(figsize=(10, 6.2)); fig.subplots_adjust(left=0.1, right=0.97, top=0.8, bottom=0.2)
for i, (nom, v, c_) in enumerate(barras):
    ax.bar(i, v, 0.55, color=c_, zorder=2)
    ax.text(i, v + 180, f"USD {miles(v)} M", ha="center", va="bottom", fontsize=17, fontweight="bold", color=c_ if c_ != LORANGE else ORANGE)
ax.set_xticks(range(3)); ax.set_xticklabels([b[0] for b in barras], fontsize=11.5)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
ax.set_ylim(0, 12_000); ax.set_yticks(range(0, 12_001, 2_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
ax.set_ylabel("Millones de dólares", fontsize=11, color=GRAY)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, f"Aunque todos los titulares de PPT pagaran la Visa R, Cancillería recibiría" + NL +
         f"USD {miles(todos)} millones una sola vez; los regulares gastan USD {miles(consumo)} millones cada año en Colombia",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.86, "Millones de dólares. Tarifa de la Visa R: USD 464.", fontsize=10.5, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.03, f"Ritmo de hoy: visas nuevas según la tendencia de Cancillería. Todos: {miles(PPT)} titulares de PPT (Migración Colombia, 2025); los demás regulares ya tienen visa o cédula."
         + NL + "Gasto: consumo de los venezolanos regulares en 2025. Fuente: cálculos propios con DANE (cuentas nacionales, GEIH), Migración Colombia y Cancillería.",
         fontsize=8, color=GRAY, ha="left")
fig.savefig(FIG / "pr33_cancilleria_vs_consumo.png", dpi=250, facecolor="white"); plt.close(fig)
