"""Descarga y normaliza los datos de football-data.co.uk.

Tabla final (una fila por partido):
    liga, temporada, fecha, hora, local, visitante,
    gl, gv            -> goles
    cl, cv            -> córners local / visitante (vacío en partidos por jugar)
    sl, sv            -> tiros local / visitante
    ch, cd, ca        -> cuota media del mercado 1X2 (local, empate, visitante)
    o25, u25          -> cuota media más/menos 2,5 goles
    jugado            -> True si ya tiene resultado
"""
from __future__ import annotations

import io
import json
import os
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent.parent


def cargar_config() -> dict:
    with open(RAIZ / "configuracion.json", encoding="utf-8") as f:
        return json.load(f)


def leer_csv(url: str, nombre_local: str) -> pd.DataFrame | None:
    """Descarga un CSV. Con la variable DATOS_LOCALES lo lee de esa carpeta (modo prueba)."""
    local = os.environ.get("DATOS_LOCALES")
    try:
        if local:
            ruta = Path(local) / nombre_local
            if not ruta.exists():
                return None
            contenido = ruta.read_bytes()
        else:
            r = None
            for intento in range(3):
                r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0 (modelo-corners)"})
                if r.status_code == 200:
                    break
                time.sleep(2 * (intento + 1))
            if r is None or r.status_code != 200:
                print(f"  aviso: no se pudo descargar {url}")
                return None
            contenido = r.content
        texto = contenido.decode("utf-8-sig", errors="replace")
        df = pd.read_csv(io.StringIO(texto), on_bad_lines="skip")
        df = df.dropna(axis=1, how="all")
        return df if len(df) else None
    except Exception as e:  # noqa: BLE001
        print(f"  aviso: error leyendo {url}: {e}")
        return None


def codigos_temporada(n: int, hoy: date | None = None) -> list[str]:
    """Últimas n temporadas en formato football-data, p. ej. '2627'."""
    hoy = hoy or date.today()
    inicio = hoy.year if hoy.month >= 7 else hoy.year - 1
    return [f"{a % 100:02d}{(a + 1) % 100:02d}" for a in range(inicio - n + 1, inicio + 1)]


def _num(df: pd.DataFrame, *candidatas: str) -> pd.Series:
    for c in candidatas:
        if c in df.columns:
            return pd.to_numeric(df[c], errors="coerce")
    return pd.Series(np.nan, index=df.index)


def normalizar(df: pd.DataFrame, liga: str, temporada: str) -> pd.DataFrame:
    o = pd.DataFrame({
        "liga": liga,
        "temporada": temporada,
        "fecha": pd.to_datetime(df["Date"], dayfirst=True, errors="coerce"),
        "hora": df["Time"].astype(str) if "Time" in df.columns else "",
        "local": df["HomeTeam"].astype(str).str.strip(),
        "visitante": df["AwayTeam"].astype(str).str.strip(),
        "gl": _num(df, "FTHG"), "gv": _num(df, "FTAG"),
        "cl": _num(df, "HC"), "cv": _num(df, "AC"),
        "sl": _num(df, "HS"), "sv": _num(df, "AS"),
        "ch": _num(df, "AvgH", "PSH", "B365H"), "cd": _num(df, "AvgD", "PSD", "B365D"),
        "ca": _num(df, "AvgA", "PSA", "B365A"),
        "o25": _num(df, "Avg>2.5", "P>2.5", "B365>2.5"), "u25": _num(df, "Avg<2.5", "P<2.5", "B365<2.5"),
    })
    o["jugado"] = o["cl"].notna() & o["cv"].notna()
    return o.dropna(subset=["fecha"])


def historico(cfg: dict) -> pd.DataFrame:
    partes = []
    for temp in codigos_temporada(cfg["temporadas_historicas"]):
        for liga in cfg["ligas"]:
            url = f"{cfg['url_base']}/mmz4281/{temp}/{liga}.csv"
            df = leer_csv(url, f"{liga}_{temp}.csv")
            if df is None or "HC" not in df.columns:
                continue
            partes.append(normalizar(df, liga, temp))
    if not partes:
        raise SystemExit("No se pudo descargar ningún dato histórico.")
    df = pd.concat(partes, ignore_index=True)
    df = df[df["jugado"]].sort_values(["fecha", "liga"]).reset_index(drop=True)
    print(f"  histórico: {len(df)} partidos con córners")
    return df


def proximos(cfg: dict) -> pd.DataFrame:
    df = leer_csv(cfg["url_fixtures"], "fixtures.csv")
    if df is None:
        return pd.DataFrame()
    df = df[df["Div"].isin(cfg["ligas"].keys())]
    if df.empty:
        return pd.DataFrame()
    partes = [normalizar(g, liga, codigos_temporada(1)[0]) for liga, g in df.groupby("Div")]
    out = pd.concat(partes, ignore_index=True)
    return out.sort_values(["fecha", "hora", "liga"]).reset_index(drop=True)
