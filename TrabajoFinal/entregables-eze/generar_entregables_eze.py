#!/usr/bin/env python3
"""
Genera los entregables de Ezequiel para el informe final:
  1. fig_36_nodos_zonas.png         - Mapa del casco urbano con 36 nodos por zona y MT093/MT095
  2. fig_validacion_agentes_r2.png  - Validacion de agentes hogar vs. curva CAMMESA (30 semillas)
  3. validacion_curva_estatica.csv  - Datos crudos del panel A (20..44 C)
  4. validacion_dia_real_03feb.csv  - Datos crudos del panel B (03/02/2026, 288 pasos)
  5. orden_caida_30_corridas.csv    - Analisis del supuesto de orden fijo de caida (formula vs. agentes)

Requiere solo libreria estandar de Python + Pillow (PIL).
"""
import csv
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ARCH_DIR = os.path.normpath(os.path.join(BASE, "..", "Archivo Principal"))
DATA_DIR = os.path.normpath(os.path.join(BASE, "..", "analisis", "data"))

NODES_CSV = os.path.join(ARCH_DIR, "nodes_netlogo.csv")
BARR_CSV = os.path.join(ARCH_DIR, "barriales_netlogo.csv")
BASEMAP_PNG = os.path.join(ARCH_DIR, "basemap_ciudad.png")
DEMANDA_CSV = os.path.join(DATA_DIR, "demanda_la_plata_2026_con_temperatura.csv")
PERFIL_CSV = os.path.join(DATA_DIR, "perfil_base_horario.csv")

# Parametros identicos a reglas_energia.nls
ESCALA = 0.50
EQ_AA_REF = 0.90
POT_AA_KW = 1.15
POT_AA_REF = EQ_AA_REF * POT_AA_KW
F_SIM_MAX = 0.85
COS_PHI = 0.95
CLI_POR_HOGAR = 100
HIST_MIN, HIST_MAX = 1.0, 2.0
UMBRAL_ALERTA = 0.85
UMBRAL_SOBRECARGA = 1.00
UMBRAL_CORTE_INM = 1.25
LIMITE_ESTRES = 0.60
ENF_OP, ENF_AL, ENF_OFF = 0.05, 0.02, 0.08
REP_MIN_TICKS, REP_MAX_TICKS = 12, 36  # 60..180 min en pasos de 5 min
FACTOR_REBOTE = 1.20
DUR_REBOTE_TICKS = 3  # 15 min
Y_KINK = 0.01132 * 8.5


def load_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def k_emp(T):
    c1 = max(0.0, min(T - 22.0, 8.5))
    c2 = max(0.0, T - 30.5)
    return math.exp(0.01132 * c1 + 0.04338 * c2)


def cargar_datos():
    nodes = list(csv.DictReader(open(NODES_CSV, encoding="utf-8")))
    barriales = list(csv.DictReader(open(BARR_CSV, encoding="utf-8")))
    perfiles = list(csv.DictReader(open(PERFIL_CSV, encoding="utf-8")))
    perfil_habil = [float(r["habil"]) for r in perfiles]

    temps_03feb = []
    with open(DEMANDA_CSV, encoding="utf-8") as f:
        for row in list(csv.reader(f))[1:]:
            if row[0].startswith("2026-02-03"):
                temps_03feb.append(float(row[3]))

    externas = [r for r in nodes if r["kind"] == "AT_MT" and r["name"] not in ("MT093", "MT095")]
    hojas = []
    for r in barriales:
        hojas.append({
            "nombre": r["nombre"],
            "zona": r["zona"],
            "sub_padre": r["sub_padre"],
            "clientes": int(r["clientes"]),
            "pot_kva": float(r["pot_instalada"]),
            "factor_aa": float(r["factor_aa"]),
            "es_bt": True,
        })
    for r in externas:
        hojas.append({
            "nombre": r["name"],
            "zona": "externa",
            "sub_padre": r["name"],
            "clientes": int(round(float(r["clientes"]))),
            "pot_kva": float(r["pot_instalada"]),
            "factor_aa": 1.0,
            "es_bt": False,
        })
    return nodes, barriales, hojas, perfil_habil, temps_03feb


def crear_hogares(hojas, perfil_habil, rng):
    tot_cli = sum(h["clientes"] for h in hojas)
    p_base_ref = (perfil_habil[15] * ESCALA * 1000.0) / tot_cli
    hogares_por_nodo = []
    for h in hojas:
        cli = h["clientes"]
        n = max(1, round(cli / CLI_POR_HOGAR))
        base_cli = cli // n
        resto = cli - base_cli * n
        lista = []
        for idx in range(n):
            cli_lote = base_cli + 1 if idx < resto else base_cli
            u = rng.random()
            if u >= F_SIM_MAX:
                umb = 999.0
            else:
                k_t = 1.0 + (u * POT_AA_REF) / p_base_ref
                y = math.log(k_t)
                if y <= Y_KINK:
                    umb = 22.0 + y / 0.01132
                else:
                    umb = 30.5 + (y - Y_KINK) / 0.04338
            hist = HIST_MIN + rng.random() * (HIST_MAX - HIST_MIN)
            lista.append([cli_lote, umb, hist, False])  # [cli, umb, hist, on]
        hogares_por_nodo.append(lista)
    return hogares_por_nodo


