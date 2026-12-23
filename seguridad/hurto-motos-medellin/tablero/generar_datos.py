"""Genera docs/seguridad/datos.js: hurtos agregados por barrio y geometría simplificada.

Ejecutar desde cualquier carpeta: python generar_datos.py
No exporta puntos individuales ni coordenadas de los hurtos.
"""
import json
import warnings
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from esda.moran import Moran_Local
from libpysal.weights import Queen
from shapely import coverage_simplify

warnings.filterwarnings("ignore")
BASE = Path(__file__).resolve().parents[1]
SALIDA = BASE.parents[1] / "docs" / "seguridad" / "datos.js"
CRS = "EPSG:9377"
ANIOS = list(range(2014, 2023))
PERIODOS = {"2014-2022": ANIOS, "2014-2016": ANIOS[:3], "2017-2019": ANIOS[3:6], "2020-2022": ANIOS[6:]}
TOLERANCIA_M = 12

# Mismas unidades y mismo orden que los notebooks 10 y 13
comunas = gpd.read_file(BASE / "datos_originales/shp_comunas_y_corregimientos_/comunas_y_corregimientos_.shp")
comunas = comunas[pd.to_numeric(comunas["codigo"], errors="coerce").between(1, 16)].to_crs(CRS)
barrios = gpd.read_file(BASE / "datos_originales/shp_barrios_y_veredas_mr/barrios_y_veredas_mr.shp").to_crs(CRS)
barrios = barrios[barrios.representative_point().within(comunas.union_all())][["codigo", "geometry"]]
barrios = barrios.merge(pd.read_csv(BASE / "salidas/09_unidades_barrio.csv"), on="codigo").reset_index(drop=True)

hurtos = pd.read_csv(BASE / "salidas/08_hurtos_ventana_analisis.csv")
puntos = gpd.GeoDataFrame(hurtos, geometry=gpd.points_from_xy(hurtos["x"], hurtos["y"]), crs=CRS)
puntos = gpd.sjoin(puntos, barrios[["codigo", "geometry"]], predicate="within").rename(columns={"index_right": "b"})
assert len(puntos) == len(hurtos), "Hay hurtos fuera de barrio o repetidos"

# Barrio x año x modalidad: [halado 2014..2022, resto 2014..2022]
cubo = np.zeros((len(barrios), 2, len(ANIOS)), dtype=int)
np.add.at(cubo, (puntos["b"], (~puntos["es_halado"]).astype(int), puntos["anio"] - ANIOS[0]), 1)
assert (cubo.sum(axis=(1, 2)) == barrios["hurtos"]).all() and (cubo[:, 0].sum(axis=1) == barrios["halado"]).all()

# Comuna x año x modalidad x día x hora
cods = sorted(barrios["cod_comuna"].unique())
com = barrios["cod_comuna"].to_numpy()[puntos["b"]] - 1
reloj = np.zeros((len(cods), len(ANIOS), 2, 7, 24), dtype=int)
np.add.at(reloj, (com, puntos["anio"] - ANIOS[0], (~puntos["es_halado"]).astype(int), puntos["dia_semana"], puntos["hora"]), 1)

# LISA por periodo, con la configuración de los notebooks
w = Queen.from_dataframe(barrios, use_index=False)
w.transform = "R"
SEMILLA = 2026
lisa = {}
for nombre, anios in PERIODOS.items():
    n = cubo[:, :, [a - ANIOS[0] for a in anios]].sum(axis=(1, 2))
    li = Moran_Local(n / barrios["area_km2"].to_numpy(), w, permutations=999, seed=SEMILLA)
    lisa[nombre] = np.where(li.p_sim < 0.05, li.q, 0).astype(int).tolist()   # 1 HH, 2 LH, 3 LL, 4 HL

# Geometría: simplificación que conserva las fronteras compartidas; metros relativos, eje y hacia abajo
minx, miny, maxx, maxy = barrios.total_bounds


def trazo(geom):
    partes = geom.geoms if geom.geom_type == "MultiPolygon" else [geom]
    anillos = []
    for p in partes:
        for r in [p.exterior, *p.interiors]:
            anillos.append("M" + "L".join(f"{x - minx:.0f} {maxy - y:.0f}" for x, y in list(r.coords)[:-1]) + "Z")
    return "".join(anillos)


simple = gpd.GeoSeries(coverage_simplify(barrios.geometry.to_numpy(), TOLERANCIA_M), crs=CRS)
limites = simple.groupby(barrios["cod_comuna"]).apply(lambda s: s.union_all())
nombres = barrios.groupby("cod_comuna")["comuna"].first()

datos = {
    "anios": ANIOS,
    "vista": [round(maxx - minx), round(maxy - miny)],
    "comunas": [{"c": int(c), "n": nombres[c], "d": trazo(limites[c])} for c in cods],
    "barrios": [{"n": f.nombre, "c": int(f.cod_comuna), "a": round(f.area_km2, 5), "h": cubo[i, 0].tolist(),
                 "r": cubo[i, 1].tolist(), "d": trazo(simple.iloc[i])} for i, f in enumerate(barrios.itertuples())],
    "reloj": reloj.reshape(len(cods), len(ANIOS), 2, 168).tolist(),
    "lisa": lisa,
}
SALIDA.parent.mkdir(parents=True, exist_ok=True)
SALIDA.write_text("window.DATOS=" + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n",
                  encoding="utf-8", newline="\n")
print("Barrios:", len(barrios), "| hurtos:", int(cubo.sum()), "| tamaño:", SALIDA.stat().st_size // 1024, "KB")
for k, v in lisa.items():
    v = np.array(v)
    print(k, "HH", (v == 1).sum(), "LL", (v == 3).sum(), "LH", (v == 2).sum(), "HL", (v == 4).sum(),
          "| hurtos en HH", int(cubo[v == 1].sum()) if k == "2014-2022" else "",
          "| HH Candelaria/Aranjuez/B. Aires", [int(((v == 1) & (barrios["cod_comuna"] == c)).sum()) for c in (10, 4, 9)])
