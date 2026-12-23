"""Figuras estáticas del README."""
import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

from comun import DATOS, FIGURAS, SALIDAS, cargar

FIGURAS.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#c2c2c2", "xtick.color": "#666666", "ytick.color": "#666666"})
AZUL, TINTA = "#257de0", "#191919"
miles = plt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "."))

a = pd.read_csv(SALIDAS / "resumen_anual.csv", index_col=0)
fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
ax.bar(a.index, a["incidencia_100mil"], width=.6, color=AZUL)
for y in (2010, 2024):
    ax.text(y, a.loc[y, "incidencia_100mil"] + 8, f"{a.loc[y, 'incidencia_100mil']:.0f}", ha="center", color=TINTA)
ax.set_xticks(a.index[::1], [str(y) if y % 2 == 0 else "" for y in a.index])
ax.set_axisbelow(True); ax.grid(axis="y", color="#e7e7e7", lw=.8)
ax.set_title("Dengue en Colombia: casos por 100.000 habitantes", loc="left", color=TINTA)
fig.savefig(FIGURAS / "incidencia_anual.png", dpi=170)

p = pd.read_csv(SALIDAS / "pronosticos_ensamble.csv.gz", dtype={"dep": str}).query("dep == '00' and h == 4").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9, 3.8), layout="constrained")
ax.fill_between(p.index, p["li80"], p["ls80"], color=AZUL, alpha=.18, lw=0, label="Intervalo del 80 %")
ax.plot(p.index, p["pred"], color=AZUL, lw=1.6, label="Pronóstico, 4 semanas antes")
ax.plot(p.index, p["obs"], color=TINTA, lw=1.6, label="Observado")
ini = p.index[p["semana"] == 1]
ax.set_xticks(ini, p.loc[ini, "ano"]); ax.set_xlim(0, len(p) - 1); ax.set_ylim(0)
ax.yaxis.set_major_formatter(miles); ax.set_axisbelow(True); ax.grid(axis="y", color="#e7e7e7", lw=.8)
ax.set_title("Casos semanales en Colombia y pronóstico fuera de muestra", loc="left", color=TINTA)
ax.legend(frameon=False, loc="upper left")
fig.savefig(FIGURAS / "pronostico_4_semanas.png", dpi=170)

d, pob = cargar()
k = d[(d["cod_eve"] != 580) & (d["ano"] == 2024)].groupby("cod_mun")["casos"].sum()
g = gpd.read_file(DATOS / "municipios_simplificado.gpkg")
g = g[g["cod_dpto"] != "88"]
v = g["cod_mun"].map(k).fillna(0) / g["cod_mun"].map(pob[pob["ano"] == 2024].set_index("cod_mun")["poblacion"]) * 1e5
cortes = [0, 50, 150, 400, 1000, 2000, max(2001, np.ceil(v.max()))]
cm = ListedColormap(["#cce3fd", "#9dc8f7", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(6.4, 7.6), layout="constrained")
g.plot(ax=ax, color="#e2e2e2")
g[v > 0].plot(ax=ax, column=v[v > 0], cmap=cm, norm=BoundaryNorm(cortes, 6), edgecolor="white", linewidth=.15)
g.dissolve("cod_dpto").boundary.plot(ax=ax, color=TINTA, linewidth=.5)
et = ["Sin casos", "Menos de 50", "50 a 150", "150 a 400", "400 a 1.000", "1.000 a 2.000", "2.000 o más"]
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in ["#e2e2e2", *cm.colors]], labels=et, frameon=False, loc="lower left",
          title="Casos por 100.000 hab.")
ax.set_axis_off(); ax.set_title("Incidencia de dengue por municipio, 2024", loc="left", color=TINTA)
fig.savefig(FIGURAS / "mapa_2024.png", dpi=170)
