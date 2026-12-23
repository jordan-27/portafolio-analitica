"""Resume la población municipal total del DANE (2007-2024) a partir de los Excel oficiales.

Uso: python 02_poblacion.py CARPETA_CON_LOS_EXCEL
Archivos: DCD-area-proypoblacion-Mun-2005-2017_VP.xlsx y PPED-AreaMun-2018-2042_VP.xlsx
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ORIGEN = Path(sys.argv[1])


def leer(archivo, hoja, fila):
    d = pd.read_excel(ORIGEN / archivo, sheet_name=hoja, header=fila, dtype={"MPIO": str})
    d = d.rename(columns={d.columns[5]: "area", d.columns[6]: "poblacion", "AÑO": "ano", "MPIO": "cod_mun"})
    d = d.dropna(subset=["poblacion", "cod_mun"])
    d = d[d["area"].str.strip().str.lower() == "total"]
    return d[["cod_mun", "ano", "poblacion"]]


p = pd.concat([leer("DCD-area-proypoblacion-Mun-2005-2017_VP.xlsx", 0, 11),
               leer("PPED-AreaMun-2018-2042_VP.xlsx", "PobMunicipalxÁrea", 7)])
p = p[p["ano"].between(2007, 2024)].astype({"ano": int, "poblacion": int})
assert not p.duplicated(["cod_mun", "ano"]).any()
p.sort_values(["cod_mun", "ano"]).to_csv(BASE / "datos/poblacion_municipal.csv", index=False)
print(p.groupby("ano")["poblacion"].agg(["sum", "size"]))
