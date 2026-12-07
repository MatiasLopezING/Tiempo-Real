# Nodos barriales y hogares como agentes

Documentación breve de los dos bloques de extensión del modelo de NetLogo sobre la red de EDELAP (La Plata), implementados en la rama **`feat/barriales-y-agentes`** en dos commits separados:

- **Bloque 1 — Nodos barriales:** desagregación del casco urbano en 36 nodos barriales MT/BT y jerarquía de 3 niveles (`AT → MT → BT`).
- **Bloque 2 — Hogares como agentes:** reemplazo de la fórmula agregada de aires acondicionados por ~1.970 agentes `hogar` con umbral individual e histéresis.

---

## 1. Bloque 1 — Nodos barriales (casco urbano)

### Qué se hizo
- Se creó el script generador [`TrabajoFinal/test/build_barriales.py`](../test/build_barriales.py) y la tabla [`TrabajoFinal/Archivo Principal/barriales_netlogo.csv`](../Archivo%20Principal/barriales_netlogo.csv) con **36 nodos barriales** (`trafos-bt`), ubicados en el centro de cada uno de los **6×6 cuadrantes entre avenidas** del casco urbano de La Plata (Av. 32, Av. 31, Av. 72 y Av. 122), en coordenadas UTM 21S (`EPSG:32721`).
- Cada nodo barrial se conectó por cercanía a su subestación AT/MT padre del casco: **`MT093`** (17 nodos) o **`MT095`** (19 nodos). Las 4 subestaciones AT/MT externas al casco (`MT099`, `MT092`, `MT194`, `MT195`) siguen funcionando como nodos hoja directos.
- Para romper el supuesto del "orden fijo de caída", cada cuadrante recibió un perfil de zona realista:
  - `microcentro` (calles 38–60 entre 1 y 13): alta densidad, margen `kVA/cliente` más ajustado y mayor penetración relativa de AA.
  - `residencial_denso` (anillo intermedio): densidad media-alta y margen intermedio.
  - `residencial_medio` (bordes del casco): menor densidad y mayor margen relativo.
  - `parque_bosque` (Paseo del Bosque y zona facultades): baja densidad residencial.
- **Conservación exacta:** dentro de `MT093` y `MT095`, la suma de `clientes` y `pot_instalada` de sus nodos barriales coincide exactamente con los datos oficiales de la Secretaría de Energía (`55.018` y `73.863` clientes; `101.829` y `117.114` kVA). Además, `factor_aa` está normalizado por clientes (media ponderada `1,0000`) para conservar la demanda agregada de CAMMESA cuando no hay cortes.

### Cómo funciona
En cada tick (5 minutos), el modelo ejecuta la jerarquía de 3 niveles:
1. **`nodos-hoja`** (36 `trafos-bt` + 4 AT/MT externas): calculan su demanda, estrés térmico y eventual corte local (`step-red-simple`).
2. **`MT093` y `MT095`**: agregan la carga real de sus nodos barriales hijos (`actualizar-subestacion-agregada`). Si una AT/MT corta, arrastra en cascada a todos sus barrios.
3. **`AT/AT`**: agregan la carga de sus AT/MT hijas. Si una AT/AT corta, el corte se propaga en el mismo tick hasta los barrios dependientes.

**Comportamiento observado (03/02/2026 +3 °C):** al saturarse primero los barrios más exigidos (`cortes-bt = 53`), su desconexión alivia la carga que sube a `MT095` y evita que colapse la subestación padre (`cortes-mt = 0`), reproduciendo el comportamiento real de fallas locales en distribución.

---

## 2. Bloque 2 — Hogares como agentes

### Qué se hizo
- Se extendió [`TrabajoFinal/Archivo Principal/reglas_energia.nls`](../Archivo%20Principal/reglas_energia.nls) (Sección 6) y [`TrabajoFinal/Archivo Principal/laplata_at.nlogox`](../Archivo%20Principal/laplata_at.nlogox) con un nuevo breed **`hogares`**.
- Cada agente `hogar` representa un lote de **~100 clientes** (`cfg-clientes-por-hogar = 100`), generando **1.967 agentes** en total (conservando los `196.972` clientes exactos) para mantener buen rendimiento incluso en corridas de 90 días.
- Se agregó en la interfaz el switch **`modo-agentes?`** (activado por defecto) para alternar en vivo entre agentes (`true`) y la fórmula agregada (`false`).

### Cómo funciona
1. **Inicialización (`crear-hogares`):** cada `hogar` nace vinculado a su `nodo-padre` y sortea:
   - Un **umbral individual de encendido** (`umbral-on`) por muestreo inverso de la curva empírica de CAMMESA (quiebres en 22 °C y 30,5 °C). El 15 % superior (`u >= 0,85`) queda en el pool no simultáneo (`umbral-on = 999`).
   - Una **histéresis de apagado** (`histeresis`) uniforme entre `1,0` y `2,0 °C`.
2. **Decisión por tick (`actualizar-hogar`):**
   - Si su `nodo-padre` está `"cortado"`, el hogar se apaga (`aa-prendido? = false`).
   - Si tiene suministro y estaba apagado, enciende cuando `T >= umbral-on`.
   - Si estaba encendido, recién apaga cuando `T < umbral-on - histeresis`.
3. **Agregación (`step-red-agentes`):** cada nodo hoja suma los clientes con AA encendido de `mis-hogares`, calcula `demanda-aa-mw` (respetando `aa-por-cliente` y `factor-aa` de la zona) y ejecuta la misma máquina de estados térmica y cascada que en el Bloque 1.

### Validación contra la curva de CAMMESA
- **Curva estática (20 a 44 °C):** RMSE = **0,83 puntos porcentuales** entre el agregado de agentes y la curva empírica.
- **Día real `03/02/2026` (sin cortes, con histéresis):** **R² = 0,9933**, RMSE = **3,85 MW** sobre un pico de 275 MW (~1,4 %).
- **Efectos emergentes en `03/02/2026` +3 °C:** desaparecen los cortes simultáneos por empate (los barrios caen escalonados: 4 → 8 → 13 → 20 → 46 cortes en el día) y se observa inercia térmica nocturna por histéresis (`23.174 AA` encendidos a las 23 h con 29,9 °C bajando, frente a `15.820 AA` a las 7 h con 29,7 °C subiendo).

---

## 3. Cómo probarlo en NetLogo 7

1. Abrir [`TrabajoFinal/Archivo Principal/laplata_at.nlogox`](../Archivo%20Principal/laplata_at.nlogox).
2. Clic en **`setup-ciudad`** → verificar en consola `barriales MT/BT: 36`, `hogares: 1967` y `196972` clientes en los tres niveles.
3. Clic en **`usar-dia-real`**, fijar `delta-temperatura` en `0` o `3.0` y correr **`go`**.
4. Alternar el switch **`modo-agentes?`** (`On` / `Off`) y volver a correr para comparar el modelo basado en agentes contra la fórmula agregada.
