"""Probabilidad de impago, pérdida esperada y orden de contacto.

Todas las predicciones son fuera de muestra (validación cruzada de 5 partes). No se usan sexo, edad, estado
civil ni educación: se reportan solo para medir el costo de excluirlos y revisar diferencias entre grupos.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parents[1]
SAL = BASE / "salidas"
SEM, MESES = 2026, ["sep", "ago", "jul", "jun", "may", "abr"]
d = pd.read_csv(BASE / "datos/clientes.csv.gz")
y = d["impago"].to_numpy()
ead = d["saldo_sep"].clip(lower=0).to_numpy(float)      # exposición: último saldo facturado
at = d[[f"atraso_{m}" for m in MESES]]
sa = d[[f"saldo_{m}" for m in MESES]]
pa = d[[f"pago_{m}" for m in MESES]]
mora = at.clip(lower=0)

X = pd.DataFrame({"Atraso actual": mora["atraso_sep"], "Atraso hace 1 mes": mora["atraso_ago"], "Atraso máximo en 6 meses": mora.max(axis=1),
                  "Meses con atraso": (mora > 0).sum(axis=1), "Sin consumo o pago total": (at < 0).sum(axis=1), "Cupo (log)": np.log(d["cupo"]),
                  "Uso del cupo": (sa["saldo_sep"] / d["cupo"]).clip(-1, 3), "Cambio del uso en 6 meses": ((sa["saldo_sep"] - sa["saldo_abr"]) / d["cupo"]).clip(-2, 2),
                  "Saldo (log)": np.log1p(ead), "Último pago (log)": np.log1p(pa["pago_sep"]), "Pago promedio (log)": np.log1p(pa.mean(axis=1)),
                  "Meses sin pago": (pa == 0).sum(axis=1)}).astype(float)
Xs = X.assign(sexo=d["sexo"], edad=d["edad"], casado=d["estado_civil"].eq(1), **{f"edu{k}": d["educacion"].eq(k) for k in (1, 2, 3)}).astype(float)


def boosting():
    return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=12, min_samples_leaf=60, l2_regularization=5, random_state=SEM)


def logistica():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))


pliegues = list(StratifiedKFold(5, shuffle=True, random_state=SEM).split(X, y))


def fuera(modelo, x):
    p = np.empty(len(y))
    for a, b in pliegues:
        p[b] = modelo().fit(x.iloc[a], y[a]).predict_proba(x.iloc[b])[:, 1]
    return p


P = {"Logística": fuera(logistica, X), "Boosting": fuera(boosting, X)}
P["Modelo (promedio)"] = (P["Logística"] + P["Boosting"]) / 2
P["Con datos personales"] = (fuera(logistica, Xs) + fuera(boosting, Xs)) / 2
tasa = np.empty(len(y))                                   # regla simple: tasa de impago según el atraso actual
k = mora["atraso_sep"].clip(upper=3).to_numpy()
for a, b in pliegues:
    t = pd.Series(y[a]).groupby(k[a]).mean()
    tasa[b] = pd.Series(k[b]).map(t)
P["Solo atraso actual"] = tasa
ev = pd.DataFrame([{"modelo": m, "auc": roc_auc_score(y, p), "precision_media": average_precision_score(y, p), "brier": brier_score_loss(y, p)}
                   for m, p in P.items()])
print(ev.round(4).to_string()); ev.round(5).to_csv(SAL / "evaluacion_modelos.csv", index=False)

pd_ = P["Modelo (promedio)"]
q = pd.qcut(pd_, 10, labels=False)
cal = pd.DataFrame({"decil": q + 1, "pred": pd_, "obs": y}).groupby("decil").agg(clientes=("obs", "size"), pred=("pred", "mean"), obs=("obs", "mean"))
print(cal.round(3).to_string()); cal.round(5).to_csv(SAL / "calibracion.csv")

# Orden de contacto. El desempate es aleatorio y común a todas las estrategias
rng = np.random.default_rng(SEM)
des = rng.random(len(y))
ordenes = {"Pérdida esperada": pd_ * ead, "Regla simple: tasa por atraso x saldo": tasa * ead, "Probabilidad de impago": pd_, "Atraso actual, luego saldo": mora["atraso_sep"].to_numpy() * 1e8 + ead,
           "Mayor saldo": ead, "Al azar": des}
perd = ead * y


def cubierto(s, w, c):
    """Proporción del saldo en impago y de los clientes en impago que queda dentro del c % contactado."""
    o = np.lexsort((-des, -s))
    dentro = np.cumsum(w[o]) <= c * w.sum()
    return (perd[o] * w[o])[dentro].sum() / (perd * w).sum(), (y[o] * w[o])[dentro].sum() / (y * w).sum()


CAP = (.05, .1, .2, .3)
uno = np.ones(len(y))
boot = [np.bincount(rng.integers(0, len(y), len(y)), minlength=len(y)).astype(float) for _ in range(500)]
fil = []
for c in CAP:
    base = {n: cubierto(s, uno, c) for n, s in ordenes.items()}
    B = {n: np.array([cubierto(s, w, c)[0] for w in boot]) for n, s in ordenes.items() if n != "Al azar"}
    for n in ordenes:
        r = {"capacidad": c, "estrategia": n, "saldo_cubierto": base[n][0] if n != "Al azar" else c, "clientes_cubiertos": base[n][1] if n != "Al azar" else c}
        if n in B:
            r["ventaja_perdida_esperada"] = base["Pérdida esperada"][0] - base[n][0]
            r["ic95_inf"], r["ic95_sup"] = np.percentile(B["Pérdida esperada"] - B[n], [2.5, 97.5])
        fil.append(r)
es = pd.DataFrame(fil); print(es.round(3).to_string()); es.round(5).to_csv(SAL / "estrategias.csv", index=False)

# Importancia por permutación, medida en la parte no usada para ajustar
imp = []
for a, b in pliegues[:3]:
    m = boosting().fit(X.iloc[a], y[a])
    imp.append(permutation_importance(m, X.iloc[b], y[b], scoring="roc_auc", n_repeats=3, random_state=SEM).importances_mean)
im = pd.Series(np.mean(imp, 0), X.columns).sort_values(ascending=False); print(im.round(4).to_string())
im.rename("caida_auc").round(5).to_csv(SAL / "importancia.csv", index_label="variable")

# Diferencias entre grupos al contactar al 20 % con mayor pérdida esperada
sel = np.zeros(len(y), bool); sel[np.lexsort((-des, -pd_ * ead))[:int(.2 * len(y))]] = True
g = {"Sexo: hombres": d["sexo"].eq(1), "Sexo: mujeres": d["sexo"].eq(2), "Edad: menos de 30": d["edad"].lt(30), "Edad: 30 a 44": d["edad"].between(30, 44), "Edad: 45 o más": d["edad"].ge(45)}
eq = pd.DataFrame([{"grupo": n, "clientes": int(m.sum()), "impago": y[m].mean(), "pred": pd_[m].mean(), "contactados": sel[m].mean(),
                    "auc": roc_auc_score(y[m], pd_[m])} for n, m in g.items()])
print(eq.round(3).to_string()); eq.round(5).to_csv(SAL / "grupos.csv", index=False)

pd.DataFrame({"id": d["id"], "prob_impago": pd_.round(4), "tasa_atraso": tasa.round(4), "exposicion": ead.astype(int), "impago": y, "atraso": mora["atraso_sep"], "cupo": d["cupo"]}).to_csv(
    SAL / "predicciones.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
print("Pérdida esperada con LGD 100 %:", round((pd_ * ead).sum() / 1e6, 1), "M; saldo en impago observado:", round(perd.sum() / 1e6, 1), "M; exposición:", round(ead.sum() / 1e6, 1))
