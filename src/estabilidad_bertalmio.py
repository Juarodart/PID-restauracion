"""
Comprobación de por qué el módulo del gradiente de Bertalmio usa diferencias hacia atrás y hacia delante
con mínimos y máximos (esquema «a favor del viento») y no diferencias centrales, y de por qué hace falta
trabajar con valores entre 0 y 1.

Se repite solo la propagación a lo largo de las isófotas (sin difusión intercalada) durante 1500 pasos de
dt = 0,1, en gris, sobre un hueco cuadrado de 32 píxeles de una foto de 256 píxeles de ancho, partiendo del
resultado de la media. Se compara:
  - el esquema del código (limitadores de pendiente) y el esquema con diferencias centrales,
  - con los valores de la imagen entre 0 y 1 y entre 0 y 255.
Se anota si el cálculo se dispara (valores mayores que 1e6 veces la escala o no finitos) y en qué paso,
el rango del hueco al final y el máximo de |beta| (la condición de estabilidad es aproximadamente dt*|beta| <= 1/2).

    python src/estabilidad_bertalmio.py

Salida: resultados/estudio_algoritmos/estabilidad_gradiente.md
"""

import cv2 as cv
import numpy as np

import bertalmio as B
import difusion
import experimentos
import mascaras

FOTO = "images/originales/photo-1473366311188-fb0d178ade27.jpg"
SALIDA = "resultados/estudio_algoritmos/estabilidad_gradiente.md"


def _beta(A):
    L = B.laplaciano(A)
    dLx = B._x(L, 1) - B._x(L, -1)
    dLy = B._y(L, 1) - B._y(L, -1)
    Nx, Ny = B.direccion_isofotas(A)
    return dLx * Nx + dLy * Ny


def paso_centrales(A, hueco, dt):
    beta = _beta(A)
    Ix = (B._x(A, 1) - B._x(A, -1)) / 2
    Iy = (B._y(A, 1) - B._y(A, -1)) / 2
    nueva = A.copy()
    nueva[hueco] = A[hueco] + dt * (beta * np.sqrt(Ix ** 2 + Iy ** 2))[hueco]
    return nueva, beta


def paso_viento(A, hueco, dt):
    return B.paso_inpainting(A, hueco, dt), _beta(A)


def correr(paso, base, mascara, escala, pasos=1500, dt=0.1):
    A = np.pad(base.astype(float) / 255 * escala, 3, mode="edge")
    hueco = np.pad(mascara, 3)
    max_beta = 0.0
    for i in range(pasos):
        A, beta = paso(A, hueco, dt)
        max_beta = max(max_beta, float(np.abs(beta[hueco]).max()))
        if not np.isfinite(A).all() or np.abs(A).max() > 1e6 * escala:
            return f"se dispara en el paso {i + 1}", max_beta
    v = A[hueco] / escala
    return f"estable: el hueco queda en [{v.min():.3f}, {v.max():.3f}]", max_beta


def main():
    foto = experimentos.cargar_imagen(FOTO, 256)
    gris = cv.cvtColor(foto, cv.COLOR_RGB2GRAY)
    mascara = mascaras.mascara_cuadrada(gris.shape, 32, (128, 128))
    base, _ = difusion.difusion_simple(gris, mascara)
    lineas = ["# Estabilidad del módulo del gradiente de Bertalmio", "",
              "1500 pasos de propagación, dt = 0,1, hueco cuadrado de 32 px (resultado de la media como partida). "
              "dt·max|beta| es la cantidad que debe ser menor que ~0,5 para que el esquema de limitadores sea estable.", "",
              "| esquema | valores de la imagen | resultado | max abs(beta) | dt · max abs(beta) |", "|---|---|---|---:|---:|"]
    for nombre, paso in (("limitadores de pendiente (código)", paso_viento), ("diferencias centrales", paso_centrales)):
        for escala in (1, 255):
            texto, mb = correr(paso, base, mascara, escala)
            lineas.append(f"| {nombre} | 0 a {escala} | {texto} | {mb:.2f} | {0.1 * mb:.3f} |")
    lineas += ["", "En los casos que se disparan, max abs(beta) incluye los pasos de la divergencia. Con valores de 0 a 255, beta es unas 255 veces mayor desde el principio que con 0 a 1 "
               "(0,28 x 255 = 71, es decir, dt·abs(beta) = 7, muy por encima de 0,5), y por eso hace falta trabajar entre 0 y 1."]
    lineas += ["", "Prueba de propagación pura (sin los pasos de difusión intercalados del algoritmo completo ni parada por tolerancia): "
               "en el algoritmo real las diferencias centrales quizá no se dispararían en una ejecución normal, pero acumularían oscilaciones."]
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
