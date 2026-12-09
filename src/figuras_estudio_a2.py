"""
Figuras de las fotos y de las máscaras que usan los estudios comunes de tamaño y de forma
(src/estudio_algoritmos.py): las 12 fotos (4 de cada tipo), las 6 formas de máscara y los
6 tamaños de hueco, dibujados sobre una de ellas.

    python src/figuras_estudio_a2.py

Salida en resultados/estudio_algoritmos/: fotos_estudio.png, mascaras_forma.png y mascaras_tamano.png.
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import estudio_algoritmos as E
import experimento_principal
import experimentos
import mascaras

SALIDA = "resultados/estudio_algoritmos"


def fotos(carpeta="images/originales", ancho=256, por_tipo=4):
    """[(tipo, nombre, foto)] de las mismas 12 fotos que usa el estudio."""
    lista = []
    for tipo, clase in experimento_principal.clasificar(carpeta, ancho, por_tipo).items():
        for nombre, _, _ in clase:
            lista.append((tipo, nombre, experimentos.cargar_imagen(os.path.join(carpeta, nombre), ancho)))
    return lista


def montaje_fotos(lista, ruta):
    tipos = ["lisa", "estructura", "textura"]
    fig, ejes = plt.subplots(3, 4, figsize=(9.6, 6.6))
    for fila, tipo in enumerate(tipos):
        deste = [f for f in lista if f[0] == tipo]
        for col in range(4):
            eje = ejes[fila][col]
            eje.imshow(deste[col][2]); eje.axis("off")
            eje.set_title(f"{tipo} {col + 1}", fontsize=9)
    fig.suptitle("Las 12 fotos de los estudios de tamaño y de forma", fontsize=11)
    fig.tight_layout(); fig.savefig(ruta, dpi=110); plt.close(fig)


def montaje_mascaras(foto, nombre, lista, ruta, titulo):
    """Una foto con cada máscara aplicada (el hueco sale en blanco)."""
    n = len(lista)
    fig, ejes = plt.subplots(1, n, figsize=(2.4 * n, 2.9))
    for eje, (etiqueta, mascara) in zip(ejes, lista):
        eje.imshow(mascaras.aplicar_mascara(foto, mascara)); eje.axis("off")
        eje.set_title(f"{etiqueta}\n{int(mascara.sum())} px", fontsize=8)
    fig.suptitle(titulo, fontsize=10)
    fig.tight_layout(); fig.savefig(ruta, dpi=110); plt.close(fig)


def main():
    os.makedirs(SALIDA, exist_ok=True)
    lista = fotos()
    montaje_fotos(lista, f"{SALIDA}/fotos_estudio.png")
    tipo, nombre, foto = next(f for f in lista if f[0] == "estructura")
    alto, ancho = foto.shape[:2]
    montaje_mascaras(foto, nombre, E.mascaras_de_forma(foto.shape[:2]), f"{SALIDA}/mascaras_forma.png",
                     "Las seis formas de máscara, de unos 1000 píxeles (foto con estructura)")
    tamanos = [(f"{lado}×{lado}", mascaras.mascara_cuadrada(foto.shape[:2], lado, (alto // 2, ancho // 2)))
               for lado in E.LADOS]
    montaje_mascaras(foto, nombre, tamanos, f"{SALIDA}/mascaras_tamano.png",
                     "Los seis tamaños de hueco cuadrado (foto con estructura)")
    print(f"Escrito en {SALIDA}/: fotos_estudio.png, mascaras_forma.png y mascaras_tamano.png")


if __name__ == "__main__":
    main()
