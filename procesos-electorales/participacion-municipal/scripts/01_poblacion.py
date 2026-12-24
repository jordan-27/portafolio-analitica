"""Resume la población de 18 años o más y la proporción urbana por municipio (DANE), años electorales 2006-2018.

Uso: python 01_poblacion.py CARPETA   con los dos Excel municipales por sexo y edad:
  DCD-area-sexo-edad-proypoblacion-Mun-2005-2017_VP.xlsx y PPED-AreaSexoEdadMun-2018-2042_VP.xlsx
https://www.dane.gov.co/index.php/estadisticas-por-tema/demografia-y-poblacion/proyecciones-de-poblacion
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import openpyxl
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ARCHIVOS = [("DCD-area-sexo-edad-proypoblacion-Mun-2005-2017_VP.xlsx", 0, 12, 3, {2006, 2010, 2014, 2017}),
            ("PPED-AreaSexoEdadMun-2018-2042_VP.xlsx", 2, 9, 2, {2018})]


def leer(a):
    ruta, hoja, fila_enc, col_mun, anios = a
    h = openpyxl.load_workbook(ruta, read_only=True).worksheets[hoja]
    filas, cols, previo = [], None, 0
    for i, r in enumerate(h.iter_rows(min_row=fila_enc, values_only=True)):
        if i == 0:
            # Solo columnas por sexo y edad simple desde los 18 años, para no contar dos veces los totales
            cols = [j for j, n in enumerate(r) if (m := re.match(r"(Hombres|Mujeres)[ _](\d+)", str(n))) and int(m[2]) >= 18]
            todas = [j for j, n in enumerate(r) if re.match(r"(Hombres|Mujeres)[ _]\d+", str(n))]
            continue
        if r[4] is None or not str(r[4]).isdigit() or int(r[4]) not in anios:
            if max(anios) == 2018 and r[4] is not None and str(r[4]).isdigit() and int(r[4]) > 2018 and len(filas) > 3300:
                break
            continue
        filas.append((str(r[col_mun]).zfill(5), int(r[4]), str(r[5]).strip(), sum(int(r[j]) for j in cols), sum(int(r[j]) for j in todas)))
    print(Path(ruta).name, "columnas 18+:", len(cols), "de", len(todas), "| filas", len(filas))
    return filas


if __name__ == "__main__":
    c = Path(sys.argv[1])
    with ProcessPoolExecutor(2) as ex:
        filas = sum(ex.map(leer, [(str(c / a[0]), *a[1:]) for a in ARCHIVOS]), [])
    d = pd.DataFrame(filas, columns=["cod_mun", "ano", "area", "pob18", "pob"])
    d = d[~d["area"].str.lower().str.startswith("total")]
    d["urb"] = d["pob18"].where(d["area"].str.startswith("Cabecera"), 0)
    r = d.groupby(["cod_mun", "ano"])[["pob18", "urb", "pob"]].sum().reset_index()
    r["pct_urbano"] = (100 * r["urb"] / r["pob18"]).round(1)
    r[["cod_mun", "ano", "pob18", "pct_urbano", "pob"]].to_csv(BASE / "datos/poblacion_18.csv", index=False)
    print(r.groupby("ano")[["pob18", "pob"]].sum(), r.groupby("ano").size())
