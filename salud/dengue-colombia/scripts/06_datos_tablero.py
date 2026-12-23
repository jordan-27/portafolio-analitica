"""Genera docs/salud/datos.js con series semanales, municipios, límites simplificados y pronósticos."""
import json
import re

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import affinity

from comun import BASE, DATOS, SALIDAS, SIN_TRANSMISION, canal_endemico, cargar

d, pob = cargar()
pob["dep"] = pob["cod_mun"].str[:2]
c = d[d["cod_eve"] != 580]
idx = c.groupby(["ano", "semana"]).size().index
ANIOS = sorted(c["ano"].unique().tolist())
NOMBRES = {"05": "Antioquia", "08": "Atlántico", "13": "Bolívar", "15": "Boyacá", "17": "Caldas", "18": "Caquetá", "19": "Cauca",
           "20": "Cesar", "23": "Córdoba", "25": "Cundinamarca", "27": "Chocó", "41": "Huila", "44": "La Guajira", "47": "Magdalena",
           "50": "Meta", "52": "Nariño", "54": "Norte de Santander", "63": "Quindío", "66": "Risaralda", "68": "Santander",
           "70": "Sucre", "73": "Tolima", "76": "Valle del Cauca", "81": "Arauca", "85": "Casanare", "86": "Putumayo",
           "88": "San Andrés y Providencia", "91": "Amazonas", "94": "Guainía", "95": "Guaviare", "97": "Vaupés", "99": "Vichada"}

pron = pd.read_csv(SALIDAS / "pronosticos_ensamble.csv.gz", dtype={"dep": str})


def territorio(dep):
    f = (lambda x: x) if dep == "00" else (lambda x: x[x["dep"] == dep])
    x, m, p = f(c), f(d[d["cod_eve"] == 580]), f(pob)
    anual = lambda y: y.groupby("ano")["casos"].sum().reindex(ANIOS, fill_value=0).tolist()
    r = {"c": dep, "n": "Colombia" if dep == "00" else NOMBRES[dep],
         "s": x.groupby(["ano", "semana"])["casos"].sum().reindex(idx, fill_value=0).tolist(),
         "g": anual(x[x["cod_eve"] == 220]), "m": anual(m), "p": p.groupby("ano")["poblacion"].sum().reindex(ANIOS).tolist()}
    q = pron[pron["dep"] == dep].sort_values(["h", "ano", "semana"])
    dec = 0 if dep == "00" else 1
    r["f"] = {str(h): [g[k].round(dec).tolist() for k in ("pred", "li80", "ls80")] for h, g in q.groupby("h")}
    return r


terr = [territorio(k) for k in ["00", *NOMBRES]]

# Comprobación: el canal endémico del tablero se calcula en el navegador; se deja un valor de control
nac = pd.Series(terr[0]["s"], idx) / pd.Series(terr[0]["p"], ANIOS).reindex(idx.get_level_values(0)).to_numpy() * 1e5
control = {str(a): [round(float(v), 4) for v in canal_endemico(nac.to_frame(), a)[20][:, 0]] for a in (2012, 2020, 2024)}

# Municipios y geometría. San Andrés se acerca a la costa y se amplía para que sea visible.
g = gpd.read_file(DATOS / "municipios_simplificado.gpkg")
isla = g["cod_dpto"] == "88"
cen = g[isla].union_all().envelope.centroid
minx, _, _, maxy = g[~isla].total_bounds
g.loc[isla, "geometry"] = [affinity.translate(affinity.scale(x, 4, 4, origin=cen), minx + 90000 - cen.x, maxy - 170000 - cen.y)
                           for x in g.loc[isla, "geometry"]]
minx, miny, maxx, maxy = g.total_bounds


def trazo(geom, minimo=0):
    out = []
    for p in (geom.geoms if geom.geom_type == "MultiPolygon" else [geom]):
        if p.area < minimo:
            continue
        for r in [p.exterior, *p.interiors]:
            out.append("M" + "L".join(f"{(x - minx) / 1000:.1f} {(maxy - y) / 1000:.1f}" for x, y in list(r.coords)[:-1]) + "Z")
    return "".join(out)


cm = c.pivot_table(index="cod_mun", columns="ano", values="casos", aggfunc="sum", fill_value=0).reindex(columns=ANIOS, fill_value=0)
pm = pob.pivot_table(index="cod_mun", columns="ano", values="poblacion", aggfunc="sum")
cero = [0] * len(ANIOS)
mun = [{"n": re.sub(r"(?<= )(De|Del|La|Las|Los|El|Y)(?= )", lambda x: x[0].lower(), f.municipio.title()), "c": f.cod_dpto, "k": cm.loc[f.cod_mun].tolist() if f.cod_mun in cm.index else cero,
        "p": [None if np.isnan(v) else int(v) for v in pm.loc[f.cod_mun]] if f.cod_mun in pm.index else [None] * len(ANIOS),
        "d": trazo(f.geometry)} for f in g.itertuples()]
lim = g.dissolve("cod_dpto")
ev = pd.read_csv(SALIDAS / "evaluacion_modelos.csv")
datos = {"anios": ANIOS, "sem": [[int(a), int(s)] for a, s in idx], "vista": [round((maxx - minx) / 1000), round((maxy - miny) / 1000)],
         "terr": terr, "mun": mun, "dep": [{"c": k, "d": trazo(v)} for k, v in lim.geometry.items()], "sin": SIN_TRANSMISION,
         "control": control, "ev": ev[["h", "modelo", "mae", "error_log", "cob80"]].round(3).values.tolist()}
salida = BASE.parents[1] / "docs/salud/datos.js"
salida.write_text("window.DATOS=" + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
print(len(mun), "municipios |", len(terr), "territorios |", salida.stat().st_size // 1024, "KB")
sin = c[~c["cod_mun"].isin(g["cod_mun"])]["casos"].sum()
print("Casos sin municipio identificado:", sin, f"({100 * sin / c['casos'].sum():.2f} %)")
