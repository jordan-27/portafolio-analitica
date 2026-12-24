"""Participación = votos / población de 18 años o más. Evolución, territorio, persistencia y cambio entre vueltas."""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from esda.moran import Moran
from libpysal.weights import Queen
from scipy.stats import spearmanr

BASE = Path(__file__).resolve().parents[1]
RAIZ = BASE.parents[1]
SAL = BASE / "salidas"
SAL.mkdir(exist_ok=True)
v = pd.read_csv(BASE / "datos/votos_municipio.csv", dtype={"cod_mun": str})
p = pd.read_csv(BASE / "datos/poblacion_18.csv", dtype={"cod_mun": str})
g = gpd.read_file(RAIZ / "salud/dengue-colombia/datos/municipios_simplificado.gpkg")

# Empalme entre las dos series del DANE: cambio 2017-2018 frente al ritmo anual 2014-2017
w = p.pivot(index="cod_mun", columns="ano", values="pob18")
esperado = w[2017] * (w[2017] / w[2014]) ** (1 / 3)
dif = 100 * (w[2018] / esperado - 1)
print(f"Empalme 2018: nacional {100 * (w[2018].sum() / esperado.sum() - 1):.1f} %, mediana municipal {dif.median():.1f} %, p5-p95 {dif.quantile(.05):.1f} a {dif.quantile(.95):.1f} %")

v["ano"] = v["eleccion"].str[:4].astype(int)
d = v[~v["exterior"]].merge(p, on=["cod_mun", "ano"], how="outer")
d = d[d["ano"] != 2017]
sin = d[d["pob18"].isna() & d["total"].notna()]
print("Votos sin municipio en DANE:", sin.groupby("eleccion")["total"].sum().astype(int).to_dict(), sin["cod_mun"].unique()[:12])
d = d[d["pob18"].notna() & d["eleccion"].notna()].copy()
d["part"] = 100 * d["total"] / d["pob18"]
d = d.merge(g[["cod_mun", "municipio", "departamento", "cod_dpto"]], on="cod_mun", how="inner")

nac = d.groupby("eleccion").agg(votos=("total", "sum"), pob18=("pob18", "sum"), municipios=("cod_mun", "size"), mediana=("part", "median"), p10=("part", lambda s: s.quantile(.1)),
                               p90=("part", lambda s: s.quantile(.9)), sobre100=("part", lambda s: int((s > 100).sum())), blanco=("blanco", "sum"), nulos=("nulos", "sum"), no_marcados=("no_marcados", "sum"))
nac["participacion"] = 100 * nac["votos"] / nac["pob18"]
for k in ("blanco", "nulos", "no_marcados"):
    nac["pct_" + k] = 100 * nac.pop(k) / nac["votos"]
print(nac.round(2).to_string()); nac.round(3).to_csv(SAL / "resumen_nacional.csv")

T = d.pivot(index="cod_mun", columns="eleccion", values="part")
nom = g.set_index("cod_mun")[["municipio", "departamento"]]
print("min/max 2018-2\n", T["2018-2"].describe().round(1).to_dict())
for e in ("2018-1", "2018-2"):
    s = T[e].sort_values(); print(e, "menor", [(nom.municipio[k], nom.departamento[k], round(x, 1)) for k, x in s.head(8).items()]); print("mayor", [(nom.municipio[k], nom.departamento[k], round(x, 1)) for k, x in s.tail(8).items()])

gg = g[(g["cod_dpto"] != "88")].set_index("cod_mun")
filas = []
for e in T.columns:
    s = T[e].reindex(gg.index).dropna().clip(upper=100)
    W = Queen.from_dataframe(gg.loc[s.index].reset_index(), use_index=False, silence_warnings=True); W.transform = "r"
    m = Moran(s.to_numpy(), W, permutations=999, seed=2026) if "seed" in Moran.__init__.__code__.co_varnames else (np.random.seed(2026), Moran(s.to_numpy(), W, permutations=999))[1]
    x = d[d["eleccion"] == e].set_index("cod_mun")
    filas.append({"eleccion": e, "moran_I": m.I, "p_moran": m.p_sim, "rho_urbano": spearmanr(x["part"], x["pct_urbano"])[0], "rho_poblacion": spearmanr(x["part"], x["pob18"])[0]})
M = pd.DataFrame(filas); print(M.round(3).to_string()); M.round(4).to_csv(SAL / "patron_territorial.csv", index=False)

C = T.corr(method="spearman"); print(C.round(2).to_string()); C.round(3).to_csv(SAL / "persistencia.csv")
Q = T[["2006-1", "2010-1", "2014-1", "2018-1"]].dropna(); q = Q.apply(lambda s: pd.qcut(s, 5, labels=False))
print("Siempre en el quinto más bajo (1ª vuelta):", int((q == 0).all(axis=1).sum()), "| más alto:", int((q == 4).all(axis=1).sum()), "de", len(q), "| al azar se esperarían", round(len(q) * .2 ** 4, 1))

cam = []
for a in (2010, 2014, 2018):
    x = d[d["eleccion"].isin([f"{a}-1", f"{a}-2"])].pivot(index="cod_mun", columns="eleccion", values="total").dropna()
    r = x[f"{a}-2"].sum() / x[f"{a}-1"].sum() - 1
    b = x[f"{a}-2"] / x[f"{a}-1"] - 1
    dep = x.groupby(x.index.str[:2]).sum(); z = (100 * (dep[f"{a}-2"] / dep[f"{a}-1"] - 1)).sort_values()
    nd = g.drop_duplicates("cod_dpto").set_index("cod_dpto")["departamento"]
    cam.append({"ano": a, "cambio_votos_pct": 100 * r, "municipios_suben_pct": 100 * (b > 0).mean()}); print(a, [(nd[k], round(t, 1)) for k, t in pd.concat([z.head(3), z.tail(5)]).items()])
print(pd.DataFrame(cam).round(1)); pd.DataFrame(cam).round(3).to_csv(SAL / "cambio_entre_vueltas.csv", index=False)
dep = d.groupby(["departamento", "eleccion"])[["total", "pob18"]].sum(); dep = (100 * dep["total"] / dep["pob18"]).unstack(); print(dep.round(1).to_string()); dep.round(2).to_csv(SAL / "participacion_departamento.csv")
d[["cod_mun", "municipio", "departamento", "eleccion", "total", "pob18", "part", "pct_urbano"]].round(2).to_csv(SAL / "participacion_municipio.csv", index=False)
