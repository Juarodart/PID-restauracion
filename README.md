# Restauración de imágenes mediante inpainting: difusión y ejemplares

Trabajo en grupo de **Procesamiento de Imágenes Digitales** (Universidad de Sevilla).

**Autores:** Juan Luis Rodríguez Artiaga y Alejandro Pineda Martín.

## De qué trata

Comparamos dos algoritmos de *inpainting*, es decir, de reconstrucción de las zonas dañadas o ausentes de una imagen a partir de lo que las rodea:

- **Difusión** (Juan Luis): propaga la información de los bordes del hueco hacia su interior. Parte de la difusión simple, que sustituye cada píxel del hueco por la media de sus cuatro vecinos, y sigue con la propagación a lo largo de las isófotas de Bertalmio et al.
- **Ejemplares** (Alejandro): rellena el hueco copiando parches de la parte conocida de la imagen, siguiendo a Criminisi et al.

Los comparamos en rendimiento (tiempo de cálculo) y en resultados (MSE, PSNR y comparación visual), con huecos de distinto tamaño y forma.

## Estructura del repositorio

```
.
├── README.md
├── requirements.txt
├── src/          código en módulos (máscaras, métricas, difusión, Bertalmio, ejemplares y los scripts de experimentos)
├── notebooks/    cuadernos de Jupyter que explican y prueban cada módulo
├── images/       imágenes de muestra y las usadas en la experimentación
├── miExperimentacion/  aquí se ponen las fotos propias para probar los métodos (cuaderno 10)
└── resultados/   datos de los experimentos (archivos CSV) y comparación visual en PDF
```

## Cómo ejecutarlo

Hace falta Python 3 (probado con Python 3.14). Desde la carpeta del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

Después se abre el cuaderno que se quiera ejecutar desde la carpeta `notebooks/`.

### Repetir los experimentos

El experimento principal (34 fotos: 14 lisas, 10 con estructura y 10 con textura; 8 máscaras y los tres métodos) es `python src/experimento_principal.py --por-tipo 10 --lisas 14` y su resumen, `python src/resumen_principal.py`. El estudio de cada algoritmo (tamaño, forma y contraste, y los parámetros propios de cada método) es `python src/estudio_algoritmos.py --metodos media Bertalmio`; para ejemplares, `--metodos ejemplares` (incluye el estudio propio de los parches 5, 7 y 9). Los datos están en `resultados/principal/` y `resultados/estudio_algoritmos/`, y el cuaderno `notebooks/08_estudio_algoritmos.ipynb` repite algunos casos y los compara con ellos.

Las medias y desviaciones por tipo y por foto, con los ejemplos y las gráficas, son `python src/medias_por_tipo.py` (salida en `resultados/principal/`: `medias_por_tipo.md`, `tablas_por_foto.md`, `estadisticas_por_foto.csv`, `resumen_variacion.md`, `ejemplos_tipo.csv` y `figuras_tipos/`), y las de las imágenes sintéticas, `python src/medias_sinteticas.py` (salida en `resultados/escenarios/`). La comprobación de la estabilidad del módulo del gradiente de Bertalmio es `python src/estabilidad_bertalmio.py` (`resultados/estudio_algoritmos/estabilidad_gradiente.md`).

Para ver en qué casos va mejor cada método (zona lisa, borde o línea que cruza el hueco, textura que se repite), `python src/escenarios.py --reales` genera escenas sintéticas con solución conocida y además usa fotos reales; deja tablas y figuras en `resultados/escenarios/`.

Para comprobar que los experimentos se pueden repetir, el cuaderno `notebooks/07_verificacion_experimentos.ipynb` (o `python src/verificar.py --por-tipo 1`) los vuelve a ejecutar con las mismas imágenes y máscaras, mide tiempo y error en ese momento, guarda el registro en `resultados/verificacion/<fecha>/registro.md` y `registro.csv` y lo compara con `resultados/principal/principal.csv`. El cuaderno `notebooks/09_tablas_y_graficas.ipynb` (rápido, no ejecuta ningún método) recalcula, a partir de `principal.csv` y `escenarios.csv`, las tablas y gráficas por tipo de foto, por foto y de las imágenes sintéticas, y comprueba que coinciden con las guardadas.

