"""Visa-R / 42: consumo de los migrantes venezolanos REGULARES en Colombia, 2019-2025.
Cantidad de personas: Migración Colombia. Regulares = todos los que no están en situación irregular: regulares por
ingreso o cédula de extranjería, PEP, PPT autorizado y en proceso de regularización del ETPV (es la definición que usa
Migración Colombia cuando dice, por ejemplo, que "el 83 % cuenta con un estatus regular").
Consumo por persona: GEIH (ingreso laboral) + cuentas nacionales (DANE), mismo método que Code/34; un regular consume
48 % más que un irregular (Ibáñez et al., 2025), así que el consumo por regular = promedio x 1,48 / (1 - r + 1,48 r),
con r = proporción de regulares de ese año.
2019-2021: consumo por persona estimado (la GEIH disponible no los cubre bien); ver más abajo.
2022 y 2023: no hay desglose oficial a diciembre a la mano; la proporción de irregulares se interpola entre feb-2022
(11,9 %) y mar-2024 (17,0 %) y se aplica al total de diciembre.
Salida: Outputs/tables/t42_consumo_venezolanos_2019_2025.csv"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "Outputs" / "tables"

# ---- Migración Colombia: venezolanos en Colombia (corte de diciembre, salvo 2025)
MIG = {2019: (1_771_237, "31-dic-2019"), 2020: (1_729_537, "dic-2020"), 2021: (1_842_390, "dic-2021"),
       2022: (2_896_748, "dic-2022"), 2023: (2_864_796, "dic-2023"), 2024: (2_815_611, "31-dic-2024"),
       2025: (2_831_561, "31-ago-2025")}
# ---- TRM promedio anual (Banco de la República); 2025 = la usada en todo el proyecto
TRM = {2019: 3281.09, 2020: 3693.36, 2021: 3743.09, 2022: 4255.44, 2023: 4325.05, 2024: 4071.35, 2025: 4052.86}

# ---- consumo de los hogares por año (DANE, enfoque del gasto, precios corrientes; billones)
d = pd.read_excel(ROOT / "Datos" / "DANE" / "anex-GastoCorriente-IIItrim2026.xlsx", "Cuadro 1", header=None)
anio = d.iloc[9].ffill()
fila = [r for r in range(12, 21) if str(d.loc[r, 0]).strip() == "P.311 + P.313 + P.323"][0]
CH = {y: d.loc[fila, [c for c in d.columns[2:] if str(anio[c])[:4] == str(y)]].astype(float).sum() / 1e3 for y in MIG}

# ---- GEIH 2022-2025: participación y venezolanos captados
g = pd.read_pickle(ROOT / "Datos" / "geih_migracion_2021_2026.pkl")
g = g[(g.anio >= 2022) & (g.anio <= 2025)][["anio", "mes", "fex_c18", "pais_nac", "nacionalidad", "inglabo"]].apply(pd.to_numeric, errors="coerce")
geih = {}
for a_, gg in g.groupby("anio"):
    w = gg.fex_c18 / gg.mes.nunique(); ven = (gg.pais_nac == 862) & (gg.nacionalidad == 3)
    s_ = (gg.inglabo.fillna(0) * w)[ven].sum() / (gg.inglabo.fillna(0) * w).sum()
    sc = 0.9 * s_ / (0.9 * s_ + 1 - s_)
    geih[int(a_)] = dict(s_ing=s_, s_cons=sc, n_geih=w[ven].sum(), c_pc=CH[int(a_)] * 1e12 * sc / w[ven].sum())
k = np.mean([geih[y]["c_pc"] / (CH[y] * 1e12) for y in geih])        # consumo por venezolano / consumo de los hogares

# ---- Migración Colombia: total e irregulares por año (cortes disponibles)
#   2019 dic: 1.771.237 total, 754.085 regulares, 1.017.152 irregulares
#   2020 dic: 1.729.537 total, 762.823 regulares, 966.714 irregulares
#   2021 ago: 1.842.390 total = 344.688 regulares + 1.182.059 en proceso (ETPV, incluye PEP) + 315.643 irregulares
#   2022 feb: 2.477.588 total, 295.038 irregulares (11,9 %)      2024 mar: 2.839.150 total, 482.849 irregulares (17,0 %)
#   2024 dic: 2.815.611 total = 86.413 regulares + 1.939.978 PPT + 334.697 en proceso + 454.514 irregulares
#   2025 jun: 2.828.195 total, 1.947.552 con PPT, 479.523 irregulares (tablero de Migración Colombia)
def irr_interp(meses_desde_feb22):
    return 0.11908 + (0.17007 - 0.11908) * meses_desde_feb22 / 25
REG = {2019: (1_771_237, 1_017_152, "dic-2019"), 2020: (1_729_537, 966_714, "dic-2020"),
       2021: (1_842_390, 315_643, "ago-2021"),
       2022: (2_896_748, round(2_896_748 * irr_interp(10)), "dic-2022 (irregulares interpolados)"),
       2023: (2_864_796, round(2_864_796 * irr_interp(22)), "dic-2023 (irregulares interpolados)"),
       2024: (2_815_611, 454_514, "31-dic-2024"), 2025: (2_828_195, 479_523, "jun-2025")}

rows = []
for y in MIG:
    n, irr, corte = REG[y]
    reg = n - irr; r = reg / n
    est = y not in geih
    c_prom = k * CH[y] * 1e12 if est else geih[y]["c_pc"]
    c_reg = c_prom * 1.48 / (1 - r + 1.48 * r)
    tot = c_reg * reg / 1e12
    rows.append({"anio": y, "corte_Migracion": corte, "venezolanos_total": n, "irregulares": irr, "regulares": reg,
                 "pct_regulares": round(100 * r, 1),
                 "consumo_por_regular_millones_COP": round(c_reg / 1e6, 2), "consumo_por_regular_USD": round(c_reg / TRM[y]),
                 "consumo_regulares_billones_COP": round(tot, 2), "pct_consumo_hogares": round(100 * tot / CH[y], 2),
                 "consumo_regulares_USD_M": round(tot * 1e12 / TRM[y] / 1e6), "consumo_hogares_DANE_billones": round(CH[y], 1),
                 "TRM_promedio": TRM[y], "consumo_por_persona": "estimado (promedio 2022-2025)" if est else "GEIH"})
t = pd.DataFrame(rows)
t.to_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv", index=False)
pd.set_option("display.width", 250); print(t.to_string(index=False))
