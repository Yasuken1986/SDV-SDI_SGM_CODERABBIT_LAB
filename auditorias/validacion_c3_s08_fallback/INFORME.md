<!-- coderabbit-ai-generated:v1 -->

# C3 — Validación complementaria S08 y fallback

**Base de producción probada:** `7a3e1dcca87bb4e421f71d754569c8506953889c`, HEAD verificado de `coderabbit/c3-soft-gating/a1252bd4`. Rama de entrega: `coderabbit/c3-s08-fallback/a1252bd4`. El código de producción no cambia. Los hashes identifican el motor, la suite heredada y los archivos de esta campaña.

## S08 — Orden de acumulación en binary64

El [Plan V3.1, S08 de I3-10](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d772d234b84b3b11d27c29951c42341f1929af29/auditorias/continuidad/PLAN_UNICO_CORRECCION_PILOTO_INVESTIGACION_3_V3_1.md#L549-L564) especifica una fixture **local** de reducción. Se probaron las claves `e_decay`, `e_proj`, `e_quad`, con pesos `(1/2, 1/4, 1/4)` y riesgos `(1, 2⁻⁵², 2⁻⁵²)`, primero en ese orden y luego con `e_decay` al final. Se conservaron los IDs de candidatos en orden `A, B, C` y las demás entradas.

| Comprobación | Estado | Evidencia observada |
|---|---|---|
| Reducción local exacta | PASS | La prueba ejecutó las instrucciones de acumulación extraídas del núcleo y usó los pesos ordenados por su propia preparación de configuración. En ambas permutaciones resultó `0x1.0000000000000p-1` (0.5), con igualdad de bytes float64. El control sin orden lexicográfico dio `0x1.0000000000001p-1` (un ULP más). |
| Decisión mediante la API pública con la fixture exacta | PASS | Ambos órdenes produjeron el mismo informe y la misma causa `invalid_indicator` en `instant`, SDV/L, trama 1, banda 1, bins 2 y 3. La huella de configuración coincidió y el SHA-256 de los bytes de los JSON de entrada difirió. Este núcleo no emite un dominante en el informe. |
| Reducción de la fixture exacta en la ruta normal de la API | BLOCKED | [Investigación 3 §3.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L200-L212) exige riesgos individuales en `[0,1)`; el valor exacto `1` detiene la celda antes de acumular. La prueba local no supone acceso a la ruta normal ni cambia la guarda. |

El límite se confirmó por ejecución y cotejo estático del contrato. No se identificó un defecto de producción en el alcance probado. Si se requiere una comprobación de la reducción por la ruta normal, hará falta acordar un oráculo adicional dentro del dominio; no se hizo esa sustitución en esta entrega.

## Fallback — Dos ejecuciones con entradas idénticas

Se reutilizó el [escenario publicado](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7a3e1dcca87bb4e421f71d754569c8506953889c/auditorias/validacion_c3_soft_gating/resultados.json) con un único descriptor NaN en SDV/L, trama 1, banda 1. Se ejecutaron dos llamadas al núcleo. La prueba comparó los tensores y el informe como estructuras, y comparó cada tensor serializado como NPY y el informe en JSON UTF-8 con claves ordenadas y sin valores no finitos, byte a byte. No se excluyeron campos del informe. Los hashes de los bytes iguales están en el JSON de resultados.

El evento `instant / invalid_indicator` se registró exactamente para los bins 2 y 3. Los candidatos instantáneo y suavizado no estaban disponibles (NaN); ambas referencias de traza apuntaron al vector realmente aplicado, `[1/3, 1/3, 1/3]` en binary64, idéntico al prior validado. El candidato interpolado se conserva como etapa separada y puede coincidir numéricamente con ese prior. No se añadieron marcas de tiempo ni rutas a los artefactos comparados; el tiempo de la suite aparece solo en el log de ejecución.

## Ejecución

**11 PASS / 0 FAIL / 0 BLOCKED / 0 NOT_EXECUTED en el runner**: dos pruebas complementarias y nueve regresiones de la suite específica de este núcleo. El `BLOCKED` adicional de la tabla corresponde a un criterio de aceptación de S08, no a una prueba omitida ni fallida del runner. No se agregaron resultados de campañas históricas.

Ubuntu 26.04.1 LTS, Python 3.14.4, NumPy 2.5.5, un hilo OpenBLAS, sin servicios. Ejecución desde la raíz del checkout, en el SHA base con el archivo de pruebas nuevo, identificado por [SHA256SUMS](SHA256SUMS).

```bash
set -o pipefail
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_3 OPENBLAS_NUM_THREADS=1 \
  /tmp/c3-s08-venv/bin/python experimentos/consenso_3/tests/test_s08_fallback.py auditorias/validacion_c3_s08_fallback/resultados.json \
  2>&1 | tee auditorias/validacion_c3_s08_fallback/ejecucion.log
sha256sum -c auditorias/validacion_c3_s08_fallback/SHA256SUMS
```

[Log íntegro](ejecucion.log) · [Resultados por prueba y evidencia](resultados.json). Las campañas anteriores, C3-K5, WAV, audio, modelos, MVSEP y C7 permanecen **NOT_EXECUTED en esta entrega**. No hubo integración ni cambio del diseño. Pendiente de auditoría de Cris y aprobación del propietario.
