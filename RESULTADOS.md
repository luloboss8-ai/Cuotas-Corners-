# Resultados del modelo de córners

_Actualizado: 2026-12-25 10:43 UTC_
## 1. Opciones publicadas antes de cada partido (en vivo)
Publicadas: **261** · Calificadas: **72** · Pendientes: **189**

Probabilidad media que dio el modelo: **80.6 %** · Acierto real: **80.6 %**

Si el acierto real queda cerca de la probabilidad media, el modelo está bien calibrado.

| familia | opciones | prob_media | acierto |
|---|---|---|---|
| Hándicap local | 14 | 81.8 % | 92.9 % |
| Hándicap visitante | 3 | 80.4 % | 66.7 % |
| Local más de | 11 | 80.2 % | 90.9 % |
| Local menos de | 6 | 80.5 % | 83.3 % |
| Total más de | 9 | 79.3 % | 100.0 % |
| Total menos de | 14 | 80.6 % | 64.3 % |
| Visitante más de | 11 | 80.5 % | 63.6 % |
| Visitante menos de | 4 | 81.5 % | 75.0 % |

## 2. Backtest (temporadas pasadas, sin mirar el futuro)
Temporadas evaluadas: 2425, 2526, 2627 · Partidos: 14208

Con las reglas actuales (probabilidad entre 70.0 % y 85.0 %) el modelo habría elegido **42624** opciones con probabilidad media **80.4 %** y acierto real **80.6 %**.

### Qué mercados predice mejor el modelo

`mejora_%` compara el modelo con usar solo el promedio de córners de la liga. Más alto = el historial de los equipos aporta más información en ese mercado.

| familia | predicciones | brier_modelo | brier_promedio_liga | mejora_% |
|---|---|---|---|---|
| handicap_local | 85248 | 0.1996 | 0.2238 | 10.8 |
| handicap_visitante | 85248 | 0.1996 | 0.2238 | 10.8 |
| local_mas | 56832 | 0.2115 | 0.2294 | 7.8 |
| local_menos | 56832 | 0.2115 | 0.2294 | 7.8 |
| visitante_menos | 56832 | 0.2066 | 0.2223 | 7.1 |
| visitante_mas | 56832 | 0.2066 | 0.2223 | 7.1 |
| total_menos | 85248 | 0.2105 | 0.2126 | 1.0 |
| total_mas | 85248 | 0.2105 | 0.2126 | 1.0 |

### ¿Las probabilidades son reales?

Cada fila agrupa predicciones con probabilidad parecida y muestra cuántas se cumplieron.

| tramo | n | prob_modelo | acierto_real |
|---|---|---|---|
| (0.0, 0.3] | 117436 | 0.214 | 0.213 |
| (0.3, 0.4] | 82565 | 0.35 | 0.35 |
| (0.4, 0.5] | 84159 | 0.45 | 0.45 |
| (0.5, 0.6] | 84159 | 0.55 | 0.55 |
| (0.6, 0.65] | 41194 | 0.625 | 0.625 |
| (0.65, 0.7] | 41371 | 0.675 | 0.676 |
| (0.7, 0.75] | 39720 | 0.725 | 0.723 |
| (0.75, 0.8] | 35053 | 0.774 | 0.774 |
| (0.8, 0.85] | 23670 | 0.823 | 0.826 |
| (0.85, 0.9] | 12342 | 0.871 | 0.873 |
| (0.9, 1.0] | 6651 | 0.931 | 0.933 |

### Opciones elegidas por mercado

| familia | opciones | prob_media | acierto_real | cuota_minima_media |
|---|---|---|---|---|
| total_menos | 9880 | 0.807 | 0.816 | 1.24 |
| handicap_local | 9233 | 0.809 | 0.811 | 1.237 |
| visitante_mas | 6020 | 0.799 | 0.796 | 1.253 |
| total_mas | 4089 | 0.796 | 0.799 | 1.258 |
| local_mas | 3748 | 0.805 | 0.802 | 1.244 |
| visitante_menos | 3677 | 0.8 | 0.797 | 1.252 |
| local_menos | 3592 | 0.798 | 0.799 | 1.255 |
| handicap_visitante | 2385 | 0.806 | 0.81 | 1.242 |
