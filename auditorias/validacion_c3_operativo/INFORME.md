<!-- coderabbit-ai-generated:v1 -->

# C3 — validación del incremento operativo

Base: `e1aab67e68b0b54d3c3ada84632ef315d4be87bf`, cuyo piloto coincide con `5daa53eb91c7ee3cc91534d7fc48a3336ffa03d9`. Referencias: [I3 aprobada](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md), [C3 v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/60b967e28b6e42237c09b274943320843c0d13e4/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md), [Plan V3.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d772d234b84b3b11d27c29951c42341f1929af29/auditorias/continuidad/PLAN_UNICO_CORRECCION_PILOTO_INVESTIGACION_3_V3_1.md).

## Cambio y compatibilidad

El piloto de la base ya contiene I3-01 a I3-10 e I3-12 para soft gating con máscaras; se conserva esa implementación. Cada rama debe suministrar `tau_config` finito y no negativo. Se valida antes de abrir el Mix, se aplica por separado a perfiles y penalizaciones y se registra por rama; `sum_tol` sigue siendo la guarda operativa. El prior explícito conserva su propia tolerancia. La adición es un cambio deliberado de interfaz: los manifiestos que omitían el campo, antes aceptados con el valor fijo `1e-12`, ahora se rechazan y deben actualizarse explícitamente. No se modifica la investigación.

Se añade una CLI delgada sobre `render_consensus` y una configuración parcial sintética; no se implementan nuevas modalidades DSP.

## Resultado local

Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Comando:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-operativo-venv/bin/python -m unittest -v auditorias.validacion_c3_operativo.test_operativo
```

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:7f76458d5d2fbf01e2c035fbd92bfa43562dac056d46737c3284a5ec265415ef -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a8b531f6337bb188ea1e3b2a9ff3d96d262741e37e10c830a066b760a38e820a -->

**61 pruebas PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED entre las seleccionadas** (seis nuevas y 55 regresiones individualizadas)

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 --><!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:236a28d6159dd8881bfd0a23773adb893c69778c47672b95804693c0f2819424 -->

Las pruebas incluyen subcasos. La primera ejecución tuvo un fallo:

<!-- /coderabbit-ai-generated:v1 --> el rechazo de `tau_config` ausente era correcto pero el diagnóstico no identificaba el campo. Se corrigió el mensaje y el pase final figura en [validacion.log](validacion.log).

- Configuración: valor explícito, ausente, nulo, negativo, booleano, no finito y desbordamiento; borde inclusivo, separación de `sum_tol`, perfiles, penalizaciones y normalización admitida.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:927a3c7f9a1c640085047dbcda7d3ae40cb268ad69c08ab58d7d5fb3b8fac76f -->

- CLI: flujo sintético hasta ambos WAV y reporte, suspensión con solo reporte, error por campo faltante y protección de destino previo. Se ejecutaron simultáneamente projected_real y magnitude_ratio en ramas diferentes; la segunda se contrastó con 5/6 en un bin sintético.

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:6ca2611aa2a4f0380de0615c3603226d9c5dc7dac77cd51531a3bea8dc4fd356 -->

- Regresión: 47 casos históricos seleccionados de configuración, prior, procedencia, colisiones, errores, fallback, orden, métricas y publicación; y los ocho casos de la adenda (K=0/1, identidad, L/R y fallo de escritura). Se repitieron porque atraviesan la configuración global modificada; sus fixtures se adaptan en memoria con `tau_config` de prueba. Los identificadores y oráculos se encuentran en [test_operativo.py](test_operativo.py).

<!-- /coderabbit-ai-generated:v1 -->

Los **48 PASS originales y ocho PASS adicionales** proceden de las campañas anteriores; no se suman a esta ejecución. D06 conserva su FAIL histórico de igualdad de bytes del contenedor RIFF/PEAK, con muestras iguales; no se repitió. La mejora I3-11 de atomicidad de conjunto y la huella semántica permanecen aplazadas. No se ejecutó la suite histórica completa ni CI.

## Reservas

- `tau_config` no tiene valor implícito; `1e-12` en los fixtures es únicamente una entrada de prueba.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a5b142b36b82a47049062aa6bb1c2bf2b5dc368c2aeb68d1cbf0be2f37116c8d -->

- En este incremento no se implementaron Top-M ni DES/Viterbi. La decisión M/K fue ratificada posteriormente por el propietario; véase [D-11](M_K_Y_TAU_CONFIG.md). Esa decisión documental no cambia el resultado de esta validación histórica.

<!-- /coderabbit-ai-generated:v1 -->
- La trazabilidad y alineación dependen de registros: no demuestran alineación acústica. Los umbrales y perfiles no están calibrados.
- Audio real, modelos, MVSEP, evaluación auditiva y C7: `NOT_EXECUTED`. Los resultados sintéticos no autorizan declarar validación perceptual ni aprobación global.
