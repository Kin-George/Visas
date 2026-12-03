"""Visa-R / 46: escenarios de la Visa R con los datos reales de 2019-2025, en millones de USD.
Historia 2019-2025 (t42, t43): gasto de todos los venezolanos = población de Migración Colombia x gasto por persona (GEIH +
cuentas nacionales), USD de cada año.
Escenarios 2026-2036 (a precios y TRM de 2025), partiendo del gasto real de 2025:
  - Regulares en firme jun-2025: 2.033.965 (1.947.552 con PPT + 86.413 con cédula u otro estatus); irregulares: 794.230.
  - Gasto por regular = gasto de los regulares / regulares; un irregular gasta 1/1,48 de eso (Ibáñez et al., 2025, JEEA).
  - Con Visa R: +8,8 % (Code/35). Mayo de 2031: vence el PPT; quien no tiene visa pasa a gastar como irregular (7/12 de 2031).
  - Visas con tarifa: 8.440 + tendencia de Cancillería (5.984, 7.450, 8.916, 10.382, 11.848 en 2027-2031).
  - Visas con tarifa cero: 80 % de los titulares de PPT que quieren quedarse (89,6 %, EPM), según cumplen 5 años con PPT.
pr29a / pr29b: los dos escenarios. pr30: lo máximo que recibiría Cancillería (todos pagan) frente a lo que pierde el país
  (en negativo) si la tarifa los deja en la irregularidad.
Salidas: Outputs/Figures/pr29a_escenario_tarifa_historia.png, pr29b_escenario_cero_historia.png, pr30_cancilleria_vs_perdida.png
         Outputs/tables/t46_escenarios_con_historia.csv"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "Outputs" / "tables", ROOT / "Outputs" / "Figures"
NAVY, BLUE, ORANGE, INK, GRAY, HIST = "#1f3b5c", "#2a79d6", "#eb6a35", "#222222", "#6b6b6b", "#4a4f57"
NL = chr(10)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10, "text.color": INK})
pc = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")
miles = lambda x: f"{x:,.0f}".replace(",", ".")

# ---- historia
t43 = pd.read_csv(TAB / "t43_consumo_colombianos_venezolanos_USD.csv")
t42 = pd.read_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv")
YH = t43.anio.values
VH = t43.venezolanos_todos_USD_M.values
REGH = t42.regulares.values; TOTH = t42.venezolanos_total.values; IRRH = TOTH - REGH

# ---- punto de partida 2025
C_REG = t43.venezolanos_regulares_USD_M.values[-1]; C_TOT = VH[-1]; C_IRR = C_TOT - C_REG
REG0, PPT, IRR0 = REGH[-1], 1_947_552, IRRH[-1]
OTROS = REG0 - PPT
c_r = C_REG / REG0; c_i = c_r / 1.48
assert abs(C_IRR / IRR0 - c_i) / c_i < 0.01, (C_IRR / IRR0, c_i)
BONO, TARIFA, BASE = 0.0883, 464, 8_440
QUIEREN, CONV = 0.896 * PPT, 0.80
YP = np.arange(2026, 2037)
ELIG = {2027: 0.8118, 2028: 0.9634, 2029: 0.9956}
VT = {2027: 5_984, 2028: 7_450, 2029: 8_916, 2030: 10_382, 2031: 11_848}
f = np.array([1.0 if y < 2031 else (7 / 12 if y == 2031 else 0.0) for y in YP])
vis_t = BASE + np.cumsum([VT.get(y, 0) for y in YP])
vis_c = np.array([BASE if y < 2027 else CONV * QUIEREN * ELIG.get(y, 1.0) for y in YP])


def gasto(vis):
    return c_r * (OTROS + vis * (1 + BONO) + (PPT - vis) * (f + (1 - f) / 1.48)) + c_i * IRR0


def personas(vis):
    reg = OTROS + vis + np.where(YP < 2031, PPT - vis, 0)
    irr = IRR0 + np.where(YP >= 2031, PPT - vis, 0)
    return reg, irr


G_t, G_c = gasto(vis_t), gasto(vis_c)
rec = np.array([VT.get(y, 0) * TARIFA / 1e6 for y in YP])
pd.DataFrame({"anio": np.r_[YH, YP], "dato": ["real"] * len(YH) + ["escenario"] * len(YP),
              "gasto_con_tarifa_USD_M": np.r_[VH, G_t], "gasto_tarifa_cero_USD_M": np.r_[VH, G_c],
              "visas_con_tarifa": np.r_[[np.nan] * len(YH), vis_t], "visas_tarifa_cero": np.r_[[np.nan] * len(YH), vis_c]}).round(0).to_csv(
    TAB / "t46_escenarios_con_historia.csv", index=False)
print("c_r", round(c_r), "c_i", round(c_i), "2025", round(C_TOT), "tarifa 2036", round(G_t[-1]), "cero 2036", round(G_c[-1]))


def grafico(G, vis, col, archivo, titulo, notas, recaudo_txt):
    Y = np.r_[YH, YP]; S = np.r_[VH, G]
    hoy = C_TOT
    reg, irr = personas(vis)
    fig, ax = plt.subplots(figsize=(10.4, 6.8)); fig.subplots_adjust(left=0.15, right=0.98, top=0.8, bottom=0.27)
    ax.fill_between(YP, hoy, G, where=G >= hoy - 1, interpolate=True, color=BLUE, alpha=0.18, lw=0, zorder=1)
    ax.fill_between(YP, hoy, G, where=G <= hoy + 1, interpolate=True, color=ORANGE, alpha=0.18, lw=0, zorder=1)
    ax.axhline(hoy, xmin=0.37, color=GRAY, lw=1, ls=":", zorder=2)
    ax.plot(YH, VH, color=HIST, lw=3.2, marker="o", ms=5.5, zorder=4)
    ax.plot(np.r_[2025, YP], np.r_[C_TOT, G], color=col, lw=3.4, marker="o", ms=5.5, zorder=4)
    for x_, v in zip(YH, VH):
        if x_ == 2020:
            ax.text(x_, v - 600, miles(v), ha="center", va="top", fontsize=9.5, fontweight="bold", color=HIST)
        elif x_ in (2021, 2022, 2023, 2024):
            ax.text(x_ - 0.12, v + 300, miles(v), ha="right", va="bottom", fontsize=9.5, fontweight="bold", color=HIST)
        else:
            ax.text(x_, v + 450, miles(v), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=HIST)
    ax.text(2036, G[-1] + (450 if G[-1] >= hoy else -450), miles(G[-1]), ha="center", va="bottom" if G[-1] >= hoy else "top",
            fontsize=12, fontweight="bold", color=col)
    ax.text(2022, 15_300, "Datos reales", fontsize=10.5, color=HIST, ha="center", va="top", style="italic")
    ax.text(2034.0, 15_300, "Escenario", fontsize=10.5, color=col, ha="center", va="top", style="italic")
    ax.axvline(2025.5, color="#b5bcc6", lw=0.8, zorder=1)
    ax.axvline(2031, color=GRAY, lw=0.8, ls="--", zorder=1)
    ax.text(2031.1, 2900, "Mayo de 2031:" + NL + "vence el PPT", fontsize=9.5, color=GRAY, va="top")
    for (x_, y_, txt, c_) in notas:
        ax.text(x_, y_, txt, fontsize=10.5, color=c_, ha="center", va="center", fontweight="bold", linespacing=1.3)
    ax.text(2018.9, 1000, recaudo_txt, fontsize=10.5, color=NAVY, va="center", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=NAVY, lw=0.8))
    ax.set_xticks(Y); ax.set_xticklabels([str(y) for y in Y], fontsize=9.5)
    ax.set_xlim(2018.5, 2036.5); ax.set_ylim(0, 16_000); ax.set_yticks(range(0, 16_001, 4_000))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: miles(v)))
    ax.set_ylabel("Millones de dólares al año", fontsize=10, color=GRAY)
    ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=9.5, colors="#444444", length=3)
    ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
    for s_ in ["top", "right"]:
        ax.spines[s_].set_visible(False)
    ax.spines["bottom"].set_color("#999999"); ax.spines["left"].set_color("#999999")
    # tabla de personas
    trans = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
    v_row = ["–"] * (len(YH) - 1) + [miles(BASE / 1e3)] + [miles(v / 1e3) for v in vis]
    r_row = [miles(v / 1e3) for v in np.r_[REGH, reg]]
    i_row = [miles(v / 1e3) for v in np.r_[IRRH, irr]]
    ax.text(2018.4, -0.11, "Personas, en miles:", transform=trans, ha="right", va="center", fontsize=9, color=GRAY, style="italic")
    for k_, (nom, row, c_) in enumerate([("Con Visa R", v_row, NAVY), ("Regulares", r_row, BLUE), ("Irregulares", i_row, ORANGE)]):
        yy = -0.165 - 0.055 * k_
        ax.text(2018.4, yy, nom, transform=trans, ha="right", va="center", fontsize=9.5, fontweight="bold", color=c_)
        for x_, txt in zip(Y, row):
            ax.text(x_, yy, txt, transform=trans, ha="center", va="center", fontsize=8.3, color=c_)
    fig.text(0.03, 0.965, titulo, fontsize=15, fontweight="bold", ha="left", va="top")
    fig.text(0.03, 0.86, "Gasto de los migrantes venezolanos en Colombia, millones de dólares al año. 2019-2025: datos reales (dólares de cada año);"
             + NL + "2026-2036: escenario a precios de 2025, todo lo demás constante.", fontsize=10, ha="left", va="top", color=GRAY)
    fig.text(0.03, 0.04, "Personas: Migración Colombia (regulares: PPT, PEP, visa o cédula; 2021-2023 estimados, 2025 a junio). Gasto por persona: GEIH y cuentas nacionales."
             + " Con permiso gastan 48 % más; con residencia, 8,8 % más.", fontsize=7.2, color=GRAY, ha="left")
    fig.text(0.03, 0.018, "Fuente: cálculos propios con DANE, EPM VIII-2025, Migración Colombia, Cancillería y Banco de la República; Ibáñez et al. (2025), JEEA; De Arcangelis y Joxhe (2015).",
             fontsize=7.2, color=GRAY, ha="left")
    fig.savefig(FIG / archivo, dpi=250, facecolor="white"); plt.close(fig)


caida_t = C_TOT - G_t[-1]
reg_t, _ = personas(vis_t); reg_c, _ = personas(vis_c)
pierden_t = 100 * (PPT - vis_t[-1]) / REG0
grafico(G_t, vis_t, ORANGE, "pr29a_escenario_tarifa_historia.png",
        "Escenario 1: si se mantiene la tarifa de USD 464, el gasto de los migrantes" + NL +
        f"venezolanos cae USD {miles(caida_t)} millones al año desde 2032",
        [(2033.8, 7_200, f"−{miles(caida_t)} al año frente a hoy:" + NL + f"el {pc(pierden_t, 0)} % de los regulares" + NL + "queda irregular y gasta 32 % menos", ORANGE)],
        f"Cancillería recauda USD {miles(rec.sum())} millones en cinco años (2027-2031)")
gan_c = (G_c - C_TOT)[(YP >= 2027) & (YP <= 2030)].max()
pierden_c = 100 * (PPT - vis_c[-1]) / REG0
grafico(G_c, vis_c, BLUE, "pr29b_escenario_cero_historia.png",
        "Escenario 2: con la Visa R gratis desde 2027, el gasto de los migrantes" + NL +
        f"venezolanos sube hasta USD {miles(gan_c)} millones al año y casi no cae cuando vence el PPT",
        [(2028.5, 14_700, f"+{miles(gan_c)} al año: con residencia" + NL + "permanente gastan 8,8 % más", BLUE),
         (2033.8, 9_800, f"−{miles(C_TOT - G_c[-1])} frente a hoy: solo el {pc(pierden_c, 0)} %" + NL + "de los regulares queda sin visa", ORANGE)],
        "Cancillería no recauda por la tarifa")

# ======================= pr30: Cancillería (todos pagan) frente a lo que pierde el país (negativo)
Y = np.arange(2019, 2037)
el = np.array([0 if y < 2027 else ELIG.get(y, 1.0) for y in Y])
nuevos = np.diff(np.r_[0, el])
fv = np.array([1.0 if y < 2031 else (7 / 12 if y == 2031 else 0.0) for y in Y])
c_ppt = c_r * PPT
recaudo = nuevos * PPT * TARIFA / 1e6
perd = c_ppt * el * BONO + c_ppt * (1 - 1 / 1.48) * (1 - fv) * (Y >= 2031)
ac_rec, ac_per = np.cumsum(recaudo), -np.cumsum(perd)
veces = -ac_per[-1] / ac_rec[-1]
print("c_ppt", round(c_ppt), "recaudo", round(ac_rec[-1]), "perdida", round(ac_per[-1]), "veces", round(veces, 1))
pd.DataFrame({"anio": Y, "recaudo_acumulado_USD_M": ac_rec, "perdida_acumulada_USD_M": ac_per}).round(1).to_csv(
    TAB / "t46b_cancilleria_vs_perdida.csv", index=False)

fig, ax = plt.subplots(figsize=(10.0, 6.0)); fig.subplots_adjust(left=0.1, right=0.96, top=0.8, bottom=0.1)
ax.fill_between(Y, 0, ac_per, color=BLUE, alpha=0.14, lw=0, zorder=1)
ax.fill_between(Y, 0, ac_rec, color=ORANGE, alpha=0.25, lw=0, zorder=1)
ax.plot(Y, ac_rec, color=ORANGE, lw=3.2, marker="o", ms=5, zorder=4)
ax.plot(Y, ac_per, color=BLUE, lw=3.4, marker="o", ms=5, zorder=4)
ax.axhline(0, color="#555555", lw=0.9, zorder=3)
ax.axvline(2031, color=GRAY, lw=0.8, ls="--", zorder=1)
ax.text(2030.9, -26_500, "Vence el PPT", fontsize=9.5, color=GRAY, ha="right", va="bottom")
ax.text(2019.2, ac_rec[-1] + 900, f"Lo máximo que recibiría Cancillería si todos pagaran: +USD {miles(ac_rec[-1])} M (una sola vez)",
        color=ORANGE, fontsize=11.5, fontweight="bold", ha="left", va="bottom")
ax.text(2035.9, ac_per[-1] - 500, f"Lo que pierde el país si quedan" + NL + f"irregulares: −USD {miles(-ac_per[-1])} M", color=BLUE, fontsize=11.5,
        fontweight="bold", ha="right", va="top")
ax.text(2033.2, -6_500, f"{miles(np.floor(veces))} veces más", fontsize=18, fontweight="bold", color=NAVY, ha="center", va="center")
ax.set_xticks(Y); ax.set_xticklabels([str(y) if (y - 2019) % 2 == 0 or y == 2036 else "" for y in Y], fontsize=10)
ax.set_xlim(2018.6, 2036.4); ax.set_ylim(-31_000, 4_500); ax.set_yticks(range(-30_000, 4_001, 5_000))
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("+" if v > 0 else "") + miles(v).replace("-", "−")))
ax.set_ylabel("Millones de dólares, acumulado", fontsize=10, color=GRAY)
ax.tick_params(axis="x", length=0); ax.tick_params(axis="y", labelsize=9.5, colors="#444444", length=3)
ax.grid(axis="y", color="#e6e9ee", lw=0.7, zorder=0)
for s_ in ["top", "right"]:
    ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_visible(False); ax.spines["left"].set_color("#999999")
fig.text(0.03, 0.965, "Aunque todos los migrantes con PPT pagaran la Visa R, Cancillería recibiría" + NL +
         f"{miles(np.floor(veces))} veces menos de lo que el país pierde si la tarifa los deja en la irregularidad",
         fontsize=15, fontweight="bold", ha="left", va="top")
fig.text(0.03, 0.855, "Millones de dólares de 2025, acumulados. Arriba lo que gana Cancillería; abajo lo que pierde el país en gasto de los hogares.",
         fontsize=10, ha="left", va="top", color=GRAY)
fig.text(0.03, 0.03, f"Recaudo: {miles(PPT)} titulares de PPT (Migración Colombia, jun-2025) x USD 464, cuando cumplen 5 años con PPT. Pérdida: sin residencia gastarían"
         + " 8,8 % menos y, al vencer el PPT, 32 % menos (Ibáñez et al., 2025, JEEA).", fontsize=7.2, color=GRAY, ha="left")
fig.text(0.03, 0.01, "Fuente: cálculos propios con DANE (GEIH, cuentas nacionales), EPM VIII-2025, Migración Colombia y Cancillería; De Arcangelis y Joxhe (2015).",
         fontsize=7.2, color=GRAY, ha="left")
fig.savefig(FIG / "pr30_cancilleria_vs_perdida.png", dpi=250, facecolor="white"); plt.close(fig)
