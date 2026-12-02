"""
Medias por escena de las imágenes sintéticas (resultados/escenarios/escenarios.csv):
borde recto, cresta ondulada, hilo fino, césped en bloques, césped aleatorio, rayas,
degradado y cielo con grano.

Cada escena tiene 12 casos (3 tamaños de hueco: 16, 32 y 48 píxeles, y 4 variantes).
Para cada escena y método calcula la media y la desviación típica (muestral, entre los 12
casos) del tiempo, del MSE y del PSNR del hueco, y en cuántos de los 12 casos gana cada
método (menor MSE). Cuando el MSE es 0 el PSNR es infinito: esos casos no entran en la
media del PSNR, y si todos son infinitos se escribe «inf».

    python src/medias_sinteticas.py

Salida en resultados/escenarios/: medias_sinteticas.csv, medias_sinteticas.md,
graficas_sinteticas.png y figuras_sinteticas/ (una tira de cinco paneles y una
miniatura de la imagen original por escena, recortadas de las figuras de escenarios.py).
"""

import csv
import math
import os
import statistics as st

import cv2 as cv
import numpy as np

CSV = "resultados/escenarios/escenarios.csv"
SALIDA = "resultados/escenarios"
METODOS = ("media", "Bertalmio", "ejemplares")
ESCENAS = [("liso", "degradado", "degradado"), ("liso", "cielo con grano", "cielo con grano"),
           ("borde", "montaña recta", "montaña recta"), ("borde", "cresta ondulada", "cresta ondulada"),
           ("borde", "hilo fino", "hilo fino"), ("repetición", "césped en bloques", "césped en bloques"),
           ("repetición", "césped aleatorio", "césped aleatorio"), ("repetición", "rayas", "rayas")]


