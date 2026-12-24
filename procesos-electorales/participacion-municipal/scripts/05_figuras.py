"""Figuras del README."""
from pathlib import Path

import geopandas as gpd
import matplotlib
import pandas as pd

matplotlib.use("agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

BASE = Path(__file__).resolve().parents[1]
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})
n = pd.read_csv(BASE / "salidas/resumen_nacional.csv")
n[["ano", "vuelta"]] = n["eleccion"].str.split("-", expand=True).astype(int)
fig, ax = plt.subplots(figsize=(7.5, 3.4), layout="constrained")
for vu, c, et, dx in ((1, "#257de0", "Primera vuelta", -.19), (2, "#f47230", "Segunda vuelta", .19)):
    s = n[n["vuelta"] == vu]
    x = [[2006, 2010, 2014, 2018].index(a) + dx for a in s["ano"]]
    ax.bar_label(ax.bar(x, s["participacion"], .34, color=c, label=et), [f"{t:.0f} %" for t in s["participacion"]], padding=2)
ax.set_xticks(range(4), [2006, 2010, 2014, 2018]); ax.set_yticks([]); ax.set_ylim(0, 72); ax.tick_params(length=0)
ax.legend(frameon=False, ncols=2, loc="upper left")
ax.set_title("Votos por cada 100 personas de 18 años o más", loc="left")
fig.savefig(BASE / "figura/participacion_nacional.png", dpi=170)

m = pd.read_csv(BASE / "salidas/participacion_municipio.csv", dtype={"cod_mun": str}).query("eleccion == '2018-1'").set_index("cod_mun")["part"]
g = gpd.read_file(BASE.parents[1] / "salud/dengue-colombia/datos/municipios_simplificado.gpkg")
g = g[g["cod_dpto"] != "88"]
v = g["cod_mun"].map(m)
cm = ListedColormap(["#cce3fd", "#9dc8f7", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(6.4, 7.6), layout="constrained")
g.plot(ax=ax, column=v, cmap=cm, norm=BoundaryNorm([0, 30, 40, 50, 60, 70, 200], 6), edgecolor="white", linewidth=.15)
g.dissolve("cod_dpto").boundary.plot(ax=ax, color="#191919", linewidth=.5)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in cm.colors], labels=["Menos de 30 %", "30 a 40 %", "40 a 50 %", "50 a 60 %", "60 a 70 %", "70 % o más"], frameon=False, loc="lower left")
ax.set_axis_off(); ax.set_title("Participación por municipio, primera vuelta de 2018", loc="left")
fig.savefig(BASE / "figura/mapa_2018.png", dpi=170)
