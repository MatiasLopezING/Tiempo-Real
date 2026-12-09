<div align="center">

<h1>Simulación de apagones eléctricos ⚡🏙️</h1>

<p><b>Modelo de simulación basada en agentes sobre la red de distribución real de EDELAP, para medir cuánto margen le queda a La Plata frente a una ola de calor.</b></p>

<p><i>Sistemas de Tiempo Real (I115) — Ingeniería en Computación, UNLP — 2026</i></p>

<p>
<a href="https://ccl.northwestern.edu/netlogo/"><img alt="NetLogo 7.0.4" src="https://img.shields.io/badge/NetLogo-7.0.4-00A0B0"></a>
<a href="https://ccl.northwestern.edu/netlogo/docs/behaviorspace.html"><img alt="BehaviorSpace headless" src="https://img.shields.io/badge/BehaviorSpace-headless-0F7B8A"></a>
<a href="https://www.python.org/"><img alt="Python 3" src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white"></a>
<a href="https://jupyter.org/"><img alt="Jupyter" src="https://img.shields.io/badge/Jupyter-notebook-F37626?logo=jupyter&logoColor=white"></a>
<a href="https://www.latex-project.org/"><img alt="LaTeX IEEEtran" src="https://img.shields.io/badge/LaTeX-IEEEtran-008080?logo=latex&logoColor=white"></a>
<a href="https://microfe.cammesa.com/static-content/CammesaWeb/download-manager-files/Api/Documentacion%20API%20Web.pdf"><img alt="Datos CAMMESA" src="https://img.shields.io/badge/datos-CAMMESA-1F6FEB"></a>
<a href="https://sig.energia.gob.ar/v/"><img alt="SIG Energía" src="https://img.shields.io/badge/red-SIG%20Energ%C3%ADa-2E7D32"></a>
<a href="https://github.com/MatiasLopezING/Tiempo-Real/wiki"><img alt="Wiki" src="https://img.shields.io/badge/docs-wiki-0969DA?logo=github&logoColor=white"></a>
<a href="TrabajoFinal/paper/paper.pdf"><img alt="Paper" src="https://img.shields.io/badge/paper-IEEE%2C%208%20p%C3%A1ginas-111111"></a>
</p>

<p>Álvarez David · Báez Ezequiel · Giacoia Pedro · López Matías</p>

</div>

---

## 📋 Tabla de Contenidos

