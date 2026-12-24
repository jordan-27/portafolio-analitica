"""Suma los votos por municipio en las elecciones presidenciales. No conserva candidatos ni partidos.

Uso: python 02_votos.py CARPETA   con los CSV de presidencia de la Registraduría (CEDAE)
https://cedae.registraduria.gov.co/datos-para-la-democracia/resultados-electorales/descarga-datos
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
ELEC = {"2006-1": "2006_presidencia_dta", **{f"{a}-{v}": f"{a}_presidencia_{n}_vuelta" for a in (2010, 2014, 2018) for v, n in ((1, "primera"), (2, "segunda"))}}
res = []
for e, patron in ELEC.items():
    f, = Path(sys.argv[1]).glob(patron + "*.csv")
    d = pd.read_csv(f, dtype={"codmpio": str})
    d["cod_mun"] = d["codmpio"].str.replace(r"\.0$", "", regex=True).str.zfill(5)
    t = d["primer_apellido"].fillna("").str.replace(r"\s+", " ", regex=True)
    d["tipo"] = t.map({"VOTOS EN BLANCO": "blanco", "VOTOS NULOS": "nulos", "TARJETAS NO MARCADAS": "no_marcados"}).fillna("candidatos")
    x = d.pivot_table(index="cod_mun", columns="tipo", values="votos", aggfunc="sum", fill_value=0).astype(int)
    x["exterior"] = d.groupby("cod_mun")["departamento"].first().eq("CONSULADOS")
    x["total"] = x[["candidatos", "blanco", "nulos", "no_marcados"]].sum(axis=1)
    assert x["total"].sum() == int(d["votos"].sum())
    x.insert(0, "eleccion", e)
    res.append(x.reset_index())
    print(e, f"{x['total'].sum():,}", "| exterior", f"{x.loc[x['exterior'], 'total'].sum():,}")
pd.concat(res).to_csv(BASE / "datos/votos_municipio.csv", index=False)
