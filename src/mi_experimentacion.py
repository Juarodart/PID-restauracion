"""
Experimentación con tus propias fotos.

Toma las fotos sanas de la carpeta miExperimentacion/, las daña con 6 máscaras al
azar (dos cuadrados, dos círculos y dos arañazos, uno pequeño y otro grande de cada
forma), las restaura con los tres métodos y mide tiempo, MSE y PSNR.

    python src/mi_experimentacion.py                  # semilla 42, ancho 256
    python src/mi_experimentacion.py --semilla 7      # otras máscaras

Cada ejecución crea miExperimentacion/resultados/<fecha_hora>/ con:
mi_experimentacion.csv (las mismas columnas que resultados/principal/principal.csv),
medias.csv, graficas.png y figuras/ (una por foto y máscara).

Con la misma semilla, las mismas fotos y los mismos nombres salen las mismas
máscaras y el mismo error. El tiempo depende del ordenador.
"""

import argparse
import csv
import datetime
import math
import os
import random
import statistics as st

import cv2 as cv
import numpy as np

import comparacion_variada as cvar
import escenarios
import experimento_principal
import experimentos
import mascaras

CARPETA = "miExperimentacion"
EXTENSIONES = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")
METODOS = escenarios.METODOS
NOMBRES = {"media": "Media", "Bertalmio": "Bertalmio", "ejemplares": "Ejemplares"}
COLORES = {"media": "#1F77B4", "Bertalmio": "#E8710A", "ejemplares": "#2CA02C"}


def buscar_fotos(carpeta=CARPETA):
    """Nombres de las fotos de la carpeta, en orden alfabético. Error si no hay ninguna."""
    fotos = []
    if os.path.isdir(carpeta):
        fotos = sorted(f for f in os.listdir(carpeta)
                       if f.lower().endswith(EXTENSIONES) and not f.startswith("."))
    if not fotos:
        raise FileNotFoundError(
            f"La carpeta {carpeta} no tiene datos: pon en ella al menos una foto "
            f"({', '.join(EXTENSIONES)}) y vuelve a ejecutar.")
    return fotos


