# Notas para el documento final

Una sola fuente de verdad para los números que van al paper. Todo lo que está
acá fue verificado contra los CSV crudos, no copiado de un resumen.

Si un número de este archivo contradice a otro del repo, manda este.

---

## 1 · Números verificados

### Datos y limpieza (Matías)

| Qué | Valor | De dónde |
|---|---|---|
| Muestras crudas | 25.920 (5 min, 91 días) | `analisis/data/demanda_la_plata_2026_con_temperatura.csv` |
| Período | 2026-02-01 a 2026-05-02 | ídem |
| Descartadas | 295 (1,14 %) | 181 por Tukey 3·RIC + 114 del bloque 19/04 09:45 – 20/04 10:00 |
| Límites de Tukey | [33, 670] MW | notebook |
| Temperatura | 7,3 a 37,8 °C, media 21,2 | verificado sobre el CSV |
| Días hábiles / fin de semana | **65 / 26** (29 % finde) | verificado sobre el CSV |

### Regla temperatura–demanda (Matías)

| Qué | Valor |
|---|---|
| Quiebres | 22,0 y 30,5 °C (elegidos por BIC) |
| Pendiente tibia | +1,14 %/°C |
| Pendiente caliente | +4,43 %/°C |
| R² | 0,650 (contra 0,510 de solo hora) |
| MAE | 28,6 MW |

> **Las pendientes se informan siempre como `exp(a) − 1`**, es decir la
> variación multiplicativa de demanda por grado, que es lo que imprime el
> notebook. Los coeficientes crudos del ajuste sobre `log(demanda)` son
> +1,13 y +4,34 %/°C: **la misma cosa en otra parametrización**, no otro
> resultado. Si en algún lado aparecen 1,11 y 4,35 son esos coeficientes
> crudos bajo una variante de la limpieza que descarta los días 19 y 20 de
> abril completos en lugar de la ventana horaria. No mezclar las dos formas
> en el mismo texto.

| Calibración / verificación | Valor |
|---|---|
| Pendientes sobre 1 feb – 15 mar | +1,00 y +3,61 %/°C (`exp(a)−1`) |
| MAE / MAPE / R² calibración | 27,6 MW · 7,3 % · 0,711 |
| MAE / MAPE / R² verificación | 33,5 MW · 10,2 % · 0,478 |
| Tmax del tramo de verificación | 31,3 °C |
| Muestras de verificación sobre el 2.º quiebre | 0,74 % |

Reproducible con `analisis/verificacion_calibracion.py`.

### La red (Pedro)

| Qué | Valor |
|---|---|
| Nodos / enlaces | 50 / 67 en el grafo AT |
| Subestaciones AT/MT | 6 |
| Clientes | 196.972 |
| Potencia instalada | 402,7 MVA (382,5 MW a cos φ 0,95) |

### Nivel barrial y agentes (Ezequiel)

Verificado sobre `entregables-eze/`. **Ninguno de estos números está afectado
por el bug del fin de semana**, porque todo se corrió sobre el 03/02/2026, que
cayó martes.

| Qué | Valor |
|---|---|
| Nodos barriales | 36 (grilla 6×6 entre avenidas) |
| Agentes hogar | ~1.967 (lotes de ~100 clientes) |
| Reparto por zona | microcentro 6 · residencial denso 10 · residencial medio 17 · Parque/Bosque 3 |
| Clientes del casco | 128.881 (MT093 55.018 + MT095 73.863) |
| kVA del casco | 218.943 (MT093 101.829 + MT095 117.114) |
| Resto de la red | 68.091 clientes → **128.881 + 68.091 = 196.972, exacto** |
| Media ponderada `factor_aa` | 1,0000 |
| Validación, día real | **R² = 0,9896 ± 0,0033** (30 semillas) |
| Validación, RMSE | 4,74 ± 0,74 MW sobre un pico de 275,0 MW (~1,7 %) |
| Validación, curva estática | RMSE 0,74 ± 0,23 puntos porcentuales, 20 a 44 °C |

---

## 2 · Las corridas de 90 días

780 corridas de 25.920 ticks, 46 minutos con 8 hilos.
Fuente: `resultados/`.

### Los tres escenarios

30 repeticiones cada uno, `escala` 0,50, `modo-agentes?` activado.

| ΔT | Cortes barriales | Mín / Máx | Cortes AT/MT | Pico de demanda |
|---|---|---|---|---|
| **0** | **14,5 ± 6,6** | 5 / 34 | **0** | 269,7 MW |
| **+1,5 °C** | **46,4 ± 10,5** | 24 / 73 | **0** | 274,3 MW |
| **+3 °C** | **104,2 ± 18,5** | 71 / 138 | **0** | 279,6 MW |

