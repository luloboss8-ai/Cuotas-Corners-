# Modelo de córners ⚽🚩

Modelo estadístico abierto y **verificable** para estimar la probabilidad de cada apuesta de córners (total, por equipo y hándicap) con el historial de los equipos.

- Descarga 6 temporadas de 17 ligas europeas con córners y tiros de cada partido (unos 33.000 partidos).
- Calcula cuántos córners se esperan de cada equipo y la probabilidad de todas las líneas: más/menos del total, más/menos de cada equipo y hándicap.
- Publica las opciones **antes** de cada partido en este repositorio. GitHub guarda la fecha y hora, así que nadie puede editarlas después.
- Califica cada opción cuando se juega el partido y compara el acierto real con la probabilidad que dio el modelo.

Todo corre gratis dentro de GitHub. No hace falta instalar nada ni registrarse en ninguna API.

📊 **Resultados:** [RESULTADOS.md](RESULTADOS.md) · 🎯 **Próximos partidos:** [picks/PROXIMOS.md](picks/PROXIMOS.md)

---

## Qué variables usa (y por qué)

Se probaron con 41.000 partidos. Estas son las que de verdad ayudan a predecir córners:

| Variable | Qué mide | Peso |
|---|---|---|
| Córners a favor del equipo | Cuántos córners saca, comparado con el promedio de su liga | Alto |
| Córners que concede el rival | Cuántos córners le sacan al rival | Alto |
| Tiros que concede el rival | Rivales que dejan tirar mucho también conceden córners | Medio |
| Fuerza según el mercado 1X2 | El favorito ataca más y saca más córners | Medio |
| Partido con goles (cuota más/menos 2,5) | Partidos abiertos traen más córners | Medio |
| Promedio de la liga y si juega de local | Cada liga y cada condición tiene su nivel | Base |

Los partidos recientes pesan más. Al empezar cada temporada los equipos se acercan al promedio, porque cambian de plantilla y entrenador.

## Lo más importante que encontramos

1. **El total de córners es casi impredecible.** El historial mejora la predicción del total apenas un 1 % frente a usar el promedio de la liga. Las probabilidades del total casi nunca salen del rango 40 % a 63 % en las líneas centrales.
2. **Qué equipo saca más córners sí se puede predecir.** En hándicap de córners el modelo mejora un 11 %, y en córners de cada equipo un 7 a 8 %. Ahí está el dato más fiable.
3. **Las probabilidades son reales.** En el backtest, cuando el modelo dijo 80 %, se cumplió el 80 %. La tabla completa está en [RESULTADOS.md](RESULTADOS.md).
4. **Acertar mucho no es ganar.** Una opción con 80 % de probabilidad solo deja ganancia si la casa paga **más de 1,25**. Por eso cada opción trae su **cuota mínima**.

## Cómo leer las opciones

En [picks/PROXIMOS.md](picks/PROXIMOS.md) cada partido trae:

- **Córners esperados** de local y visitante.
- Hasta 3 opciones con probabilidad entre 70 % y 85 % (se puede cambiar).
- **Cuota mínima** = 1 ÷ probabilidad. Si tu casa te paga esa cuota o más, la apuesta tiene sentido. Si paga menos, no apuestes aunque la probabilidad sea alta.

¿Quieres ver otra línea que tu casa ofrece? Búscala en [picks/probabilidades_proximos.csv](picks/probabilidades_proximos.csv): ahí están todas las líneas de todos los partidos.

**Hándicap de córners:** "Hándicap córners local +1.5" gana si el local termina con al menos 1 córner menos que el visitante, empata en córners o saca más. "Local −1.5" gana si el local saca 2 o más córners que el visitante. "Local −0.5" es lo mismo que "el local saca más córners".

---

## Puesta en marcha (sin saber programar)

### 1. Crear el repositorio
1. En [github.com](https://github.com) pulsa **+** → **New repository**.
2. Nombre: `modelo-corners`. Marca **Public**. Pulsa **Create repository**.

### 2. Subir los archivos
1. En la página del repositorio vacío pulsa **uploading an existing file**.
2. Descomprime el `.zip`, abre la carpeta `modelo-corners` y **arrastra todo su contenido** a la ventana del navegador.
3. Pulsa **Commit changes**.

⚠️ La carpeta `.github` empieza con punto y puede estar oculta. En Windows: Explorador → **Vista** → **Mostrar** → **Elementos ocultos**. Revisa que en GitHub aparezca `.github/workflows` con dos archivos.

### 3. Activar la automatización
1. **Settings** → **Actions** → **General** → **Workflow permissions** → **Read and write permissions** → **Save**.
2. Pestaña **Actions**. Si lo pide, habilita los workflows.
3. Ejecuta primero **Backtest** → **Run workflow**. Tarda 1 o 2 minutos y crea la calibración.
4. Luego **Corners diario** → **Run workflow**.
5. Abre `RESULTADOS.md` y `picks/PROXIMOS.md`.

Después, **Corners diario** corre solo a las 5 a. m. y a las 12 m. (hora de Colombia) y **Backtest** cada lunes.

---

## Configuración

Todo se cambia en [`configuracion.json`](configuracion.json) (icono de lápiz → cambiar → **Commit changes**).

| Campo | Qué hace |
|---|---|
| `probabilidad_minima` / `probabilidad_maxima` | Rango de probabilidad de las opciones publicadas. Subir la mínima da más aciertos pero cuotas más bajas |
| `opciones_por_partido` | Cuántas opciones se publican por partido (máximo una por tipo de mercado) |
| `lineas` | Líneas evaluadas para total, local, visitante y hándicap |
| `ligas` | Ligas incluidas. Borra una línea para quitar una liga |
| `historial_equipo.peso_partido_reciente` | Cuánto pesa cada partido nuevo (0,08 ≈ los últimos 12 partidos) |

Después de cambiar algo, ejecuta **Backtest** de nuevo.

## Fuente de datos

[football-data.co.uk](https://www.football-data.co.uk): córners, tiros, resultados y cuotas medias del mercado. Gratis y sin registro. Las ligas de América (Argentina, Brasil, México, MLS) no traen córners en esta fuente, por eso no están.

## Estructura

```
configuracion.json      ← lo que puedes editar
src/datos.py            ← descarga y limpia los datos
src/rasgos.py           ← historial de cada equipo antes de cada partido
src/modelo.py           ← regresión de Poisson, mercados y calibración
src/seleccion.py        ← reglas para elegir opciones
src/backtest.py         ← evaluación con temporadas pasadas
src/picks.py            ← publica y califica opciones
src/reporte.py          ← genera RESULTADOS.md y PROXIMOS.md
picks/historial.csv     ← registro verificable de todas las opciones
.github/workflows/      ← automatización
```

## Ideas para mejorar (por probar)

- Árbitro (solo las ligas de Inglaterra y Escocia lo traen).
- Clima y viento (Open-Meteo, gratis).
- Córners del primer tiempo (requiere otra fuente de datos).
- Alineaciones (API-Football, 100 consultas al día).

Cada idea se debe probar en el backtest antes de usarla. Si no mejora la tabla "Qué mercados predice mejor el modelo", no se agrega.

## Advertencias

- Esto es análisis, no una garantía. Las casas también saben calcular córners.
- Lo recomendable es acumular 2 o 3 meses de opciones publicadas sin dinero real y revisar si el acierto real coincide con la probabilidad.
- Apuesta solo lo que puedas perder. Si deja de ser un juego, busca ayuda.
