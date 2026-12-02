# Estabilidad del módulo del gradiente de Bertalmio

1500 pasos de propagación, dt = 0,1, hueco cuadrado de 32 px (resultado de la media como partida). dt·max|beta| es la cantidad que debe ser menor que ~0,5 para que el esquema de limitadores sea estable.

| esquema | valores de la imagen | resultado | max abs(beta) | dt · max abs(beta) |
|---|---|---|---:|---:|
| limitadores de pendiente (código) | 0 a 1 | estable: el hueco queda en [0.143, 0.592] | 0.28 | 0.028 |
| limitadores de pendiente (código) | 0 a 255 | se dispara en el paso 5 | 32868782.97 | 3286878.297 |
| diferencias centrales | 0 a 1 | se dispara en el paso 690 | 14249.24 | 1424.924 |
| diferencias centrales | 0 a 255 | se dispara en el paso 5 | 320134.55 | 32013.455 |

En los casos que se disparan, max abs(beta) incluye los pasos de la divergencia. Con valores de 0 a 255, beta es unas 255 veces mayor desde el principio que con 0 a 1 (0,28 x 255 = 71, es decir, dt·abs(beta) = 7, muy por encima de 0,5), y por eso hace falta trabajar entre 0 y 1.

Prueba de propagación pura (sin los pasos de difusión intercalados del algoritmo completo ni parada por tolerancia): en el algoritmo real las diferencias centrales quizá no se dispararían en una ejecución normal, pero acumularían oscilaciones.
