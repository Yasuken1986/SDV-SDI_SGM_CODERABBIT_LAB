<!-- coderabbit-ai-generated:v1 -->

# C2 — Evaluación mínima de viabilidad de Weiszfeld

**Dictamen: SIN VENTAJA DEMOSTRABLE.** La mediana geométrica cambia el resultado en el fixture obligatorio, pero en el único caso con referencia conocida presenta mayor error que la mediana ordinaria, Huber y Tukey. No se recomienda incorporar la variante a C2 con esta evidencia.

## Método y alcance

Base del laboratorio: `d482ae064138fe2de2ab75acc67df48f4124efa2`. Cada evaluación considera exactamente dos bins de una sola máscara, dentro de un canal y una rama. No comparte datos entre canales o ramas ni define un esquema global de ventanas. La comparación escalar calcula la mediana por coordenada y usa los agregadores Huber y Tukey existentes, sin ejecutar sus motores.

Se minimiza la suma de distancias euclídeas con Weiszfeld modificado. Cuando un iterado coincide con una observación se comprueba la condición de subgradiente y se corrige el paso si aún no es óptimo. Se exige una distancia al cero del subgradiente de como máximo `1e-12`; el límite de 10 000 iteraciones y la detección de estancamiento no certifican convergencia. Las actualizaciones son combinaciones convexas de puntos acotados, con recorte por seguridad numérica.

El [diseño C2 v0.4, §9.3](../continuidad/DISEÑO_OPERATIVO_CONSENSO_2_V0_4.md) describe la ruta regularizada para coeficientes STFT complejos. Esta evaluación usa dos bins reales de máscara y no introduce regularización del objetivo; por ello no valida aquella ruta ni fija sus parámetros.

## Fixture discriminante obligatorio

Observaciones: `[(0.1,0.1), (0.9,0.1), (0.1,0.9), (0.9,0.9), (0.6,0.2)]`.

| Método | Estimación | Suma de distancias a las cinco observaciones |
| --- | --- | ---: |
| Mediana coordenada a coordenada | (0.60000000, 0.20000000) | 2.44793955 |
| Weiszfeld | (0.58856969, 0.24981299) | 2.44193699 |

Diferencia Weiszfeld − mediana: `(-0.01143031, +0.04981299)`, norma L2 `0.05110759`. Con inicio en la mediana marginal, que coincide con la quinta observación, Weiszfeld convergió en 146 iteraciones (residuo `8.55e-13`). Con inicio en la media y tolerancia `1e-13` convergió en 162 iteraciones (residuo `8.49e-14`); las dos soluciones distan `2.14e-13`. Esta comprobación de estabilidad se limita al fixture y a los dos arranques. Reducir el objetivo geométrico propio no demuestra una mejora frente a una referencia musical.

## Único caso de utilidad con referencia conocida

Referencia: `(0.45, 0.55)`. Se modelan cuatro desviaciones compartidas entre bins, de `−0.10, −0.05, +0.05, +0.10`, y una sobreestimación localizada de `+0.20` en el primer bin de la quinta guía. Es un modelo simple de sesgo común y error localizado; no se ajustaron los datos ni se hizo un barrido de parámetros para favorecer un método. Huber y Tukey usan los parámetros vigentes y el mismo piso experimental `sigma_min=0.025`. El criterio común es error L2 respecto a la referencia.

| Método | Estimación | Error L2 |
| --- | --- | ---: |
| Mediana ordinaria | (0.500000, 0.550000) | 0.050000 |
| Huber IRLS | (0.490000, 0.550000) | 0.040000 |
| Tukey Biweight | (0.489240, 0.550000) | 0.039240 |
| Weiszfeld | (0.500473, 0.597810) | 0.069522 |

Weiszfeld convergió en 513 iteraciones (residuo `9.72e-13`). En este caso, ajustar ambos bins conjuntamente desplazó también el segundo bin hacia arriba; los tres métodos univariados conservaron allí la referencia. Un único caso no demuestra inferioridad general ni permite calibrar el costo operativo o inferir calidad perceptual. Se detiene la evaluación sin agregar más escenarios.

## Reproducción

Desde la raíz del repositorio, con Python 3.14.4 y NumPy 2.5.5 en el entorno local de C2:

```bash
python -m auditorias.viabilidad_c2_weiszfeld.evaluar
python -m unittest auditorias.viabilidad_c2_weiszfeld.test_evaluar -v
```

Resultado local: **2/2 pruebas sintéticas**. Ningún motor existente fue modificado ni ejecutado. Canciones, WAV, audio real, modelos, MVSEP, evaluación perceptual y C7: `NOT_EXECUTED`. No hubo integración en la rama principal.
