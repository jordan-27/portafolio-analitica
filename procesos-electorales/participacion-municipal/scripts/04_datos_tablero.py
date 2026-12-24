"""Genera docs/electoral/datos.js: votos totales, población de 18 años o más y límites simplificados."""
import json
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely import affinity

BASE = Path(__file__).resolve().parents[1]
RAIZ = BASE.parents[1]
v = pd.read_csv(BASE / "datos/votos_municipio.csv", dtype={"cod_mun": str}).pivot(index="cod_mun", columns="eleccion", values="total")
p = pd.read_csv(BASE / "datos/poblacion_18.csv", dtype={"cod_mun": str}).pivot(index="cod_mun", columns="ano", values="pob18")[[2006, 2010, 2014, 2018]]
g = gpd.read_file(RAIZ / "salud/dengue-colombia/datos/municipios_simplificado.gpkg")

# San Andrés y Providencia se amplía y se acerca a la costa para que sea visible
isla = g["cod_dpto"] == "88"
cen = g[isla].union_all().envelope.centroid
minx, _, _, maxy = g[~isla].total_bounds
g.loc[isla, "geometry"] = [affinity.translate(affinity.scale(x, 4, 4, origin=cen), minx + 90000 - cen.x, maxy - 170000 - cen.y) for x in g.loc[isla, "geometry"]]
minx, miny, maxx, maxy = g.total_bounds


def trazo(geom):
    return "".join("M" + "L".join(f"{(x - minx) / 1000:.1f} {(maxy - y) / 1000:.1f}" for x, y in list(r.coords)[:-1]) + "Z"
                   for q in getattr(geom, "geoms", [geom]) for r in [q.exterior, *q.interiors])


def titulo(s):
    s = re.sub(r"(?<= )(De|Del|La|Las|Los|El|Y)(?= )", lambda x: x[0].lower(), s.title())
    return "San Andrés y Providencia" if s.startswith("Archipiélago") else s


def lista(t, k):
    return [None if pd.isna(x) else int(x) for x in t.loc[k]] if k in t.index else [None] * t.shape[1]


mun = [{"n": titulo(f.municipio), "c": f.cod_dpto, "v": lista(v, f.cod_mun), "p": lista(p, f.cod_mun), "d": trazo(f.geometry)} for f in g.itertuples()]
dep = [{"c": k, "n": titulo(f["departamento"]), "d": trazo(f.geometry)} for k, f in g.dissolve("cod_dpto").iterrows()]
datos = {"el": v.columns.tolist(), "vista": [round((maxx - minx) / 1000), round((maxy - miny) / 1000)], "mun": mun, "dep": dep}
f = RAIZ / "docs/electoral/datos.js"
f.write_text("window.DATOS=" + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
print(len(mun), "municipios |", f.stat().st_size // 1024, "KB")
