<!-- coderabbit-ai-generated:v1 -->

# C3 — comprobación sintética de consistencia STFT (D-08)

**Dictamen limitado: comprobación sintética completada; no se identificó un defecto concreto de WOLA.** El espectro modificado variable no se conserva exactamente al reconstruir y reanalizar. Para las señales y máscaras estudiadas, la evidencia es compatible con la inconsistencia esperada de una STFT modificada, no demuestra por sí sola un error de implementación. Se recomienda documentar y medir el residuo; el criterio de aceptación y el estado documental de D-08 siguen sujetos a decisión técnica. No se propone modificar el motor con esta evidencia.

Base `881a67fbfcc7db624b59bfafdd040d7f8922c494`, rama `coderabbit/c3-operativo/a1252bd4`. El [diseño C3 v0.2, §9.4](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/60b967e28b6e42237c09b274943320843c0d13e4/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md) mantiene D-08 abierto y distingue ambas verificaciones. Esta comprobación no modifica esa decisión ni cierra C3.

## Implementación examinada

En [`consenso_inv3.py`](../../../experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py), `_synthesize` calcula `retained = X * (1 - removal)`. La comprobación `identity.push(x)` y el límite de error se aplican a **X, la STFT original del Mix**, antes de la exportación. No reanalizan `retained` ni miden su consistencia. El resultado modificado se sintetiza aparte con `OLA` y se escribe como WAV float32.

[`motor_base.py`](../../../experimentos/v2_evaluaciones/elis/motor/motor_base.py) aplica `rfft` sin normalización directa a cada trama con ventana Hann periódica; la fase corresponde al origen de la ventana extraída, sin rotación adicional. `irfft` aporta la normalización inversa. La misma ventana en síntesis y la división por la suma de sus cuadrados implementan WOLA. La primera trama comienza en `−2048`; el relleno fuera de la señal es cero. Se procesan canales separados y bloques de hasta 32 tramas. La guarda de cobertura rechaza denominadores `≤ 1e-12`.

## Diseño y métricas

Para A–C se generaron señales estéreo diferentes, sin aleatoriedad, con transitorios y bordes no nulos: **48.173 muestras por canal**, 44.100 Hz, `n_fft=4096`, `hop=1024`, 50 tramas y 2049 bins rFFT. La primera ventana cubre `[-2048, 2048)` y la última `[48128, 52224)`; esta última incluye 4051 muestras de relleno a la derecha. Hay 44 tramas interiores y seis que cruzan un borde. La longitud no es múltiplo del salto y se cruza el límite de bloques. El mínimo observado de la suma de ventanas al cuadrado en el soporte real fue **1,25**; todas las salidas tuvieron longitud exacta.

- **A:** espectro original.
- **B:** espectro multiplicado por la constante `0,37`.
- **C:** máscara en `[0,15; 0,85]` que varía con frecuencia, trama y canal: `0.5 + 0.35*cos(2*pi*bin/241 + 0.37*trama + 0.31*canal)`.
- **D:** se aísla cada canal en A–C y se comprueba que su salida es idéntica a la obtenida con ambos canales; el canal silenciado queda exactamente cero.
- **E:** se repite toda la comprobación en el mismo entorno y se exige igualdad exacta de hashes y métricas. Adicionalmente se captura la STFT retenida que el soft gating de C3 entrega realmente a WOLA, con el fixture de procedencia existente y perfiles y penalización activos; se comprueba su exportación contra una WOLA calculada independientemente.

El lector en memoria usa `_read_span`, `stft`, `_CoverageOLA` y `_FloatWriter` del piloto. Se conserva el resultado float64 antes del escritor y el float32 después de él; el caso del motor adaptativo se compara tras exportación WAV. Para cada canal, el **máximo** es `max(abs(S_reanalizada − S_objetivo))`, el **RMS** es la raíz de la media de `abs(diferencia)^2`, y el **relativo** es `norma_L2(diferencia)/norma_L2(S_objetivo)` sin piso. Los bins rFFT se cuentan con el mismo peso; las magnitudes espectrales usan la FFT sin normalizar. El JSON incluye también métricas temporales, resultados interiores y de borde, cobertura, hashes y diagnósticos.

