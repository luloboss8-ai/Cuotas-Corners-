"""Genera RESULTADOS.md y picks/PROXIMOS.md."""
from __future__ import annotations

import json
from datetime import datetime, timezone

import pandas as pd

from . import datos

RAIZ = datos.RAIZ
NOMBRES = {
    "total_mas": "Total más de", "total_menos": "Total menos de",
    "local_mas": "Local más de", "local_menos": "Local menos de",
    "visitante_mas": "Visitante más de", "visitante_menos": "Visitante menos de",
    "handicap_local": "Hándicap local", "handicap_visitante": "Hándicap visitante",
}


def _tabla(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return "_Sin datos todavía._\n"
    cab = "| " + " | ".join(map(str, df.columns)) + " |\n"
    sep = "|" + "---|" * len(df.columns) + "\n"
    filas = "".join("| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |\n" for r in df.itertuples(index=False))
    return cab + sep + filas


def _pct(x):
    return f"{100 * x:.1f} %"


def generar() -> None:
    cfg = datos.cargar_config()
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    res = RAIZ / "resultados"
    md = [f"# Resultados del modelo de córners\n\n_Actualizado: {ahora}_\n"]

    # ---- En vivo
    hist_path = RAIZ / "picks" / "historial.csv"
    md.append("## 1. Opciones publicadas antes de cada partido (en vivo)\n")
    if hist_path.exists():
        h = pd.read_csv(hist_path)
        cal = h.dropna(subset=["acierto"])
        md.append(f"Publicadas: **{len(h)}** · Calificadas: **{len(cal)}** · Pendientes: **{len(h) - len(cal)}**\n")
        if len(cal):
            md.append(f"\nProbabilidad media que dio el modelo: **{_pct(cal['prob'].mean())}** · "
                      f"Acierto real: **{_pct(cal['acierto'].mean())}**\n")
            md.append("\nSi el acierto real queda cerca de la probabilidad media, el modelo está bien calibrado.\n")
            fam = (cal.groupby("familia").agg(opciones=("acierto", "size"), prob_media=("prob", "mean"), acierto=("acierto", "mean"))
                   .reset_index())
            fam["familia"] = fam["familia"].map(NOMBRES).fillna(fam["familia"])
            fam["prob_media"] = fam["prob_media"].map(_pct); fam["acierto"] = fam["acierto"].map(_pct)
            md.append("\n" + _tabla(fam))
    else:
        md.append("_Todavía no hay opciones publicadas._\n")

    # ---- Backtest
    md.append("\n## 2. Backtest (temporadas pasadas, sin mirar el futuro)\n")
    try:
        resumen = json.loads((res / "backtest_resumen.json").read_text(encoding="utf-8"))
        md.append(f"Temporadas evaluadas: {', '.join(resumen['temporadas_evaluadas'])} · Partidos: {resumen['partidos']}\n\n"
                  f"Con las reglas actuales (probabilidad entre {_pct(cfg['probabilidad_minima'])} y {_pct(cfg['probabilidad_maxima'])}) "
                  f"el modelo habría elegido **{resumen['opciones']}** opciones con probabilidad media **{_pct(resumen['prob_media'])}** "
                  f"y acierto real **{_pct(resumen['acierto_real'])}**.\n")
        md.append("\n### Qué mercados predice mejor el modelo\n\n"
                  "`mejora_%` compara el modelo con usar solo el promedio de córners de la liga. "
                  "Más alto = el historial de los equipos aporta más información en ese mercado.\n\n")
        md.append(_tabla(pd.read_csv(res / "backtest_por_mercado.csv")))
        md.append("\n### ¿Las probabilidades son reales?\n\nCada fila agrupa predicciones con probabilidad parecida y muestra cuántas se cumplieron.\n\n")
        md.append(_tabla(pd.read_csv(res / "backtest_calibracion.csv")))
        md.append("\n### Opciones elegidas por mercado\n\n")
        md.append(_tabla(pd.read_csv(res / "backtest_selecciones.csv")))
    except FileNotFoundError:
        md.append("_Ejecuta el workflow **Backtest** para ver esta sección._\n")
    (RAIZ / "RESULTADOS.md").write_text("".join(md), encoding="utf-8")

    # ---- Próximos
    p = [f"# Próximos partidos\n\n_Actualizado: {ahora}_\n\n"
         "**Prob.** = probabilidad estimada por el modelo. **Cuota mínima** = la cuota más baja a la que "
         "vale la pena apostar (1 ÷ prob.). Si tu casa paga menos que eso, a largo plazo pierdes aunque aciertes seguido.\n\n"
         "Tabla con todas las líneas de todos los partidos: [probabilidades_proximos.csv](probabilidades_proximos.csv)\n\n"]
    if hist_path.exists():
        h = pd.read_csv(hist_path)
        pend = h[h["acierto"].isna()].copy()
        if len(pend):
            pend["Partido"] = pend["local"] + " vs " + pend["visitante"]
            pend["Liga"] = pend["liga"].map(cfg["ligas"]).fillna(pend["liga"])
            pend["Córners esperados"] = (pend["corners_esperados_local"].round(1).astype(str) + " - "
                                        + pend["corners_esperados_visitante"].round(1).astype(str))
            pend["Prob."] = pend["prob"].map(_pct)
            t = pend[["fecha", "hora", "Liga", "Partido", "Córners esperados", "mercado", "Prob.", "cuota_minima"]]
            t.columns = ["Fecha", "Hora (Reino Unido)", "Liga", "Partido", "Córners esperados", "Opción", "Prob.", "Cuota mínima"]
            p.append(_tabla(t))
        else:
            p.append("_No hay opciones pendientes._\n")
    (RAIZ / "picks" / "PROXIMOS.md").write_text("".join(p), encoding="utf-8")
