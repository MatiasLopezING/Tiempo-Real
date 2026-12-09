"""
Genera fig_sensibilidad.png a partir de los barridos de BehaviorSpace.

Correr desde TrabajoFinal/resultados/:
    python fig_sensibilidad.py
"""
import csv
import statistics as st
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
COL = "cortes-acumulados trafos-bt"


def resumen(archivo, parametro):
    """Media y desvio de los cortes para cada valor del parametro barrido."""
    filas = list(csv.reader(open(AQUI / archivo, encoding="utf-8")))
    cab = filas[6]                      # las 6 primeras son metadatos de BehaviorSpace
    grupos = defaultdict(list)
    for f in filas[7:]:
        if not f:
            continue
        d = dict(zip(cab, f))
        grupos[float(d[parametro])].append(float(d[COL]))
    return sorted((k, st.mean(v), st.stdev(v)) for k, v in grupos.items())


dt = resumen("barrido_delta_temp.csv", "delta-temperatura")
esc = resumen("barrido_escala.csv", "escala")

plt.rcParams.update({
    "font.family": "serif", "font.size": 7.5, "axes.labelsize": 7.5,
    "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "axes.linewidth": 0.5,
    "grid.linewidth": 0.35, "lines.linewidth": 1.0,
})
TINTA = "#1a1a1a"
fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.4, 3.9))

a1.errorbar([p[0] for p in dt], [p[1] for p in dt], yerr=[p[2] for p in dt],
            fmt="o-", color=TINTA, ecolor=TINTA, elinewidth=0.7,
            capsize=2, markersize=3)
a1.axvline(0, color="#aaaaaa", lw=0.5, ls=":")
a1.set_xlabel(r"$\Delta T$ (°C)")
a1.set_ylabel("Cortes en 90 días")
a1.set_title("(a) Sensibilidad a la temperatura", fontsize=7.5, pad=4)

# escala 0,40 da cero cortes y no entra en un eje logaritmico: se anota aparte
p = [q for q in esc if q[1] > 0]
a2.axvspan(0.50, 0.61, color="#dcdcdc", zorder=0)
a2.errorbar([q[0] for q in p], [q[1] for q in p], yerr=[q[2] for q in p],
            fmt="o-", color=TINTA, ecolor=TINTA, elinewidth=0.7,
            capsize=2, markersize=3)
a2.set_yscale("log")
a2.set_xlim(0.38, 0.72)
a2.set_xlabel("escala")
a2.set_ylabel("Cortes en 90 días")
a2.set_title("(b) Sensibilidad al reparto de demanda", fontsize=7.5, pad=4)
a2.annotate("0,40: sin cortes", xy=(0.392, 5), ha="left", fontsize=6, color="#4d4d4d")
a2.annotate("banda\ndeclarada", xy=(0.555, 1.3), ha="center", fontsize=6, color="#4d4d4d")

for ax in (a1, a2):
    ax.grid(True, alpha=0.3, which="both")
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)

fig.tight_layout(pad=0.3, h_pad=1.2)
fig.savefig(AQUI / "fig_sensibilidad.png", dpi=300)
print("fig_sensibilidad.png generada")
