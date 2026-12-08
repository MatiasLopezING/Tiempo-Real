# Sistemas de Tiempo Real

Trabajos prácticos y trabajo final de la materia **Sistemas de Tiempo Real**
(I115) — Ingeniería en Computación, UNLP, 2026.

Álvarez David · Báez Ezequiel · Giacoia Pedro · López Matías.

---

## Trabajo final — Simulación de apagones eléctricos

Modelo de simulación basada en agentes, en NetLogo, sobre la red de
distribución eléctrica real de la concesión de EDELAP (La Plata, Berisso,
Ensenada, Magdalena y Punta Indio). Responde una pregunta concreta:

> ¿Cuánto margen le queda a la red frente a una ola de calor, y qué pasa con
> ese margen si la temperatura sube?

El modelo llega hasta el nivel barrial: 6 subestaciones AT/MT reales, 36
transformadores MT/BT en el casco urbano y ~1.967 hogares que deciden
individualmente si prenden el aire. La suma de esos hogares reproduce la curva
de demanda medida sobre datos de CAMMESA con **R² = 0,9896 ± 0,0033**.

**📖 La documentación completa está en la [wiki](https://github.com/MatiasLopezING/Tiempo-Real/wiki).**
Ahí está explicado de dónde salen los datos, cómo se mide la relación entre
temperatura y demanda, cómo funciona el modelo y qué supuestos tiene.

### Cómo correrlo rápido

```bash
# el análisis de datos
cd TrabajoFinal/analisis && pip install -r requirements.txt
jupyter notebook analisis_demanda.ipynb

# el modelo: abrir con NetLogo 7
TrabajoFinal/Archivo Principal/laplata_at.nlogox
#   1. setup-ciudad      carga la red real
#   2. usar-dia-real     el 03/02/2026, o usar-90-dias para el periodo entero
#   3. go
```

Para las corridas en lote, los experimentos de BehaviorSpace están guardados
dentro del `.nlogox`:

```bash
NetLogo_Console --headless --model "laplata_at.nlogox" \
  --experiment escenario_90_dias --table salida.csv --threads 8
```

El flag `--headless` es obligatorio en NetLogo 7. Ver
[7 · Cómo correrlo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/7-Como-correrlo).

### Qué hay en `TrabajoFinal/`

| Carpeta | Contenido |
|---|---|
| `Archivo Principal/` | El modelo de NetLogo, el módulo de reglas y los CSV que lee |
| `analisis/` | Notebook del análisis de demanda y los datos que alimentan el modelo |
| `Datasets/` | Scripts de descarga de CAMMESA y los datos crudos |
| `test/` | Shapefiles del SIG y los scripts que generan el grafo y los barrios |
| `entregables-eze/` | Figuras y CSV de validación del nivel barrial y los agentes |
| `resultados/` | Salidas de las corridas en lote |
| `presentacion-avance/` | Presentación de avance y su guion |
| `NOTAS-PARA-EL-PAPER.md` | Números verificados y correcciones para el documento final |

### Fuentes de datos

| Qué | Dónde |
|---|---|
| Demanda eléctrica, cada 5 min | API de CAMMESA, `id_region` 1943 (EDELAP) |
| Subestaciones y líneas de alta tensión | [sig.energia.gob.ar](https://sig.energia.gob.ar/v/) |
| Temperatura del aire, horaria | Fuente externa sin documentar — ver la wiki |

---

## Trabajos prácticos

### TP1 — Interrupciones

Programación de microcontroladores: manejo de interrupciones sobre AVR.
Enunciado en `TP1-Interrupciones/Practica-1-Interrupciones.pdf`.

### TP2 — FreeRTOS

Introducción a FreeRTOS: tareas, sincronización y comunicación entre tareas.
Enunciado en `TP2-FreeRTOS/Practica-2.pdf`.

### TP3 — Planificación

Planificación de tareas sobre FreeRTOS en ATmega328P, simulado en Proteus:
Round Robin con reparto por cuantos (Ejercicio 4) contra FIFO no expropiativo
(Ejercicio 5). Cada ejercicio tiene su informe y su guía en PDF.

Los pasos para reproducir los ejercicios 4 y 5 —qué archivos van dónde, qué
hay que cambiar en la configuración de la biblioteca y cómo armar el
analizador lógico en Proteus— están en
[`TP3-Planificacion/COMO-REPRODUCIR.txt`](TP3-Planificacion/COMO-REPRODUCIR.txt).

Entorno: VS Code + PlatformIO, placa `uno`, biblioteca `feilipu/FreeRTOS`,
simulación en Proteus 8.

---

## Estructura

```
TP1-Interrupciones/      práctica 1
TP2-FreeRTOS/            práctica 2
TP3-Planificacion/       práctica 3, con informes y guías por ejercicio
TrabajoFinal/            el proyecto de simulación
wiki/                    fuente de la wiki de GitHub
```

## Trabajar sobre el modelo de NetLogo

El archivo `.nlogox` guarda todo su código dentro de una sola línea de XML, así
que **git no lo puede mergear**: si dos personas lo editan a la vez, alguien
pierde su trabajo. La regla es que lo toca una persona por vez, y todo lo que
se pueda escribir en `reglas_energia.nls` va ahí, que es texto plano.

Los experimentos de BehaviorSpace también viven dentro del `.nlogox`, así que
agregarlos o cambiarles las repeticiones cuenta como tocar el archivo.