def leer():
    with open(CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def estadisticas(filas):
    """{subtipo: {método: {medida: (media, sd)}, 'gana': {método: n}, 'casos': n}}"""
    salida = {}
    for familia, subtipo, _ in ESCENAS:
        fs = [r for r in filas if r["familia"] == familia and r["subtipo"] == subtipo]
        casos = {}
        for r in fs:
            casos.setdefault((r["variante"], r["lado"]), {})[r["metodo"]] = float(r["mse_hueco"])
        gana = {m: 0 for m in METODOS}
        for c in casos.values():
            gana[min(METODOS, key=lambda m: c[m])] += 1
        d = {"gana": gana, "casos": len(casos)}
        for m in METODOS:
            rr = [r for r in fs if r["metodo"] == m]
            d[m] = {}
            for clave, col in (("tiempo", "tiempo_s"), ("mse", "mse_hueco"), ("psnr", "psnr_hueco")):
                v = [float(r[col]) for r in rr]
                v = [x for x in v if math.isfinite(x)]
                d[m][clave] = (st.mean(v), st.stdev(v) if len(v) > 1 else 0.0) if v else (float("inf"), 0.0)
        salida[subtipo] = d
    return salida


def recortar(familia, subtipo):
    """Tira de los cinco paneles (sin títulos) y miniatura del primero, de la figura de la escena."""
    nombre = f"{familia}_{subtipo.replace(' ', '_')}.png"
    fig = cv.imread(f"{SALIDA}/figuras/{nombre}", cv.IMREAD_UNCHANGED)
    base = subtipo.replace(" ", "_")
    cv.imwrite(f"{SALIDA}/figuras_sinteticas/tira_{base}.png", fig[47:286, 17:1283])
    cv.imwrite(f"{SALIDA}/figuras_sinteticas/miniatura_{base}.png", fig[47:286, 17:255])


def coma(x, d):
    return "inf" if not math.isfinite(x) else f"{x:.{d}f}".replace(".", ",")


def graficas(est):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colores = {"media": "#1F77B4", "Bertalmio": "#E8710A", "ejemplares": "#2CA02C"}
    nombres = {"media": "Media", "Bertalmio": "Bertalmio", "ejemplares": "Ejemplares"}
    paneles = (("mse", "MSE del hueco", False), ("psnr", "PSNR del hueco (dB)", False), ("tiempo", "Tiempo (s, escala log)", True))
    fig, ejes = plt.subplots(1, 3, figsize=(16.6, 5.6), dpi=100)
    etiquetas = [e[2] for e in ESCENAS]
    for eje, (clave, etiqueta, log) in zip(ejes, paneles):
        tope = max(d[m][clave][0] + d[m][clave][1] for d in est.values() for m in METODOS if math.isfinite(d[m][clave][0])) * 1.05
        for j, m in enumerate(METODOS):
            x = np.arange(len(ESCENAS)) + (j - 1) * 0.27
            y = np.array([est[e[1]][m][clave][0] for e in ESCENAS])
            e_ = np.array([est[e[1]][m][clave][1] for e in ESCENAS])
            infinito = ~np.isfinite(y)
            y_ = np.where(infinito, 0, y)
            bajo = np.minimum(e_, y_ * 0.9) if log else (np.minimum(e_, y_) if clave == "mse" else e_)
            eje.bar(x, y_, width=0.26, color=colores[m], label=nombres[m], zorder=2)
            eje.errorbar(x, y_, yerr=[bajo, e_], fmt="none", ecolor="#222222", elinewidth=1.1, capsize=2.5, zorder=3)
            for xi in x[infinito]:
                eje.text(xi, tope * 0.92, "∞", ha="center", fontsize=15, color=colores[m], fontweight="bold")
        if log:
            eje.set_yscale("log")
            eje.set_ylim(bottom=1e-2)
        else:
            eje.set_ylim(0, tope)
        eje.set_xticks(range(len(ESCENAS)))
        eje.set_xticklabels(etiquetas, rotation=30, ha="right", fontsize=12)
        eje.set_ylabel(etiqueta, fontsize=15)
        eje.tick_params(axis="y", labelsize=13)
        eje.grid(axis="y", alpha=0.3, zorder=0)
    fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", ncol=3, fontsize=15, frameon=False)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(f"{SALIDA}/graficas_sinteticas.png")
    plt.close(fig)


def escribir_md(est):
    lineas = ["# Medias por escena de las imágenes sintéticas", "",
              "Cada escena tiene 12 casos (3 tamaños de hueco x 4 variantes). Media de cada medida; «gana» cuenta los casos con menor MSE. "
              "Con MSE 0 el PSNR es infinito y no entra en la media (inf si todos lo son); donde el MSE es casi 0 en los tres métodos "
              "(degradado) las victorias no significan una diferencia real.", ""]
    cab = ["medida"] + [e[2] for e in ESCENAS]
    lineas += ["| " + " | ".join(cab) + " |", "|---|" + "---:|" * len(ESCENAS)]
    for etiqueta, clave, dec in (("MSE medio", "mse", 1), ("PSNR medio (dB)", "psnr", 1), ("tiempo medio (s)", "tiempo", 2)):
        for m in METODOS:
            lineas.append(f"| {etiqueta} · {m} | " + " | ".join(coma(est[e[1]][m][clave][0], dec) for e in ESCENAS) + " |")
    for m in METODOS:
        lineas.append(f"| gana · {m} | " + " | ".join(f"{est[e[1]]['gana'][m]}/{est[e[1]]['casos']}" for e in ESCENAS) + " |")
    with open(f"{SALIDA}/medias_sinteticas.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")


def main():
    filas = leer()
    est = estadisticas(filas)
    os.makedirs(f"{SALIDA}/figuras_sinteticas", exist_ok=True)
    for familia, subtipo, _ in ESCENAS:
        recortar(familia, subtipo)
    with open(f"{SALIDA}/medias_sinteticas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["familia", "escena", "metodo", "casos", "tiempo_medio_s", "tiempo_sd", "mse_medio", "mse_sd", "psnr_medio_db", "psnr_sd", "gana"])
        for familia, subtipo, _ in ESCENAS:
            d = est[subtipo]
            for m in METODOS:
                w.writerow([familia, subtipo, m, d["casos"]] + [f"{x:.3f}" for c in ("tiempo", "mse", "psnr") for x in d[m][c]] + [d["gana"][m]])
    escribir_md(est)
    graficas(est)
    print(f"Escrito en {SALIDA}/: medias_sinteticas.csv, medias_sinteticas.md, graficas_sinteticas.png, figuras_sinteticas/")


if __name__ == "__main__":
    main()
