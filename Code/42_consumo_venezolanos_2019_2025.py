"""Visa-R / 42: consumo de los migrantes venezolanos REGULARES en Colombia, 2019-2025 (definición estricta).
Regulares = solo quienes ya tienen estatus regular: PPT autorizado, PEP vigente, visa o cédula de extranjería, o ingreso
regular sin superar el tiempo de permanencia. NO incluye a quienes están "en proceso de regularización" del ETPV.
Cantidad de personas: Migración Colombia. Consumo por persona: GEIH (ingreso laboral) + cuentas nacionales (DANE), mismo
método que Code/34; un regular consume 48 % más que un irregular (Ibáñez et al., 2025): consumo por regular =
promedio x 1,48 / (1 - r + 1,48 r), con r = regulares / total de ese año.
2019-2021: el consumo por persona se estima (la GEIH disponible no cubre bien esos años).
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

# ---- Migración Colombia: venezolanos con estatus regular en firme (sin "en proceso")
#   2019 dic: 754.085 regulares (incluye PEP) de 1.771.237           -> oficial
#   2020 dic: 762.823 regulares de 1.729.537                          -> oficial
#   2021 dic: 344.688 regulares (ago-2021) + 224.000 PPT aprobados (Migración Colombia, 10-dic-2021)       -> suma de dos cortes
#   2022 dic: PPT autorizados estimados + otros regulares interpolados                                     -> estimado
#   2023 dic: ídem                                                                                         -> estimado
#      PPT autorizados = 1.939.978 (dic-2024) x proporción de titulares que ya tenían PPT ese año (EPM: 81,2 % en 2022,
#      96,3 % en 2023); cuadra con ~1 millón en jun-2022, ~1,4 millones en sep-2022 y 1.931.114 en mar-2024.
#      Otros regulares: interpolados entre 333.806 (feb-2022) y 73.684 (mar-2024).
#   2024 dic: 86.413 regulares + 1.939.978 PPT autorizados = 2.026.391 de 2.815.611                       -> oficial
#   2025 jun: 1.947.552 con PPT (tablero) + 86.413 otros regulares (se mantiene el dato de dic-2024)        -> casi oficial
otros = lambda m: 333_806 + (73_684 - 333_806) * m / 25           # meses desde feb-2022
REG = {2019: (1_771_237, 754_085, "dic-2019", "oficial"),
       2020: (1_729_537, 762_823, "dic-2020", "oficial"),
       2021: (1_842_390, 344_688 + 224_000, "ago/dic-2021", "suma de cortes"),
       2022: (2_896_748, round(1_939_978 * 0.812 + otros(10)), "dic-2022", "estimado"),
       2023: (2_864_796, round(1_939_978 * 0.963 + otros(22)), "dic-2023", "estimado"),
       2024: (2_815_611, 86_413 + 1_939_978, "31-dic-2024", "oficial"),
       2025: (2_828_195, 1_947_552 + 86_413, "jun-2025", "PPT oficial + otros de dic-2024")}

rows = []
for y in MIG:
    n, reg, corte, tipo = REG[y]
    r = reg / n
    est = y not in geih
    c_prom = k * CH[y] * 1e12 if est else geih[y]["c_pc"]
    c_reg = c_prom * 1.48 / (1 - r + 1.48 * r)
    tot = c_reg * reg / 1e12
    rows.append({"anio": y, "corte_Migracion": corte, "dato_regulares": tipo, "venezolanos_total": n, "regulares": reg,
                 "pct_regulares": round(100 * r, 1),
                 "consumo_por_regular_millones_COP": round(c_reg / 1e6, 2), "consumo_por_regular_USD": round(c_reg / TRM[y]),
                 "consumo_regulares_billones_COP": round(tot, 2), "pct_consumo_hogares": round(100 * tot / CH[y], 2),
                 "consumo_regulares_USD_M": round(tot * 1e12 / TRM[y] / 1e6), "consumo_hogares_DANE_billones": round(CH[y], 1),
                 "TRM_promedio": TRM[y], "consumo_por_persona": "estimado (promedio 2022-2025)" if est else "GEIH"})
t = pd.DataFrame(rows)
t.to_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv", index=False)
pd.set_option("display.width", 250); print(t.to_string(index=False))
