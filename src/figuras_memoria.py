"""
Figuras de la memoria que se dibujan a partir de los CSV de resultados/:

    python src/figuras_memoria.py

Salida en resultados/figuras_memoria/:
  ciclos_bertalmio.png     error y tiempo de Bertalmio según el máximo de ciclos (160 casos;
                           datos: resultados/ciclos_bertalmio.csv y resultados/experimentos.csv)
  tres_metodos_hueco.png   tiempo y error de los tres métodos según los píxeles del hueco
                           (datos: resultados/experimentos.csv)
  variados_dispersion.png  MSE de Bertalmio frente al de la media en los casos variados
                           (datos: resultados/comparacion_variada.csv)
"""

import csv
import math
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SALIDA = "resultados/figuras_memoria"
COL = {"media": "#1F77B4", "Bertalmio": "#2CA02C", "ejemplares": "#D62728"}


def leer(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def media(v):
    v = list(v)
    return sum(v) / len(v)


def ciclos():
    c = leer("resultados/ciclos_bertalmio.csv")
    e = leer("resultados/experimentos.csv")
    x, err, t = [], [], []
    por_masc = {}
    med_err = media(float(r["mse_hueco"]) for r in e if r["metodo"] == "media")
    med_t = media(float(r["tiempo_s"]) for r in e if r["metodo"] == "media")
    puntos = [(int(m.split("_c")[1]), [r for r in c if r["metodo"] == m]) for m in sorted({r["metodo"] for r in c}, key=lambda s: int(s.split("_c")[1]))]
    puntos.append((600, [r for r in e if r["metodo"] == "Bertalmio"]))
    for ciclos_, filas in puntos:
        x.append(ciclos_)
        err.append(media(float(r["mse_hueco"]) for r in filas))
        t.append(media(float(r["tiempo_s"]) for r in filas))
        for masc in sorted({r["mascara"] for r in filas}):
            b = media(float(r["mse_hueco"]) for r in filas if r["mascara"] == masc)
            m = media(float(r["mse_hueco"]) for r in e if r["metodo"] == "media" and r["mascara"] == masc)
            por_masc.setdefault(masc, []).append(b / m)
    fig, ejes = plt.subplots(1, 3, figsize=(14.3, 4.2), dpi=100)
    ejes[0].plot(x, err, "o-", color=COL["Bertalmio"], label="Bertalmio", ms=3)
    ejes[0].axhline(med_err, ls="--", lw=1, color=COL["media"], label="media")
    ejes[0].set(title="Error medio según los ciclos", xlabel="máximo de ciclos", ylabel="MSE medio del hueco (160 casos)")
    ejes[0].legend(fontsize=8)
    for masc, ys in por_masc.items():
        ejes[1].plot(x, ys, "o-", ms=2, lw=1, label=masc)
    ejes[1].axhline(1, ls=":", color="k", lw=1)
    ejes[1].set(title="Por máscara (1 = igual que la media)", xlabel="máximo de ciclos", ylabel="MSE de Bertalmio / MSE de la media")
    ejes[1].legend(fontsize=6, ncol=2)
    ejes[2].plot(x, t, "o-", color=COL["Bertalmio"], label="Bertalmio", ms=3)
    ejes[2].axhline(med_t, ls="--", lw=1, color=COL["media"], label="media")
    ejes[2].set(title="Tiempo medio según los ciclos", xlabel="máximo de ciclos", ylabel="tiempo medio (s)")
    ejes[2].legend(fontsize=8)
    for eje in ejes:
        eje.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(f"{SALIDA}/ciclos_bertalmio.png"); plt.close(fig)


def tres_metodos():
    e = leer("resultados/experimentos.csv")
    masc = [("cuadrado_16", "cua 16"), ("circulo_16", "cir 16"), ("cuadrado_32", "cua 32"), ("circulo_32", "cir 32"), ("cuadrado_64", "cua 64")]
    px = {m: int(next(r["pixeles_hueco"] for r in e if r["mascara"] == m)) for m, _ in masc}
    orden = sorted(masc, key=lambda p: px[p[0]])
    fig, ejes = plt.subplots(1, 2, figsize=(12.9, 4.1), dpi=100)
    for metodo in ("media", "Bertalmio", "ejemplares"):
        xs = [px[m] for m, _ in orden]
        ts, ms, es = [], [], []
        for m, _ in orden:
            f = [r for r in e if r["metodo"] == metodo and r["mascara"] == m]
            v = [float(r["mse_hueco"]) for r in f]
            ts.append(media(float(r["tiempo_s"]) for r in f)); ms.append(media(v)); es.append(st.stdev(v) / math.sqrt(len(v)))
        ejes[0].plot(xs, ts, "o-", color=COL[metodo], label=metodo, ms=4)
        ejes[1].errorbar(xs, ms, yerr=es, fmt="o-", color=COL[metodo], label=metodo, ms=4, capsize=3)
    ejes[0].set_yscale("log"); ejes[0].set(title="Tiempo según el tamaño del hueco (20 fotos)", ylabel="tiempo medio (s)")
    ejes[1].set(title="Error según el tamaño del hueco (20 fotos)", ylabel="MSE medio del hueco (± error estándar)")
    for eje in ejes:
        eje.set_xticks([px[m] for m, _ in orden]); eje.set_xticklabels([f"{px[m]}\n{n}" for m, n in orden], fontsize=7)
        eje.set_xlabel("píxeles del hueco"); eje.grid(alpha=0.3); eje.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f"{SALIDA}/tres_metodos_hueco.png"); plt.close(fig)


def variados():
    v = leer("resultados/comparacion_variada.csv")
    casos = {}
    for r in v:
        casos.setdefault((r["foto"], r["caso"], r["colocacion"]), {})[r["metodo"]] = (float(r["mse_hueco"]), r["tipo"], r["colocacion"])
    etiquetas = {"cuadrado": "cuadrado sobre borde", "circulo": "círculo sobre textura", "rayon": "rayón cruzando un borde"}
    fig, eje = plt.subplots(figsize=(6.1, 5.1), dpi=100)
    for tipo in ("cuadrado", "circulo", "rayon"):
        pts = [(c["media"][0], c["Bertalmio"][0]) for c in casos.values() if "media" in c and "Bertalmio" in c and c["media"][1] == tipo]
        eje.scatter([p[0] for p in pts], [p[1] for p in pts], s=14, label=etiquetas[tipo])
    eje.plot([1, 2e4], [1, 2e4], "k--", lw=1)
    eje.set_xscale("log"); eje.set_yscale("log")
    eje.set(title="Casos variados (debajo de la línea gana Bertalmio)", xlabel="MSE del hueco con la media", ylabel="MSE del hueco con Bertalmio")
    eje.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{SALIDA}/variados_dispersion.png"); plt.close(fig)


def main():
    os.makedirs(SALIDA, exist_ok=True)
    ciclos(); tres_metodos(); variados()
    print(f"Escrito en {SALIDA}/: ciclos_bertalmio.png, tres_metodos_hueco.png y variados_dispersion.png")


if __name__ == "__main__":
    main()
