"""Genera docs/finanzas/datos.js. Los datos son públicos y anónimos; se omiten el identificador y los datos personales."""
import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
S = BASE / "salidas"
p = pd.read_csv(S / "predicciones.csv.gz").sample(frac=1, random_state=2026)      # el orden mezclado sirve de desempate
grupo = pd.cut(p["cupo"], [0, 50000, 150000, 300000, 1e9], labels=False)
datos = {"p": (p["prob_impago"] * 1e4).round().astype(int).tolist(), "t": (p["tasa_atraso"] * 1e4).round().astype(int).tolist(),
         "e": p["exposicion"].tolist(), "y": "".join(map(str, p["impago"])), "a": "".join(map(str, p["atraso"].clip(upper=3))),
         "c": "".join(map(str, grupo)), "ev": pd.read_csv(S / "evaluacion_modelos.csv").round(4).values.tolist(),
         "gr": pd.read_csv(S / "grupos.csv").round(4).values.tolist()}
f = BASE.parents[1] / "docs/finanzas/datos.js"
f.write_text("window.DATOS=" + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8", newline="\n")
print(len(p), "clientes |", f.stat().st_size // 1024, "KB")
