"""
Mapa de vulnerabilidad barrial: cortes promedio de cada uno de los 36
transformadores MT/BT sobre los noventa dias, en el escenario de +3 C.

Cruza la columna por nodo de escenario_90_dias.csv (ordenada por agente, que
coincide con el campo bid) con las coordenadas de barriales_netlogo.csv.

Correr desde TrabajoFinal/resultados/:
    python fig_vulnerabilidad.py
"""
import ast
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
MODELO = AQUI.parent / "Archivo Principal"
COL = "map [ t -> [cant-cortes] of t ] sort trafos-bt"
ESCENARIO = "3"          # delta-temperatura

# --- barrios y subestaciones ---
barrios = list(csv.DictReader(open(MODELO / "barriales_netlogo.csv", encoding="utf-8-sig")))
barrios.sort(key=lambda r: int(r["bid"]))
subs = {r["name"]: r for r in csv.DictReader(open(MODELO / "nodes_netlogo.csv", encoding="utf-8-sig"))
        if r["name"] in ("MT093", "MT095")}

# --- cortes promedio por nodo ---
filas = list(csv.reader(open(AQUI / "escenario_90_dias.csv", encoding="utf-8")))
cab = filas[6]
acum, n = [0.0] * len(barrios), 0
for f in filas[7:]:
    if not f:
        continue
    d = dict(zip(cab, f))
    if d["delta-temperatura"] != ESCENARIO:
        continue
    v = ast.literal_eval(d[COL].replace(" ", ","))
    for i, x in enumerate(v):
        acum[i] += x
    n += 1
medias = [a / n for a in acum]
print(f"{n} corridas | nodos que cortan: {sum(1 for m in medias if m > 0)}/{len(barrios)}")

# --- figura ---
plt.rcParams.update({
    "font.family": "serif", "font.size": 7.5, "axes.labelsize": 7,
    "xtick.labelsize": 6, "ytick.labelsize": 6, "axes.linewidth": 0.5,
})
fig, ax = plt.subplots(figsize=(3.4, 3.1))

xs = [float(b["x"]) for b in barrios]
ys = [float(b["y"]) for b in barrios]

# enlaces a la subestacion de la que cuelga cada barrio
for b in barrios:
    s = subs[b["sub_padre"]]
    ax.plot([float(b["x"]), float(s["x"])], [float(b["y"]), float(s["y"])],
            color="#cccccc", lw=0.35, zorder=1)

sin = [i for i, m in enumerate(medias) if m == 0]
con = [i for i, m in enumerate(medias) if m > 0]
ax.scatter([xs[i] for i in sin], [ys[i] for i in sin], s=16, facecolors="none",
           edgecolors="#9a9a9a", linewidths=0.6, zorder=3)
sc = ax.scatter([xs[i] for i in con], [ys[i] for i in con],
                c=[medias[i] for i in con],
                s=[18 + 7 * medias[i] for i in con],
                cmap="Reds", vmin=0, edgecolors="#4d4d4d", linewidths=0.4, zorder=4)

DESPLAZA = {"MT093": (7, -2), "MT095": (-34, -2)}   # evitar pisar los nodos
for nom, s in subs.items():
    ax.scatter([float(s["x"])], [float(s["y"])], marker="^", s=55, color="#1a1a1a", zorder=5)
    ax.annotate(nom, xy=(float(s["x"]), float(s["y"])), xytext=DESPLAZA[nom],
                textcoords="offset points", fontsize=6.5, color="#1a1a1a",
                zorder=6)

cb = fig.colorbar(sc, ax=ax, shrink=0.82, pad=0.02)
cb.set_label("Cortes en 90 días (media de 30)", fontsize=6.5)
cb.ax.tick_params(labelsize=6)
ax.set_aspect("equal")
ax.set_xlabel("Este (m, UTM 21S)")
ax.set_ylabel("Norte (m, UTM 21S)")
ax.ticklabel_format(style="plain", useOffset=False)
ax.tick_params(labelsize=5.5)
for lado in ("top", "right"):
    ax.spines[lado].set_visible(False)
fig.tight_layout(pad=0.3)
fig.savefig(AQUI / "fig_vulnerabilidad.png", dpi=300)

orden = sorted(range(len(barrios)), key=lambda i: -medias[i])[:5]
print("mas vulnerables:")
for i in orden:
    print(f"  {barrios[i]['nombre']:22} {barrios[i]['zona']:18} {barrios[i]['sub_padre']}  {medias[i]:5.1f}")
