<!-- coderabbit-ai-generated:v1 -->

# C2 — Tukey Biweight experimental v0.1

Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`. Rama: `coderabbit/respond-spanish-greeting/a1252bd4`. Base exacta: `8d71b60a188f0554881ec4c01c729e7b691c4a56`. Pendiente de auditoría independiente de Cris.

## Implementación

`robust_method: tukey_biweight` activa la variante en `mask_stft / projected_real`. Requiere `sigma_min` finito y estrictamente positivo y rechaza claves no admitidas. Se conserva la admisión Core-5, el procesamiento por canal y rama, la STFT de C1 y la derivación mediante el complemento de la máscara proyectada aplicado al espectro del Mix Original. La mediana y Huber conservan sus rutas de cálculo.

Cada bin inicializa en la mediana de las cinco máscaras y fija la escala en `max(1.4826 × MAD, sigma_min)`. Los priors son uniformes, `c = 4.685`, con un máximo de 10 iteraciones. Se asigna peso cero desde el umbral inclusive, se detiene si el cambio absoluto es inferior a `1e-5` y se conserva la mediana si el denominador es no finito o inferior a `1e-12`, o si el candidato no es finito. Agotar las iteraciones solo permite conservar el candidato si reduce estrictamente el objetivo respecto a la mediana con la misma escala fija y los mismos priors. Internamente se compara una forma expandida y escalada por un factor positivo común por bin para evitar cancelación y desbordamiento. La salida permanece en `[0,1]`. La identificación pública y las comparaciones de parada y denominador siguen los nombres y bordes del encargo v0.1.

`report.json` registra parámetros efectivos y contadores por L/R. Cada bin corresponde exactamente a una de cuatro categorías: `converged`, `irls_non_converged`, `irls_fallback_zero_weight` (incluye denominador inválido o por debajo de la guarda) o `irls_fallback_non_finite`. `non_converged_kept_candidate` es un subconjunto de `irls_non_converged`. `mad_zero` y `sigma_floor_applied` son diagnósticos independientes.

## Ejecución local

| Suite | PASS | FAIL | BLOCKED | NOT_EXECUTED |
| --- | ---: | ---: | ---: | ---: |
| C2, 7 pruebas nuevas y 17 regresiones de mediana y Huber | 24 | 0 | 0 | 0 |
| C1, suite actual | 22 | 0 | 0 | 0 |
| Total de pruebas seleccionadas | 46 | 0 | 0 | 0 |

Entorno: Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Sin servicios externos. Desde la raíz del repositorio y con esas dependencias instaladas:

```bash
set -o pipefail
PYTHONDONTWRITEBYTECODE=1 /tmp/c1-first-engine-venv/bin/python -m unittest discover -s experimentos/consenso_2/tests -v 2>&1 | tee /tmp/c2-tukey.log
PYTHONDONTWRITEBYTECODE=1 /tmp/c1-first-engine-venv/bin/python -m unittest discover -s experimentos/consenso_1/tests -v 2>&1 | tee /tmp/c1-tukey-regresion.log
```

Sustituir la ruta del intérprete por la del entorno local equivalente. Ambos comandos terminaron con código 0. Los logs completos enumeran cada método de [C2](ejecucion_c2.log) y [C1](regresion_c1.log). Los estados `BLOCKED` esperados del motor ante entradas inválidas cuentan como pruebas `PASS` si coinciden con el oráculo. El `PASS_LIMITED` del motor en los casos positivos se refiere a expedientes sintéticos. El agente no ejecutó CI ni repitió la campaña histórica de 34 pruebas de C1.

## Evidencia y límites

- El oráculo escalar verifica atenuación, rechazo por peso cero, el piso con MAD cero y que Tukey cambie materialmente el resultado frente a la mediana en datos adecuados.
- Las inyecciones verifican el manejo defensivo de pesos nulos, denominadores inválidos, iterados no finitos y un empate exacto de objetivo. En una inicialización normal la mediana tiene al menos una guía con residuo cero; el caso de todos los pesos nulos no se presenta como un evento observado en las máscaras válidas.
- La integración con cinco guías espectralmente distintas compara las muestras WAV exportadas con DFT directa, proyección y recorte por bin, oráculo escalar, complemento y síntesis independientes. Tolerancia absoluta de muestras: `1e-7`; la repetición conserva las muestras de forma exacta en este entorno. No se exige identidad binaria del contenedor WAV.
- La perturbación de un canal no cambia el otro ni la rama independiente. La cobertura incluye COLA/NOLA, round-trip y geometría estéreo; un fallo de NOLA bloquea la rama afectada y conserva la salida de la otra.
- El objetivo es no convexo. Ni la convergencia ni el fallback garantizan un óptimo global. El peso cero puede eliminar detalle legítimo que solo conserve una minoría. Los resultados no acreditan calidad musical ni seleccionan un método ganador.

Audio real, MVSEP, descarga o ejecución de modelos, evaluación auditiva y C7: `NOT_EXECUTED`.
