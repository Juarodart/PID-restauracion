"""
Figura «ejemplares pega trozos de árbol en el cielo»: una foto, tres huecos (cuadrado de lado 32,
círculo de radio 16 y cuadrado de lado 64) y los tres métodos. Las máscaras y la foto son las
del experimento principal (resultados/experimentos.csv, foto photo-1581314096407-d3ce57a1f853).

    python src/figura_ejemplares_cielo.py

Salida: resultados/figuras_memoria/ejemplares_cielo.png y los MSE del hueco por pantalla
(coinciden con las filas de resultados/experimentos.csv).
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import escenarios
import experimentos
import mascaras

FOTO = "images/originales/photo-1581314096407-d3ce57a1f853.jpg"
HUECOS = ("cuadrado_32", "circulo_16", "cuadrado_64")


def main():
    foto = experimentos.cargar_imagen(FOTO, 256)
    lista = {n: m for n, _, m in experimentos.definir_mascaras(foto.shape[:2], 42)}
    os.makedirs("resultados/figuras_memoria", exist_ok=True)
    fig, ejes = plt.subplots(len(HUECOS), 5, figsize=(10, 6), dpi=100)
    for i, nombre in enumerate(HUECOS):
        mascara = lista[nombre]
        danada, salida = escenarios.ejecutar_caso(foto, mascara)
        ys, xs = mascara.nonzero()
        recorte = (slice(max(ys.min() - 60, 0), ys.max() + 60), slice(max(xs.min() - 60, 0), xs.max() + 60))
        imagenes = [foto, danada] + [salida[m][0] for m in ("media", "Bertalmio", "ejemplares")]
        for j, im in enumerate(imagenes):
            ejes[i][j].imshow(im[recorte]); ejes[i][j].axis("off")
        print(nombre, {m: round(salida[m][3]["mse_hueco"], 2) for m in salida})
    for j, t in enumerate(("original", "dañada", "media", "Bertalmio", "ejemplares")):
        ejes[0][j].set_title(t, fontsize=9)
    fig.tight_layout(); fig.savefig("resultados/figuras_memoria/ejemplares_cielo.png"); plt.close(fig)


if __name__ == "__main__":
    main()