**Las subestaciones AT/MT no cortan nunca**, en ninguna de las 90 corridas.
Los barrios cortan antes y les sacan carga. El fenómeno se mudó un escalón
abajo, que es donde ocurren los apagones reales.

### Fechas críticas

Días con cortes recurrentes (media de 30 corridas). El día 0 es el 01/02/2026.

| Fecha | Día | ΔT = 0 | +1,5 °C | +3 °C |
|---|---|---|---|---|
| **03/02** (martes) | 2 | **11,0** | **27,9** | **47,7** |
| **10/02** (martes) | 9 | 2,6 | 11,4 | 26,3 |
| 02/02 (lunes) | 1 | 0,6 | 5,1 | 16,7 |
| 23/02 (lunes) | 22 | 0,3 | 2,1 | 10,2 |
| 20/02 (viernes) | 19 | — | — | 0,9 |
| 21/02 (sábado) | 20 | — | — | 0,7 |
| **Días afectados** | | **3** | **4** | **7** |

Todo el verano se juega en **cuatro días de febrero**, y el 03/02 solo
concentra entre el 45 % y el 76 % de los cortes según el escenario. Subir la
temperatura no reparte el problema: lo concentra y lo profundiza.

### Frecuencia de falla por nodo

| ΔT | Nodos que cortan alguna vez |
|---|---|
| 0 | 14 de 36 |
| +1,5 °C | 16 de 36 |
| +3 °C | **25 de 36** |

La lista completa por barrio está en la columna
`map [ t -> [cant-cortes] of t ] sort trafos-bt`, ordenada por agente, lista
para cruzar con `barriales_netlogo.csv`. **Es el insumo del mapa de
vulnerabilidad de Pedro.**

### Agentes contra fórmula agregada — el resultado más interesante

Mismo escenario (+3 °C), 30 repeticiones de cada modo:

| Modo | Cortes barriales | Desvío |
|---|---|---|
| Fórmula agregada | 100,3 | **± 2,8** |
| Hogares como agentes | 102,6 | **± 17,8** |

**La media es prácticamente la misma; el desvío es seis veces mayor.** O sea
que el modelo de agentes no cambia *cuántos cortes se esperan*, cambia *cuánto
pueden variar*. La fórmula agregada subestima sistemáticamente la cola: predice
siempre ~100 cortes, mientras que la realidad simulada va de 71 a 138.

Para una empresa que dimensiona infraestructura, el número que importa no es la
media sino el peor caso plausible, y ahí la diferencia es enorme. Es el
argumento más fuerte a favor de haber hecho el modelo basado en agentes.

### Barridos de sensibilidad

30 repeticiones por punto, un parámetro por vez, el resto en el caso base.

| `escala` | Cortes | | ΔT | Cortes | | Umbral | Cortes |
|---|---|---|---|---|---|---|---|
| 0,40 | 0,0 | | −2 | 1,1 | | 0,90 | 70,2 |
| 0,45 | 0,6 | | −1 | 4,0 | | 0,95 | 36,0 |
| **0,50** | **12,9** | | **0** | **13,5** | | **1,00** | **14,5** |
| 0,55 | 64,7 | | +1 | 31,7 | | 1,05 | 4,0 |
| 0,60 | 194,1 | | +2 | 62,8 | | 1,10 | 0,5 |
| 0,65 | 650,5 | | +3 | 103,0 | | | |
| 0,70 | 2.081,3 | | +4 | 167,1 | | | |
| | | | +5 | 271,8 | | | |
| | | | +6 | 432,8 | | | |

Dentro de la banda declarada **0,50–0,61** los cortes van de 13 a ~194: **un
factor 15**. El resultado principal es muy sensible al parámetro peor
justificado del modelo, y eso hay que escribirlo antes de que lo pregunten.

### Coherencia interna

La misma configuración (`escala` 0,50, ΔT +3) aparece en tres experimentos
independientes y da:

| Experimento | Cortes |
|---|---|
| `escenario_90_dias` | 104,2 |
| `barrido_delta_temp` | 103,0 |
| `barrido_agentes` | 102,6 |

Tres estimaciones separadas dentro de 1,6 puntos. Conviene ponerlo en la
sección de validación: es una verificación barata y convincente.

### El sesgo del fin de semana, y cuánto pesaba

Vale la pena contarlo en la sección de validación: es una verificación propia y
muestra que el modelo se auditó.

La primera tanda de corridas trataba los 91 días como hábiles, cuando 26 son
fin de semana y la demanda base del finde es menor. Corregido con el reporter
`finde-ahora?`, que deduce el tipo de día del tick.

