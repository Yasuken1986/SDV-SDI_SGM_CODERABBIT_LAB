<!-- coderabbit-ai-generated:v1 -->

# C456: publicación WAV de C4 sin hardlink

**Base y padre directo:** `74d9e7b8d8f3de526c05caf17ec1dd0817718272`. Rama: `coderabbit/c456-c4-wav-termux/a1252bd4`. Este informe se fija al commit que lo contiene; el SHA se identifica con `git rev-parse HEAD` al abrir ese commit.

## Cambio y garantías

Los tres fallos reportados por Will en Python 3.14.6 de Termux procedían de `run_reviewed → _c4_branch → render_admitted_branch → write_verified → Path.hardlink_to`. El diagnóstico anterior reprodujo los tres fallos en Linux al deshabilitar ese método. El nuevo exportador emplea la misma primitiva `renameat2(RENAME_NOREPLACE)` que el proyecto ya utiliza, conservando el uso autónomo de C4. Crea el temporal exclusivo en el directorio abierto, lee y verifica el WAV antes de cerrar el temporal y lo publica en una sola operación con ambos nombres relativos al mismo descriptor. Una colisión se comunica como EEXIST: el destino previo conserva sus bytes. Si falta la primitiva o el sistema de archivos la rechaza, la operación falla sin copia ni reemplazo alternativo. Se retira el temporal no publicado y se cierra el descriptor. No se añade una garantía de durabilidad frente a cortes de energía.

El único archivo productivo modificado es `experimentos/consenso_4/consenso.py`, con el cambio dentro de `write_verified` y sus imports. El encabezado, contenido PCM IEEE Float64, verificación, SHA-256 y operaciones DSP permanecen iguales. La campaña original y el requisito `gmpy2==2.2.2` se conservan.

## Validación reproducible

Linux Ubuntu 26.04.1 x86_64, kernel 6.18.67, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 (libsndfile 1.2.2), gmpy2 2.2.2. Desde la raíz, en un entorno con las dependencias fijadas en los requirements de C4 y del certificador C5:

```sh
python -I -B auditorias/integracion_c1_c6/c456_c4_wav_termux/validar.py
PYTHONPATH="$PWD/experimentos/consenso_4:$PWD/experimentos/consenso_4/tests" python -B -m unittest -v test_consenso.Execution.test_success_reproducible test_consenso.Execution.test_write_failure_isolated
(cd auditorias/integracion_c1_c6/c456_c4_wav_termux && sha256sum -c SHA256SUMS)
```

El validador utiliza el runner intacto, que extrae `5633ffbea8ed20a992a0db51ad44d451dea225d9` (árbol `864b16cc21221a5ce5fe5b966b4b8b4f6024c615`), y superpone solo el módulo corregido en el temporal. Durante los 13 casos impide usar `Path.hardlink_to`. Las mediciones WAV que registra la campaña coincidieron con las de la corrida anterior de Linux.

### Primitiva y C4 autónomo

| Prueba | Resultado Linux |
| --- | --- |
| Visibilidad solo después de verificación, lectura y geometría | PASS |
| Colisión: destino y SHA-256 preservados, temporal retirado | PASS |
| Fallo de lectura intermedio: limpieza del temporal | PASS |
| Primitiva ausente: rechazo seguro sin archivos | PASS |
| Directorio renombrado durante la verificación: el descriptor conserva el anclaje | PASS |
| Regresión C4: publicación reproducible | PASS |
| Regresión C4: fallo de escritura aislado a su rama | PASS |

### Campaña de 13 casos

| Caso | Resultado Linux |
| --- | --- |
| `test_dependency_negative` | PASS |
| `test_authorization_is_per_call_and_does_not_override_admission` | PASS |
| `test_c4_admission_distinct_then_real_interface_on_artificial_data` | PASS |
| `test_c6_default_policy_does_not_dispatch` | PASS |
| `test_c6_explicit_h3_reuses_scores_and_exports_without_cross_talk` | PASS |
| `test_rejected_guide_only_leaves_other_valid_branch` | PASS |
| `test_c5_repeat_and_verify_exports` | PASS |
| `test_c5_channel_and_branch_isolation` | PASS |
| `test_c5_certified_dispatch_and_native_atomic_collision` | PASS |
| `test_c5_selector_refuses_inactive_unproved_guide_before_cells` | PASS |
| `test_c5_second_writer_abort` | PASS |
| `test_reviewed_export_failure_preserves_other_branch` | PASS |
| `test_f02_unavailable_publication_fails_closed` | PASS |

Resultado global del runner: **PASS_LIMITED**. Limpieza del directorio de campaña: **PASS**. Sin FAIL ni BLOCKED en la selección final.

**Android/Termux: NOT_EXECUTED para este cambio.** El preflight F-02 aportado por Will acredita disponibilidad de la primitiva en su entorno para aquel diagnóstico JSON, no la ejecución del nuevo exportador WAV. Queda pendiente auditoría de Cris, revisión independiente de Arena y ejecución autorizada en Termux. Audio real, MVSEP y C7: NOT_EXECUTED.

Archivos adicionales en este directorio: el validador, los dos logs, el JSON individual y el manifiesto SHA-256 que cubre estos artefactos, el informe y el módulo productivo.
