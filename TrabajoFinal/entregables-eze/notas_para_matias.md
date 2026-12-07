# Entregables de Ezequiel para el documento final

Todos los archivos de esta carpeta se generan de forma reproducible con `generar_entregables_eze.py` (usando los mismos parámetros y ecuaciones de `reglas_energia.nls` y `barriales_netlogo.csv`).

## Archivos incluidos
- `fig_36_nodos_zonas.png` — Mapa del casco urbano de La Plata (6×6 cuadrantes entre avenidas) con los 36 nodos barriales coloreados por zona y conectados a `MT093` y `MT095`.
- `fig_validacion_agentes_r2.png` — Validación del agregado de los ~1.967 agentes `hogar` frente a la curva empírica de CAMMESA (30 semillas, promedio ± 2σ): curva estática 20–44 °C (Panel A) y día real 03/02/2026 con histéresis (Panel B).
- `validacion_curva_estatica.csv` — Datos crudos del Panel A (`temperatura_C`, `formula_pct`, `agentes_media_pct`, `agentes_std_pct`).
- `validacion_dia_real_03feb.csv` — Datos crudos del Panel B (288 pasos de 5 min del 03/02/2026: fórmula vs. media y desvío de 30 semillas de agentes).
- `orden_caida_30_corridas.csv` — Análisis por barrio del orden de caída en 30 corridas del 03/02/2026 (+3 °C), comparando modo fórmula contra modo agentes.

---

## 1. Máquina de estados del agente `hogar` (4 renglones)

- **Atributos individuales:** cada agente representa un lote de ~100 clientes colgado de un `nodo-padre`, con umbral de encendido `umbral-on` (sorteado por inversión de la curva de CAMMESA; el 15 % superior queda en `999`, no simultáneo) e `histeresis` uniforme entre `1,0` y `2,0 °C`.
- **Estado `apagado` → `encendido`:** si el `nodo-padre` tiene suministro y `T >= umbral-on`, el agente pasa a `aa-prendido? = true`.
- **Estado `encendido` → `apagado`:** si `T < umbral-on - histeresis`, el agente pasa a `aa-prendido? = false` (evita parpadeo cada 5 min e introduce inercia térmica).
- **Corte forzado (`sin suministro`):** si `[estado] of nodo-padre = "cortado"`, el agente pasa forzosamente a `aa-prendido? = false` hasta que se repone el servicio.

---

## 2. Resumen numérico de la validación (30 semillas)

- **Curva estática (20 a 44 °C):** RMSE = **0,74 ± 0,23 puntos porcentuales** respecto a `fraccion-aa-encendidos` de CAMMESA.
- **Día real `03/02/2026` (288 pasos, sin cortes, con histéresis):** **R² = 0,9896 ± 0,0033** (0,993 en una corrida puntual; media de 30 semillas = 0,990) y **RMSE = 4,74 ± 0,74 MW** sobre un pico de 275,0 MW (~1,7 %). La diferencia residual aparece en la bajada de temperatura de la tarde/noche justamente por la histéresis de 1–2 °C.

---

## 3. Supuesto de la slide 12: ¿sigue siendo fijo el orden de caída?

Respuesta corta: **ya no es completamente fijo**, aunque el grupo más vulnerable sigue concentrado en el mismo estrato.

- **En modo fórmula (`modo-agentes? = false`):**
  - El ranking entre grupos **ya depende de la temperatura**: a 22 °C (sin AA) el tercer grupo más exigido es `residencial_medio` de `MT095`, mientras que a 41 °C lo supera `residencial_denso` de `MT093` por su mayor `factor_aa` (`1,05` vs. `0,90`).
  - Sin embargo, el **primer lugar sigue fijo** y empatado: en `03/02/2026` +3 °C, los 8 nodos `residencial_denso` de `MT095` cortan juntos en el tick `143` (`11:55 h`).
- **En modo agentes (`modo-agentes? = true`, 30 corridas en `03/02/2026` +3 °C):**
  - **10 barrios distintos** llegaron a caer primeros a lo largo de las 30 corridas (el más frecuente, `BT_44-51_13-19`, cayó primero en 7 de 30 corridas = 23 %; seguido por `BT_53-60_13-19` con 6/30).
  - La variabilidad muestral de los umbrales individuales rompe el empate determinista, aunque las caídas tempranas siguen concentradas en `residencial_denso` (`MT095`) y `microcentro` (`MT093`). Ver detalle por barrio en `orden_caida_30_corridas.csv`.

---

## 4. Referencias bibliográficas (tema: AA, transformadores, *cold load pickup* y agentes con histéresis)

1. **IEEE Power and Energy Society (2011).** *IEEE Std C57.91-2011: IEEE Guide for Loading Mineral-Oil-Immersed Transformers and Step-Voltage Regulators*. Institute of Electrical and Electronics Engineers. — *Referencia técnica para el comportamiento térmico y sobrecarga temporal de transformadores inmersos en aceite.*
2. **Ihara, S., & Schweppe, F. C. (1981).** Physically Based Modeling of Cold Load Pickup. *IEEE Transactions on Power Apparatus and Systems*, Vol. PAS-100, No. 9, pp. 4142–4150. — *Modelo físico fundacional del pico transitorio de reconexión (cold load pickup) tras cortes de suministro por pérdida de diversidad en cargas termostáticas.*
3. **IRAM (2019).** *Norma IRAM 62406:2019 — Acondicionadores de aire. Etiquetado de eficiencia energética y métodos de ensayo*. Instituto Argentino de Normalización y Certificación / Secretaría de Energía de la Nación, Argentina. — *Marco normativo local de etiquetado y potencia eléctrica efectiva de equipos split residenciales (on/off e inverter).*
4. **INDEC & Secretaría de Energía (2020).** *Encuesta Nacional de Gastos de los Hogares (ENGHo) 2017–2018: Uso hogareño de la energía*. Instituto Nacional de Estadística y Censos, República Argentina. — *Datos oficiales de equipamiento de refrigeración (84,8 % nacional urbano y ~92 % en GBA, incluyendo ventiladores) y tenencia de aire acondicionado (47,1 % promedio nacional urbano; 61,7 % en el quintil de mayores ingresos). **Aclaración para el texto:** no citar esta fuente como respaldo literal del 75 %; nuestro parámetro de referencia (`0,90 eq/cli`, pensado como ~75 % × 1,2 equipos) adopta una penetración superior a la de 2017–2018 considerando: (i) ocho años de crecimiento del parque hasta 2026, (ii) que el casco urbano de La Plata es zona urbana densa de ingresos medio-altos, y (iii) que `clientes` incluye comercios y oficinas además de viviendas. Además, con los valores por defecto los factores se cancelan y la demanda total en MW no depende de ese `0,90` (solo la cantidad estimada de equipos).*
5. **Callaway, D. S. (2009).** Tapping the energy storage potential in electric loads to deliver load following and regulation, with application to wind energy. *Energy Conversion and Management*, Vol. 50, Issue 5, pp. 1389–1400. — *Referencia clásica sobre modelado agregado de poblaciones heterogéneas de cargas termostáticamente controladas (TCLs, como aires acondicionados) con umbral de encendido e histéresis.*
