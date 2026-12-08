# Experimentos en lote (BehaviorSpace) — Red La Plata

Este documento resume las simulaciones ejecutadas en NetLogo (`laplata_at.nlogox`) con el modelo de agentes hogar (`modo-agentes? = true`) y cómo interpretar los archivos CSV crudos generados para el informe final y el mapa de vulnerabilidad barrial.

---

## 1. Ajuste previo en el modelo
El modelo original solo permitía cargar un día real (`usar-dia-real`, correspondiente al 03/02/2026). Para correr el período completo de verano se agregó el procedimiento `usar-90-dias`, que carga la serie completa de 90 días desde `../analisis/data/demanda_la_plata_2026_con_temperatura.csv` (**25.920 ticks** de 5 minutos cada uno).

---

## 2. Experimentos ejecutados
Todos los experimentos se corrieron mediante **BehaviorSpace** en formato de salida **tabulada** (una fila por corrida, midiendo los indicadores acumulados al finalizar los 90 días, `step = 25920`).

Parámetros base fijos (salvo cuando se barren):
- `modo-agentes?`: `true`
- `escala`: `0.50`
- `aa-por-cliente`: `0.90`
- `delta-temperatura`: `0`

### A. Escenarios de 90 días (`laplata_at escenario_90_dias.csv`)
- **Configuración:** 3 escenarios de `delta-temperatura` (`0`, `+1.5` y `+3.0 °C`) × **30 repeticiones** cada uno (**90 corridas totales**).
- **Resumen preliminar de resultados:**

| Escenario (`delta-temperatura`) | Corridas | Cortes barriales MT/BT (promedio ± desvío) | Mín / Máx cortes barriales | Cortes en AT/MT |
| :---: | :---: | :---: | :---: | :---: |
| **0,0 °C** | 30 | **14,0 ± 5,5** | 6 / 28 | 0 |
| **+1,5 °C** | 30 | **44,7 ± 13,6** | 21 / 77 | 0 |
| **+3,0 °C** | 30 | **120,3 ± 20,2** | 85 / 156 | 0 |

### B. Barridos de sensibilidad
- **`barrido_escala`**: varía `escala` de `0.40` a `0.70` (paso `0.05`).
- **`barrido_delta_temp`**: varía `delta-temperatura` de `-2` a `6 °C`.
- **`barrido_umbral`**: varía `cfg-umbral-sobrecarga` de `0.90` a `1.10` (paso `0.05`), preservando el valor seteado por BehaviorSpace tras el `setup-ciudad`.

---

## 3. Cómo leer y usar los CSV crudos

Las primeras 6 filas de cada archivo corresponden a metadatos estándar de BehaviorSpace (en Python con pandas se saltean usando `skiprows=6`).

Columnas principales de salida:
- `[run number]`: número de corrida.
- Parámetros de entrada (`modo-agentes?`, `escala`, `aa-por-cliente`, `delta-temperatura`, etc.).
- `[step]`: tick final de la simulación (`25920`).
- `demanda-total-mw nodos-hoja`: demanda total (MW) en el último tick.
- `clientes-sin-luz nodos-hoja`: clientes sin suministro en el último tick.
- `cortes-acumulados trafos-bt`: total de cortes acumulados en los 36 nodos barriales durante los 90 días.
- `cortes-acumulados mt-subs`: total de cortes acumulados en subestaciones AT/MT durante los 90 días.
- `map [ t -> [cant-cortes] of t ] sort trafos-bt` *(incluida en `escenario_90_dias.csv`)*: lista con la cantidad de cortes acumulados de cada uno de los **36 transformadores barriales** ordenados por agente (`sort trafos-bt`), lista para cruzar con `barriales_netlogo.csv` y armar el mapa de vulnerabilidad barrial.