- [Inicio Rápido](#-inicio-rápido)
- [Descripción del Proyecto](#-descripción-del-proyecto)
- [Arquitectura del Sistema](#-arquitectura-del-sistema)
- [Principios Rectores](#-principios-rectores)
- [Tecnologías Principales](#-tecnologías-principales)
- [Resultados](#-resultados)
- [Reproducir las Corridas](#-reproducir-las-corridas)
- [Estructura del Repositorio](#-estructura-del-repositorio)
- [Documentación y Wiki](#-documentación-y-wiki)
- [Trabajos Prácticos](#-trabajos-prácticos)

---

## 🚀 Inicio Rápido

> **Requisito:** [NetLogo 7](https://ccl.northwestern.edu/netlogo/) para el modelo, y Python 3 con `pandas`, `numpy` y `matplotlib` para el análisis.
>
> 📘 **Guía completa** (de dónde salen los datos, cómo se mide la relación temperatura–demanda, qué supuestos tiene el modelo y cómo reproducir todo desde cero): [wiki, Cómo correrlo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/7-Como-correrlo).

```bash
git clone https://github.com/MatiasLopezING/Tiempo-Real.git
cd Tiempo-Real

# 1. el análisis de datos
cd TrabajoFinal/analisis && pip install -r requirements.txt
jupyter notebook analisis_demanda.ipynb

# 2. el modelo: abrir con NetLogo 7
#    TrabajoFinal/Archivo Principal/laplata_at.nlogox
#      setup-ciudad    -> carga la red real
#      usar-dia-real   -> el 03/02/2026 (o usar-90-dias para el período entero)
#      go
```

---

## 📖 Descripción del Proyecto

Este trabajo simula el comportamiento de la red de distribución eléctrica de la
concesión de **EDELAP** (La Plata, Berisso, Ensenada, Magdalena y Punta Indio)
bajo estrés térmico, y responde una pregunta concreta:

> ¿Cuánto margen le queda a la red frente a una ola de calor, y qué pasa con
> ese margen si la temperatura sube?

La red no se inventa: las **6 subestaciones AT/MT** y las líneas de alta tensión
provienen del sistema de información geográfica oficial de la Secretaría de
Energía, con sus 196.972 clientes y sus 402,7 MVA de potencia instalada. La
demanda tampoco: son noventa días de telemetría real de CAMMESA, cada cinco
minutos, limpiados con un criterio estadístico explícito.

Sobre esa base el modelo baja **dos escalones por debajo del dato público**: 36
transformadores barriales en el casco urbano y **1.967 agentes hogar** que
deciden individualmente si encienden el aire acondicionado, cada uno con su
propio umbral de temperatura y su histéresis. La suma de esas decisiones
individuales reproduce la curva de demanda medida con **R² = 0,9896 ± 0,0033**,
sin haber sido ajustada contra ella.

La pregunta que justifica el salto a agentes no es cuántos cortes habrá en
promedio —una fórmula agregada acierta ese número—, sino **cuál es el peor caso
plausible**, que es la magnitud que importa cuando se dimensiona
infraestructura. Ahí las dos formulaciones se separan por un factor seis en
dispersión.

---

## 🏛️ Arquitectura del Sistema

El trabajo opera como una cadena de **cinco etapas**, cada una con su entrada
verificable y su salida versionada:

```mermaid
flowchart TD
    E1["Etapa 1 · Datos crudos<br/>CAMMESA (demanda, 5 min) · temperatura horaria<br/>SIG Energía (shapefiles AT/MT)"]
    E2["Etapa 2 · Análisis<br/>Limpieza por criterio de Tukey (3·RIC)<br/>Regresión por tramos sobre log(demanda), quiebres por BIC"]
    E3["Etapa 3 · Modelo NetLogo<br/>Red real + 36 nodos barriales<br/>1.967 agentes hogar con umbral e histéresis"]
    E4["Etapa 4 · Experimentos<br/>BehaviorSpace headless · 30 repeticiones<br/>780 corridas de 25.920 pasos"]
    csv["CSV de<br/>resultados"]
    fig["Figuras"]
    pap["Paper IEEE"]
    wk["Wiki"]
    E1 -->|"serie limpia + grafo"| E2
    E2 -->|"regla de demanda<br/>+1,14 %/°C y +4,43 %/°C"| E3
    E3 -->|"modelo validado<br/>R² = 0,9896"| E4
    E4 --> csv
    E4 --> fig
    E4 --> pap
    E4 --> wk
```

---

## 🧭 Principios Rectores

El trabajo se rige por cuatro premisas, y cada una tiene consecuencias visibles
en el repositorio:

1. **El dato oficial y la caracterización propia nunca se mezclan.** La red de
   alta y media tensión es dato medido; la subdivisión del casco en 36
   cuadrantes es una construcción nuestra. Lo segundo está declarado como tal en
   el paper y en la wiki, y lo que se conserva de forma exacta son los
   agregados verificables: 128.881 clientes y 218.943 kVA en el casco, que
   sumados al resto reproducen los 196.972 originales.

2. **Ningún umbral se elige a criterio.** Los puntos de quiebre de la regla de
   demanda los seleccionó el criterio de información bayesiano, no nosotros. El
   corte de atípicos es el de Tukey con 3·RIC. Cuando un valor sí es una
   decisión —el reparto de demanda, el umbral de sobrecarga— se declara y se
   barre su sensibilidad en lugar de defenderlo.

3. **Validar antes que concluir.** El agregado de agentes se contrasta contra
   una curva que no participó de su construcción; la regla de demanda se ajusta
   sobre un tramo y se verifica sobre otro que el ajuste nunca vio. Lo que no
   pudo verificarse —la rama caliente, por falta de días calurosos fuera de
   muestra— está dicho en negrita en el paper.

4. **Una sola versión de cada resultado.** Los experimentos de BehaviorSpace
   viven dentro del propio `.nlogox`, de modo que cualquiera reproduce las
   corridas abriendo el modelo, y en `resultados/` hay un único CSV por
   experimento: el definitivo.

---

## 🛠️ Tecnologías Principales

| Componente | Tecnología | Rol en el Trabajo |
| :--- | :--- | :--- |
| **Simulación** | [NetLogo 7.0.4](https://ccl.northwestern.edu/netlogo/) | Modelo basado en agentes. Nodos de red con acumulador de estrés térmico y agentes hogar con umbral individual e histéresis. |
| **Corridas en lote** | [BehaviorSpace](https://ccl.northwestern.edu/netlogo/docs/behaviorspace.html) *headless* | 780 corridas de 25.920 pasos, 30 repeticiones por configuración, paralelizadas por hilos. Los experimentos se versionan dentro del `.nlogox`. |
| **Análisis de datos** | Python 3 · pandas · numpy · matplotlib | Limpieza de la serie, regresión por tramos con indicadores hora × tipo de día, selección de quiebres por BIC y generación de figuras. |
| **Datos de demanda** | [API de CAMMESA](https://microfe.cammesa.com/static-content/CammesaWeb/download-manager-files/Api/Documentacion%20API%20Web.pdf) | Telemetría cada 5 minutos de la región EDELAP (`id_region` 1943), febrero–mayo de 2026. |
| **Topología de red** | [SIG de la Secretaría de Energía](https://sig.energia.gob.ar/v/) | Shapefiles de subestaciones y líneas de alta tensión, convertidos a un grafo de 50 nodos y 67 enlaces. |
| **Documento final** | LaTeX · IEEEtran · BibTeX | Paper de 8 páginas en formato de la cátedra, con 24 referencias verificadas. |

---

## 📊 Resultados

Noventa días del verano 2026, 36 transformadores barriales, agentes hogar,
30 repeticiones por escenario:

| Escenario | Cortes barriales | Cortes AT/MT | Días afectados | Nodos que cortan |
| :--- | :---: | :---: | :---: | :---: |
| Observado | **14,5 ± 6,6** | 0 | 3 | 14 / 36 |
| **+1,5 °C** | **46,4 ± 10,5** | 0 | 4 | 16 / 36 |
| **+3 °C** | **104,2 ± 18,5** | 0 | 7 | 25 / 36 |

Tres grados multiplican los cortes por **siete**. Tres hallazgos sostienen el
trabajo:

- **Las subestaciones de alta tensión no cortan nunca.** En la entrega de avance
  cortaban; con el nivel barrial modelado, los transformadores de barrio caen
  antes y les retiran la carga. El fenómeno no desapareció: se mudó un escalón
  más abajo, que es donde ocurren los apagones reales de La Plata.
- **Todo el verano se juega en cuatro días de febrero.** El 3 de febrero
  concentra por sí solo entre el 45 % y el 76 % de los cortes según el
  escenario. Subir la temperatura no reparte el problema: lo concentra.
- **La media no es el resultado.** La fórmula agregada predice 100,3 ± 2,8
  cortes y el modelo de agentes 102,6 ± 17,8: el mismo número esperado con seis
  veces la dispersión, recorriendo un rango de 71 a 138.

El mapa de vulnerabilidad muestra que el riesgo no decae con la distancia a la
subestación: se concentra en una banda central de zona residencial densa
colgada de `MT095`, mientras la periferia y el sector del Parque no se
desconectan nunca.

---

## 🧪 Reproducir las Corridas

Los experimentos están guardados **dentro** del `.nlogox`, así que no hace falta
ningún archivo de configuración aparte:

```bash
cd "TrabajoFinal/Archivo Principal"

NetLogo_Console --headless \
  --model "laplata_at.nlogox" \
  --experiment escenario_90_dias \
  --table ../resultados/escenario_90_dias.csv \
  --threads 8
```

> ⚠️ El flag `--headless` es **obligatorio** en NetLogo 7: sin él se abre la
> interfaz gráfica y el experimento se ignora en silencio. `NetLogo_Console` es
> un ejecutable, no un script: hay que invocarlo directamente, no con `bash`.

Experimentos disponibles: `escenario_90_dias`, `barrido_delta_temp`,
`barrido_escala`, `barrido_umbral` y `barrido_agentes`. Referencia completa en
[7 · Cómo correrlo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/7-Como-correrlo).

### Compilar el paper

```bash
cd TrabajoFinal/paper
pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper
```

---

## 📁 Estructura del Repositorio

```
Tiempo-Real/
├── TrabajoFinal/                  # El proyecto de simulación
│   ├── Archivo Principal/         # El modelo
│   │   ├── laplata_at.nlogox      #   modelo NetLogo + experimentos de BehaviorSpace
│   │   ├── reglas_energia.nls     #   módulo de reglas físicas (texto plano, mergeable)
│   │   ├── nodes_netlogo.csv      #   subestaciones AT/MT reales
│   │   ├── edges_netlogo.csv      #   líneas de alta tensión
│   │   └── barriales_netlogo.csv  #   los 36 nodos barriales del casco urbano
│   ├── analisis/                  # Análisis de demanda
│   │   ├── analisis_demanda.ipynb #   limpieza, regresión por tramos y selección por BIC
│   │   ├── data/                  #   series y curvas que alimentan el modelo
│   │   ├── figuras/               #   figuras del análisis y el script que las regenera
│   │   └── modelo_aa_y_cortes.md  #   derivación del modelo de climatización
│   ├── Datasets/                  # Datos crudos de CAMMESA y scripts de descarga
│   ├── test/                      # Shapefiles del SIG y scripts que generan el grafo
│   ├── entregables-eze/           # Validación del nivel barrial y de los agentes
│   ├── resultados/                # Salidas de las corridas en lote
│   │   ├── escenario_90_dias.csv  #   los tres escenarios de temperatura
│   │   ├── barrido_*.csv          #   análisis de sensibilidad, un parámetro por vez
│   │   └── fig_*.py / fig_*.png   #   figuras de resultados y los scripts que las generan
│   ├── paper/                     # Documento final
│   │   ├── paper.tex              #   IEEEtran, 8 páginas
│   │   ├── paper.pdf              #   el PDF compilado, versionado
│   │   └── referencias.bib        #   24 referencias, todas citadas
│   ├── presentacion-avance/       # Presentación de avance y su guion
│   └── NOTAS-PARA-EL-PAPER.md     # Números verificados: fuente única de verdad
├── TP1-Interrupciones/            # Práctica 1
├── TP2-FreeRTOS/                  # Práctica 2
├── TP3-Planificacion/             # Práctica 3, con informes y guías por ejercicio
└── README.md
```

> ⚠️ **El `.nlogox` no se puede mergear.** Guarda todo su código dentro de un
> único bloque XML, así que si dos personas lo editan a la vez alguien pierde su
> trabajo. La regla es: lo toca una persona por vez, y todo lo que se pueda
> escribir en `reglas_energia.nls` va ahí, que es texto plano. Agregar o
> modificar experimentos de BehaviorSpace también cuenta como tocar el archivo.

---

## 📚 Documentación y Wiki

| Página | Contenido |
| :--- | :--- |
| [🎯 1 · Problema y objetivos](https://github.com/MatiasLopezING/Tiempo-Real/wiki/1-Problema-y-objetivos) | Qué se quiere simular y por qué |
| [🧹 2 · Datos y limpieza](https://github.com/MatiasLopezING/Tiempo-Real/wiki/2-Datos-y-limpieza) | De dónde salen los datos y qué hubo que descartar |
| [🌡️ 3 · Regla temperatura–demanda](https://github.com/MatiasLopezING/Tiempo-Real/wiki/3-Regla-temperatura-demanda) | El núcleo del trabajo: cómo se separa el efecto del calor del de la hora |
| [🗺️ 4 · La red y el grafo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/4-La-red-y-el-grafo) | Las subestaciones reales, el grafo y el nivel barrial |
| [🤖 5 · El modelo en NetLogo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/5-El-modelo-en-NetLogo) | Arquitectura, reglas físicas y máquina de estados del agente |
| [⚠️ 6 · Supuestos y límites](https://github.com/MatiasLopezING/Tiempo-Real/wiki/6-Supuestos-y-limites) | Lo que es hipótesis nuestra y no dato |
| [▶️ 7 · Cómo correrlo](https://github.com/MatiasLopezING/Tiempo-Real/wiki/7-Como-correrlo) | Pasos para reproducir todo desde cero |
| [✅ 8 · Validación y calibración](https://github.com/MatiasLopezING/Tiempo-Real/wiki/8-Validacion-y-calibracion) | Cómo se comprueba que el modelo y la regla no están sobreajustados |
| [📊 9 · Resultados](https://github.com/MatiasLopezING/Tiempo-Real/wiki/9-Resultados) | Escenarios, fechas críticas, vulnerabilidad barrial y sensibilidad |
| [📄 10 · El paper](https://github.com/MatiasLopezING/Tiempo-Real/wiki/10-El-paper) | Estructura del documento final y cómo compilarlo |

Si venís a **entender** el trabajo, leé 1, 3 y 5 en ese orden. Si venís a
**reproducirlo**, andá directo a la 7. Si venís a **evaluarlo**, la 6 y la 8 son
las que importan.

---

## 🎓 Trabajos Prácticos

| TP | Tema | Contenido |
| :--- | :--- | :--- |
| **TP1** | Interrupciones | Manejo de interrupciones sobre AVR. Enunciado en `TP1-Interrupciones/`. |
| **TP2** | FreeRTOS | Tareas, sincronización y comunicación entre tareas. Enunciado en `TP2-FreeRTOS/`. |
| **TP3** | Planificación | Round Robin con reparto por cuantos (Ej. 4) contra FIFO no expropiativo (Ej. 5), sobre FreeRTOS en ATmega328P simulado en Proteus. Informe y guía por ejercicio. |

Los pasos para reproducir los ejercicios 4 y 5 —qué archivos van dónde, qué hay
que cambiar en la configuración de la biblioteca y cómo armar el analizador
lógico en Proteus— están en
[`TP3-Planificacion/COMO-REPRODUCIR.txt`](TP3-Planificacion/COMO-REPRODUCIR.txt).

> **Entorno:** VS Code + PlatformIO, placa `uno`, biblioteca `feilipu/FreeRTOS`,
> simulación en Proteus 8.

---

<div align="center">

**Sistemas de Tiempo Real** — Ingeniería en Computación, UNLP — 2026

</div>
