"""Simplifica los límites municipales del DANE (MGN 2023) para los mapas.

Uso: python 03_limites.py RUTA_AL_GPKG
Fuente: geoportal.dane.gov.co, "Versión MGN2023-Nivel Municipio" (Geopackage).
"""
import sys
from pathlib import Path

import geopandas as gpd
from shapely import MultiPolygon, coverage_simplify, make_valid

BASE = Path(__file__).resolve().parents[1]
m = gpd.read_file(sys.argv[1]).to_crs("EPSG:9377")
m.columns = [c.lower() if c != "geometry" else c for c in m.columns]
m = m.rename(columns={"mpio_cdpmp": "cod_mun", "mpio_cnmbr": "municipio", "dpto_cnmbr": "departamento", "dpto_ccdgo": "cod_dpto"})
m = m[["cod_mun", "municipio", "cod_dpto", "departamento", "geometry"]].dissolve(
    by="cod_mun", as_index=False, aggfunc="first").sort_values("cod_mun")


def poligonos(g):
    """Repara la geometría y conserva solo sus partes poligonales."""
    g = make_valid(g)
    partes = [p for x in getattr(g, "geoms", [g]) for p in getattr(x, "geoms", [x]) if p.geom_type == "Polygon"]
    return partes[0] if len(partes) == 1 else MultiPolygon(partes)


area = m.geometry.area
m["geometry"] = m.geometry.map(poligonos)
m["geometry"] = [poligonos(g) for g in coverage_simplify(m.geometry.to_numpy(), 1500)]
assert m.geometry.is_valid.all() and not m.geometry.is_empty.any()
print(f"Cambio de área: total {100 * (m.geometry.area.sum() / area.sum() - 1):.3f} %, máximo municipal "
      f"{100 * (m.geometry.area / area - 1).abs().max():.1f} %")
m.to_file(BASE / "datos/municipios_simplificado.gpkg", driver="GPKG")
print(len(m), "municipios;", m["cod_dpto"].nunique(), "departamentos")
