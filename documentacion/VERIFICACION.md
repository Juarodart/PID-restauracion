# Verificación de la memoria contra los datos

Cada tabla de la memoria se ha comprobado cifra a cifra contra los CSV de `resultados/` (medianas, medias y recuentos recalculados desde los datos, con el redondeo que muestra la tabla).

| Tabla de la memoria | Datos |
|---|---|
| Huecos grandes (`tab:grandes`) | `resultados/huecos_grandes/huecos_grandes.csv` |
| Tamaño del hueco, forma, contraste (`tab:tam`, `tab:forma`, `tab:cborde`, `tab:clinea`) | `resultados/estudio_algoritmos/{media,Bertalmio,ejemplares}.csv` |
| Estudios propios de la media, Bertalmio y ejemplares (`tab:iter`, `tab:tol`, `tab:inicio`, `tab:dt`, `tab:difusion`, `tab:parche`) | `resultados/estudio_algoritmos/*.csv` |
| Experimento principal (`tab:tipo`, `tab:mascara`, `tab:medias`) | `resultados/principal/principal.csv` |
| Escenas sintéticas y fotos reales por zona (`tab:escenarios`, `tab:escenarios-reales`) | `resultados/escenarios/escenarios.csv` y `reales.csv` |
| Bordes curvos y repetición con ruido (`tab:curvatura`, `tab:ruido`) | `resultados/hipotesis/curvatura.csv` y `repeticion_ruido.csv` |
| Tiempos y exponentes, y contrastes de signos de las hipótesis (`tab:tiempo-exponentes`, `tab:hipotesis`) | `resultados/hipotesis/hipotesis.md` |
| Cronometraje (`tab:crono-hueco`, `tab:crono-imagen`) | `resultados/cronometraje.csv` |
| Primer experimento con la media (`tab:tamanos`) | salida de `notebooks/03_difusion_simple.ipynb` |
| Ciclos de Bertalmio sobre 160 casos | `resultados/ciclos_bertalmio.csv` y `resultados/experimentos.csv` |
| Casos variados y controles (`tab:variados`, `tab:control`, `tab:tres-principal`) | `resultados/comparacion_variada*.csv`, `resultados/control_*.csv` y `resultados/experimentos.csv` |

Las cifras de la prosa que no están en una tabla (los 240 casos variados, las proporciones, el ejemplo del cielo, etc.) se han recalculado también desde esos CSV. Los valores 142, 97 y 33 victorias de 272 salen de `resultados/principal/principal.csv` y los recalcula `notebooks/09_tablas_y_graficas.ipynb`.

Las figuras y su origen, en `figuras/FUENTES.md`.
