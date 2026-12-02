# Medias por tipo de foto (experimento principal)

Medias sobre todos los casos (foto x máscara). «Gana» cuenta los casos con menor MSE del hueco. Las medias del MSE las arrastran los casos de error muy grande; el MSE mediano se da aparte.

| tipo | método | casos | tiempo medio (s) | MSE medio | PSNR medio (dB) | MSE mediano | gana |
|---|---|---:|---:|---:|---:|---:|---:|
| lisa | media | 112 | 0,12 | 167,2 | 33,00 | 53,5 | 54/112 |
| lisa | Bertalmio | 112 | 9,91 | 164,0 | 33,42 | 42,4 | 45/112 |
| lisa | ejemplares | 112 | 4,97 | 310,1 | 30,05 | 95,1 | 13/112 |
| estructura | media | 80 | 0,14 | 952,9 | 20,99 | 588,3 | 40/80 |
| estructura | Bertalmio | 80 | 6,91 | 964,1 | 21,19 | 458,1 | 23/80 |
| estructura | ejemplares | 80 | 3,84 | 1267,5 | 19,81 | 653,0 | 17/80 |
| textura | media | 80 | 0,15 | 1404,6 | 19,34 | 1184,5 | 48/80 |
| textura | Bertalmio | 80 | 8,25 | 1459,6 | 19,29 | 1335,2 | 29/80 |
| textura | ejemplares | 80 | 4,06 | 3122,3 | 15,86 | 2518,0 | 3/80 |
