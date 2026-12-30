# Resultados del modelo de córners

_Actualizado: 2026-12-30 10:44 UTC_
## 1. Opciones publicadas antes de cada partido (en vivo)
Publicadas: **390** · Calificadas: **261** · Pendientes: **129**

Probabilidad media que dio el modelo: **80.5 %** · Acierto real: **85.4 %**

Si el acierto real queda cerca de la probabilidad media, el modelo está bien calibrado.

| familia | opciones | prob_media | acierto |
|---|---|---|---|
| Hándicap local | 51 | 81.4 % | 90.2 % |
| Hándicap visitante | 20 | 80.4 % | 80.0 % |
| Local más de | 30 | 80.0 % | 93.3 % |
| Local menos de | 26 | 80.8 % | 84.6 % |
| Total más de | 38 | 79.5 % | 89.5 % |
| Total menos de | 42 | 80.2 % | 76.2 % |
| Visitante más de | 40 | 80.8 % | 82.5 % |
| Visitante menos de | 14 | 80.8 % | 85.7 % |

## 2. Backtest (temporadas pasadas, sin mirar el futuro)
Temporadas evaluadas: 2425, 2526, 2627 · Partidos: 14352

Con las reglas actuales (probabilidad entre 70.0 % y 85.0 %) el modelo habría elegido **43056** opciones con probabilidad media **80.4 %** y acierto real **80.6 %**.

### Qué mercados predice mejor el modelo

`mejora_%` compara el modelo con usar solo el promedio de córners de la liga. Más alto = el historial de los equipos aporta más información en ese mercado.

| familia | predicciones | brier_modelo | brier_promedio_liga | mejora_% |
|---|---|---|---|---|
| handicap_local | 86112 | 0.1996 | 0.2237 | 10.8 |
| handicap_visitante | 86112 | 0.1996 | 0.2237 | 10.8 |
| local_mas | 57408 | 0.2115 | 0.2292 | 7.8 |
| local_menos | 57408 | 0.2115 | 0.2292 | 7.8 |
| visitante_menos | 57408 | 0.2066 | 0.2224 | 7.1 |
| visitante_mas | 57408 | 0.2066 | 0.2224 | 7.1 |
| total_menos | 86112 | 0.2105 | 0.2126 | 1.0 |
| total_mas | 86112 | 0.2105 | 0.2126 | 1.0 |

### ¿Las probabilidades son reales?

Cada fila agrupa predicciones con probabilidad parecida y muestra cuántas se cumplieron.

| tramo | n | prob_modelo | acierto_real |
|---|---|---|---|
| (0.0, 0.3] | 118618 | 0.214 | 0.213 |
| (0.3, 0.4] | 83387 | 0.35 | 0.35 |
| (0.4, 0.5] | 85035 | 0.45 | 0.45 |
| (0.5, 0.6] | 85035 | 0.55 | 0.55 |
| (0.6, 0.65] | 41589 | 0.625 | 0.625 |
| (0.65, 0.7] | 41798 | 0.675 | 0.676 |
| (0.7, 0.75] | 40111 | 0.725 | 0.723 |
| (0.75, 0.8] | 35430 | 0.774 | 0.775 |
| (0.8, 0.85] | 23895 | 0.823 | 0.826 |
| (0.85, 0.9] | 12449 | 0.871 | 0.873 |
| (0.9, 1.0] | 6733 | 0.931 | 0.933 |

### Opciones elegidas por mercado

| familia | opciones | prob_media | acierto_real | cuota_minima_media |
|---|---|---|---|---|
| total_menos | 9956 | 0.807 | 0.815 | 1.24 |
| handicap_local | 9334 | 0.809 | 0.811 | 1.237 |
| visitante_mas | 6080 | 0.799 | 0.796 | 1.253 |
| total_mas | 4153 | 0.796 | 0.799 | 1.258 |
| local_mas | 3798 | 0.805 | 0.803 | 1.244 |
| visitante_menos | 3702 | 0.8 | 0.797 | 1.252 |
| local_menos | 3622 | 0.798 | 0.797 | 1.255 |
| handicap_visitante | 2411 | 0.806 | 0.809 | 1.242 |
