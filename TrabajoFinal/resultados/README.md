# Resultados de las corridas en lote

Acá van las salidas de BehaviorSpace. **No van en `Archivo Principal/`**: esa
carpeta es el modelo y los CSV que el modelo *lee*, no los que produce.

## Qué hay

| Carpeta | Qué |
|---|---|
| `v2-finde-corregido/` | Las corridas buenas. Son las que se citan |
| `v1-sesgo-finde/` | La primera tanda. **No citar** |

## Por qué hay una v1 que no se cita

La primera tanda de 90 días corrió con el procedimiento `usar-90-dias` tal como
estaba escrito al principio, que hacía `set dia-finde? false` fijo. De los 91
días del período, **26 son fin de semana** (el 29 %), y la demanda base del
finde es menor que la del día hábil. Al correrlos todos como hábiles, la
demanda quedó inflada en casi un tercio de los días y, como los cortes son muy
no lineales con la carga, los conteos quedaron **sobreestimados**.

Se arregló con el reporter `finde-ahora?`, que deduce el tipo de día a partir
del tick: la serie arranca el 2026-02-01, que cayó domingo, y cada día son 288
ticks.

Lo que sí se sostiene de la v1, porque no depende del tipo de día:

- Los cortes en AT/MT dan **cero** en las 90 corridas, en los tres escenarios.
- La forma de los barridos de `escala` y de umbral.

La v1 se conserva por trazabilidad y porque el contraste entre las dos tandas
es, en sí mismo, una medida de cuánto pesaba el sesgo.

## Cómo leer los CSV

Las primeras 6 filas son metadatos de BehaviorSpace:

```python
import pandas as pd
df = pd.read_csv("escenario_90_dias.csv", skiprows=6)
```

Dos columnas vienen como listas de texto y hay que parsearlas:

```python
import ast
# cortes por cada uno de los 36 barrios
por_nodo = df["map [ t -> [cant-cortes] of t ] sort trafos-bt"].apply(
    lambda s: ast.literal_eval(s.replace(" ", ",")))
# cortes por cada uno de los 91 dias
por_dia = df["cortes-por-dia"].apply(
    lambda s: ast.literal_eval(s.replace(" ", ",")))
```

De la primera sale la **frecuencia de falla por nodo**, que alimenta el mapa de
vulnerabilidad barrial. De la segunda salen las **fechas críticas**: el día 0
es el 2026-02-01.

## Una advertencia sobre promediar

Con los hogares como agentes el modelo **es estocástico**: cada corrida da
distinto. Un valor suelto no es un resultado. Cada configuración se corre 30
veces y se reporta media y desvío, que es lo que pide el formato del paper.