Los primeros experimentos, anteriores al principal, se ejecutan así desde la carpeta del repositorio, con el entorno activado. Tardan desde unos minutos hasta unos 30, según el método; el de ejemplares es el más lento.

```bash
# la media, Bertalmio y ejemplares sobre 20 fotos y 8 máscaras (los resultados se añaden al CSV)
python src/experimentos.py --imagenes 20 --ancho 256 --salida resultados/experimentos.csv

# comparación con huecos sobre bordes, textura y rayones, con PDF de original y resultados
python src/comparacion_variada.py --fotos 20 --metodos media Bertalmio ejemplares --csv resultados/comparacion_variada_3metodos.csv --pdf resultados/comparacion_variada_3metodos.pdf
```

Los dos scripts se pueden interrumpir y reanudar. Los tiempos dependen del ordenador: los de los resultados se midieron en un MacBook con chip Apple M4 y 16 GB de memoria.

Versiones con las que se ha probado: NumPy 2.5, OpenCV 5.0 y Matplotlib 3.11.

### Reproducir todo, en orden

Desde la capreta del repositorio y con el entorno activado. Los tiempos son aproximados (en un MacBook con chip Apple M4); los experimentos se pueden interrumpir y reanudar. Cada paso deja sus datos en `resultados/` y se comprueba en los cuadernos 07, 08 y 09.

| Orden | Qué | Comando | Tiempo | Resultados |
|---|---|---|---|---|
| 1 | Experimento principal (34 fotos, 8 máscaras, 3 métodos) | `python src/experimento_principal.py --por-tipo 10 --lisas 14` | 1 a 2 h | `resultados/principal/principal.csv` |
| 2 | Resumen y medias por tipo, por foto y gráficas | `python src/resumen_principal.py` y `python src/medias_por_tipo.py` | segundos | `resultados/principal/` |
| 3 | Escenas construidas (borde, línea, repetición) y fotos reales | `python src/escenarios.py --reales` | 10 a 20 min | `resultados/escenarios/` |
| 4 | Medias por escena sintética | `python src/medias_sinteticas.py` | segundos | `resultados/escenarios/` |
| 5 | Huecos grandes (30 fotos) | `python src/huecos_grandes.py --por-tipo 10` | 1,5 a 2,5 h | `resultados/huecos_grandes/` |
| 6 | Bordes curvos y repetición con ruido; veredicto de las hipótesis | `python src/hipotesis_extra.py` y `python src/hipotesis.py` | 10 a 20 min | `resultados/hipotesis/` |
| 7 | Estudio de cada algoritmo (tamaño, forma, contraste y parámetros propios) | `python src/estudio_algoritmos.py --metodos media Bertalmio ejemplares` y, para las figuras de las fotos y las máscaras, `python src/figuras_estudio_a2.py`; para las figuras de la memoria que se dibujan desde los CSV, `python src/figuras_memoria.py` y `python src/figura_ejemplares_cielo.py` | 30 a 60 min | `resultados/estudio_algoritmos/` |
| 8 | Estabilidad del módulo del gradiente de Bertalmio | `python src/estabilidad_bertalmio.py` | segundos | `resultados/estudio_algoritmos/estabilidad_gradiente.md` |
| 9 | Comprobaciones | cuadernos `07_verificacion_experimentos`, `08_estudio_algoritmos` y `09_tablas_y_graficas` | 5 a 15 min | tablas en los propios cuadernos |

Los cuadernos 01 a 06 explican paso a paso cada pieza (máscaras, métricas, la media, Bertalmio, ejemplares y el cronometraje) y se pueden leer o ejecutar en cualquier momento. Los parámetros de cada método (iteraciones, tolerancia, ciclos, paso temporal, tamaño del parche, etc.) son argumentos de sus funciones en `src/`.

### Crea tu propia experimentación

Además de repetir nuestros experimentos, se pueden probar los tres métodos con fotos propias:

1. Copiar fotos **sanas** (`.jpg`, `.jpeg`, `.png`, `.bmp` o `.tif`) en `miExperimentacion/`.
2. Ejecutar `notebooks/10_tu_experimentacion.ipynb` (o `python src/mi_experimentacion.py`).