def mascaras_al_azar(forma, semilla):
    """Lista de (nombre, tipo, máscara): dos tamaños de cuadrado, círculo y arañazo."""
    alto, ancho = forma
    base = min(alto, ancho)
    azar = random.Random(semilla)

    def centro(margen):
        return (azar.randint(margen, alto - 1 - margen), azar.randint(margen, ancho - 1 - margen))

    lista = []
    for desde, hasta in ((base // 16, base // 8), (base // 8 + 1, base // 4)):
        lado = azar.randint(max(2, desde), max(2, hasta))
        lista.append((f"cuadrado_{lado}", "cuadrado", mascaras.mascara_cuadrada(forma, lado, centro(lado // 2))))
    for desde, hasta in ((base // 32, base // 16), (base // 16 + 1, base // 8)):
        radio = azar.randint(max(2, desde), max(2, hasta))
        lista.append((f"circulo_{radio}", "circulo", mascaras.mascara_circular(forma, radio, centro(radio))))
    for desde, hasta in ((2, 4), (5, 8)):
        grosor = azar.randint(desde, hasta)
        inicio, fin = centro(grosor), centro(grosor)
        while math.dist(inicio, fin) < base / 3:          # que no salga un arañazo diminuto
            fin = centro(grosor)
        lista.append((f"aranazo_{grosor}", "aranazo", mascaras.mascara_aranazo(forma, inicio, fin, grosor)))
    return lista


def _figura(ruta, titulo, foto, danada, salida):
    import matplotlib.pyplot as plt
    paneles = [("original", foto), ("dañada", danada)] + [
        (f"{NOMBRES[m]}\nMSE {s[3]['mse_hueco']:.0f}", s[0]) for m, s in salida.items()]
    alto, ancho = foto.shape[:2]
    fig, ejes = plt.subplots(1, len(paneles), figsize=(3.0 * len(paneles), 3.0 * alto / ancho + 0.9))
    for eje, (t, im) in zip(ejes, paneles):
        eje.imshow(im, interpolation="nearest")
        eje.set_title(t, fontsize=10)
        eje.axis("off")
    fig.suptitle(titulo, fontsize=11)
    fig.tight_layout()
    fig.savefig(ruta, dpi=100)
    plt.close(fig)


def resumir(filas):
    """Medias y desviaciones por foto y método, más las de todas las fotos juntas («todas»)."""
    fotos = sorted({f["imagen"] for f in filas})
    salida = []
    for foto in fotos + ["todas"]:
        de_foto = [f for f in filas if foto in ("todas", f["imagen"])]
        casos = {}
        for f in de_foto:
            casos.setdefault((f["imagen"], f["mascara"]), {})[f["metodo"]] = float(f["mse_hueco"])
        gana = {m: 0 for m in METODOS}
        for c in casos.values():
            gana[min(c, key=c.get)] += 1
        for m in METODOS:
            fila = {"imagen": foto, "metodo": m, "casos": len(casos), "gana": gana[m]}
            for clave, columna in (("tiempo_s", "tiempo_s"), ("mse", "mse_hueco"), ("psnr", "psnr_hueco")):
                v = [float(f[columna]) for f in de_foto if f["metodo"] == m]
                v = [x for x in v if math.isfinite(x)]            # PSNR infinito si el MSE es 0
                fila[f"{clave}_medio"] = round(st.mean(v), 3) if v else float("inf")
                fila[f"{clave}_sd"] = round(st.stdev(v), 3) if len(v) > 1 else 0.0
            salida.append(fila)
    return salida


def graficas(resumen, ruta):
    """MSE, PSNR y tiempo de cada foto: barras con la media y una desviación típica."""
    import matplotlib.pyplot as plt
    fotos = [r["imagen"] for r in resumen if r["metodo"] == METODOS[0] and r["imagen"] != "todas"]
    dato = {(r["imagen"], r["metodo"]): r for r in resumen}
    fig, ejes = plt.subplots(3, 1, figsize=(max(9, 1.4 * len(fotos)), 12))
    for eje, (clave, titulo) in zip(ejes, (("mse", "MSE del hueco"), ("psnr", "PSNR del hueco (dB)"),
                                           ("tiempo_s", "Tiempo (s, escala logarítmica)"))):
        for j, m in enumerate(METODOS):
            x = np.arange(len(fotos)) + (j - 1) * 0.27
            y = np.array([dato[(f, m)][f"{clave}_medio"] for f in fotos], float)
            sd = np.array([dato[(f, m)][f"{clave}_sd"] for f in fotos], float)
            y = np.where(np.isfinite(y), y, 0)
            abajo = np.minimum(sd, y * 0.9)
            eje.bar(x, y, width=0.26, color=COLORES[m], label=NOMBRES[m], zorder=2)
            eje.errorbar(x, y, yerr=[abajo, sd], fmt="none", ecolor="#222222", capsize=2.5, zorder=3)
        if clave == "tiempo_s":
            eje.set_yscale("log")
        eje.set_ylabel(titulo)
        eje.set_xticks(range(len(fotos)))
        eje.set_xticklabels([f"foto {i + 1}\n{f[:18]}" for i, f in enumerate(fotos)], fontsize=9)
        eje.grid(axis="y", alpha=0.3, zorder=0)
    ejes[0].legend(ncol=3, frameon=False)
    fig.tight_layout()
    fig.savefig(ruta, dpi=100)
    plt.close(fig)


def _guardar_csv(ruta, filas, columnas):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)


def ejecutar(carpeta=CARPETA, ancho=256, semilla=42):
    """Hace la experimentación completa y devuelve la carpeta con los resultados."""
    import matplotlib
    matplotlib.use("Agg")
    fotos = buscar_fotos(carpeta)
    for nombre in fotos:                                   # avisar antes de empezar a calcular
        if cv.imread(os.path.join(carpeta, nombre)) is None:
            raise ValueError(f"No se puede leer {nombre}: no es una imagen válida")

    destino = os.path.join(carpeta, "resultados", datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S"))
    figuras = os.path.join(destino, "figuras")
    os.makedirs(figuras, exist_ok=True)

    filas = []
    for i, nombre in enumerate(fotos):
        foto = experimentos.cargar_imagen(os.path.join(carpeta, nombre), ancho)
        energia, coherencia = cvar.caracteristicas_global(foto)
        for nombre_mascara, tipo, mascara in mascaras_al_azar(foto.shape[:2], semilla + i):
            danada, salida = escenarios.ejecutar_caso(foto, mascara)
            for metodo, (_, t, it, med) in salida.items():
                filas.append({
                    "tipo_imagen": "propia", "imagen": nombre, "energia": f"{energia:.1f}",
                    "coherencia": f"{coherencia:.3f}", "mascara": nombre_mascara, "tipo": tipo,
                    "pixeles_hueco": int(mascara.sum()), "metodo": metodo, "tiempo_s": f"{t:.4f}",
                    "iteraciones": it, "mse_hueco": f"{med['mse_hueco']:.2f}",
                    "psnr_hueco": f"{med['psnr_hueco']:.2f}", "mse_imagen": f"{med['mse_imagen']:.3f}",
                    "psnr_imagen": f"{med['psnr_imagen']:.2f}"})
            _figura(os.path.join(figuras, f"{os.path.splitext(nombre)[0]}_{nombre_mascara}.png"),
                    f"{nombre} · {nombre_mascara}", foto, danada, salida)
            print(f"{nombre} · {nombre_mascara}: " +
                  "  ".join(f"{m} {s[3]['mse_hueco']:.1f}" for m, s in salida.items()), flush=True)
        # Se guarda tras cada foto, para no perder lo hecho si se interrumpe
        _guardar_csv(os.path.join(destino, "mi_experimentacion.csv"), filas, experimento_principal.COLUMNAS)

    resumen = resumir(filas)
    _guardar_csv(os.path.join(destino, "medias.csv"), resumen, list(resumen[0]))
    graficas(resumen, os.path.join(destino, "graficas.png"))
    print(f"Resultados en {destino}")
    return destino


def main():
    a = argparse.ArgumentParser(description="Experimentación con tus propias fotos")
    a.add_argument("--carpeta", default=CARPETA)
    a.add_argument("--ancho", type=int, default=256)
    a.add_argument("--semilla", type=int, default=42)
    args = a.parse_args()
    try:
        ejecutar(args.carpeta, args.ancho, args.semilla)
    except (FileNotFoundError, ValueError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
