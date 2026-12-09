# El documento final

Paper a dos columnas en formato IEEEtran, con la estructura del modelo de la
cátedra. **8 páginas, 8 figuras, 6 tablas, 24 referencias.**

El PDF compilado está versionado acá como [`paper.pdf`](paper.pdf), para que no
haga falta tener LaTeX instalado solo para leerlo.

## Compilar

```bash
pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper
```

Las tres pasadas de `pdflatex` hacen falta: la primera genera las referencias
cruzadas, `bibtex` arma la bibliografía y las dos últimas resuelven los números
de tablas, figuras y citas.

En Overleaf funciona subiendo `paper.tex` y `referencias.bib`, pero hay que
subir también las figuras, porque allá no existen las rutas relativas al repo.

### Qué hace falta instalado

`IEEEtran`, `babel-spanish`, `siunitx`, `booktabs`, `csquotes`, `tikz`. En
TeX Live:

```bash
sudo apt install texlive-publishers texlive-lang-spanish texlive-science
```

## De dónde salen las figuras

`\graphicspath` apunta a cuatro carpetas del repo, así que las figuras **no se
duplican acá**. Si se regenera una, el paper la levanta en la compilación
siguiente.

| Fig. | Archivo | Script que la genera |
|---|---|---|
| 1 · Serie de demanda y temperatura | `../analisis/figuras/demandaVStiempo-TemperaturaVStiempo.png` | notebook de análisis |
| 2 · Perfil horario | `../analisis/figuras/fig_perfil_horario.png` | `fig_regla_demanda.py` |
| 3 · Curva de temperatura | `../analisis/figuras/fig_curva_temperatura.png` | `fig_regla_demanda.py` |
| 4 · Grilla barrial | `../entregables-eze/fig_36_nodos_zonas.png` | `generar_entregables_eze.py` |
| 5 · Máquina de estados | — | TikZ, dentro del `.tex` |
| 6 · Validación de agentes | `../entregables-eze/fig_validacion_agentes_r2.png` | `generar_entregables_eze.py` |
| 7 · Mapa de vulnerabilidad | `../resultados/fig_vulnerabilidad.png` | `fig_vulnerabilidad.py` |
| 8 · Sensibilidad | `../resultados/fig_sensibilidad.png` | `fig_sensibilidad.py` |

## Los números

**No inventar ni recalcular nada acá.** Todo lo que está en el `.tex` sale de
`../NOTAS-PARA-EL-PAPER.md`, que es la única fuente de verdad y está verificado
contra los CSV crudos. Si un número cambia, se cambia primero ahí.

Los parámetros de la Tabla II salen directamente de los valores por defecto de
`../Archivo Principal/reglas_energia.nls`; los perfiles de zona de la Tabla I,
de `../Archivo Principal/barriales_netlogo.csv`.

## La bibliografía

`referencias.bib` tiene **24 entradas y las 24 están citadas**. BibTeX solo
imprime lo que tiene un `\cite`, así que una entrada sin citar no aparece en el
PDF (y tampoco cuenta).

## Chequeo antes de entregar

```bash
grep -n "PENDIENTE\|BORRADOR\|TODO" paper.tex   # vacío
grep -c "Overfull" paper.log                     # 0
grep -c "undefined" paper.log                    # 0
grep -c "bibitem" paper.bbl                      # 24
pdfinfo paper.pdf | grep Pages                   # 8
```
