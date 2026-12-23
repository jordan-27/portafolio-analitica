"""Carga y depuración compartidas por los análisis."""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATOS, SALIDAS, FIGURAS = BASE / "datos", BASE / "salidas", BASE / "figura"
SIN_TRANSMISION = "11"   # Bogotá: por su altitud no tiene transmisión local


def cargar():
    """Casos con departamento de ocurrencia en Colombia. Excluye exterior y procedencia desconocida."""
    d = pd.read_csv(DATOS / "dengue_municipio_semana.csv.gz")
    d = d[d["cod_dpto_o"] > 1].copy()
    d["cod_mun"] = d["cod_mun_o"].astype(str).str.zfill(5)
    d["dep"] = d["cod_dpto_o"].astype(str).str.zfill(2)
    pob = pd.read_csv(DATOS / "poblacion_municipal.csv", dtype={"cod_mun": str})
    pob["dep"] = pob["cod_mun"].str[:2]
    return d, pob


def panel():
    """Matrices semana x departamento de casos (dengue + dengue grave) e incidencia por 100.000."""
    d, pob = cargar()
    c = d[(d["cod_eve"] != 580) & (d["dep"] != SIN_TRANSMISION)]
    casos = c.pivot_table(index=["ano", "semana"], columns="dep", values="casos", aggfunc="sum", fill_value=0).sort_index()
    p = pob.pivot_table(index="ano", columns="dep", values="poblacion", aggfunc="sum")[casos.columns]
    p = p.loc[casos.index.get_level_values("ano")].set_axis(casos.index)
    return casos, p


def canal_endemico(inc, anio, previos=7, ventana=1):
    """Percentiles 25, 50 y 75 de la incidencia en los 7 años previos, con +/-1 semana de ventana."""
    s = inc.index.get_level_values("semana").to_numpy()
    a = inc.index.get_level_values("ano").to_numpy()
    base = (a >= anio - previos) & (a < anio)
    q = {}
    for w in np.unique(s[a == anio]):
        ref = min(w, 52)
        dist = np.abs(np.minimum(s, 52) - ref)
        q[w] = np.percentile(inc.to_numpy()[base & (np.minimum(dist, 52 - dist) <= ventana)], [25, 50, 75], axis=0)
    return q
