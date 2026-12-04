#!/usr/bin/env python3
"""
Genera la grilla de 36 nodos barriales (6x6 cuadrantes entre avenidas) dentro
del casco urbano de La Plata y la guarda en `barriales_netlogo.csv`.

Cada nodo:
  - Se ubica en el centro de uno de los 36 cuadrantes entre avenidas del casco
    fundacional (Av. 32, Av. 31, Av. 72, Av. 122), en UTM 21S (EPSG:32721).
  - Se asigna a su subestacion AT/MT padre mas cercana dentro del casco
    (MT093 en 4 y 44, o MT095 en 58 e/ 21 y 22).
  - Recibe un perfil de zona realista (microcentro, residencial_denso,
    residencial_medio o parque_bosque) que diferencia densidad de clientes,
    margen instalado (kVA/cliente) y penetracion relativa de AA.
  - Conserva exactamente los totales oficiales de `clientes` y `pot_instalada`
    de MT093 y MT095, y normaliza `factor_aa` (media ponderada por clientes = 1)
    para preservar la curva agregada de CAMMESA cuando no hay cortes.

Uso (desde la carpeta `TrabajoFinal/test` o pasando rutas):
    python build_barriales.py
"""
import argparse
import csv
import math
import os


# Cuatro vertices del casco urbano fundacional en UTM 21S (EPSG:32721):
# Av. 32 y 122 (N), Av. 32 y 31 (O), Av. 72 y 31 (S), Av. 72 y 122 (E)
C_32_122 = (412850.0, 6138420.0)
C_32_31  = (409620.0, 6135180.0)
C_72_31  = (412860.0, 6131980.0)
C_72_122 = (416090.0, 6135220.0)

# Etiquetas de calles para nombres legibles de los cuadrantes
BANDAS_ROW = ["32-38", "38-44", "44-51", "53-60", "60-66", "66-72"]
BANDAS_COL = ["122-1", "1-7", "7-13", "13-19", "19-25", "25-31"]

# Perfiles por zona:
#   peso_cli   : densidad relativa de clientes en el cuadrante
#   factor_cap : margen relativo kVA/cliente (< 1 mas exigido, > 1 mas holgado)
#   factor_aa  : intensidad relativa de parque AA por cliente (se normaliza a media 1)
PERFILES = {
    "microcentro":       {"peso_cli": 1.45, "factor_cap": 0.88, "factor_aa": 1.15},
    "residencial_denso": {"peso_cli": 1.15, "factor_cap": 0.96, "factor_aa": 1.05},
    "residencial_medio": {"peso_cli": 0.80, "factor_cap": 1.12, "factor_aa": 0.90},
    "parque_bosque":     {"peso_cli": 0.35, "factor_cap": 1.25, "factor_aa": 0.85},
}


def clasificar_zona(row, col):
    """Clasifica cada cuadrante (row=0..5 de 32 a 72, col=0..5 de 122 a 31)."""
    # Paseo del Bosque y zona facultades (122 a 1, de 32 a 60)
    if col == 0 and row in (0, 1, 2):
        return "parque_bosque"
    # Microcentro comercial/administrativo y torres (calles 38-60 entre 1 y 13)
    if row in (1, 2, 3) and col in (1, 2):
        return "microcentro"
    # Anillo residencial denso (edificios, zona universitaria y eje central)
    if row in (1, 2, 3, 4) and col in (1, 2, 3, 4):
        return "residencial_denso"
    # Resto del casco: residencial medio/bajo (bordes 32, 72, 31, El Mondongo)
    return "residencial_medio"


def repartir_entero(total, pesos):
    """Reparte `total` entero proporcional a `pesos` conservando la suma exacta."""
    s = sum(pesos)
    exactos = [total * p / s for p in pesos]
    enteros = [int(math.floor(v)) for v in exactos]
    resto = total - sum(enteros)
    orden = sorted(range(len(pesos)), key=lambda i: exactos[i] - enteros[i], reverse=True)
    for i in orden[:resto]:
        enteros[i] += 1
    assert sum(enteros) == total
    return enteros


