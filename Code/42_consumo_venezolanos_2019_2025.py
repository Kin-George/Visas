"""Visa-R / 42: consumo de los migrantes venezolanos en Colombia, 2019-2025.
Cantidad de personas: Migración Colombia (la GEIH capta muchos menos venezolanos que los registros administrativos).
Consumo por persona: GEIH (ingreso laboral) + cuentas nacionales (DANE), mismo método que Code/34:
  1. Participación venezolana en el ingreso laboral (GEIH) -> en el consumo, descontando 10 % de remesas: 0,9 s / (0,9 s + 1 - s).
  2. Consumo de los venezolanos según la GEIH = consumo de los hogares del año (DANE, precios corrientes) x esa participación.
  3. Consumo por venezolano = ese consumo / venezolanos que capta la GEIH.
  4. Consumo total = consumo por venezolano x venezolanos según Migración Colombia.
2019-2021: la GEIH disponible (2021-2026) casi no identifica a los venezolanos en 2021 y no cubre 2019-2020. Para esos años el
consumo por venezolano se estima como el promedio 2022-2025 de su relación con el consumo de los hogares de cada año.
Venezolanos = nacidos en Venezuela con nacionalidad solo extranjera.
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

rows = []
for y in MIG:
    n, corte = MIG[y]
    est = y not in geih
    c_pc = k * CH[y] * 1e12 if est else geih[y]["c_pc"]
    tot = c_pc * n / 1e12
    rows.append({"anio": y, "venezolanos_Migracion": n, "corte_Migracion": corte,
                 "venezolanos_GEIH": np.nan if est else round(geih[y]["n_geih"]),
                 "consumo_hogares_DANE_billones": round(CH[y], 1),
                 "consumo_por_venezolano_millones_COP": round(c_pc / 1e6, 2),
                 "consumo_por_venezolano_USD": round(c_pc / TRM[y]),
                 "consumo_venezolanos_billones_COP": round(tot, 2),
                 "pct_consumo_hogares": round(100 * tot / CH[y], 2),
                 "consumo_venezolanos_USD_M": round(tot * 1e12 / TRM[y] / 1e6),
                 "TRM_promedio": TRM[y],
                 "consumo_por_persona": "estimado (promedio 2022-2025)" if est else "GEIH"})
t = pd.DataFrame(rows)
t.to_csv(TAB / "t42_consumo_venezolanos_2019_2025.csv", index=False)
pd.set_option("display.width", 250); print(t.to_string(index=False))
print("k", k, {y: round(100 * v["s_cons"], 3) for y, v in geih.items()})
