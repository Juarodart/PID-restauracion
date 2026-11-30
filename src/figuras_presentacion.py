"""
Ejemplos visuales para la presentación: para cada experimento con gráfica se
muestra un solo caso concreto, con la imagen original, la máscara y la solución
de cada método.

Cada figura es una fila: original, máscara y las soluciones, con el MSE del hueco
de cada una. Se guardan en resultados/presentacion/.

    python src/figuras_presentacion.py
"""

import functools
import os

import cv2 as cv
import numpy as np

import bertalmio
import difusion
import ejemplares
import escenarios
import experimentos
import hipotesis_extra
import estudio_algoritmos
import mascaras
import metricas

CARPETA = "resultados/presentacion"
FOTO = "images/originales/photo-1473366311188-fb0d178ade27.jpg"      # foto con estructura (un camino)


def fila(ruta, titulo, foto, mascara, resultados, ventana=(92, 150)):
    """Una fila de imágenes: original, máscara y soluciones [(nombre, imagen, mse)]. La ventana se centra en el hueco."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    alto, ancho = foto.shape[:2]
    ys, xs = np.nonzero(mascara)
    cy, cx = int(ys.mean()), int(xs.mean())
    if ventana is None or (ys.max() - ys.min() + 1) * 1.1 > ventana[0]:
        recorte = (slice(0, alto), slice(0, ancho))
    else:
        y0 = int(np.clip(cy - ventana[0] // 2, 0, alto - ventana[0]))
        x0 = int(np.clip(cx - ventana[1] // 2, 0, ancho - ventana[1]))
        recorte = (slice(y0, y0 + ventana[0]), slice(x0, x0 + ventana[1]))
    paneles = [("original", foto), ("máscara", np.where(mascara[..., None], 255, 40).astype(np.uint8).repeat(3, axis=2))]
    paneles += [(f"{n}\nMSE {m:.0f}", im) for n, im, m in resultados]
    figura, ejes = plt.subplots(1, len(paneles), figsize=(15, 2.6))
    for eje, (t, im) in zip(ejes, paneles):
        eje.imshow(im[recorte], interpolation="nearest")
        eje.set_title(t, fontsize=12)
        eje.axis("off")
    figura.subplots_adjust(top=0.76, bottom=0.01, left=0.004, right=0.996, wspace=0.03)
    figura.savefig(ruta, dpi=108)
    plt.close(figura)


def caso(foto, mascara, funciones):
    """Aplica cada función (nombre, f) y devuelve [(nombre, restaurada, mse_hueco)]."""
    danada = mascaras.aplicar_mascara(foto, mascara)
    salida = []
    for nombre, f in funciones:
        restaurada, _ = f(danada, mascara)
        salida.append((nombre, restaurada, metricas.evaluar(foto, restaurada, mascara)["mse_hueco"]))
    return salida


def main():
    os.makedirs(CARPETA, exist_ok=True)
    foto = experimentos.cargar_imagen(FOTO, 256)
    alto, ancho = foto.shape[:2]
    centro = (alto // 2, ancho // 2)
    tres = [("media", difusion.difusion_simple), ("Bertalmio", bertalmio.bertalmio), ("ejemplares", ejemplares.inpainting_ejemplares)]

    # tamaño del hueco: cuadrado de 32 píxeles
    m = mascaras.mascara_cuadrada(foto.shape[:2], 32, centro)
    fila(f"{CARPETA}/tamano.png", "tamaño", foto, m, caso(foto, m, tres))
    # hueco grande: cuadrado de 128 píxeles, foto entera
    m = mascaras.mascara_cuadrada(foto.shape[:2], 128, centro)
    fila(f"{CARPETA}/grandes.png", "hueco grande", foto, m, caso(foto, m, tres), ventana=None)
    # forma: círculo
    m = mascaras.mascara_circular(foto.shape[:2], 18, centro)
    fila(f"{CARPETA}/forma.png", "forma", foto, m, caso(foto, m, tres))
    # parámetros propios: media con 100 iteraciones; Bertalmio con 25 y con 600 ciclos
    m = mascaras.mascara_cuadrada(foto.shape[:2], 32, centro)
    fila(f"{CARPETA}/iteraciones.png", "iteraciones", foto, m, caso(foto, m, [
        ("media, 10 it.", functools.partial(difusion.difusion_simple, iteraciones=10, tolerancia=0)),
        ("media, 100 it.", functools.partial(difusion.difusion_simple, iteraciones=100, tolerancia=0)),
        ("media, 1000 it.", functools.partial(difusion.difusion_simple, iteraciones=1000, tolerancia=0))]))
    fila(f"{CARPETA}/ciclos.png", "ciclos", foto, m, caso(foto, m, [
        ("Bertalmio, 25 ciclos", functools.partial(bertalmio.bertalmio, ciclos=25)),
        ("Bertalmio, 100 ciclos", functools.partial(bertalmio.bertalmio, ciclos=100)),
        ("Bertalmio, 600 ciclos", functools.partial(bertalmio.bertalmio, ciclos=600))]))
    # valor de partida de Bertalmio
    fila(f"{CARPETA}/inicio.png", "valor de partida", foto, m, caso(foto, m, [
        ("partir de la media", functools.partial(bertalmio.bertalmio, inicio="difusion")),
        ("partir de un valor plano", functools.partial(bertalmio.bertalmio, inicio="media")),
        ("partir de ruido", functools.partial(bertalmio.bertalmio, inicio="ruido"))]))

    # experimento principal: un caso, con la máscara «cuadrado_32» del experimento
    for nombre, tipo, masc in experimentos.definir_mascaras(foto.shape[:2], 42):
        if nombre.startswith("cuadrado_32"):
            fila(f"{CARPETA}/principal.png", "experimento principal", foto, masc, caso(foto, masc, tres))
    # contraste: borde y línea fina sintéticos, contraste 160
    m32 = mascaras.mascara_cuadrada((256, 256), 32, (128, 128))
    for tipo, nombre in (("borde", "contraste_borde"), ("linea", "contraste_linea")):
        sint = estudio_algoritmos.escena_contraste(tipo, 160, 0)
        fila(f"{CARPETA}/{nombre}.png", nombre, sint, m32, caso(sint, m32, tres), ventana=(92, 150))

    # H3: arco muy cerrado (radio 12); H4: rayas con ruido 40
    arco = hipotesis_extra.escena_curva(12, 0)
    fila(f"{CARPETA}/curva.png", "arco de radio 12", arco, m32, caso(arco, m32, tres))
    rayas = hipotesis_extra.escena_ruido("rayas", 40, 0)
    fila(f"{CARPETA}/ruido.png", "rayas con ruido 40", rayas, m32, caso(rayas, m32, tres))
    print("figuras en", CARPETA)


if __name__ == "__main__":
    main()