A cada foto se le aplican al azar 6 máscaras (dos cuadrados, dos círculos y dos arañazos) con semilla, y se mide tiempo, MSE y PSNR. Cada ejecución deja en `miExperimentacion/resultados/<fecha_hora>/` el CSV (con las mismas columnas que `principal.csv`), las medias, las gráficas y una figura por caso. Con la carpeta vacía se muestra un error. Tarda alrededor de un minuto por foto.

## Imágenes

Las imágenes de prueba proceden del conjunto **OpenPhoto Restore** (J. Chin, 2025, licencia CC BY 4.0, fotografías de Unsplash):
<https://huggingface.co/datasets/joshuachin/openphoto-restore-dataset>

Usamos sus imágenes originales, a las que aplicamos nuestras propias máscaras para poder medirr el error, y sus versiones dañadas solo como ejemplos visuales.

En `images/originales/` hay 100 imágenes originales, elegidas al azar del subconjunto de prueba. Cómo se han elegido y su licencia están en [`images/ORIGEN.md`](images/ORIGEN.md). De ese conjunto saldrán las que se usen en los experimentos.

## Qué es original y qué no

- **Todo el código es nuestro.** No partimos de ningún repositorio existente ni hacemos *fork*: los dos algoritmos se programan desde cero.
- **Librerías usadas:** NumPy, OpenCV (para leer, mostrar y operar con imágenes) y Matplotlib. No se usan funciones de *inpainting* ya hechas.
- **Los métodos no son invención nuestra.** Salen de los artículos de la bibliografía. En la documentación se indica, junto a cada cosa, en qué sección, ecuación y página está.
- **Uso de IA:** se declara en la documentación, en el apartado «Uso de IA en este trabajo».

## Estado

Fase 3. Está hecho:

- **Máscaras, métricas y tiempos** (`src/mascaras.py` y `src/metricas.py`, cuadernos 01 y 02).
- **Los tres métodos, con la misma interfaz** (entra la imagen dañada y la máscara; salen la imagen restaurada y el número de iteraciones): la media de los cuatro vecinos (`src/difusion.py`, cuaderno 03), el método de Bertalmio et al. (`src/bertalmio.py`, cuaderno 04) y el de ejemplares, basado en el de Criminisi et al. (`src/ejemplares.py`, cuaderno 05).
- **Experimentos** (cuadernos 06 a 09): experimento principal por tipo de foto, imágenes sintéticas, huecos grandes, estudio de cada algoritmo e hipótesis. Los datos están en `resultados/`.
- **Experimentación propia** con fotos del usuario (cuaderno 10).

Pendiente, en la parte de ejemplares: más formas y tamaños de máscara y revisar el desempate en zonas lisas.

**Lo que se ha visto**, con el MSE y el PSNR sobre el hueco y fotos reducidas a 256 píxeles de ancho: en 34 fotos y 8 máscaras (272 casos), la media gana en 142, Bertalmio en 97 y ejemplares en 33. La media es además la más rápida, y Bertalmio queda con un error medio parecido. Ejemplares tiene más error de media, pero gana por mucho cuando lo que falta se repite o continúa en otra parte de la imagen. El MSE favorece el resultado borroso; el detalle y las cautelas están en la documentación.

**Autores:** el método de ejemplares y su cuaderno, Alejandro Pineda Martín. Difusión, cuadernos de experimentación y la experimentación personalizada, Juan Luis Rodríguez Artiaga.

## Bibliografía

1. M. Bertalmio, G. Sapiro, V. Caselles y C. Ballester, «Image inpainting», *Proceedings of the 27th Annual Conference on Computer Graphics and Interactive Techniques (SIGGRAPH)*, 2000, pp. 417–424. DOI 10.1145/344779.344972.
2. J. Chin, «OpenPhoto Restore Dataset», Hugging Face, 2025, licencia CC BY 4.0.
3. A. Criminisi, P. Pérez y K. Toyama, «Region filling and object removal by exemplar-based image inpainting», *IEEE Transactions on Image Processing*, vol. 13, n.º 9, pp. 1200–1212, 2004.
4. T. Shanmukhaprasanthi, S. M. Rayavarapu, Y. L. Lavanya y G. S. Rao, «A comprehensive study of image inpainting techniques with algorithmic approach», *2023 6th International Conference on Information Systems and Computer Networks (ISCON)*, IEEE, 2023. DOI 10.1109/ISCON57294.2023.10112205.
