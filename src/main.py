"""Punto de entrada.

    python -m src.main diario     -> publica opciones nuevas, califica las jugadas, actualiza reportes
    python -m src.main backtest   -> evalúa el modelo con temporadas pasadas y guarda la calibración
"""
import sys

from . import backtest, picks, reporte


def main() -> None:
    orden = sys.argv[1] if len(sys.argv) > 1 else "diario"
    if orden == "diario":
        picks.ejecutar_diario()
    elif orden == "backtest":
        backtest.ejecutar()
    else:
        raise SystemExit(f"Orden desconocida: {orden}. Usa 'diario' o 'backtest'.")
    reporte.generar()
    print("Listo.")


if __name__ == "__main__":
    main()