# ============================================================================
# 1. FIGURA DE LOS 36 NODOS BARRIALES Y ZONAS
# ============================================================================
def generar_figura_zonas(nodes, barriales):
    ref = [r for r in nodes if r["kind"] == "AT_AT"]
    xmin, xmax = min(float(r["x"]) for r in ref), max(float(r["x"]) for r in ref)
    ymin, ymax = min(float(r["y"]) for r in ref), max(float(r["y"]) for r in ref)
    margen = 0.1 * max(xmax - xmin, ymax - ymin)
    xmin, xmax, ymin, ymax = xmin - margen, xmax + margen, ymin - margen, ymax + margen
    lado = max(xmax - xmin, ymax - ymin)
    xc, yc = (xmin + xmax) / 2.0, (ymin + ymax) / 2.0
    x0, y1 = xc - lado / 2.0, yc + lado / 2.0

    bg = Image.open(BASEMAP_PNG).convert("RGBA")
    W, H = bg.size

    # Recorte centrado en el casco urbano
    rx, ry = int(W * 0.57), int(H * 0.34)
    rw, rh = int(W * 0.40), int(H * 0.40)
    crop = bg.crop((rx, ry, rx + rw, ry + rh))

    # Escalamos a lienzo de alta resolucion (1200x1200 mapa + panel leyenda derecho 520px)
    MAP_SZ = 1200
    LEG_W = 540
    PAD = 36
    canvas = Image.new("RGBA", (MAP_SZ + LEG_W + PAD * 3, MAP_SZ + PAD * 2), (255, 255, 255, 255))
    map_img = crop.resize((MAP_SZ, MAP_SZ), Image.Resampling.LANCZOS)

    # Suavizar levemente el basemap con velo blanco sutil para que resalten los nodos
    veil = Image.new("RGBA", (MAP_SZ, MAP_SZ), (255, 255, 255, 48))
    map_img = Image.alpha_composite(map_img, veil)
    canvas.paste(map_img, (PAD, PAD))

    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([PAD, PAD, PAD + MAP_SZ, PAD + MAP_SZ], outline=(180, 185, 192, 255), width=2)

    def utm_to_px(x, y):
        gx = ((x - x0) / lado) * W
        gy = ((y1 - y) / lado) * H
        px = PAD + ((gx - rx) / rw) * MAP_SZ
        py = PAD + ((gy - ry) / rh) * MAP_SZ
        return px, py

    mt_coords = {
        r["name"]: utm_to_px(float(r["x"]), float(r["y"]))
        for r in nodes
        if r["name"] in ("MT093", "MT095")
    }

    # Colores sobrios, distinguibles incluso en escala de grises / daltonismo
    colores_zona = {
        "microcentro":       (192, 57, 43, 255),   # rojo ladrillo
        "residencial_denso": (230, 126, 34, 255),  # naranja
        "residencial_medio": (41, 128, 185, 255),  # azul
        "parque_bosque":     (39, 174, 96, 255),   # verde
    }
    nombres_zona = {
        "microcentro":       "Microcentro",
        "residencial_denso": "Residencial denso",
        "residencial_medio": "Residencial medio",
        "parque_bosque":     "Parque / Bosque",
    }

    # 1) Enlaces finos mt-feeders hacia MT093 / MT095
    for r in barriales:
        px, py = utm_to_px(float(r["x"]), float(r["y"]))
        mx, my = mt_coords[r["sub_padre"]]
        line_col = (52, 73, 94, 95) if r["sub_padre"] == "MT093" else (127, 85, 57, 95)
        draw.line([(px, py), (mx, my)], fill=line_col, width=2)

    # 2) Nodos barriales (circulos con borde blanco)
    for r in barriales:
        px, py = utm_to_px(float(r["x"]), float(r["y"]))
        col = colores_zona[r["zona"]]
        rad = 14
        draw.ellipse([px - rad - 2, py - rad - 2, px + rad + 2, py + rad + 2], fill=(255, 255, 255, 240))
        draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col, outline=(30, 35, 42, 220), width=2)

    # 3) Subestaciones AT/MT (triangulos oscuros con etiqueta)
    f_mt = load_font(22, bold=True)
    for name, (mx, my) in mt_coords.items():
        s = 22
        tri = [(mx, my - s), (mx - s * 0.92, my + s * 0.72), (mx + s * 0.92, my + s * 0.72)]
        draw.polygon(tri, fill=(21, 32, 43, 255), outline=(255, 255, 255, 255))
        # etiqueta con fondo blanco semitransparente
        lbl = f"{name} ({'4 y 44' if name == 'MT093' else '58 e/ 21 y 22'})"
        bx = mx + 26
        by = my - 16
        bb = draw.textbbox((bx, by), lbl, font=f_mt)
        draw.rectangle([bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4], fill=(255, 255, 255, 230), outline=(21, 32, 43, 180), width=1)
        draw.text((bx, by), lbl, fill=(21, 32, 43, 255), font=f_mt)

    # 4) Panel lateral de leyenda y resumen
    lx = PAD * 2 + MAP_SZ
    ly = PAD + 10
    f_h1 = load_font(28, bold=True)
    f_h2 = load_font(21, bold=True)
    f_txt = load_font(19, bold=False)
    f_sm = load_font(17, bold=False)

    draw.text((lx, ly), "Grilla barrial del casco urbano", fill=(21, 32, 43, 255), font=f_h1)
    ly += 40
    draw.text((lx, ly), "36 cuadrantes (6×6 entre avenidas)", fill=(90, 102, 114, 255), font=f_txt)
    ly += 46
    draw.line([(lx, ly), (lx + LEG_W, ly)], fill=(210, 214, 220, 255), width=2)
    ly += 24

    draw.text((lx, ly), "Zonas (perfil heterogéneo)", fill=(21, 32, 43, 255), font=f_h2)
    ly += 38

    for zk in ("microcentro", "residencial_denso", "residencial_medio", "parque_bosque"):
        sub = [r for r in barriales if r["zona"] == zk]
        cnt = len(sub)
        cli_sum = sum(int(r["clientes"]) for r in sub)
        ratios = [float(r["pot_instalada"]) / int(r["clientes"]) for r in sub]
        faa = float(sub[0]["factor_aa"])
        draw.ellipse([lx + 4, ly + 4, lx + 30, ly + 30], fill=colores_zona[zk], outline=(30, 35, 42, 220), width=2)
        draw.text((lx + 44, ly + 2), f"{nombres_zona[zk]} ({cnt} nodos)", fill=(21, 32, 43, 255), font=f_h2)
        ly += 30
        r_str = f"{min(ratios):.2f}" if abs(max(ratios) - min(ratios)) < 0.005 else f"{min(ratios):.2f}–{max(ratios):.2f}"
        draw.text(
            (lx + 44, ly),
            f"{cli_sum:,} clientes · {r_str} kVA/cli · AA ×{faa:.2f}".replace(",", ".").replace(".", ",", 0),
            fill=(85, 95, 105, 255),
            font=f_sm,
        )
        ly += 40

    ly += 10
    draw.line([(lx, ly), (lx + LEG_W, ly)], fill=(210, 214, 220, 255), width=2)
    ly += 24

    draw.text((lx, ly), "Subestaciones AT/MT del casco", fill=(21, 32, 43, 255), font=f_h2)
    ly += 36
    # Triangulo de muestra
    mx0, my0 = lx + 17, ly + 12
    draw.polygon([(mx0, my0 - 12), (mx0 - 11, my0 + 9), (mx0 + 11, my0 + 9)], fill=(21, 32, 43, 255))
    draw.text((lx + 44, ly), "MT093 (4 y 44): 17 nodos", fill=(21, 32, 43, 255), font=f_txt)
    ly += 26
    draw.text((lx + 44, ly), "55.018 clientes · 101.829 kVA", fill=(85, 95, 105, 255), font=f_sm)
    ly += 38

    mx0, my0 = lx + 17, ly + 12
    draw.polygon([(mx0, my0 - 12), (mx0 - 11, my0 + 9), (mx0 + 11, my0 + 9)], fill=(21, 32, 43, 255))
    draw.text((lx + 44, ly), "MT095 (58 e/ 21 y 22): 19 nodos", fill=(21, 32, 43, 255), font=f_txt)
    ly += 26
    draw.text((lx + 44, ly), "73.863 clientes · 117.114 kVA", fill=(85, 95, 105, 255), font=f_sm)
    ly += 48

    draw.line([(lx, ly), (lx + LEG_W, ly)], fill=(210, 214, 220, 255), width=2)
    ly += 24
    draw.text((lx, ly), "Conservación exacta del SIG", fill=(21, 32, 43, 255), font=f_h2)
    ly += 34
    for line in [
        "• Total casco: 128.881 clientes, 218.943 kVA",
        "• Resto red (4 MT externas): 68.091 clientes",
        "• Media ponderada factor_aa = 1,0000",
        "• Conexión a MT por cercanía euclidiana",
        "• Mapa base: OpenStreetMap (UTM 21S)",
    ]:
        draw.text((lx, ly), line, fill=(70, 80, 90, 255), font=f_sm)
        ly += 28

    out_path = os.path.join(BASE, "fig_36_nodos_zonas.png")
    canvas.convert("RGB").save(out_path, "PNG", dpi=(300, 300))
    print(f"OK {out_path}")


