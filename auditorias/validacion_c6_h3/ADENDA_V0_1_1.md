<!-- coderabbit-ai-generated:v1 -->

# Adenda C6-H3 v0.1.1 — cardinalidad global

**Resultado sintético: PASS para el alcance probado**, pendiente de auditoría de Cris. Se admite K≥1 y se sigue rechazando K=0. La elección entre media y Huber depende del soporte efectivo después de la proyección: soporte 1 o 2 usa media en ambos modos, y Huber se contempla desde soporte 3 únicamente en su modo configurado. El cambio en el motor se limita a la condición de cardinalidad y su mensaje.

## Contrato y alcance de la decisión

[Investigación 6 §2.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md#L135) establece que con K global de 1 no procede ningún híbrido y con K global de 2 bloquea H3. [§3.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md#L255) define la media cuando el **soporte efectivo** es de hasta dos, lo cual por sí solo no modifica esa restricción de K global.

La instrucción expresa de esta corrección amplía el **piloto** para K global de 1 o 2: es una desviación respecto de §2.1, sin modificación de la investigación aprobada. Esta comprobación sintética no acredita conformidad con la restricción global de ese documento; la compatibilidad documental requiere revisión de Cris. Para las configuraciones anteriormente admitidas se conserva el recorrido previo.

## Trazabilidad

- Base y padre de la corrección: [`6c0a187e4c08079dd3d57b9da24f3ad89727fb05`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/6c0a187e4c08079dd3d57b9da24f3ad89727fb05). Rama prevista: `coderabbit/c6-h3-v0-1-1/a1252bd4`. El commit que contiene esta adenda identifica la versión entregada.
- Campaña anterior: [informe v0.1](INFORME.md) y [log original](ejecucion.log), que documentan 13 PASS en el segundo pase y un error inicial de fixture corregido. Esos 13 PASS corresponden al código original y no se suman a la nueva ejecución.
- Resultado de esta corrección: **4 PASS** en las pruebas nuevas y, en ejecución separada, **13 PASS** de regresión; en ambas ejecuciones **0 FAIL, 0 BLOCKED y 0 NOT_EXECUTED**. [Log completo de esta adenda](ejecucion_v0_1_1.log).
- Se modifican el núcleo, el archivo de pruebas y [SHA256SUMS](SHA256SUMS); se añaden esta adenda y su log. El manifiesto actualizado conserva los hashes del informe y log anteriores e incluye los artefactos nuevos. No incluye su propio hash.
- En la prueba anterior de entradas incompatibles, la expectativa de rechazar K=2 contradecía el cambio solicitado y se sustituyó por K=0. Los demás criterios se conservaron; las nuevas pruebas acreditan explícitamente la admisión de K=2.

## Casos nuevos

| Caso | Estado | Comprobación |
| --- | --- | --- |
| `test_single_guide_is_selected_and_returned_for_both_modes` | PASS | K=1, dos canales y dos tramas: selección, peso uno, salida idéntica, sin Huber ni respaldo de proyección, en ambos modos. |
| `test_two_guides_with_one_or_two_active_use_weighted_mean` | PASS | K=2: L con pesos 0.75/0.25 y soporte dos; R con soporte uno. Ambas salidas y pesos se comparan exactamente, en ambos modos; Huber no se invoca. |
| `test_empty_guides_rejected_with_matching_metadata` | PASS | K=0 rechazado con metadatos vacíos coherentes. |
| `test_small_cardinality_still_rejects_wrong_shapes_and_nonfinite` | PASS | Para K=1 y 2 se rechazan dimensiones erróneas y valores no finitos en máscaras o puntajes. |

La regresión separada conserva la comprobación de inicialización por media ponderada y Huber con tres guías; incluye respaldo por candidato no finito, empate de objetivos y empeoramiento inyectado, además de las demás pruebas originales. La inyección controla estados internos desde el arnés y no constituye evidencia de que esas condiciones ocurran naturalmente en una señal real.

## Entorno y reproducción

Ubuntu 26.04.1, Linux x86_64, Python 3.14.4 y NumPy 2.5.5. Desde la raíz del repositorio, con ese entorno preparado:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-s08-venv/bin/python -m unittest -v experimentos.consenso_6.tests.test_h3.GlobalCardinalityTests
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-s08-venv/bin/python -m unittest -v experimentos.consenso_6.tests.test_h3.H3Tests
sha256sum -c auditorias/validacion_c6_h3/SHA256SUMS
```

El entorno `/tmp/c3-s08-venv` es local; otro entorno equivalente necesita las versiones indicadas. Los archivos concretos del pase probado están identificados en el inventario y en el commit de esta corrección.

## Limitaciones

Los resultados solo cubren matrices sintéticas y las rutas de máscaras reales disponibles. Permanecen sin ejecutar la ruta compleja, la variante comparativa de mediana, la derivación de puntajes desde el Mix, la integración y la evaluación perceptual. No se procesaron WAV, audio real, modelos ni MVSEP. **C7: NOT_EXECUTED**.
