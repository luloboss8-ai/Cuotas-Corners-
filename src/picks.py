"""Publica las opciones de los próximos partidos y califica las ya jugadas.

picks/historial.csv es el registro verificable: cada fila se escribe antes del
partido y nunca se modifica (solo se completan las columnas del resultado).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from . import datos, modelo, rasgos, seleccion

RAIZ = datos.RAIZ
CARPETA = RAIZ / "picks"
HISTORIAL = CARPETA / "historial.csv"
COLUMNAS = ["publicado_utc", "liga", "fecha", "hora", "local", "visitante",
            "corners_esperados_local", "corners_esperados_visitante", "corners_esperados_total",
            "mercado", "familia", "linea", "prob", "cuota_minima",
            "corners_local", "corners_visitante", "acierto"]


def _cargar_calibracion() -> dict:
    ruta = RAIZ / "modelo" / "calibracion.json"
    if not ruta.exists():
        print("  aviso: falta modelo/calibracion.json (ejecuta Backtest). Se usan probabilidades sin corregir.")
        return {}
    with open(ruta, encoding="utf-8") as f:
        return {k: tuple(v) for k, v in json.load(f).items()}


def cargar_historial() -> pd.DataFrame:
    if HISTORIAL.exists():
        return pd.read_csv(HISTORIAL, dtype={"hora": str})
    return pd.DataFrame(columns=COLUMNAS)


def calificar(h: pd.DataFrame, hist: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    if h.empty:
        return h
    reglas = {(fam, float(x)): f for fam, x, _, f in modelo.mercados(cfg)}
    jug = hist.assign(fecha_txt=hist["fecha"].dt.strftime("%Y-%m-%d")).set_index(["liga", "fecha_txt", "local", "visitante"])
    jug = jug[~jug.index.duplicated()]
    for i, r in h[h["acierto"].isna()].iterrows():
        clave = (r["liga"], r["fecha"], r["local"], r["visitante"])
        if clave not in jug.index:
            continue
        cl, cv = jug.loc[clave, "cl"], jug.loc[clave, "cv"]
        f = reglas.get((r["familia"], float(r["linea"])))
        if f is None:
            continue
        h.at[i, "corners_local"] = int(cl)
        h.at[i, "corners_visitante"] = int(cv)
        h.at[i, "acierto"] = int(bool(f(cl, cv)))
    return h


def ejecutar_diario() -> None:
    cfg = datos.cargar_config()
    minimos = cfg["historial_equipo"]["partidos_minimos"]
    print("Descargando datos...")
    hist = datos.historico(cfg)
    fut = datos.proximos(cfg)
    h = cargar_historial()
    h = calificar(h, hist, cfg)

    CARPETA.mkdir(exist_ok=True)
    hoy = pd.Timestamp(datetime.now(timezone.utc).date())
    if fut.empty:
        print("  no hay próximos partidos publicados")
        fut_ok = pd.DataFrame()
    else:
        # Solo partidos que aún no empiezan (la hora del archivo es de Reino Unido).
        inicio = pd.to_datetime(fut["fecha"].dt.strftime("%Y-%m-%d") + " " + fut["hora"].fillna("00:00").astype(str),
                                errors="coerce").dt.tz_localize("Europe/London", ambiguous="NaT", nonexistent="NaT")
        ahora_utc = pd.Timestamp.now(tz="UTC")
        fut = fut[(inicio > ahora_utc + pd.Timedelta(minutes=15)) | (inicio.isna() & (fut["fecha"] > hoy))].reset_index(drop=True)
        df, fut = rasgos.construir(hist, cfg, fut)
        m = modelo.Modelo(minimos).entrenar(df)
        fut_ok = pd.DataFrame() if fut is None else fut[(fut["l_n"] >= minimos) & (fut["v_n"] >= minimos)].reset_index(drop=True) 
    if len(fut_ok):
        esp = m.predecir(fut_ok)
        fut_ok["esp_l"], fut_ok["esp_v"] = esp["esp_l"].to_numpy(), esp["esp_v"].to_numpy()
        P = modelo.probabilidades(fut_ok["esp_l"].to_numpy(), fut_ok["esp_v"].to_numpy(), cfg)
        cal = _cargar_calibracion()
        for fam in sorted(set(P.columns.get_level_values(0))):
            P[fam] = modelo.calibrar(P[fam].to_numpy(), cal.get(fam))
        sel = seleccion.elegir(P, cfg)

        # Tabla completa de probabilidades para comparar con tu casa de apuestas.
        largo = P.stack(level=[0, 1, 2], future_stack=True).rename("prob").reset_index()
        largo.columns = ["fila", "familia", "linea", "mercado", "prob"]
        info = fut_ok[["liga", "fecha", "hora", "local", "visitante"]].assign(fecha=fut_ok["fecha"].dt.strftime("%Y-%m-%d"))
        largo = largo.join(info, on="fila")
        largo["prob"] = largo["prob"].round(3)
        largo["cuota_justa"] = (1 / largo["prob"]).round(2)
        largo[["liga", "fecha", "hora", "local", "visitante", "mercado", "prob", "cuota_justa"]].to_csv(
            CARPETA / "probabilidades_proximos.csv", index=False)

        ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        ya = set(zip(h["liga"], h["fecha"].astype(str), h["local"], h["visitante"]))
        nuevas = []
        for r in sel.itertuples(index=False):
            p = fut_ok.loc[r.fila]
            fecha = p["fecha"].strftime("%Y-%m-%d")
            if (p["liga"], fecha, p["local"], p["visitante"]) in ya:
                continue  # el partido ya tiene opciones publicadas: no se cambian
            nuevas.append({"publicado_utc": ahora, "liga": p["liga"], "fecha": fecha, "hora": p["hora"],
                           "local": p["local"], "visitante": p["visitante"],
                           "corners_esperados_local": round(p["esp_l"], 2),
                           "corners_esperados_visitante": round(p["esp_v"], 2),
                           "corners_esperados_total": round(p["esp_l"] + p["esp_v"], 2),
                           "mercado": r.mercado, "familia": r.familia, "linea": r.linea,
                           "prob": round(r.prob, 3), "cuota_minima": r.cuota_minima,
                           "corners_local": np.nan, "corners_visitante": np.nan, "acierto": np.nan})
        if nuevas:
            h = pd.concat([h, pd.DataFrame(nuevas)], ignore_index=True)
        print(f"  {len(nuevas)} opciones nuevas publicadas")

        resumen = fut_ok[["liga", "fecha", "hora", "local", "visitante", "esp_l", "esp_v"]].copy()
        resumen["fecha"] = resumen["fecha"].dt.strftime("%Y-%m-%d")
        resumen.to_csv(CARPETA / "proximos_partidos.csv", index=False)
    h[COLUMNAS].to_csv(HISTORIAL, index=False)
