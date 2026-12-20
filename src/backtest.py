"""Backtest honesto (walk-forward).

Para cada temporada se entrena el modelo SOLO con las temporadas anteriores y se
predice la temporada completa. La corrección de calibración de cada temporada
también se aprende solo con temporadas anteriores. Así las cifras son las que
se habrían obtenido en tiempo real.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import datos, modelo, rasgos, seleccion

RAIZ = datos.RAIZ
SALIDA = RAIZ / "resultados"


def _resultado(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    H, A = df["cl"].to_numpy(), df["cv"].to_numpy()
    cols = {(fam, x, desc): f(H, A) for fam, x, desc, f in modelo.mercados(cfg)}
    out = pd.DataFrame(cols, index=df.index).astype(float)
    out.columns = pd.MultiIndex.from_tuples(out.columns, names=["familia", "linea", "mercado"])
    return out


def _brier(p, y):
    return float(np.mean((p - y) ** 2))


def ejecutar() -> dict:
    cfg = datos.cargar_config()
    minimos = cfg["historial_equipo"]["partidos_minimos"]
    print("Descargando histórico...")
    hist = datos.historico(cfg)
    df, _ = rasgos.construir(hist, cfg)
    temporadas = sorted(df["temporada"].unique())
    validos = (df["l_n"] >= minimos) & (df["v_n"] >= minimos)

    preds, bases, ys, temps = [], [], [], []
    for t in temporadas[2:]:
        ent = df[df["temporada"] < t]
        pru = df[(df["temporada"] == t) & validos]
        if len(pru) == 0:
            continue
        m = modelo.Modelo(minimos).entrenar(ent)
        esp = m.predecir(pru)
        p = modelo.probabilidades(esp["esp_l"].to_numpy(), esp["esp_v"].to_numpy(), cfg)
        b = modelo.probabilidades(pru["liga_cl"].to_numpy(), pru["liga_cv"].to_numpy(), cfg)
        p.index = b.index = pru.index
        preds.append(p); bases.append(b); ys.append(_resultado(pru, cfg)); temps.append(pd.Series(t, index=pru.index))
        print(f"  temporada {t}: {len(pru)} partidos")
    P, B, Y, T = pd.concat(preds), pd.concat(bases), pd.concat(ys), pd.concat(temps)
    familias = sorted(set(P.columns.get_level_values(0)))
    temps_pred = sorted(T.unique())

    # Calibración: para cada temporada, aprendida solo con temporadas anteriores ya predichas.
    PC = P.copy()
    for i, t in enumerate(temps_pred):
        filas = T == t
        for fam in familias:
            if i == 0:
                PC.loc[filas, fam] = np.nan
                continue
            prev = T.isin(temps_pred[:i])
            ab = modelo.ajustar_calibracion(P.loc[prev, fam].to_numpy().ravel(), Y.loc[prev, fam].to_numpy().ravel())
            PC.loc[filas, fam] = modelo.calibrar(P.loc[filas, fam].to_numpy(), ab)
    evaluadas = T != temps_pred[0]

    # Métricas por familia de mercado
    filas_res = []
    for fam in familias:
        pc = PC.loc[evaluadas, fam].to_numpy().ravel()
        b = B.loc[evaluadas, fam].to_numpy().ravel()
        y = Y.loc[evaluadas, fam].to_numpy().ravel()
        bm, bb = _brier(pc, y), _brier(b, y)
        filas_res.append({"familia": fam, "predicciones": len(y), "brier_modelo": round(bm, 4),
                          "brier_promedio_liga": round(bb, 4), "mejora_%": round(100 * (1 - bm / bb), 1)})
    por_familia = pd.DataFrame(filas_res).sort_values("mejora_%", ascending=False)

    # Calibración por tramos de probabilidad (todas las opciones)
    pc = PC.loc[evaluadas].to_numpy().ravel(); y = Y.loc[evaluadas].to_numpy().ravel()
    tramos = pd.cut(pc, [0, .3, .4, .5, .6, .65, .7, .75, .8, .85, .9, 1])
    calib = (pd.DataFrame({"p": pc, "y": y}).groupby(tramos, observed=True)
             .agg(n=("y", "size"), prob_modelo=("p", "mean"), acierto_real=("y", "mean")).round(3).reset_index())
    calib["tramo"] = calib.iloc[:, 0].astype(str)
    calib = calib[["tramo", "n", "prob_modelo", "acierto_real"]]

    # Simulación de las reglas de selección
    sel = seleccion.elegir(PC.loc[evaluadas].reset_index(drop=True), cfg)
    Yl = Y.loc[evaluadas].reset_index(drop=True)
    sel["acierto"] = [Yl.at[f, (fa, li, me)] for f, fa, li, me in sel[["fila", "familia", "linea", "mercado"]].itertuples(index=False)]
    sim = (sel.groupby("familia").agg(opciones=("acierto", "size"), prob_media=("prob", "mean"),
                                      acierto_real=("acierto", "mean"), cuota_minima_media=("cuota_minima", "mean"))
           .round(3).reset_index().sort_values("opciones", ascending=False))
    total = {"opciones": len(sel), "prob_media": round(float(sel["prob"].mean()), 3),
             "acierto_real": round(float(sel["acierto"].mean()), 3),
             "partidos": int(evaluadas.sum()), "temporadas_evaluadas": temps_pred[1:]}

    # Calibración final para producción (con todas las temporadas predichas)
    cal_final = {fam: modelo.ajustar_calibracion(P[fam].to_numpy().ravel(), Y[fam].to_numpy().ravel()) for fam in familias}
    m_final = modelo.Modelo(minimos).entrenar(df)

    SALIDA.mkdir(exist_ok=True)
    (RAIZ / "modelo").mkdir(exist_ok=True)
    with open(RAIZ / "modelo" / "calibracion.json", "w", encoding="utf-8") as f:
        json.dump({k: list(v) for k, v in cal_final.items()}, f, indent=2)
    por_familia.to_csv(SALIDA / "backtest_por_mercado.csv", index=False)
    calib.to_csv(SALIDA / "backtest_calibracion.csv", index=False)
    sim.to_csv(SALIDA / "backtest_selecciones.csv", index=False)
    m_final.resumen().to_csv(SALIDA / "coeficientes.csv")
    with open(SALIDA / "backtest_resumen.json", "w", encoding="utf-8") as f:
        json.dump(total, f, indent=2, ensure_ascii=False)
    print(por_familia.to_string(index=False))
    print(total)
    return total
