"""Reglas para elegir las opciones de cada partido."""
from __future__ import annotations

import numpy as np
import pandas as pd


def elegir(probs: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """probs: filas = partidos, columnas MultiIndex (familia, linea, mercado), ya calibradas.

    Para cada partido toma las opciones con probabilidad entre probabilidad_minima
    y probabilidad_maxima, ordenadas de mayor a menor, máximo una por familia.
    Devuelve formato largo: fila_partido, familia, linea, mercado, prob.
    """
    pmin, pmax = cfg["probabilidad_minima"], cfg["probabilidad_maxima"]
    n_max = cfg["opciones_por_partido"]
    largo = probs.stack(level=[0, 1, 2], future_stack=True).rename("prob").reset_index()
    largo.columns = ["fila", "familia", "linea", "mercado", "prob"]
    largo = largo[(largo["prob"] >= pmin) & (largo["prob"] <= pmax)]
    largo = largo.sort_values(["fila", "prob"], ascending=[True, False])
    largo = largo.drop_duplicates(["fila", "familia"])
    largo = largo.groupby("fila").head(n_max)
    largo["cuota_minima"] = np.round(1 / largo["prob"], 2)
    return largo.reset_index(drop=True)
