"""
Medias por tipo de foto del experimento principal (resultados/principal/principal.csv),
con los dos ejemplos y las otras fotos de cada tipo que se enseñan en la presentación.

Para cada tipo de foto (lisa, estructura, textura) calcula, sobre todos los casos
(foto x máscara), la MEDIA del tiempo, del MSE del hueco y del PSNR del hueco de
cada método, y cuántos casos gana cada método (menor MSE del hueco).

Elección de los ejemplos, sin escoger a favor de ningún método: de cada tipo se
toman las dos fotos cuyo MSE de la media, con la máscara cuadrado_32, está más
cerca de la mediana del tipo. Las otras fotos que se enseñan son las cinco primeras,
por orden alfabético, que no son ejemplos.

    python src/medias_por_tipo.py

Además, para las cinco «otras fotos» de cada tipo, una tabla con las fotos en las
columnas y las medidas en las filas: tiempo, MSE y PSNR medios sobre las 8 máscaras
de cada foto y casos ganados (de 8), más la columna con todos los casos del tipo.

También, para TODAS las fotos de cada tipo, la media y la desviación típica (sobre sus
8 máscaras) del tiempo, del MSE y del PSNR de cada método, y tres gráficas por tipo
(barras: fotos en el eje x, medida en el eje y, con ±1 desviación típica).

Salida en resultados/principal/: resumen_variacion.md (las cifras de lectura de las gráficas), medias_por_tipo.csv, medias_por_tipo.md,
tablas_por_foto.csv, tablas_por_foto.md, estadisticas_por_foto.csv, ejemplos_tipo.csv y figuras_tipos/
(incluidas graficas_<tipo>.png)
(copias de las figuras de los ejemplos, un montaje con las otras fotos de cada tipo
y una miniatura por foto).
"""

import csv
import os
import shutil
import statistics as st

import cv2 as cv
import numpy as np

import experimentos

CSV = "resultados/principal/principal.csv"
SALIDA = "resultados/principal"
METODOS = ("media", "Bertalmio", "ejemplares")
TIPOS = ("lisa", "estructura", "textura")
MASCARA = "cuadrado_32"