# ============================================================================
# 2. VALIDACION R2 DE AGENTES VS. CURVA CAMMESA (30 SEMILLAS)
# ============================================================================
def generar_validacion(hojas, perfil_habil, temps_03feb, n_seeds=30):
    tot_cli = sum(h["clientes"] for h in hojas)
    p_base_ref = (perfil_habil[15] * ESCALA * 1000.0) / tot_cli

    # --- Panel A: curva estatica T = 20..44 C (paso 0.5 C) ---
    Ts = [20.0 + 0.5 * i for i in range(49)]
    f_form_list = [min(F_SIM_MAX, max(0.0, p_base_ref * (k_emp(T) - 1.0) / POT_AA_REF)) for T in Ts]
    ag_est_runs = [[] for _ in Ts]

    # --- Panel B: dia real 03/02/2026 (288 pasos, sin cortes, con histeresis) ---
    mw_form_day = []
    aa_form_day = []
    for tick, T in enumerate(temps_03feb):
        h = (tick * 5 // 60) % 24
        p_b = (perfil_habil[h] * ESCALA * 1000.0) / tot_cli
        f_on = min(F_SIM_MAX, max(0.0, p_b * (k_emp(T) - 1.0) / POT_AA_REF))
        db = (tot_cli * p_b) / 1000.0
        aa = round(tot_cli * EQ_AA_REF * f_on)
        da = (aa * POT_AA_KW) / 1000.0
        mw_form_day.append(db + da)
        aa_form_day.append(aa)

    mw_ag_runs = [[] for _ in range(len(temps_03feb))]
    aa_ag_runs = [[] for _ in range(len(temps_03feb))]
    r2_seeds = []
    rmse_mw_seeds = []
    rmse_est_seeds = []

    for seed in range(n_seeds):
        rng = random.Random(1000 + seed)
        hogares_nodos = crear_hogares(hojas, perfil_habil, rng)

        # Evaluar curva estatica (subiendo sin histeresis)
        sq_e = 0.0
        for idx_t, T in enumerate(Ts):
            cli_on = 0
            for lst in hogares_nodos:
                for ag in lst:
                    if T >= ag[1]:
                        cli_on += ag[0]
            f_ag = cli_on / tot_cli
            ag_est_runs[idx_t].append(f_ag)
            sq_e += (f_form_list[idx_t] - f_ag) ** 2
        rmse_est_seeds.append(math.sqrt(sq_e / len(Ts)))

        # Evaluar dia real 03/02/2026 con histeresis
        sq_mw = 0.0
        for tick, T in enumerate(temps_03feb):
            h = (tick * 5 // 60) % 24
            p_b = (perfil_habil[h] * ESCALA * 1000.0) / tot_cli
            tot_mw = 0.0
            tot_aa = 0
            for nodo, lst in zip(hojas, hogares_nodos):
                cli_on = 0
                for ag in lst:
                    if not ag[3]:
                        if T >= ag[1]:
                            ag[3] = True
                    else:
                        if T < ag[1] - ag[2]:
                            ag[3] = False
                    if ag[3]:
                        cli_on += ag[0]
                db = (nodo["clientes"] * p_b) / 1000.0
                aa = round(cli_on * EQ_AA_REF * nodo["factor_aa"])
                da = (aa * POT_AA_KW) / 1000.0
                tot_mw += db + da
                tot_aa += aa
            mw_ag_runs[tick].append(tot_mw)
            aa_ag_runs[tick].append(tot_aa)
            sq_mw += (mw_form_day[tick] - tot_mw) ** 2

        mean_f = sum(mw_form_day) / len(mw_form_day)
        ss_tot = sum((y - mean_f) ** 2 for y in mw_form_day)
        r2_seeds.append(1.0 - sq_mw / ss_tot)
        rmse_mw_seeds.append(math.sqrt(sq_mw / len(temps_03feb)))

    def mean_std(vals):
        m = sum(vals) / len(vals)
        v = sum((x - m) ** 2 for x in vals) / max(1, len(vals) - 1)
        return m, math.sqrt(v)

    # Guardar CSVs crudos
    csv_est = os.path.join(BASE, "validacion_curva_estatica.csv")
    est_means, est_stds = [], []
    with open(csv_est, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["temperatura_C", "formula_pct", "agentes_media_pct", "agentes_std_pct"])
        for T, ff, vals in zip(Ts, f_form_list, ag_est_runs):
            m, s = mean_std(vals)
            est_means.append(m); est_stds.append(s)
            w.writerow([f"{T:.1f}", f"{ff*100:.3f}", f"{m*100:.3f}", f"{s*100:.3f}"])

    csv_day = os.path.join(BASE, "validacion_dia_real_03feb.csv")
    mw_means, mw_stds = [], []
    with open(csv_day, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tick", "hora", "temperatura_C", "demanda_formula_mw", "demanda_agentes_media_mw", "demanda_agentes_std_mw", "aa_formula", "aa_agentes_media"])
        for tick, T in enumerate(temps_03feb):
            m, s = mean_std(mw_ag_runs[tick])
            ma, _ = mean_std(aa_ag_runs[tick])
            mw_means.append(m); mw_stds.append(s)
            w.writerow([tick, f"{tick*5/60:.3f}", f"{T:.2f}", f"{mw_form_day[tick]:.3f}", f"{m:.3f}", f"{s:.3f}", aa_form_day[tick], f"{ma:.1f}"])

    r2_m, r2_s = mean_std(r2_seeds)
    rmw_m, rmw_s = mean_std(rmse_mw_seeds)
    rest_m, rest_s = mean_std(rmse_est_seeds)
    print(f"Validacion ({n_seeds} semillas):")
    print(f"  Curva estatica RMSE = {rest_m*100:.2f} +/- {rest_s*100:.2f} pp")
    print(f"  Dia real 03/02/2026: R2 = {r2_m:.4f} +/- {r2_s:.4f} | RMSE = {rmw_m:.2f} +/- {rmw_s:.2f} MW")

    # --- Dibujar figura 2 paneles en alta resolucion (2000 x 860) ---
    W, H = 2000, 860
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    f_title = load_font(26, bold=True)
    f_ax = load_font(22, bold=True)
    f_tk = load_font(19, bold=False)
    f_leg = load_font(20, bold=False)
    f_box = load_font(20, bold=True)

    def draw_panel(x0, y0, pw, ph, xmin, xmax, ymin, ymax, xticks, yticks, xlabel, ylabel, title):
        # Ejes y grilla
        for yt in yticks:
            py = y0 + ph - ((yt - ymin) / (ymax - ymin)) * ph
            draw.line([(x0, py), (x0 + pw, py)], fill=(230, 234, 238, 255), width=2)
            lbl = f"{yt:.0f}"
            bb = draw.textbbox((0, 0), lbl, font=f_tk)
            draw.text((x0 - 12 - (bb[2] - bb[0]), py - (bb[3] - bb[1]) / 2), lbl, fill=(70, 80, 90, 255), font=f_tk)
        for xt in xticks:
            px = x0 + ((xt - xmin) / (xmax - xmin)) * pw
            draw.line([(px, y0), (px, y0 + ph)], fill=(230, 234, 238, 255), width=2)
            lbl = f"{xt:.0f}"
            bb = draw.textbbox((0, 0), lbl, font=f_tk)
            draw.text((px - (bb[2] - bb[0]) / 2, y0 + ph + 10), lbl, fill=(70, 80, 90, 255), font=f_tk)

        draw.rectangle([x0, y0, x0 + pw, y0 + ph], outline=(60, 70, 80, 255), width=2)
        draw.text((x0, y0 - 44), title, fill=(21, 32, 43, 255), font=f_title)
        bb = draw.textbbox((0, 0), xlabel, font=f_ax)
        draw.text((x0 + (pw - (bb[2] - bb[0])) / 2, y0 + ph + 46), xlabel, fill=(30, 40, 50, 255), font=f_ax)

        # Y-label vertical (rotada)
        tmp = Image.new("RGBA", (400, 50), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.text((10, 8), ylabel, fill=(30, 40, 50, 255), font=f_ax)
        bb = tmp.getbbox()
        if bb:
            rot = tmp.crop(bb).rotate(90, expand=True)
            img.alpha_composite(rot, (int(x0 - 84), int(y0 + (ph - rot.height) / 2)))

        def map_pt(xv, yv):
            return (
                x0 + ((xv - xmin) / (xmax - xmin)) * pw,
                y0 + ph - ((yv - ymin) / (ymax - ymin)) * ph,
            )
        return map_pt

    # Panel A (izquierda)
    mA = draw_panel(
        130, 95, 810, 640,
        20, 44, 0, 95,
        [20, 24, 28, 32, 36, 40, 44], [0, 20, 40, 60, 80],
        "Temperatura (°C)", "Aires encendidos (%)",
        "A) Curva estática (30 semillas)",
    )
    # Quiebres 22 y 30.5 C
    for qx, ql in [(22.0, "22 °C"), (30.5, "30,5 °C")]:
        p1, p2 = mA(qx, 0), mA(qx, 95)
        for yy in range(int(p2[1]), int(p1[1]), 14):
            draw.line([(p1[0], yy), (p1[0], min(yy + 7, p1[1]))], fill=(160, 170, 180, 200), width=2)
        draw.text((p1[0] + 6, p2[1] + 8), ql, fill=(110, 120, 130, 255), font=f_tk)

    # Banda +/- 2 sigma (sobre capa separada para alpha real)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    upper = [mA(T, min(95, (m + 2 * s) * 100)) for T, m, s in zip(Ts, est_means, est_stds)]
    lower = [mA(T, max(0, (m - 2 * s) * 100)) for T, m, s in zip(Ts, est_means, est_stds)]
    od.polygon(upper + lower[::-1], fill=(192, 57, 43, 55))
    img = Image.alpha_composite(img, ov)
    draw = ImageDraw.Draw(img, "RGBA")
    # Curva formula y agentes
    pts_f = [mA(T, ff * 100) for T, ff in zip(Ts, f_form_list)]
    pts_a = [mA(T, m * 100) for T, m in zip(Ts, est_means)]
    draw.line(pts_f, fill=(21, 32, 43, 255), width=4)
    draw.line(pts_a, fill=(192, 57, 43, 255), width=3)

    # Leyenda A
    lx, ly = 155, 165
    draw.rectangle([lx, ly, lx + 365, ly + 118], fill=(255, 255, 255, 240), outline=(200, 205, 210, 255), width=2)
    draw.line([(lx + 16, ly + 26), (lx + 56, ly + 26)], fill=(21, 32, 43, 255), width=4)
    draw.text((lx + 68, ly + 14), "Fórmula CAMMESA", fill=(21, 32, 43, 255), font=f_leg)
    draw.line([(lx + 16, ly + 60), (lx + 56, ly + 60)], fill=(192, 57, 43, 255), width=3)
    draw.text((lx + 68, ly + 48), "Agentes hogar (media ± 2σ)", fill=(21, 32, 43, 255), font=f_leg)
    draw.text((lx + 16, ly + 84), f"RMSE = {rest_m*100:.2f} ± {rest_s*100:.2f} pp".replace(".", ","), fill=(192, 57, 43, 255), font=f_box)

    # Panel B (derecha)
    hrs = [t * 5.0 / 60.0 for t in range(len(temps_03feb))]
    mB = draw_panel(
        1110, 95, 830, 640,
        0, 24, 130, 295,
        [0, 4, 8, 12, 16, 20, 24], [140, 170, 200, 230, 260, 290],
        "Hora del día (03/02/2026)", "Demanda total de la red (MW)",
        "B) Día real 03/02/2026 con histéresis (sin cortes)",
    )
    ovB = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odB = ImageDraw.Draw(ovB)
    upperB = [mB(h, min(295, m + 2 * s)) for h, m, s in zip(hrs, mw_means, mw_stds)]
    lowerB = [mB(h, max(130, m - 2 * s)) for h, m, s in zip(hrs, mw_means, mw_stds)]
    odB.polygon(upperB + lowerB[::-1], fill=(192, 57, 43, 55))
    img = Image.alpha_composite(img, ovB)
    draw = ImageDraw.Draw(img, "RGBA")
    pts_fB = [mB(h, y) for h, y in zip(hrs, mw_form_day)]
    pts_aB = [mB(h, m) for h, m in zip(hrs, mw_means)]
    draw.line(pts_fB, fill=(21, 32, 43, 255), width=4)
    draw.line(pts_aB, fill=(192, 57, 43, 255), width=3)

    # Leyenda B (abajo-derecha, zona libre)
    lx, ly = 1525, 565
    draw.rectangle([lx, ly, lx + 395, ly + 148], fill=(255, 255, 255, 240), outline=(200, 205, 210, 255), width=2)
    draw.line([(lx + 16, ly + 26), (lx + 56, ly + 26)], fill=(21, 32, 43, 255), width=4)
    draw.text((lx + 68, ly + 14), "Fórmula agregada", fill=(21, 32, 43, 255), font=f_leg)
    draw.line([(lx + 16, ly + 60), (lx + 56, ly + 60)], fill=(192, 57, 43, 255), width=3)
    draw.text((lx + 68, ly + 48), "Agentes hogar (media ± 2σ)", fill=(21, 32, 43, 255), font=f_leg)
    draw.text((lx + 16, ly + 84), f"R² = {r2_m:.4f} ± {r2_s:.4f}".replace(".", ","), fill=(192, 57, 43, 255), font=f_box)
    draw.text((lx + 16, ly + 114), f"RMSE = {rmw_m:.2f} ± {rmw_s:.2f} MW".replace(".", ","), fill=(192, 57, 43, 255), font=f_box)

    out_png = os.path.join(BASE, "fig_validacion_agentes_r2.png")
    img.convert("RGB").save(out_png, "PNG", dpi=(300, 300))
    print(f"OK {out_png}")
    return (rest_m * 100, rest_s * 100, r2_m, r2_s, rmw_m, rmw_s)


# ============================================================================
# 3. ANALISIS DEL ORDEN DE CAIDA (SUPUESTO SLIDE 12) EN 30 CORRIDAS
# ============================================================================
def simular_dia_cortes(hojas, perfil_habil, temps, delta_t, modo_agentes, seed):
    rng = random.Random(seed)
    tot_cli = sum(h["clientes"] for h in hojas)
    hogares_nodos = crear_hogares(hojas, perfil_habil, rng) if modo_agentes else None

    # Estado por nodo hoja
    st = []
    for h in hojas:
        st.append({
            "estado": "operativo",
            "estres": 0.0,
            "timer": 0,
            "rebote": 0,
            "cortes": 0,
            "primer_tick": None,
        })

    for tick, T0 in enumerate(temps):
        T = T0 + delta_t
        hr = (tick * 5 // 60) % 24
        p_b = (perfil_habil[hr] * ESCALA * 1000.0) / tot_cli
        f_on = min(F_SIM_MAX, max(0.0, p_b * (k_emp(T) - 1.0) / POT_AA_REF))

        for i, h in enumerate(hojas):
            s = st[i]
            if modo_agentes:
                if s["estado"] == "cortado":
                    for ag in hogares_nodos[i]:
                        ag[3] = False
                else:
                    for ag in hogares_nodos[i]:
                        if not ag[3]:
                            if T >= ag[1]:
                                ag[3] = True
                        else:
                            if T < ag[1] - ag[2]:
                                ag[3] = False

            if s["estado"] == "cortado":
                s["estres"] = max(0.0, s["estres"] - ENF_OFF)
                s["timer"] -= 1
                if s["timer"] <= 0:
                    s["estado"] = "operativo"
                    s["estres"] = 0.0
                    s["rebote"] = DUR_REBOTE_TICKS
                continue

            db = (h["clientes"] * p_b) / 1000.0
            if modo_agentes:
                cli_on = sum(ag[0] for ag in hogares_nodos[i] if ag[3])
                aa = round(cli_on * EQ_AA_REF * h["factor_aa"])
            else:
                aa = round(h["clientes"] * EQ_AA_REF * h["factor_aa"] * f_on)
            da = (aa * POT_AA_KW) / 1000.0
            carga = db + da
            cap = (h["pot_kva"] / 1000.0) * COS_PHI
            if s["rebote"] > 0:
                carga = min(carga * FACTOR_REBOTE, (UMBRAL_CORTE_INM - 0.01) * cap)
                s["rebote"] -= 1
            fc = carga / cap if cap > 0 else 0.0

            disparo = False
            if fc >= UMBRAL_CORTE_INM:
                disparo = True
            elif fc > UMBRAL_SOBRECARGA:
                s["estado"] = "sobrecargado"
                s["estres"] += (fc - UMBRAL_SOBRECARGA)
                if s["estres"] >= LIMITE_ESTRES:
                    disparo = True
            elif fc >= UMBRAL_ALERTA:
                s["estado"] = "sobrecargado"
                s["estres"] = max(0.0, s["estres"] - ENF_AL)
            else:
                s["estado"] = "operativo"
                s["estres"] = max(0.0, s["estres"] - ENF_OP)

            if disparo:
                s["estado"] = "cortado"
                s["cortes"] += 1
                if s["primer_tick"] is None:
                    s["primer_tick"] = tick
                s["rebote"] = 0
                dur_min = 60.0 + rng.random() * 120.0
                s["timer"] = max(1, round(dur_min / 5.0))

    return st


def analizar_orden_caida(hojas, perfil_habil, temps_03feb, n_seeds=30):
    # 1) Modo formula: ver orden exacto a 03/02/2026 +3 C
    st_f = simular_dia_cortes(hojas, perfil_habil, temps_03feb, 3.0, False, 42)
    cortaron_f = [(st_f[i]["primer_tick"], hojas[i]["nombre"], hojas[i]["zona"], hojas[i]["sub_padre"])
                  for i in range(len(hojas)) if st_f[i]["primer_tick"] is not None]
    cortaron_f.sort()
    min_tick_f = cortaron_f[0][0] if cortaron_f else None
    primeros_f = [x[1] for x in cortaron_f if x[0] == min_tick_f]

    # Chequear si en modo formula alguna vez cambia el ranking relativo de carga con T (22..42 C)
    tot_cli = sum(h["clientes"] for h in hojas)
    p_b = (perfil_habil[15] * ESCALA * 1000.0) / tot_cli
    def ranking_a(T):
        f_on = min(F_SIM_MAX, max(0.0, p_b * (k_emp(T) - 1.0) / POT_AA_REF))
        vals = []
        for h in hojas:
            if not h["es_bt"]:
                continue
            db = (h["clientes"] * p_b) / 1000.0
            da = (h["clientes"] * EQ_AA_REF * h["factor_aa"] * f_on * POT_AA_KW) / 1000.0
            fc = (db + da) / ((h["pot_kva"] / 1000.0) * COS_PHI)
            vals.append((round(fc, 6), h["zona"], h["sub_padre"], h["nombre"]))
        vals.sort(reverse=True)
        # grupos unicos de (zona, sub_padre) en orden
        orden_grupos = []
        for _, z, p, _ in vals:
            if (z, p) not in orden_grupos:
                orden_grupos.append((z, p))
        return orden_grupos

    rk_22 = ranking_a(22.0)
    rk_41 = ranking_a(41.0)

    # 2) Modo agentes: 30 corridas en 03/02/2026 +3 C
    n_bt = sum(1 for h in hojas if h["es_bt"])
    veces_primero = [0] * n_bt
    ticks_primero = [[] for _ in range(n_bt)]
    cortes_runs = [[] for _ in range(n_bt)]
    rangos = [[] for _ in range(n_bt)]
    ganadores_distintos = set()

    for seed in range(n_seeds):
        st = simular_dia_cortes(hojas, perfil_habil, temps_03feb, 3.0, True, 2000 + seed)
        bt_ticks = [(st[i]["primer_tick"], i) for i in range(n_bt) if st[i]["primer_tick"] is not None]
        bt_ticks.sort()
        if bt_ticks:
            tmin = bt_ticks[0][0]
            for tk, idx in bt_ticks:
                if tk == tmin:
                    veces_primero[idx] += 1
                    ganadores_distintos.add(hojas[idx]["nombre"])
            # asignar rango (empates comparten rango promedio)
            pos = 1
            j = 0
            while j < len(bt_ticks):
                k = j
                while k < len(bt_ticks) and bt_ticks[k][0] == bt_ticks[j][0]:
                    k += 1
                rango_medio = (pos + (pos + (k - j) - 1)) / 2.0
                for m in range(j, k):
                    rangos[bt_ticks[m][1]].append(rango_medio)
                pos += (k - j)
                j = k
        for i in range(n_bt):
            cortes_runs[i].append(st[i]["cortes"])
            if st[i]["primer_tick"] is not None:
                ticks_primero[i].append(st[i]["primer_tick"])

    out_csv = os.path.join(BASE, "orden_caida_30_corridas.csv")
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "nombre", "zona", "sub_padre", "kva_por_cliente", "factor_aa",
            "primer_tick_formula", "veces_primero_agentes_30",
            "rango_caida_media", "rango_caida_std",
            "cortes_media_30", "cortes_std_30",
        ])
        for i in range(n_bt):
            h = hojas[i]
            cm = sum(cortes_runs[i]) / n_seeds
            cs = math.sqrt(sum((x - cm) ** 2 for x in cortes_runs[i]) / (n_seeds - 1))
            if rangos[i]:
                rm = sum(rangos[i]) / len(rangos[i])
                rs = math.sqrt(sum((x - rm) ** 2 for x in rangos[i]) / max(1, len(rangos[i]) - 1)) if len(rangos[i]) > 1 else 0.0
            else:
                rm, rs = None, None
            w.writerow([
                h["nombre"], h["zona"], h["sub_padre"],
                f"{h['pot_kva']/h['clientes']:.3f}", f"{h['factor_aa']:.4f}",
                st_f[i]["primer_tick"] if st_f[i]["primer_tick"] is not None else "",
                veces_primero[i],
                f"{rm:.2f}" if rm is not None else "",
                f"{rs:.2f}" if rs is not None else "",
                f"{cm:.2f}", f"{cs:.2f}",
            ])

    print(f"OK {out_csv}")
    print(f"  Modo formula: ranking grupos a 22 C == a 41 C? {rk_22 == rk_41}")
    print(f"    22 C top3: {rk_22[:3]}")
    print(f"    41 C top3: {rk_41[:3]}")
    print(f"    Formula +3 C: caen primero {len(primeros_f)} nodos empatados en tick {min_tick_f} (h={min_tick_f*5/60:.2f})")
    print(f"  Modo agentes ({n_seeds} corridas, +3 C): {len(ganadores_distintos)} barrios distintos llegaron a caer primeros")
    top_g = sorted([(veces_primero[i], hojas[i]["nombre"], hojas[i]["zona"], hojas[i]["sub_padre"]) for i in range(n_bt) if veces_primero[i] > 0], reverse=True)
    print(f"    Top primeros en caer: {top_g[:6]}")


def main():
    os.makedirs(BASE, exist_ok=True)
    nodes, barriales, hojas, perfil_habil, temps_03feb = cargar_datos()
    generar_figura_zonas(nodes, barriales)
    generar_validacion(hojas, perfil_habil, temps_03feb, n_seeds=30)
    analizar_orden_caida(hojas, perfil_habil, temps_03feb, n_seeds=30)


if __name__ == "__main__":
    main()