La comparación de WOLA con la suma independiente utiliza `atol=2e-15` en muestras float64 para este cálculo; la reconstrucción original y la segunda síntesis del espectro reanalizado utilizan `1e-12` en amplitud, coherente con la guarda existente para el Mix en este fixture. La comprobación relativa `1e-12` para A y B es una tolerancia numérica de esta prueba, no un umbral contractual o perceptual de C3. El WAV adaptativo float32 se compara con WOLA independiente con `atol=3e-8`. No se impone un umbral de aceptación al residuo variable.

## Resultados

Errores de consistencia **antes de convertir a float32**:

| Caso y canal | Máximo absoluto espectral | RMS espectral | Error relativo L2 |
| --- | ---: | ---: | ---: |
| Original L | 2,95e-14 | 1,66e-15 | 3,21e-16 |
| Original R | 2,93e-14 | 1,20e-15 | 3,20e-16 |
| Constante L | 1,48e-14 | 6,84e-16 | 3,56e-16 |
| Constante R | 9,81e-15 | 5,01e-16 | 3,62e-16 |
| Variable L | 10,1249 | 0,27391 | 0,09916 |
| Variable R | 6,54735 | 0,19103 | 0,09357 |

La máscara variable genera un residuo relativo mayor que la referencia numérica, tanto en tramas interiores (L `0,10022`, R `0,09536`) como en tramas con borde (L `0,09006`, R `0,07358`). La conversión float32 por sí sola produce para la máscara variable un error temporal relativo de aproximadamente `2,56e-8` L y `2,54e-8` R; su reanálisis conserva prácticamente el mismo residuo relativo mostrado. Para la máscara constante, el residuo relativo después de float32 es `2,61e-8` L y `2,46e-8` R. En el original, la señal de entrada ya era float32 y el redondeo recupera esas muestras exactamente en esta ejecución.

Para el espectro **realmente retenido por C3** en el fixture adaptativo SDV de 4096 muestras y seis tramas, el residuo relativo tras exportación fue `0,08941` L y `0,16639` R. Los diagnósticos muestran pesos no uniformes y cero fallbacks; el WAV coincide con la WOLA independiente con error máximo `7,45e-9` en cada canal. Esto es una observación de ese fixture, no una cota para otras señales. En A–C, reanalizar y sintetizar por segunda vez cambió las muestras float64 menos de `1,4e-16`; esto respalda la explicación como proyección de un espectro modificado sobre una representación realizable con la cobertura y el recorte del piloto.

La prueba pasó las aserciones de referencia, cobertura, oráculo WOLA, independencia L/R y repetición exacta. Su veredicto **PASS** se refiere a la ejecución y a esas comprobaciones, no a una tolerancia contractual de calidad del espectro modificado. Hash SHA-256 de las muestras de entrada float32 little-endian: `e69a3a2110adf78092c2edfed1f225490443bd304d14808d0b8c33986de65f21`. Los hashes de máscaras, STFT objetivo, señales y reanálisis se detallan en [resultados.json](resultados.json); el [log](ejecucion.log) conserva la ejecución.

## Reproducción

Ubuntu 26.04.1; Python 3.14.4; NumPy 2.5.5; SoundFile 0.14.0; libsndfile 1.2.2. Desde la raíz, tras preparar un entorno virtual con `experimentos/v2_evaluaciones/elis/motor/requirements.txt`:

```bash
set -o pipefail
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /tmp/c3-operativo-venv/bin/python \
  auditorias/validacion_c3_operativo/d08_consistency/verificar_d08.py \
  --output auditorias/validacion_c3_operativo/d08_consistency/resultados.json \
  2>&1 | tee auditorias/validacion_c3_operativo/d08_consistency/ejecucion.log
```

Código de salida 0. La ruta del intérprete puede sustituirse por la del entorno preparado. La repetición exacta se exige dentro del mismo entorno, no entre bibliotecas o plataformas distintas. No se repitieron campañas históricas ni CI.

## Alcance y límites

El roundtrip del original y de una ganancia constante es numéricamente preciso en estos casos; la máscara variable y el caso adaptativo producen espectros objetivo que no coinciden exactamente con el reanálisis. La magnitud del residuo depende de la señal, máscara, ventana, salto y bordes; no demuestra audibilidad, calidad musical ni un fallo general del algoritmo. No se ha establecido una tolerancia aceptable para el residuo ni se ha evaluado audio real. No se modificaron motores o contratos; modelos, MVSEP, audio real, evaluación perceptual y **C7: `NOT_EXECUTED`**.
