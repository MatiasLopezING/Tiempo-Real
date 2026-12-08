# Resultados de las corridas en lote

Salidas de BehaviorSpace. **No van en `Archivo Principal/`**: esa carpeta es el
modelo y los CSV que el modelo *lee*, no los que produce.

Se regeneran con los experimentos guardados dentro de `laplata_at.nlogox`. Ver
[7 · Cómo correrlo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/7-Como-correrlo).

## Qué hay

| Archivo | Corridas | Qué barre |
|---|---|---|
| `escenario_90_dias.csv` | 90 | ΔT 0 / +1,5 / +3, 30 repeticiones cada uno |
| `barrido_agentes.csv` | 60 | agentes contra fórmula agregada, a +3 °C |
| `barrido_umbral.csv` | 150 | umbral de sobrecarga 0,90 a 1,10 |
| `barrido_delta_temp.csv` | 270 | ΔT de −2 a +6 |
| `barrido_escala.csv` | 210 | `escala` de 0,40 a 0,70 |

780 corridas de 25.920 ticks, unos 46 minutos con 8 hilos.

## Cómo leer los CSV

Las primeras 6 filas son metadatos de BehaviorSpace:

```python
import pandas as pd
df = pd.read_csv("escenario_90_dias.csv", skiprows=6)
```

Dos columnas vienen como listas de texto y hay que parsearlas:

```python
import ast
# cortes de cada uno de los 36 barrios, ordenados por agente
por_nodo = df["map [ t -> [cant-cortes] of t ] sort trafos-bt"].apply(
    lambda s: ast.literal_eval(s.replace(" ", ",")))
# cortes de cada uno de los 91 dias
por_dia = df["cortes-por-dia"].apply(
    lambda s: ast.literal_eval(s.replace(" ", ",")))
```

De la primera sale la **frecuencia de falla por nodo**, que se cruza con
`Archivo Principal/barriales_netlogo.csv` para el mapa de vulnerabilidad. De la
segunda salen las **fechas críticas**: el día 0 es el 2026-02-01.

## Dos advertencias

**El modelo es estocástico.** Con los hogares como agentes, cada corrida da
distinto. Un valor suelto no es un resultado: cada configuración se corre 30
veces y se reporta media y desvío.

**Usar `max-demanda` y `max-sin-luz`, no las columnas de demanda instantánea.**
Las primeras son máximos de todo el período; cualquier medición tomada en el
último tick es una foto de un momento cualquiera y no significa nada.

## Una tanda anterior que no está acá

Hubo una primera versión de estas corridas con un sesgo: el procedimiento
`usar-90-dias` trataba los 91 días como hábiles, y 26 son fin de semana, cuando
la demanda base es menor. Eso sobreestimaba los cortes un 13 % en el escenario
de +3 °C.

Se corrigió con el reporter `finde-ahora?`, que deduce el tipo de día a partir
del tick: la serie arranca el 2026-02-01, que cayó domingo, y cada día son 288
ticks.

Esos archivos **se quitaron del repo para que nadie los cite por error**, pero
siguen en el historial de git si alguna vez hacen falta. El efecto del sesgo,
medido, está en `../NOTAS-PARA-EL-PAPER.md`.
