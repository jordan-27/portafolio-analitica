"""Tablas descriptivas: evolución anual, estacionalidad, departamentos y municipios. Valida contra el INS."""
import numpy as np
import pandas as pd

from comun import SALIDAS, cargar

SALIDAS.mkdir(exist_ok=True)
d, pob = cargar()
crudo = pd.read_csv(SALIDAS.parent / "datos/dengue_municipio_semana.csv.gz")

# Totales publicados en los informes de evento del INS (incluyen casos procedentes del exterior)
INS = {2022: 67031, 2023: 128132, 2024: 312643}
tot = crudo[crudo["cod_eve"] != 580].groupby("ano")["casos"].sum()
assert all(tot[a] == v for a, v in INS.items()), "No coincide con los informes del INS"
assert crudo.query("ano == 2024 and cod_eve == 580")["casos"].sum() == 284

c = d[d["cod_eve"] != 580]
P = pob.groupby("ano")["poblacion"].sum()
a = pd.DataFrame({"casos": c.groupby("ano")["casos"].sum(), "graves": c[c["cod_eve"] == 220].groupby("ano")["casos"].sum(),
                  "muertes": d[d["cod_eve"] == 580].groupby("ano")["casos"].sum(), "municipios": c.groupby("ano")["cod_mun"].nunique()})
a["incidencia_100mil"] = a["casos"] / P * 1e5
a["pct_graves"] = 100 * a["graves"] / a["casos"]
a["letalidad_pct"] = 100 * a["muertes"] / a["casos"]
a.round(3).to_csv(SALIDAS / "resumen_anual.csv")

s = c[c["semana"] <= 52].pivot_table(index="semana", columns="ano", values="casos", aggfunc="sum")
r = s / s.mean()
pd.DataFrame({"indice_mediano": r.median(axis=1), "p25": r.quantile(.25, axis=1), "p75": r.quantile(.75, axis=1)}).round(3).to_csv(
    SALIDAS / "estacionalidad.csv")

m = c.groupby("cod_mun")["casos"].sum().sort_values(ascending=False)
m = m[m.index.isin(pob["cod_mun"])]
ac = m.cumsum() / m.sum()
print("Municipios que suman 50 % y 80 %:", int((ac < .5).sum() + 1), int((ac < .8).sum() + 1))

pob["dep"] = pob["cod_mun"].str[:2]
dep = (c.pivot_table(index="dep", columns="ano", values="casos", aggfunc="sum", fill_value=0)
       / pob.pivot_table(index="dep", columns="ano", values="poblacion", aggfunc="sum") * 1e5)
dep.insert(0, "departamento", c.groupby("dep")["departamento_ocurrencia"].first())
dep.round(1).to_csv(SALIDAS / "incidencia_departamento.csv")
print(a.round(2).tail(6))
