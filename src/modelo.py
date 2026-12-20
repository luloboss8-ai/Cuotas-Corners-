"""Modelo de córners: regresión de Poisson para los córners de cada equipo.

    córners esperados = promedio de la liga × índice de córners del equipo
                        × índice de córners concedidos del rival × tiros × mercado

Los coeficientes se aprenden de los datos (no se ponen a mano). Con los dos
promedios (local y visitante) se arma la tabla de probabilidades de cada
marcador de córners (0-0, 1-0, ... 25-25) y de ahí salen todos los mercados.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import poisson

MAX_C = 26


def _x(df: pd.DataFrame, lado: str, con_mercado: bool) -> np.ndarray:
    yo, rival = ("l", "v") if lado == "l" else ("v", "l")
    media = df["liga_cl"] if lado == "l" else df["liga_cv"]
    cols = [np.ones(len(df)), np.log(media),
            np.log(df[f"{yo}_cf"]), np.log(df[f"{rival}_ca"]),
            np.log(df[f"{yo}_sf"]), np.log(df[f"{rival}_sa"])]
    if con_mercado:
        signo = 1 if lado == "l" else -1
        cols += [signo * df["fuerza"], df["fuerza"] ** 2, df["p_goles"]]
    return np.column_stack([np.asarray(c, dtype=float) for c in cols])


def _poisson_glm(X: np.ndarray, y: np.ndarray, iters: int = 50) -> np.ndarray:
    """Regresión de Poisson (IRLS) con una pequeña penalización para estabilidad."""
    b = np.zeros(X.shape[1])
    b[0] = np.log(y.mean())
    pen = np.eye(X.shape[1]) * 1e-3
    pen[0, 0] = 0
    for _ in range(iters):
        mu = np.exp(np.clip(X @ b, -10, 10))
        g = X.T @ (y - mu) - pen @ b
        H = (X * mu[:, None]).T @ X + pen
        paso = np.linalg.solve(H, g)
        b += paso
        if np.abs(paso).max() < 1e-8:
            break
    return b


NOMBRES = ["constante", "promedio_liga", "corners_a_favor", "corners_concedidos_rival",
           "tiros_a_favor", "tiros_concedidos_rival", "fuerza_mercado", "fuerza_mercado^2", "prob_goles"]


class Modelo:
    def __init__(self, minimos: int = 4):
        self.minimos = minimos
        self.coef: dict = {}

    def entrenar(self, df: pd.DataFrame) -> "Modelo":
        d = df[(df["l_n"] >= self.minimos) & (df["v_n"] >= self.minimos)]
        for cm in (True, False):
            dd = d[d["tiene_cuotas"]] if cm else d
            for lado, y in (("l", "cl"), ("v", "cv")):
                self.coef[(lado, cm)] = _poisson_glm(_x(dd, lado, cm), dd[y].to_numpy(float))
        return self

    def predecir(self, df: pd.DataFrame) -> pd.DataFrame:
        out = pd.DataFrame(index=df.index)
        cm = df["tiene_cuotas"].to_numpy()
        for lado in ("l", "v"):
            lam = np.full(len(df), np.nan)
            for flag in (True, False):
                m = cm == flag
                if m.any():
                    lam[m] = np.exp(_x(df[m], lado, flag) @ self.coef[(lado, flag)])
            out["esp_" + lado] = lam
        return out

    def resumen(self) -> pd.DataFrame:
        filas = {}
        for lado, nom in (("l", "local"), ("v", "visitante")):
            c = self.coef[(lado, True)]
            filas[nom] = dict(zip(NOMBRES, np.round(c, 3)))
        return pd.DataFrame(filas)


# ------------------------------------------------------------- mercados
def mercados(cfg: dict) -> list[tuple]:
    """Lista de (familia, línea, descripción, función(H, A) -> bool)."""
    L = cfg["lineas"]
    out = []
    for x in L["total"]:
        out.append(("total_mas", x, f"Más de {x} córners en total", lambda H, A, x=x: H + A > x))
        out.append(("total_menos", x, f"Menos de {x} córners en total", lambda H, A, x=x: H + A < x))
    for x in L["local"]:
        out.append(("local_mas", x, f"Local más de {x} córners", lambda H, A, x=x: H > x))
        out.append(("local_menos", x, f"Local menos de {x} córners", lambda H, A, x=x: H < x))
    for x in L["visitante"]:
        out.append(("visitante_mas", x, f"Visitante más de {x} córners", lambda H, A, x=x: A > x))
        out.append(("visitante_menos", x, f"Visitante menos de {x} córners", lambda H, A, x=x: A < x))
    for x in L["handicap_local"]:
        out.append(("handicap_local", x, f"Hándicap córners local {x:+g}", lambda H, A, x=x: H + x > A))
        out.append(("handicap_visitante", -x, f"Hándicap córners visitante {-x:+g}", lambda H, A, x=x: A - x > H))
    return out


def probabilidades(esp_l: np.ndarray, esp_v: np.ndarray, cfg: dict) -> pd.DataFrame:
    """Probabilidad de cada mercado para cada partido (filas) usando la tabla de marcadores."""
    k = np.arange(MAX_C)
    pl = poisson.pmf(k[None, :], esp_l[:, None])
    pv = poisson.pmf(k[None, :], esp_v[:, None])
    J = pl[:, :, None] * pv[:, None, :]
    H, A = np.meshgrid(k, k, indexing="ij")
    cols = {}
    for fam, x, desc, f in mercados(cfg):
        cols[(fam, x, desc)] = (J * f(H, A)[None]).sum(axis=(1, 2))
    out = pd.DataFrame(cols)
    out.columns = pd.MultiIndex.from_tuples(out.columns, names=["familia", "linea", "mercado"])
    return out


# ---------------------------------------------------------- calibración
def _logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def ajustar_calibracion(p: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Corrige probabilidades demasiado confiadas: logit(q) = a + b·logit(p)."""
    X = np.column_stack([np.ones(len(p)), _logit(p)])
    w = np.array([0.0, 1.0])
    for _ in range(50):
        q = 1 / (1 + np.exp(-(X @ w)))
        g = X.T @ (y - q)
        Hs = (X * (q * (1 - q))[:, None]).T @ X + np.eye(2) * 1e-6
        paso = np.linalg.solve(Hs, g)
        w += paso
        if np.abs(paso).max() < 1e-9:
            break
    return float(w[0]), float(w[1])


def calibrar(p: np.ndarray, ab: tuple[float, float] | None) -> np.ndarray:
    if not ab:
        return p
    a, b = ab
    return 1 / (1 + np.exp(-(a + b * _logit(p))))