def leer():
    with open(CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def medias(filas):
    """{tipo: {método: (casos, tiempo, mse, psnr, mse mediano, gana)}} con las medias sobre todos los casos."""
    salida = {}
    for tipo in TIPOS:
        fs = [r for r in filas if r["tipo_imagen"] == tipo]
        casos = {}
        for r in fs:
            casos.setdefault((r["imagen"], r["mascara"]), {})[r["metodo"]] = float(r["mse_hueco"])
        gana = {m: 0 for m in METODOS}
        for c in casos.values():
            gana[min(METODOS, key=lambda m: c[m])] += 1
        salida[tipo] = {}
        for m in METODOS:
            rr = [r for r in fs if r["metodo"] == m]
            salida[tipo][m] = (len(rr), st.mean(float(r["tiempo_s"]) for r in rr), st.mean(float(r["mse_hueco"]) for r in rr),
                               st.mean(float(r["psnr_hueco"]) for r in rr), st.median(float(r["mse_hueco"]) for r in rr), gana[m])
    return salida


def ejemplos(filas):
    """{tipo: (fotos, [dos ejemplos], [cinco otras])} según la regla del encabezado."""
    salida = {}
    for tipo in TIPOS:
        mse = {r["imagen"]: float(r["mse_hueco"]) for r in filas
               if r["tipo_imagen"] == tipo and r["mascara"] == MASCARA and r["metodo"] == "media"}
        fotos = sorted(mse)
        mediana = st.median(mse.values())
        ej = sorted(fotos, key=lambda f: abs(mse[f] - mediana))[:2]
        salida[tipo] = (fotos, ej, [f for f in fotos if f not in ej][:5])
    return salida


def montaje(fotos, ruta, rutas_miniaturas=None):
    """Fila de 5 miniaturas de 320 x 240 (recorte 4:3 centrado) de las fotos reducidas a 256 píxeles de ancho.
    Si se pasan rutas_miniaturas, guarda también cada miniatura por separado."""
    mini = []
    for f in fotos:
        im = experimentos.cargar_imagen(f"images/originales/{f}", 256)
        alto, ancho = im.shape[:2]
        if ancho / alto > 4 / 3:
            n = int(alto * 4 / 3)
            x0 = (ancho - n) // 2
            im = im[:, x0:x0 + n]
        else:
            n = int(ancho * 3 / 4)
            y0 = (alto - n) // 2
            im = im[y0:y0 + n]
        mini.append(cv.resize(im, (320, 240), interpolation=cv.INTER_AREA))
    for m, r in zip(mini, rutas_miniaturas or []):
        cv.imwrite(r, cv.cvtColor(m, cv.COLOR_RGB2BGR))
    hueco = np.full((240, 16, 3), 255, np.uint8)
    fila = mini[0]
    for m in mini[1:]:
        fila = np.hstack([fila, hueco, m])
    cv.imwrite(ruta, cv.cvtColor(fila, cv.COLOR_RGB2BGR))


def por_foto(filas, tipo, foto):
    """{método: (tiempo medio, MSE medio, PSNR medio, casos ganados, casos)} sobre las 8 máscaras de una foto (foto=None: todo el tipo)."""
    fs = [r for r in filas if r["tipo_imagen"] == tipo and (foto is None or r["imagen"] == foto)]
    casos = {}
    for r in fs:
        casos.setdefault((r["imagen"], r["mascara"]), {})[r["metodo"]] = float(r["mse_hueco"])
    gana = {m: 0 for m in METODOS}
    for c in casos.values():
        gana[min(METODOS, key=lambda m: c[m])] += 1
    salida = {}
    for m in METODOS:
        rr = [r for r in fs if r["metodo"] == m]
        salida[m] = (st.mean(float(r["tiempo_s"]) for r in rr), st.mean(float(r["mse_hueco"]) for r in rr),
                     st.mean(float(r["psnr_hueco"]) for r in rr), gana[m], len(rr))
    return salida


def tablas_por_foto(filas, ej):
    """Tabla con las fotos en las columnas y las medidas en las filas, para cada tipo."""
    with open(f"{SALIDA}/tablas_por_foto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tipo", "foto", "metodo", "casos", "tiempo_medio_s", "mse_medio", "psnr_medio_db", "gana"])
        lineas = ["# Medidas por foto (experimento principal)", "",
                  "Cada columna es una foto: media sobre sus 8 máscaras (tiempo, MSE y PSNR del hueco) y casos ganados de 8. "
                  "La última columna es la media de todos los casos del tipo.", ""]
        for tipo in TIPOS:
            otras = ej[tipo][2]
            cols = [(f"foto {k}", o) for k, o in enumerate(otras, 1)] + [("todos", None)]
            datos = [por_foto(filas, tipo, foto) for _, foto in cols]
            for (nombre, foto), d in zip(cols, datos):
                for m in METODOS:
                    t, e, p, g, n = d[m]
                    w.writerow([tipo, foto or "todos", m, n // 1, f"{t:.3f}", f"{e:.2f}", f"{p:.2f}", g])
            lineas += [f"## {tipo}", "", "| medida | " + " | ".join(n for n, _ in cols) + " |", "|---|" + "---:|" * len(cols)]
            lineas += ["| fichero | " + " | ".join((o or "todos")[:22] for _, o in cols) + " |"]
            for etiqueta, k, d_ in (("MSE medio", 1, 1), ("PSNR medio (dB)", 2, 2), ("tiempo medio (s)", 0, 2)):
                for m in METODOS:
                    lineas.append(f"| {etiqueta} · {m} | " + " | ".join(coma(d[m][k], d_) for d in datos) + " |")
            for m in METODOS:
                lineas.append(f"| gana · {m} | " + " | ".join(f"{d[m][3]}/{d[m][4]}" for d in datos) + " |")
            lineas.append("")
    with open(f"{SALIDA}/tablas_por_foto.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")


def estadisticas_por_foto(filas):
    """{tipo: [(número de foto, imagen, {método: {medida: (media, desviación típica)}})]} sobre las 8 máscaras de cada foto.
    El número de foto es su posición (desde 1) en el orden alfabético de las fotos del tipo."""
    salida = {}
    for tipo in TIPOS:
        fotos = sorted({r["imagen"] for r in filas if r["tipo_imagen"] == tipo})
        lista = []
        for k, foto in enumerate(fotos, 1):
            d = {}
            for m in METODOS:
                rr = [r for r in filas if r["tipo_imagen"] == tipo and r["imagen"] == foto and r["metodo"] == m]
                d[m] = {}
                for clave, col in (("tiempo", "tiempo_s"), ("mse", "mse_hueco"), ("psnr", "psnr_hueco")):
                    v = [float(r[col]) for r in rr]
                    d[m][clave] = (st.mean(v), st.stdev(v))
            lista.append((k, foto, d))
        salida[tipo] = lista
    return salida


def graficas(estad):
    """Tres paneles por tipo: tiempo (escala log), MSE y PSNR del hueco por foto, con ±1 desviación típica de sus 8 máscaras."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colores = {"media": "#1F77B4", "Bertalmio": "#E8710A", "ejemplares": "#2CA02C"}
    nombres = {"media": "Media", "Bertalmio": "Bertalmio", "ejemplares": "Ejemplares"}
    paneles = (("mse", "MSE del hueco", False), ("psnr", "PSNR del hueco (dB)", False), ("tiempo", "Tiempo (s, escala log)", True))
    with open(f"{SALIDA}/estadisticas_por_foto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tipo", "foto_num", "imagen", "metodo", "n_mascaras", "tiempo_medio_s", "tiempo_sd", "mse_medio", "mse_sd", "psnr_medio_db", "psnr_sd"])
        for tipo, lista in estad.items():
            for k, foto, d in lista:
                for m in METODOS:
                    w.writerow([tipo, k, foto, m, 8] + [f"{x:.3f}" for c in ("tiempo", "mse", "psnr") for x in d[m][c]])
    for tipo, lista in estad.items():
        fig, ejes = plt.subplots(1, 3, figsize=(16.6, 5.6), dpi=100)
        for eje, (clave, etiqueta, log) in zip(ejes, paneles):
            for j, m in enumerate(METODOS):
                x = np.array([k for k, _, _ in lista], float) + (j - 1) * 0.27
                y = np.array([d[m][clave][0] for _, _, d in lista])
                e = np.array([d[m][clave][1] for _, _, d in lista])
                bajo = np.minimum(e, y * 0.9) if log else (np.minimum(e, y) if clave == "mse" else e)   # sin valores negativos
                eje.bar(x, y, width=0.26, color=colores[m], label=nombres[m], zorder=2)
                eje.errorbar(x, y, yerr=[bajo, e], fmt="none", ecolor="#222222", elinewidth=1.1, capsize=2.5, zorder=3)
            if log:
                eje.set_yscale("log")
                eje.set_ylim(bottom=1e-2)
            else:
                alto = max((d[m][clave][0] + d[m][clave][1]) for _, _, d in lista for m in METODOS)
                eje.set_ylim(0, alto * 1.05)
            eje.set_xticks([k for k, _, _ in lista])
            eje.set_xlabel("Foto", fontsize=15)
            eje.set_ylabel(etiqueta, fontsize=15)
            eje.tick_params(labelsize=13)
            eje.grid(axis="y", alpha=0.3, zorder=0)
        fig.legend(*ejes[0].get_legend_handles_labels(), loc="upper center", ncol=3, fontsize=15, frameon=False)
        fig.tight_layout(rect=[0, 0, 1, 0.93])
        fig.savefig(f"{SALIDA}/figuras_tipos/graficas_{tipo}.png")
        plt.close(fig)


def resumen_variacion(estad):
    """Cifras que se citan al leer las gráficas por foto: en cuántas fotos un método tiene menos MSE medio que la media,
    cuánto pesa la desviación entre máscaras frente a la diferencia entre métodos, y cuánto más rápida es la media."""
    lineas = ["# Lectura de las gráficas por foto", "",
              "Cada foto se resume con la media y la desviación típica (muestral, n = 8) de sus 8 máscaras. Aquí se resumen esas 34 fotos.", "",
              "| tipo | fotos | Bertalmio < media (MSE medio) | ejemplares < media (MSE medio) | desviación / MSE medio de la media (mediana) | diferencia de PSNR Bertalmio - media (mediana, dB) | desviación del PSNR de la media (mediana, dB) |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    razon_b, razon_e, b_mas_lento = [], [], 0
    for tipo, lista in estad.items():
        n = len(lista)
        nb = sum(d["Bertalmio"]["mse"][0] < d["media"]["mse"][0] for _, _, d in lista)
        ne = sum(d["ejemplares"]["mse"][0] < d["media"]["mse"][0] for _, _, d in lista)
        cv = st.median(d["media"]["mse"][1] / d["media"]["mse"][0] for _, _, d in lista)
        dif = st.median(abs(d["Bertalmio"]["psnr"][0] - d["media"]["psnr"][0]) for _, _, d in lista)
        sd = st.median(d["media"]["psnr"][1] for _, _, d in lista)
        lineas.append(f"| {tipo} | {n} | {nb}/{n} | {ne}/{n} | {coma(cv, 1)} | {coma(dif, 1)} | {coma(sd, 1)} |")
        for _, _, d in lista:
            razon_b.append(d["Bertalmio"]["tiempo"][0] / d["media"]["tiempo"][0])
            razon_e.append(d["ejemplares"]["tiempo"][0] / d["media"]["tiempo"][0])
            b_mas_lento += d["Bertalmio"]["tiempo"][0] > d["ejemplares"]["tiempo"][0]
    total = len(razon_b)
    lineas += ["", f"Tiempo, por foto: la media es entre {coma(min(razon_e + razon_b), 0)} y {coma(max(razon_e + razon_b), 0)} veces más rápida que los otros dos "
               f"(Bertalmio: de {coma(min(razon_b), 0)} a {coma(max(razon_b), 0)}; ejemplares: de {coma(min(razon_e), 0)} a {coma(max(razon_e), 0)}). "
               f"Bertalmio es más lento que ejemplares en {b_mas_lento} de las {total} fotos."]
    with open(f"{SALIDA}/resumen_variacion.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")


def coma(x, d):
    return f"{x:.{d}f}".replace(".", ",")


def main():
    filas = leer()
    med = medias(filas)
    ej = ejemplos(filas)
    os.makedirs(f"{SALIDA}/figuras_tipos", exist_ok=True)

    with open(f"{SALIDA}/medias_por_tipo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tipo", "metodo", "casos", "tiempo_medio_s", "mse_medio", "psnr_medio_db", "mse_mediano", "gana"])
        for tipo in TIPOS:
            for m in METODOS:
                c, t, e, p, md, g = med[tipo][m]
                w.writerow([tipo, m, c, f"{t:.3f}", f"{e:.2f}", f"{p:.2f}", f"{md:.2f}", g])

    lineas = ["# Medias por tipo de foto (experimento principal)", "",
              "Medias sobre todos los casos (foto x máscara). «Gana» cuenta los casos con menor MSE del hueco. "
              "Las medias del MSE las arrastran los casos de error muy grande; el MSE mediano se da aparte.", "",
              "| tipo | método | casos | tiempo medio (s) | MSE medio | PSNR medio (dB) | MSE mediano | gana |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for tipo in TIPOS:
        for m in METODOS:
            c, t, e, p, md, g = med[tipo][m]
            lineas.append(f"| {tipo} | {m} | {c} | {coma(t, 2)} | {coma(e, 1)} | {coma(p, 2)} | {coma(md, 1)} | {g}/{c} |")
    with open(f"{SALIDA}/medias_por_tipo.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")

    mse_caso = {(r["imagen"], r["metodo"]): r["mse_hueco"] for r in filas if r["mascara"] == MASCARA}
    with open(f"{SALIDA}/ejemplos_tipo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tipo", "imagen", "rol", f"mse_media_{MASCARA}", f"mse_Bertalmio_{MASCARA}", f"mse_ejemplares_{MASCARA}", "figura"])
        for tipo in TIPOS:
            fotos, dos, otras = ej[tipo]
            for k, foto in enumerate(dos, 1):
                fig = f"{tipo}_{foto[:22]}_{MASCARA}.png"
                destino = f"{SALIDA}/figuras_tipos/ejemplo_{tipo}_{k}.png"
                shutil.copy(f"{SALIDA}/figuras/{fig}", destino)
                w.writerow([tipo, foto, f"ejemplo {k}"] + [mse_caso[(foto, m)] for m in METODOS] + [destino])
            for foto in otras:
                w.writerow([tipo, foto, "otra foto"] + [mse_caso[(foto, m)] for m in METODOS] + [""])
            montaje(otras, f"{SALIDA}/figuras_tipos/montaje_{tipo}.png",
                    [f"{SALIDA}/figuras_tipos/foto_{tipo}_{k}.png" for k in range(1, len(otras) + 1)])
    tablas_por_foto(filas, ej)
    estad = estadisticas_por_foto(filas)
    graficas(estad)
    resumen_variacion(estad)
    print(f"Escrito en {SALIDA}/: medias_por_tipo.csv, medias_por_tipo.md, ejemplos_tipo.csv, figuras_tipos/")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
