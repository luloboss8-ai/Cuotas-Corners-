"""Variables de cada partido calculadas SOLO con información previa al partido.

Para cada equipo se guarda un "índice" (1,0 = promedio de su liga) que se
actualiza después de cada partido con más peso en los partidos recientes:
    cf  córners a favor          ca  córners en contra
    sf  tiros a favor            sa  tiros en contra
Al empezar una temporada nueva los índices se acercan al promedio.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

INDICES = ["cf", "ca", "sf", "sa"]


def _medias_liga(df: pd.DataFrame) -> pd.DataFrame:
    """Promedio de córners y tiros de local/visitante de cada liga, con datos previos."""
    for c in ["cl", "cv", "sl", "sv"]:
        df["liga_" + c] = df.groupby("liga")[c].transform(
            lambda s: s.shift().ewm(alpha=0.01, min_periods=30).mean())
    # Primeros partidos sin promedio: usar el de toda la tabla.
    for c in ["cl", "cv", "sl", "sv"]:
        df["liga_" + c] = df["liga_" + c].fillna(df[c].mean())
    return df


class Historial:
    def __init__(self, cfg: dict):
        h = cfg["historial_equipo"]
        self.alfa = h["peso_partido_reciente"]
        self.reg = h["regresion_entre_temporadas"]
        self.estado: dict = {}
        self.medias_liga: dict = {}

    def leer(self, liga: str, equipo: str, temporada: str) -> dict:
        st = self.estado.get((liga, equipo))
        if st is None:
            st = {c: 1.0 for c in INDICES} | {"n": 0, "temporada": temporada}
            self.estado[(liga, equipo)] = st
        if st["temporada"] != temporada:
            for c in INDICES:
                st[c] = 1 + self.reg * (st[c] - 1)
            st["temporada"] = temporada
            st["n"] = min(st["n"], 5)
        return st

    def actualizar(self, st: dict, valores: dict) -> None:
        a = max(self.alfa, 1 / (st["n"] + 3))
        for c, v in valores.items():
            if v == v and np.isfinite(v):
                st[c] = (1 - a) * st[c] + a * v
        st["n"] += 1


def _r(x, m):
    return x / m if (x == x and m == m and m > 0) else np.nan


def construir(hist: pd.DataFrame, cfg: dict, futuros: pd.DataFrame | None = None):
    """Devuelve (histórico con variables, futuros con variables)."""
    df = _medias_liga(hist.copy())
    h = Historial(cfg)
    filas = {f"{p}_{c}": [] for p in "lv" for c in INDICES + ["n"]}
    for r in df.itertuples(index=False):
        el = h.leer(r.liga, r.local, r.temporada)
        ev = h.leer(r.liga, r.visitante, r.temporada)
        for p, st in (("l", el), ("v", ev)):
            for c in INDICES + ["n"]:
                filas[f"{p}_{c}"].append(st[c])
        h.actualizar(el, {"cf": _r(r.cl, r.liga_cl), "ca": _r(r.cv, r.liga_cv),
                          "sf": _r(r.sl, r.liga_sl), "sa": _r(r.sv, r.liga_sv)})
        h.actualizar(ev, {"cf": _r(r.cv, r.liga_cv), "ca": _r(r.cl, r.liga_cl),
                          "sf": _r(r.sv, r.liga_sv), "sa": _r(r.sl, r.liga_sl)})
    for k, v in filas.items():
        df[k] = v
    df = _mercado(df)

    fut = None
    if futuros is not None and len(futuros):
        fut = futuros.copy()
        ultimas = df.groupby("liga")[["cl", "cv", "sl", "sv"]].apply(
            lambda g: g.ewm(alpha=0.01).mean().iloc[-1])
        for c in ["cl", "cv", "sl", "sv"]:
            fut["liga_" + c] = fut["liga"].map(ultimas[c]) if len(ultimas) else np.nan
            fut["liga_" + c] = fut["liga_" + c].fillna(df[c].mean())
        filas = {f"{p}_{c}": [] for p in "lv" for c in INDICES + ["n"]}
        for r in fut.itertuples(index=False):
            for p, eq in (("l", r.local), ("v", r.visitante)):
                st = h.estado.get((r.liga, eq))
                st = dict(st) if st else {c: 1.0 for c in INDICES} | {"n": 0, "temporada": r.temporada}
                if st["temporada"] != r.temporada:
                    for c in INDICES:
                        st[c] = 1 + h.reg * (st[c] - 1)
                    st["n"] = min(st["n"], 5)
                for c in INDICES + ["n"]:
                    filas[f"{p}_{c}"].append(st[c])
        for k, v in filas.items():
            fut[k] = v
        fut = _mercado(fut)
    return df, fut


def _mercado(df: pd.DataFrame) -> pd.DataFrame:
    """Probabilidades del mercado sin margen: diferencia de fuerza y partido con goles."""
    inv = 1 / df[["ch", "cd", "ca"]]
    s = inv.sum(axis=1)
    pl, pv = inv["ch"] / s, inv["ca"] / s
    df["fuerza"] = np.log(pl / pv)
    io, iu = 1 / df["o25"], 1 / df["u25"]
    df["p_goles"] = io / (io + iu)
    df["tiene_cuotas"] = df["fuerza"].notna() & df["p_goles"].notna()
    return df
