<!-- coderabbit-ai-generated:v1 -->

# Auditoría de alcance sintético C5

Base auditada y padre directo: `2c07f9238ec7459c4c85ac54a835ba0f3f4b9069`. Rama `coderabbit/c5-alcance-sintetico/a1252bd4`. Resultado de la corrección: PASS_LIMITED en el entorno sintético; pendiente de nueva auditoría de Cris.

## Barrera y límite de confianza

Cada descriptor requiere `synthetic_provenance` con generador `c5_tones_v1`, receta y SHA-256 del WAV. Cada guía añade el SHA-256 del Mix, rama, ID de guía, trabajo y modelo. La familia del modelo debe ser `synthetic`; la admisión documental previa verifica esa identidad contra sus respaldos y revisiones. La barrera coteja las muestras decodificadas del mismo archivo verificado por SHA-256 contra una regeneración local exacta; modificar únicamente una etiqueta o actualizar todos los hashes tras sustituir audio no basta.

El generador es cerrado: Mix de tonos discretos (o silencio), guías obtenidas de los tonos por un divisor fijo por rama y posición de manifiesto. Se permiten dos a cuatro guías por rama, con variantes de perturbación unicanal para regresión. El alcance se acredita solo si pasan todos los archivos, incluidas guías con peso cero. Recetas desconocidas y otros expedientes sintéticos requieren una ampliación explícita del generador. La verificación demuestra equivalencia exacta a la receta, no autentica la historia de un archivo idéntico ni constituye detección general de audio real.

La barrera falla en admisión con `synthetic_scope_rejected`, activo y motivo; el alcance sigue `unverified`. Se publica solo el informe de fallo. Continúan las comprobaciones previas de integridad, geometría y revisión. No se modificaron el certificador, su contrato, el núcleo ni las fórmulas, parámetros y tolerancias de DSP.

## Evidencia

| Prueba | Resultado |
|---|---|
| Nominal repetida | PASS: mismo reporte entre ejecuciones y WAV idénticos byte a byte; frente al padre, iguales hashes, diagnósticos y resultados, con un único campo nuevo de procedencia |
| Mix sin prueba | PASS: rechazo explícito |
| Guía inactiva sin prueba | PASS: rechazo explícito con peso cero |
| Declaraciones reales o mixtas | PASS: rechaza generador del Mix y familia de una guía |
| Desconocida o incompleta | PASS: rechaza receta desconocida y ausencia de ID de trabajo |
| Mezcla de expedientes | PASS: rechaza prueba de guía vinculada a otro Mix |
| Prueba falsa con hashes coherentes | PASS: una sola muestra alterada en guía inactiva se rechaza aunque se actualicen los respaldos |
| Regresiones focalizadas | 3 PASS: nominal y consistencia, Mix silencioso e independencia por canal y rama |

**10 PASS, 0 FAIL, 0 BLOCKED en pruebas seleccionadas.** Los 8 escenarios de rechazo esperado dejaron cero visitas, sin llamadas a STFT, certificador ni exportador y sin WAV parciales. Se usaron únicamente fixtures: las declaraciones reales son simuladas. La suite histórica completa y N01–N16 quedan NOT_EXECUTED. C7: NOT_EXECUTED.

Python 3.14.4, NumPy 2.5.5, soundfile 0.14.0, gmpy2 2.2.2, Ubuntu 26.04.1. Desde la raíz, en el entorno del informe integral:

```bash
PYTHONPATH=experimentos/consenso_1/tests PYTHONDONTWRITEBYTECODE=1 /tmp/c1-avg-integ-venv/bin/python -u -m unittest -v experimentos.consenso_5.tests.test_alcance_sintetico experimentos.consenso_5.tests.test_sintesis.Campaign.test_repeat_and_consistency experimentos.consenso_5.tests.test_sintesis.Campaign.test_silent_mix experimentos.consenso_5.tests.test_sintesis.Campaign.test_isolation
sha256sum -c auditorias/validacion_c5_alcance/SHA256SUMS
```

[Log íntegro](ejecucion.log) · [Diagnósticos](diagnosticos.json) · [SHA256SUMS](SHA256SUMS) · [Salida del verificador](verificacion_sha256.log) · [Parche de código y pruebas](alcance.patch), aplicable con `git apply` sobre la base auditada.
