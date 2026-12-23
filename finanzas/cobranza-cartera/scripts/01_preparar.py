"""Convierte el Excel original de la UCI en un CSV comprimido con nombres en español.

Uso: python 01_preparar.py "RUTA/default of credit card clients.xls"   (requiere xlrd)
Fuente: https://doi.org/10.24432/C55S3H (CC BY 4.0)
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
d = pd.read_excel(sys.argv[1], header=1)
d.columns = [c.strip() for c in d.columns]
assert d.shape == (30000, 25) and d.notna().all().all()
MESES = ["sep", "ago", "jul", "jun", "may", "abr"]
d = d.rename(columns={"ID": "id", "LIMIT_BAL": "cupo", "SEX": "sexo", "EDUCATION": "educacion", "MARRIAGE": "estado_civil", "AGE": "edad",
                      "default payment next month": "impago",
                      **{f"PAY_{k}": f"atraso_{m}" for k, m in zip([0, 2, 3, 4, 5, 6], MESES)},
                      **{f"BILL_AMT{k + 1}": f"saldo_{m}" for k, m in enumerate(MESES)},
                      **{f"PAY_AMT{k + 1}": f"pago_{m}" for k, m in enumerate(MESES)}})
n = len(d)
d = d[~d.drop(columns="id").duplicated()]
print("Registros idénticos retirados:", n - len(d), "| quedan", len(d))
d.to_csv(BASE / "datos/clientes.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