| ΔT | Antes de corregir | Después | Cambio |
|---|---|---|---|
| 0 | 14,0 ± 5,5 | 14,5 ± 6,6 | +4 % (dentro del ruido) |
| +1,5 | 44,7 ± 13,6 | 46,4 ± 10,5 | +4 % (dentro del ruido) |
| **+3** | **120,3 ± 20,2** | **104,2 ± 18,5** | **−13 %, significativo** |

Tiene sentido: los días críticos son todos lunes y martes, así que a ΔT bajo la
corrección no toca nada. Recién con +3 °C los cortes alcanzan a un sábado
(21/02) y ahí el sesgo pesaba. **La corrección importa justo en el escenario
del titular.**

Los CSV de esa primera tanda se quitaron del repo para que nadie los cite por
error; quedan en el historial de git.

---

## 3 · Correcciones a aplicar al escribir

1. **El R² no es 0,993.** Ese fue el valor de una corrida suelta. El que va al
   paper es **0,9896 ± 0,0033**, la media de 30 semillas.

2. **El orden de caída: la columna suma 33 sobre 30 corridas.** Cuando dos
   barrios caen en el mismo tick se cuentan los dos. Hay que aclararlo.

3. **En modo fórmula cortan 14 nodos, no 8.** 8 de `residencial_denso` de MT095
   en el tick 143 **más 6 de `microcentro` de MT093 en el tick 159**.

4. **El tope del 85 % hay que condicionarlo.** Que el `0,90 eq/cliente` no
   altere los MW vale mientras el tope no actúe, y empieza a morder entre 43,5
   y 44 °C. Con +3 °C se llega a 40,8 °C.

5. **La grilla barrial es sintética y hay que declararlo.** Ver el supuesto 3
   de la wiki.

6. **No citar la ENGHo como respaldo del 75 %.** Da 47,1 % nacional urbano.

7. **Usar `max-demanda` y `max-sin-luz`.** Cualquier medición de demanda o de
   clientes sin luz tomada en el último tick es una foto de un momento
   cualquiera del 2 de mayo, no un máximo del período.

8. **La atribución de la temperatura.** En el paper va como fuente sin
   documentar, con las tres pruebas de verificación del cruce.

---

## 4 · Lo que cambia respecto de la entrega de avance

| En el avance dijimos | Ahora |
|---|---|
| "Con +3 °C, MT095 corta tres veces" | Las AT/MT **no cortan en ninguna de las 90 corridas**. Los barrios cortan antes y les sacan carga |
| "El orden de caída es fijo" | **Resuelto.** 10 barrios distintos encabezaron la caída en 30 corridas |
| "Hoy no es un modelo de agentes" | Lo es, y se nota: mismo promedio, seis veces más dispersión |
| "No inventamos la red" | Vale para AT/MT. **A nivel barrial sí hay una subdivisión nuestra** |

---

## 5 · Qué archivo alimenta qué parte del paper

| Sección | Material |
|---|---|
| 2 · Datos | `analisis/analisis_demanda.ipynb`, `analisis/figuras/` |
| 3 · Modelado — la red | `entregables-eze/fig_36_nodos_zonas.png`, `Archivo Principal/grafo.png` |
| 3 · Modelado — el agente hogar | `entregables-eze/notas_para_matias.md`, punto 1 |
| 4 · Validación | `entregables-eze/fig_validacion_agentes_r2.png` + la coherencia interna de arriba |
| 4 · Calibración / verificación | **falta**: calibrar con feb–mar y verificar con abr–may |
| 5 · Resultados | `resultados/` |
| 5 · Mapa de vulnerabilidad | la columna por nodo + la cartografía de Pedro |
| 6 · Trabajos futuros | aceleración con Repast HPC o FLAME GPU; bajar a MT/BT con datos reales |
| Referencias | 5 de Eze; faltan las de los otros tres |

---

## 6 · Reproducibilidad

Los cinco experimentos de BehaviorSpace **están guardados dentro de
`laplata_at.nlogox`**, en formato NetLogo 7. Se corren sin `--setup-file`:

```bash
NetLogo_Console --headless \
  --model "laplata_at.nlogox" \
  --experiment escenario_90_dias \
  --table salida.csv --threads 8
```

Hay un experimento `probe` de 600 ticks y una repetición para verificar que el
modelo compila y que las métricas están, antes de largar el cómputo. El lote
completo son unos 46 minutos con 8 hilos.

Las figuras y los CSV de Ezequiel se regeneran con
`entregables-eze/generar_entregables_eze.py`.
