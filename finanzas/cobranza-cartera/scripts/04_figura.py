"""Figura del README: saldo impago cubierto por estrategia al contactar al 20 %."""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
e = pd.read_csv(BASE / "salidas/estrategias.csv").query("capacidad == 0.2").sort_values("saldo_cubierto")
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11})
fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
et = e["estrategia"].replace({"Regla simple: tasa por atraso x saldo": "Regla simple: atraso × saldo", "Pérdida esperada": "Pérdida esperada (modelo)", "Atraso actual, luego saldo": "Mayor atraso, luego saldo"})
b = ax.barh(et, 100 * e["saldo_cubierto"], height=.6, color=["#257de0" if n == "Pérdida esperada" else "#a8cbf3" for n in e["estrategia"]])
ax.bar_label(b, labels=[f"{100 * v:.0f} %" for v in e["saldo_cubierto"]], padding=4, color="#191919")
ax.set_xticks([]); ax.tick_params(length=0); ax.spines[:].set_visible(False); ax.set_xlim(0, 85)
ax.set_title("Saldo impago cubierto al contactar al 20 % de los clientes", loc="left", fontsize=12, color="#191919")
(BASE / "figura").mkdir(exist_ok=True)
fig.savefig(BASE / "figura/estrategias.png", dpi=170)