def generar(nodes_csv, out_csv):
    with open(nodes_csv, encoding="utf-8", newline="") as f:
        nodes = list(csv.DictReader(f))

    padres_casco = {
        r["name"]: {
            "x": float(r["x"]),
            "y": float(r["y"]),
            "clientes": int(round(float(r["clientes"]))),
            "pot_instalada": int(round(float(r["pot_instalada"]))),
        }
        for r in nodes
        if r["name"] in ("MT093", "MT095")
    }
    if len(padres_casco) != 2:
        raise SystemExit("No se encontraron MT093 y MT095 en nodes_netlogo.csv")

    celdas = []
    bid = 0
    for r in range(6):
        u = (r + 0.5) / 6.0  # 32 -> 72
        for c in range(6):
            v = (c + 0.5) / 6.0  # 122 -> 31
            x = (
                (1 - u) * (1 - v) * C_32_122[0]
                + (1 - u) * v * C_32_31[0]
                + u * v * C_72_31[0]
                + u * (1 - v) * C_72_122[0]
            )
            y = (
                (1 - u) * (1 - v) * C_32_122[1]
                + (1 - u) * v * C_32_31[1]
                + u * v * C_72_31[1]
                + u * (1 - v) * C_72_122[1]
            )
            zona = clasificar_zona(r, c)
            sub_padre = min(
                padres_casco.keys(),
                key=lambda k: math.hypot(x - padres_casco[k]["x"], y - padres_casco[k]["y"]),
            )
            celdas.append({
                "bid": bid,
                "x": round(x, 1),
                "y": round(y, 1),
                "row": r,
                "col": c,
                "nombre": f"BT_{BANDAS_ROW[r]}_{BANDAS_COL[c]}",
                "zona": zona,
                "sub_padre": sub_padre,
                "peso_cli": PERFILES[zona]["peso_cli"],
                "factor_cap": PERFILES[zona]["factor_cap"],
                "factor_aa_raw": PERFILES[zona]["factor_aa"],
            })
            bid += 1

    # Reparto exacto de clientes y potencia instalada dentro de cada subestacion padre
    for nombre_padre, info in padres_casco.items():
        hijos = [d for d in celdas if d["sub_padre"] == nombre_padre]
        clis = repartir_entero(info["clientes"], [d["peso_cli"] for d in hijos])
        for d, cli in zip(hijos, clis):
            d["clientes"] = cli
        pots = repartir_entero(
            info["pot_instalada"],
            [d["clientes"] * d["factor_cap"] for d in hijos],
        )
        for d, pot in zip(hijos, pots):
            d["pot_instalada"] = pot

    # Normalizar factor_aa por clientes dentro del casco para que su media ponderada sea 1.0
    tot_cli = sum(d["clientes"] for d in celdas)
    media_aa = sum(d["clientes"] * d["factor_aa_raw"] for d in celdas) / tot_cli
    for d in celdas:
        d["factor_aa"] = round(d["factor_aa_raw"] / media_aa, 4)

    cols = [
        "bid", "x", "y", "row", "col", "nombre", "zona",
        "sub_padre", "clientes", "pot_instalada", "factor_aa",
    ]
    os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for d in celdas:
            w.writerow({k: d[k] for k in cols})

    print(f"Generado {out_csv}: {len(celdas)} nodos barriales")
    for nombre_padre, info in padres_casco.items():
        hijos = [d for d in celdas if d["sub_padre"] == nombre_padre]
        s_cli = sum(d["clientes"] for d in hijos)
        s_pot = sum(d["pot_instalada"] for d in hijos)
        ratios = [d["pot_instalada"] / d["clientes"] for d in hijos]
        print(
            f"  {nombre_padre}: {len(hijos)} hijos | clientes={s_cli}/{info['clientes']} | "
            f"pot={s_pot}/{info['pot_instalada']} kVA | kVA/cli min={min(ratios):.2f} max={max(ratios):.2f}"
        )
    media_check = sum(d["clientes"] * d["factor_aa"] for d in celdas) / tot_cli
    print(f"  Media ponderada factor_aa: {media_check:.4f}")


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--nodes",
        default=os.path.normpath(os.path.join(base, "..", "Archivo Principal", "nodes_netlogo.csv")),
    )
    ap.add_argument(
        "--out",
        default=os.path.normpath(os.path.join(base, "..", "Archivo Principal", "barriales_netlogo.csv")),
    )
    a = ap.parse_args()
    generar(a.nodes, a.out)


if __name__ == "__main__":
    main()
