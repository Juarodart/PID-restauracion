# Medias por escena de las imágenes sintéticas

Cada escena tiene 12 casos (3 tamaños de hueco x 4 variantes). Media de cada medida; «gana» cuenta los casos con menor MSE. Con MSE 0 el PSNR es infinito y no entra en la media (inf si todos lo son); donde el MSE es casi 0 en los tres métodos (degradado) las victorias no significan una diferencia real.

| medida | degradado | cielo con grano | montaña recta | cresta ondulada | hilo fino | césped en bloques | césped aleatorio | rayas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MSE medio · media | 0,3 | 10,1 | 1003,0 | 1020,4 | 1748,7 | 518,9 | 55,4 | 1286,7 |
| MSE medio · Bertalmio | 0,3 | 9,9 | 682,2 | 642,5 | 2150,2 | 506,1 | 57,1 | 1318,5 |
| MSE medio · ejemplares | 0,0 | 19,3 | 206,0 | 1201,8 | 295,4 | 0,0 | 109,8 | 0,0 |
| PSNR medio (dB) · media | 54,3 | 38,1 | 18,1 | 18,1 | 16,0 | 21,0 | 30,7 | 17,0 |
| PSNR medio (dB) · Bertalmio | 54,3 | 38,2 | 19,9 | 20,8 | 15,2 | 21,1 | 30,6 | 16,9 |
| PSNR medio (dB) · ejemplares | 70,5 | 35,3 | 32,1 | 18,7 | 24,0 | inf | 27,7 | inf |
| tiempo medio (s) · media | 0,03 | 0,03 | 0,07 | 0,07 | 0,04 | 0,03 | 0,01 | 0,04 |
| tiempo medio (s) · Bertalmio | 0,14 | 0,93 | 2,39 | 2,38 | 2,01 | 2,16 | 1,83 | 2,07 |
| tiempo medio (s) · ejemplares | 2,51 | 2,35 | 2,37 | 2,32 | 2,42 | 2,20 | 2,38 | 2,26 |
| gana · media | 0/12 | 1/12 | 0/12 | 0/12 | 0/12 | 0/12 | 10/12 | 0/12 |
| gana · Bertalmio | 0/12 | 11/12 | 1/12 | 9/12 | 0/12 | 0/12 | 2/12 | 0/12 |
| gana · ejemplares | 12/12 | 0/12 | 11/12 | 3/12 | 12/12 | 12/12 | 0/12 | 12/12 |
