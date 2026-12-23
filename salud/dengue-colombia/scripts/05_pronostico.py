"""Pronóstico semanal por departamento a 1, 4 y 8 semanas, con evaluación fuera de muestra (2019-2024).

Para cada año de prueba el modelo se entrena solo con semanas anteriores a ese año. Los intervalos se
calibran con los errores del año inmediatamente anterior, que tampoco se usó para ajustar ese modelo.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from comun import SALIDAS, canal_endemico, panel

HORIZONTES, PRUEBA, REZAGOS = (1, 4, 8), range(2019, 2025), 9
casos, pob = panel()
inc = casos / pob * 1e5
Y = np.log1p(casos.to_numpy(float))
T, N = Y.shape
anio, sem = (casos.index.get_level_values(k).to_numpy() for k in ("ano", "semana"))
ang = 2 * np.pi * np.minimum(sem, 52) / 52
nac = np.log1p(casos.sum(axis=1).to_numpy(float))
lp = np.log(pob.to_numpy(float))


def variables(h):
    """Variables conocidas en la semana t para predecir t+h. Filas: t x departamento."""
    c = [np.roll(Y, k, 0) for k in range(REZAGOS)]
    c += [Y - np.roll(Y, 4, 0), np.roll(Y, 52 - h, 0), lp]
    c += [np.repeat(v[:, None], N, 1) for v in (nac, nac - np.roll(nac, 4))]
    fut = ang + 2 * np.pi * h / 52
    c += [np.repeat(f(k * fut)[:, None], N, 1) for k in (1, 2) for f in (np.sin, np.cos)]
    return np.stack(c, -1)


res, PRED = [], {}
for h in HORIZONTES:
    X = variables(h)
    t = np.arange(52, T - h)            # origen; el objetivo es t + h
    # El modelo predice el cambio respecto a la última semana observada
    D = Y[t + h] - Y[t]
    pred = {k: np.full((T, N), np.nan) for k in ("Ridge", "Boosting")}
    for a in range(PRUEBA[0] - 1, PRUEBA[-1] + 1):
        ent, pru = anio[t + h] < a, anio[t + h] == a
        # Origen dentro del año de prueba o final del anterior; el objetivo de entrenamiento siempre es previo
        Xe, De, Xp = X[t[ent]].reshape(-1, X.shape[-1]), D[ent].ravel(), X[t[pru]].reshape(-1, X.shape[-1])
        for k, m in {"Ridge": make_pipeline(StandardScaler(), Ridge(10.0)),
                     "Boosting": HistGradientBoostingRegressor(max_iter=250, learning_rate=0.04, max_leaf_nodes=12,
                                                              min_samples_leaf=80, l2_regularization=5, random_state=2026)}.items():
            pred[k][t[pru] + h] = Y[t[pru]] + m.fit(Xe, De).predict(Xp).reshape(-1, N)
    pred["Ensamble"] = (pred["Ridge"] + pred["Boosting"]) / 2
    PRED[h] = pred["Ensamble"]
    pred["Última semana"] = np.roll(Y, h, 0)
    pred["Mismo periodo del año anterior"] = np.roll(Y, 52, 0)
    # Mediana histórica: canal endémico
    hist = np.full((T, N), np.nan)
    for a in range(PRUEBA[0] - 1, PRUEBA[-1] + 1):
        for w, q in canal_endemico(inc, a).items():
            i = (anio == a) & (sem == w)
            hist[i] = np.log1p(q[1] * pob.to_numpy()[i] / 1e5)
    pred["Mediana histórica"] = hist
    for k, P in pred.items():
        E = Y - P
        for a in PRUEBA:
            i = np.flatnonzero(anio == a)
            cal = E[anio == a - 1]
            q = {}
            for niv in (80, 95):
                q[niv] = np.nanquantile(np.abs(cal), niv / 100, axis=0)   # por departamento
            f = pd.DataFrame({"h": h, "modelo": k, "ano": a, "semana": np.repeat(sem[i], N), "dep": np.tile(casos.columns, len(i)),
                              "obs": casos.to_numpy()[i].ravel(), "pred": np.expm1(P[i]).clip(0).ravel()})
            for niv in (80, 95):
                f[f"li{niv}"] = np.expm1(P[i] - q[niv]).clip(0).ravel()
                f[f"ls{niv}"] = np.expm1(P[i] + q[niv]).ravel()
            res.append(f)
R = pd.concat(res, ignore_index=True)
R["ea"] = (R["obs"] - R["pred"]).abs()
R["el"] = (np.log1p(R["obs"]) - np.log1p(R["pred"])).abs()
for niv in (80, 95):
    R[f"c{niv}"] = R["obs"].between(R[f"li{niv}"].round(6) - .5, R[f"ls{niv}"].round(6) + .5)

m = R.groupby(["h", "modelo"]).agg(mae=("ea", "mean"), error_log=("el", "mean"), cob80=("c80", "mean"), cob95=("c95", "mean")).reset_index()
ref = m[m["modelo"] == "Última semana"].set_index("h")
m["mejora_mae_%"] = 100 * (1 - m["mae"] / m["h"].map(ref["mae"]))
m["mejora_log_%"] = 100 * (1 - m["error_log"] / m["h"].map(ref["error_log"]))
print(m.round(3).to_string())
m.to_csv(SALIDAS / "evaluacion_modelos.csv", index=False)

# ¿La mejora frente a la última semana es sólida? Bootstrap por bloques de 13 semanas, común a todos los departamentos
rng = np.random.default_rng(2026)
filas = []
for h in HORIZONTES:
    w = R[(R["h"] == h) & R["modelo"].isin(["Ensamble", "Última semana"])].groupby(["ano", "semana", "modelo"])[["ea", "el"]].mean().unstack()
    n = len(w)
    ini = rng.integers(0, n - 12, (4000, int(np.ceil(n / 13))))
    idx = (ini[:, :, None] + np.arange(13)).reshape(4000, -1)[:, :n]
    for v in ("ea", "el"):
        a, b = w[(v, "Ensamble")].to_numpy(), w[(v, "Última semana")].to_numpy()
        dist = 100 * (1 - a[idx].mean(1) / b[idx].mean(1))
        filas.append({"h": h, "medida": {"ea": "MAE", "el": "error_log"}[v], "mejora_%": 100 * (1 - a.mean() / b.mean()),
                      "ic95_inf": np.percentile(dist, 2.5), "ic95_sup": np.percentile(dist, 97.5)})
S = pd.DataFrame(filas)
S.to_csv(SALIDAS / "mejora_ensamble.csv", index=False)
print(S.round(2).to_string())

# Alertas: ¿se anticipa que la incidencia superará el percentil 75 del canal endémico?
umbral = np.full((T, N), np.nan)
for a in range(2018, 2025):
    for s_, q in canal_endemico(inc, a).items():
        umbral[(anio == a) & (sem == s_)] = q[2]
I = inc.to_numpy()
sobre = I > umbral
filas = []
for h in HORIZONTES:
    e = R[(R["h"] == h) & (R["modelo"] == "Ensamble")]
    i = np.flatnonzero(np.isin(anio, PRUEBA))
    P = e["pred"].to_numpy().reshape(len(i), N) / pob.to_numpy()[i] * 1e5
    al, ob, antes = P > umbral[i], sobre[i], sobre[i - h]
    for nombre, x in (("Ensamble", al), ("Última semana", I[i - h] > umbral[i])):
        nuevos = ob & ~antes
        filas.append({"h": h, "modelo": nombre, "sensibilidad": x[ob].mean(), "valor_predictivo": ob[x].mean(),
                      "especificidad": (~x)[~ob].mean(), "sens_inicio": x[nuevos].mean(), "n_semanas_sobre": int(ob.sum()), "n_inicio": int(nuevos.sum())})
A = pd.DataFrame(filas)
A.to_csv(SALIDAS / "evaluacion_alertas.csv", index=False)
print(A.round(3).to_string())

# Serie nacional: suma de pronósticos departamentales, con intervalos calibrados igual
nacional = []
for h in HORIZONTES:
    i = np.flatnonzero(anio >= 2018)
    P = np.full(T, np.nan)
    P[i] = np.expm1(PRED[h][i]).clip(0).sum(1)
    obs = casos.to_numpy().sum(1)
    E = np.abs(np.log1p(obs) - np.log1p(P))
    for a in PRUEBA:
        j = np.flatnonzero(anio == a)
        q = np.nanquantile(E[anio == a - 1], .8)
        nacional.append(pd.DataFrame({"h": h, "ano": a, "semana": sem[j], "dep": "00", "obs": obs[j], "pred": P[j],
                                      "li80": np.expm1(np.log1p(P[j]) - q), "ls80": np.expm1(np.log1p(P[j]) + q)}))
NAC = pd.concat(nacional)
NAC["dentro"] = NAC["obs"].between(NAC["li80"], NAC["ls80"])
NAC["ep"] = (NAC["obs"] - NAC["pred"]).abs() / NAC["obs"]
print(NAC.groupby("h")[["dentro", "ep"]].mean().round(3))
cols = ["h", "dep", "ano", "semana", "obs", "pred", "li80", "ls80"]
pd.concat([NAC[cols], R.loc[R["modelo"] == "Ensamble", cols]]).round(1).to_csv(
    SALIDAS / "pronosticos_ensamble.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
