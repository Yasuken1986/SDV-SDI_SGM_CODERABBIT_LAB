<!-- coderabbit-ai-generated:v1 -->

# C2 — Verificación operativa mínima del ejecutor CLI

Base: `0a0f79d4318bf9c989745980ad21aa25a1b342ab`. Rama: `coderabbit/respond-spanish-greeting/a1252bd4`.

Se añadió cobertura por subproceso a [las pruebas C2](../../experimentos/consenso_2/tests/test_consenso.py). Se separó la escritura de los fixtures de su ejecución para reutilizar los mismos expedientes, manifiestos y WAV sintéticos. Las pruebas invocan el punto de entrada real, sin llamar a `render()` desde el proceso de prueba:

```bash
python -m experimentos.consenso_2.consenso CONFIG DIR_SALIDA --trusted-review-path REGISTRO
```

Se eligió `huber_irls` con `sigma_min=0.025` para el caso válido: cubre en ambos casos el mismo selector, la recepción de un parámetro iterativo y la comunicación del estado general. Las pruebas existentes ya cubren las rutas de mediana, Huber y Tukey. No se detectaron defectos del CLI y no se modificó el motor.

| Caso | Resultado local |
| --- | --- |
| A — ejecución válida | Salida del proceso **0**; genera `SDV.wav`, `SDI.wav` y `report.json`. Informe `PASS_LIMITED`, consenso `C2`, perfil `core5` y cinco guías por rama. Ambos WAV son FLOAT, estéreo, de 77 muestras por canal a 8 kHz. |
| B — `sigma_min=0` solo en SDV | Salida del proceso **2**; informe general y SDV en `BLOCKED`, con diagnóstico `sigma_min`. No se genera `SDV.wav`; SDI queda `PASS_LIMITED` y conserva la geometría esperada. |
| Regresión directa del fixture compartido | Pasa el flujo existente y reproducible de la mediana. |

Comando ejecutado desde la raíz, con Python 3.14.4 del entorno de C2 en Ubuntu 26.04.1:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/c1-first-engine-venv/bin/python -m unittest -v experimentos.consenso_2.tests.test_consenso.TestC2CLI experimentos.consenso_2.tests.test_consenso.TestC2.test_flujo_completo_y_reproducible
```

Resultado: **3/3 pruebas pasaron**, código de salida 0 de unittest. No se repitió la suite completa. El estado `PASS_LIMITED` corresponde al flujo con entradas sintéticas. Audio real, modelos, MVSEP, evaluación perceptual y C7: `NOT_EXECUTED`.
