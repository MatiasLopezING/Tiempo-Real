"""
Calibracion y verificacion fuera de muestra de la regla de demanda termica.

Reproduce los numeros de la Tabla III del paper y las pendientes que se citan
en las Secciones III-A y IV-D, partiendo del CSV crudo y sin depender del
notebook.

    python verificacion_calibracion.py

Procedimiento, identico al del notebook:
  1. descarte de atipicos extremos por Tukey con factor 3 sobre el RIC;
  2. descarte del bloque de telemetria fallada del 19/04 09:45 al 20/04 10:00;
  3. regresion sobre log(demanda) con una indicadora por cada combinacion de
     hora y tipo de dia, mas dos tramos lineales de temperatura con los
     quiebres fijados en 22,0 y 30,5 C (elegidos por BIC en el notebook).

Las pendientes se informan como exp(a) - 1, la variacion multiplicativa de
demanda por grado. Los coeficientes crudos tambien se imprimen, para que no
haya ambiguedad sobre cual es cual.
"""

import csv
import datetime
import pathlib

import numpy as np

CSV = pathlib.Path(__file__).parent / "data" / "demanda_la_plata_2026_con_temperatura.csv"

B1, B2 = 22.0, 30.5                      # quiebres, en C
FALLA = ("2026-04-19T09:45:00", "2026-04-20T10:00:00")
CORTE = datetime.date(2026, 3, 15)       # fin del tramo de calibracion


def cargar():
    fechas, dem, temp = [], [], []
    with open(CSV, encoding="utf-8-sig") as fh:
        for fila in csv.DictReader(fh):
            fechas.append(datetime.datetime.fromisoformat(fila["fecha"]))
            dem.append(float(fila["dem_mw"]))
            temp.append(float(fila["temperatura_c"]))
    return np.array(fechas), np.array(dem), np.array(temp)


def limpiar(fechas, dem):
    q1, q3 = np.percentile(dem, [25, 75])
    ric = q3 - q1
    lo, hi = q1 - 3 * ric, q3 + 3 * ric
    en_rango = (dem >= lo) & (dem <= hi)

    tz = fechas[0].tzinfo
    desde, hasta = (datetime.datetime.fromisoformat(t).replace(tzinfo=tz) for t in FALLA)
    falla = np.array([desde <= f <= hasta for f in fechas])

    print(f"Tukey 3*RIC -> [{lo:.0f}, {hi:.0f}] MW: descarta {(~en_rango).sum()} muestras")
    print(f"Bloque de telemetria fallada: descarta {(en_rango & falla).sum()} mas")
    print(f"Quedan {(en_rango & ~falla).sum()} de {len(dem)} observaciones\n")
    return en_rango & ~falla


def diseno(mask, fechas, temp):
    """Matriz de diseno: 48 indicadoras hora x tipo de dia + 2 tramos de T."""
    hora = np.array([f.hour for f in fechas[mask]])
    finde = np.array([f.weekday() >= 5 for f in fechas[mask]], dtype=int)
    n = mask.sum()
    X = np.zeros((n, 50))
    X[np.arange(n), hora * 2 + finde] = 1.0
    X[:, 48] = np.clip(temp[mask] - B1, 0, B2 - B1)
    X[:, 49] = np.maximum(0, temp[mask] - B2)
    return X


def metricas(mask, beta, fechas, dem, temp):
    pred = np.exp(diseno(mask, fechas, temp) @ beta)
    real = dem[mask]
    mae = np.mean(np.abs(pred - real))
    mape = np.mean(np.abs(pred - real) / real) * 100
    r2 = 1 - np.sum((real - pred) ** 2) / np.sum((real - real.mean()) ** 2)
    return mae, mape, r2


def pendientes(beta):
    return 100 * (np.exp(beta[48]) - 1), 100 * (np.exp(beta[49]) - 1)


def main():
    fechas, dem, temp = cargar()
    ok = limpiar(fechas, dem)
    dia = np.array([f.date() for f in fechas])

    completo = ok
    calib = ok & (dia <= CORTE)
    verif = ok & (dia > CORTE)

    b_comp, *_ = np.linalg.lstsq(diseno(completo, fechas, temp), np.log(dem[completo]), rcond=None)
    b_cal, *_ = np.linalg.lstsq(diseno(calib, fechas, temp), np.log(dem[calib]), rcond=None)

    print("Pendientes, como exp(a) - 1 (coeficiente crudo entre parentesis)")
    for etiqueta, b in (("periodo completo", b_comp), ("calibracion", b_cal)):
        p1, p2 = pendientes(b)
        print(f"  {etiqueta:18s} tibia +{p1:.2f} %/C ({100*b[48]:.2f})"
              f"   caliente +{p2:.2f} %/C ({100*b[49]:.2f})")

    print("\nAjuste sobre 1 feb - 15 mar, verificado sobre 16 mar - 2 may")
    print(f"  {'tramo':14s} {'n':>6s} {'MAE':>7s} {'MAPE':>7s} {'R2':>7s}")
    for etiqueta, mask in (("calibracion", calib), ("verificacion", verif)):
        mae, mape, r2 = metricas(mask, b_cal, fechas, dem, temp)
        print(f"  {etiqueta:14s} {mask.sum():6d} {mae:7.1f} {mape:7.2f} {r2:7.3f}")

    sobre = (temp[verif] > B2).mean() * 100
    print(f"\nTmax del tramo de verificacion: {temp[verif].max():.1f} C")
    print(f"Muestras de verificacion por encima del segundo quiebre: {sobre:.2f} %")
    print("La rama caliente no queda verificada fuera de muestra.")


if __name__ == "__main__":
    main()
