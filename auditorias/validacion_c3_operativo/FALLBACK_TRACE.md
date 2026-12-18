<!-- coderabbit-ai-generated:v1 -->

# C3 — trazabilidad de los fallbacks del soft gating

Candidato y padre directo del parche: `ef365a137496e9e6b57fb891d2a814843ce5d932`. Base declarada del incremento anterior: `e1aab67e68b0b54d3c3ada84632ef315d4be87bf`. Rama: `coderabbit/c3-operativo/a1252bd4`.

## Defecto y corrección

La traza aceptaba un argumento ambiguo `weights` y lo indexaba por bin. Con una matriz de dos bandas, el candidato reproducía `IndexError: index 47 is out of bounds for axis 1 with size 2`. Los tres fallbacks probados por síntesis ya recibían pesos por bin en el candidato y pasaron también allí; el error se reprodujo al entregar la matriz de bandas al método directamente.

Ahora la traza exige forma `[modelos admitidos, bins]` y rechaza una matriz de bandas antes de emitir eventos. La síntesis pasa a la traza la misma matriz que multiplica por las máscaras, una vez sustituidos los bins de las bandas fallidas por `prior_bins`. Los eventos de interpolación solo cubren bins marcados como inválidos; los eventos de banda identifican la banda y cada bin donde se aplicó el prior interpolado. El orden de modelos, las referencias a vectores, el esquema y la deduplicación se conservan.

## Validación

**7 PASS · 0 FAIL · 0 BLOCKED · 0 NOT_EXECUTED en la selección final.** Cuatro pruebas nuevas y tres regresiones: C01 (traza y fallback previo), D02 (determinismo de muestras e informe), AD-C1 (independencia L/R). En la base, las cuatro pruebas nuevas dieron tres PASS y un FAIL por el IndexError reproducido. De las 61 pruebas previas, las otras 58 no se repitieron; se conserva su evidencia histórica con alcance al candidato. El ejemplo del README y la configuración no cambiaron, por lo que no se repitió el procedimiento.

Desde la raíz, con las dependencias del motor instaladas:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v \
  auditorias.validacion_c3_operativo.test_fallback_trace \
  auditorias.validacion_c3_operativo.test_operativo.TestRegression.test_C01 \
  auditorias.validacion_c3_operativo.test_operativo.TestRegression.test_D02 \
  auditorias.validacion_c3_operativo.test_operativo.TestRegression.test_AD_C1
```

[Log completo](fallback_trace.log). Cada guarda recibe un valor no finito inyectado en su etapa; el motor toma la decisión y registra la causa. Las pruebas usan 2.049 bins y dos bandas. Comparan cada vector registrado con el operando del producto de síntesis mediante igualdad exacta, y con el prior interpolado calculado de forma independiente. También comprueban coordenadas, SHA de configuración y deduplicación.

| Causa | Etapa | Bins verificados |
| --- | --- | --- |
| `invalid_softmax` | `decision` | 47–2048 |
| `invalid_smoothed_weights` | `smoothing` | 47–2048 |
| `invalid_interpolated_weights` | `interpolation` | 128 |

Las tres líneas `EVIDENCIA` muestran SDV/L, trama 0, banda 1, bin 128, con `registered = applied = [0.2755810657596372, 0.4616284013605442, 0.2627905328798186]`. Ese vector difiere del prior de banda `[0.5, 0.125, 0.375]`.

Pendiente: auditoría independiente de Cris. No se modificaron ecuaciones, modos de máscara, política de tolerancias ni la investigación. Audio real, modelos, MVSEP, evaluación auditiva y C7: `NOT_EXECUTED`.
