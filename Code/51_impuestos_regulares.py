"""Visa-R / 51: el Estado también gana en impuestos.
Impuestos y aportes por persona al año: USD 935 (hogar con permiso) y USD 498 (hogar sin permiso), Ibáñez et al. (2025, JEEA,
cuadro 7, USD de 2020) / 2,25 venezolanos por hogar -> USD 416 frente a USD 221 por persona.
Panel izquierdo: por persona. Panel derecho: lo que pagan de más los 2.033.965 regulares (Migración Colombia, jun-2025) cada año,
frente a lo que recibiría Cancillería con la tarifa al ritmo de hoy (USD 21 M en 2027-2031).
Salida: Outputs/Figures/pr35_impuestos_regulares.png"""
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

T_REG, T_IRR = 935.19 / 2.25, 498.0 / 2.25
REG = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv").set_index("anio").loc[2025, "regulares"]
EXTRA = REG * (T_REG - T_IRR) / 1e6
TOTAL = REG * T_REG / 1e6
CANC = (5_984 + 7_450 + 8_916 + 10_382 + 11_848) * 464 / 1e6
TODOS = REG * 464 / 1e6
print("por persona", round(T_REG), round(T_IRR), "extra/año", round(EXTRA), "total/año", round(TOTAL), "canc", round(CANC, 1), "todos", round(TODOS))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.6, 5.9), gridspec_kw={"width_ratios": [1, 1.15], "wspace": 0.35})
fig.subplots_adjust(left=0.07, right=0.97, top=0.74, bottom=0.17)


def estilo(ax, ymax, paso, ylab):
    ax.set_ylim(0, ymax); ax.set_yticks(range(0, int(ymax) + 1, paso))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
    ax.set_ylabel(ylab, fontsize=10.5, color=GRAY)
    ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=10, colors="#444444", length=3)
    ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
    for s_ in ["top", "right"]:
        ax.spines[s_].set_visible(False)
    ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")


# ---- panel 1: por persona
a1.bar(0, T_REG, 0.55, color=BLUE, zorder=2); a1.bar(1, T_IRR, 0.55, color=LORANGE, zorder=2)
a1.text(0, T_REG + 10, f"USD {miles(T_REG)}", ha="center", va="bottom", fontsize=16, fontweight="bold", color=BLUE)
a1.text(1, T_IRR + 10, f"USD {miles(T_IRR)}", ha="center", va="bottom", fontsize=16, fontweight="bold", color=ORANGE)
a1.set_xticks([0, 1]); a1.set_xticklabels(["Venezolano" + NL + "regular", "Venezolano" + NL + "irregular"], fontsize=12)
estilo(a1, 500, 100, "Dólares por persona al año")
a1.set_title("1. Impuestos y aportes que paga cada persona", loc="left", fontsize=12.5, fontweight="bold", pad=10)

# ---- panel 2: lo que gana el Estado frente a Cancillería
a2.bar(0, CANC, 0.55, color=ORANGE, zorder=2); a2.bar(1, EXTRA, 0.55, color=BLUE, zorder=2)
a2.text(0, CANC + 8, f"USD {miles(CANC)} M", ha="center", va="bottom", fontsize=16, fontweight="bold", color=ORANGE)
a2.text(1, EXTRA + 8, f"USD {miles(EXTRA)} M", ha="center", va="bottom", fontsize=16, fontweight="bold", color=BLUE)
a2.set_xticks([0, 1]); a2.set_xticklabels(["Lo que recibe Cancillería" + NL + "con la tarifa (en total)", "Lo que pagan de más los" + NL + "regulares (cada año)"], fontsize=12)
estilo(a2, 450, 100, "Millones de dólares")
a2.set_title("2. Lo que gana el Estado", loc="left", fontsize=12.5, fontweight="bold", pad=10)

fig.text(0.03, 0.965, f"Un venezolano regular paga casi el doble de impuestos que uno irregular: los regulares" + NL +
         f"le dejan al Estado USD {miles(EXTRA)} millones más cada año; la tarifa, USD {miles(CANC)} millones en total",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.035, f"Impuestos y aportes: Ibáñez et al. (2025), Journal of the European Economic Association, cuadro 7 (por hogar, USD de 2020; 2,25 personas por hogar). "
         + f"Regulares: {miles(REG)}" + NL + "(Migración Colombia, junio de 2025). Cancillería: visas que se pagarían con la tarifa al ritmo de hoy en 2027-2031 x USD 464.",
         fontsize=7.8, color=GRAY, ha="left")
fig.savefig(FIG / "pr35_impuestos_regulares.png", dpi=250, facecolor="white"); plt.close(fig)
