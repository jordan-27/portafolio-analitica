"""Descarga los casos semanales de dengue por municipio desde datos.gov.co (INS, SIVIGILA).

Eventos: 210 dengue, 220 dengue grave, 580 mortalidad por dengue.
2007-2021 sale de 4hyg-wa9d y 2022-2024 de wns8-p38i (2022 está en ambas y coincide).
"""
import io
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
CAMPOS = "ano,semana,cod_eve,cod_dpto_o,cod_mun_o,departamento_ocurrencia,municipio_ocurrencia"


def anio(a):
    conjunto = "4hyg-wa9d" if a <= 2021 else "wns8-p38i"
    q = urllib.parse.urlencode({
        "$select": CAMPOS + ",sum(conteo) as casos",
        "$where": f"ano={a} and cod_eve in(210,220,580)",
        "$group": CAMPOS, "$order": CAMPOS, "$limit": 50000})
    for intento in range(4):
        try:
            with urllib.request.urlopen(f"https://www.datos.gov.co/resource/{conjunto}.csv?{q}", timeout=90) as r:
                d = pd.read_csv(io.BytesIO(r.read()))
            assert len(d) < 50000, "Resultado truncado"
            return d
        except OSError:
            time.sleep(3 * (intento + 1))
    raise RuntimeError(f"No se pudo descargar {a}")


with ThreadPoolExecutor(4) as ex:
    datos = pd.concat(ex.map(anio, range(2007, 2025)), ignore_index=True)
datos.to_csv(BASE / "datos/dengue_municipio_semana.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
print(len(datos), "filas")
print(datos.pivot_table(index="ano", columns="cod_eve", values="casos", aggfunc="sum"))
