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
| Descartadas | 295 (1,14 %) | notebook, criterio de Tukey con 3·RIC |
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

### Corridas de 90 días (Matías, rehechas)

**Pendientes.** Las primeras (`v1`, de David) tenían el sesgo del fin de
semana y quedan como referencia histórica, no para citar. Los valores que
daban: 14,0 ± 5,5 / 44,7 ± 13,6 / 120,3 ± 20,2 cortes barriales para 0, +1,5 y
+3 °C. Los nuevos deberían dar **más bajos**; si dan iguales, el arreglo no se
aplicó.

Lo que sí se sostiene de esa tanda, porque no depende del tipo de día:

- **Los cortes en AT/MT dan cero en las 90 corridas**, en los tres escenarios.
- El barrido de `escala`: 0,40 → 0 · 0,50 → 12,4 · 0,55 → 68,7 · 0,60 → 278,5 ·
  0,70 → 2.679,3 cortes barriales. **Factor 22 dentro de la banda declarada.**
- El barrido de umbral: 0,90 → 80,6 · 1,00 → 14,9 · 1,10 → 0,5.

---

## 2 · Correcciones a aplicar al escribir

Cosas que están mal o incompletas en el material que ya circuló. Ninguna es
grave, pero todas se arrastran si no se corrigen a tiempo.

1. **El R² no es 0,993.** Ese fue el valor de una corrida suelta. El que va al
   paper es **0,9896 ± 0,0033**, la media de 30 semillas. Corregir en el
   mensaje del grupo, en el documento de reparto y donde haya quedado escrito.

2. **El orden de caída: la columna suma 33 sobre 30 corridas.** No es un error:
   cuando dos barrios caen en el mismo tick se cuentan los dos. Hay que
   aclararlo o los porcentajes no cierran.

3. **En modo fórmula cortan 14 nodos, no 8.** Son 8 de `residencial_denso` de
   MT095 en el tick 143 (11:55 h) **más 6 de `microcentro` de MT093 en el tick
   159**. Las notas de Eze solo mencionan los 8.

4. **El tope del 85 % hay que condicionarlo.** Que el `0,90 eq/cliente` no
   altere los MW vale solo mientras el tope no actúe, y el tope empieza a
   morder entre 43,5 y 44 °C. Con +3 °C sobre el día pico se llega a 40,8 °C,
   así que estamos cómodos — pero la afirmación va condicionada, no absoluta.

5. **La grilla barrial es sintética y hay que declararlo.** Ver el supuesto 3
   de la wiki. Es el supuesto más fuerte que agregó el nivel barrial y choca
   con la frase "no inventamos la red" de la presentación de avance.

6. **No citar la ENGHo como respaldo del 75 %.** Da 47,1 % nacional urbano. Ver
   el supuesto 8 de la wiki para el texto exacto.

7. **Dos de las columnas de las corridas no miden el período.**
   `demanda-total-mw` y `clientes-sin-luz`, tal como las medía la versión
   original, eran una foto del último tick. Ahora el modelo reporta
   `max-demanda` y `max-sin-luz`, que sí son máximos del período. No usar las
   viejas.

8. **La atribución de la temperatura.** La presentación de avance dice Servicio
   Meteorológico Nacional y eso no está confirmado. En el paper va como fuente
   sin documentar, con las tres pruebas de verificación del cruce.

---

## 3 · Lo que cambia respecto de la entrega de avance

Esto hay que contarlo nosotros, no que lo descubra el jurado comparando.

| En el avance dijimos | Ahora |
|---|---|
| "Con +3 °C, MT095 corta tres veces" | Las AT/MT **no cortan**: los barrios cortan antes y les sacan carga. El fenómeno se muda un nivel abajo, que es donde ocurre de verdad |
| "El orden de caída es fijo, tres de seis nodos no pueden caerse" | **Resuelto.** Con perfiles por zona y agentes, 10 barrios distintos encabezaron la caída en 30 corridas |
| "Hoy no es un modelo de agentes" | Lo es. ~1.967 hogares con umbral individual e histéresis |
| "No inventamos la red" | Sigue valiendo para AT/MT. **A nivel barrial sí hay una subdivisión nuestra** |

---

## 4 · Qué archivo alimenta qué parte del paper

| Sección del paper | Material |
|---|---|
| 2 · Datos | `analisis/analisis_demanda.ipynb`, `analisis/figuras/` |
| 3 · Modelado — la red | `entregables-eze/fig_36_nodos_zonas.png`, `Archivo Principal/grafo.png` |
| 3 · Modelado — el agente hogar | `entregables-eze/notas_para_matias.md`, punto 1 (máquina de estados) |
| 4 · Validación | `entregables-eze/fig_validacion_agentes_r2.png` y sus dos CSV |
| 4 · Calibración / verificación | **falta**: calibrar con feb–mar y verificar con abr–may |
| 5 · Resultados | las corridas de 90 días y los tres barridos |
| 5 · Mapa de vulnerabilidad | la columna por nodo de `escenario_90_dias.csv` + la cartografía de Pedro |
| 6 · Trabajos futuros | aceleración con Repast HPC o FLAME GPU; bajar a MT/BT con datos reales |
| Referencias | 5 de Eze en sus notas; faltan las de los otros tres |

---

## 5 · Reproducibilidad

Los cinco experimentos de BehaviorSpace **están guardados dentro de
`laplata_at.nlogox`**, en formato NetLogo 7. Se corren sin `--setup-file`:

```bash
NetLogo_Console --headless \
  --model "laplata_at.nlogox" \
  --experiment escenario_90_dias \
  --table salida.csv --threads 8
```

Hay un experimento `probe` de 600 ticks y una repetición para verificar que el
modelo compila y que las métricas están, antes de largar las horas de cómputo.

Las figuras y los CSV de Ezequiel se regeneran con
`entregables-eze/generar_entregables_eze.py`.
