# Auditoría independiente Arena — F-02 / F-03 / F-04 del candidato `5633ffbe` (C456)

- **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`
- **Objeto:** commit `5633ffbea8ed20a992a0db51ad44d451dea225d9`
- **Padre exacto:** `5633ffbe^ = e90a6815d6eb7fc316b9dbca496fdab6aaba4ce3` (verificado con `git rev-parse`)
- **Rama del candidato:** `coderabbit/c456-f02-f04/a1252bd4` (verificada con `git ls-remote`, apunta a `5633ffbe`)
- **Alcance:** F-02 (publicación anclada al descriptor), F-03 (diagnóstico inicial), F-04 (contrato de render C4)
- **Clasificación:** **PASS / PASS_LIMITED / FAIL / BLOCKED / NOT_EXECUTED — resultados individuales en §7**
- **Aceptación final:** corresponde a Cris y al propietario del proyecto; esta auditoría es una revisión independiente, no una aprobación.

---

## 0. Método y condiciones

Rol: auditor intentando **refutar** la seguridad/corrección de los cambios. Restricciones cumplidas:

- Solo lectura de código: ninguna modificación de código, pruebas ni artefactos de implementación.
- **No se ejecutó audio real, MVSEP, C7 ni Termux/Android.**
- **F-01 no se reabre:** ninguna regresión directa detectada (ver §6).
- Ningún PASS se basa en el informe del implementador: cada claim se verificó contra el código del candidato y/o por reproducción propia.
- Distingo **defectos reproducidos**, **riesgos teóricos no reproducidos** y **limitaciones fuera de alcance**.

Entorno de reproducción (diferente al de entrega, declarado):

| | Entorno de entrega del candidato | Entorno de esta auditoría |
|---|---|---|
| OS / Python | Ubuntu 26.04.1 LTS, CPython 3.14.4 | Linux, CPython 3.11.2 |
| numpy / soundfile | 2.5.5 / 0.14.0 (libsndfile 1.2.2) | 2.4.6 / 0.14.0 (libsndfile 1.2.2) |
| gmpy2 | 2.2.2 (distro) | 2.3.2 (pip) |

Worktree aislado en `/tmp/f02wt`, checkout limpio de `5633ffbe`.

---

## 1. F-02 — La publicación C5 está anclada al descriptor original

Inspeccionados: `experimentos/consenso_5/sintesis.py`, `experimentos/integracion_c1_c6/publicacion.py` (archivo nuevo), `experimentos/consenso_1/adaptador_termux.py` (dif sin cambios respecto a su versión publicada en C5).

### 1.1 Los 7 puntos de refutación

**(1) Staging, publicación y limpieza permanecen anclados al descriptor original — VERIFICADO.**
- `publicacion.py:20-48` (`staging`): `mkdir(dir_fd=parent_fd)` → `open(..., O_DIRECTORY|O_NOFOLLOW, dir_fd=...)` → `samestat` → **sin `/proc`, falla cerrada** (`rmtree.avoids_symlink_attacks` inspeccionado en `publicacion.py:24-25`) → **`/proc/self/fd/{token}`** (`publicacion.py:34-36`).
- Escrituras posteriores usan la vista del descriptor: `sintesis.py:366-371` (`with staging(parent_fd) … _publish`), `revisados.py:149-157` (mismo patrón), `sintesis.py:277-310` (roundtrip/subtracción/redacción dentro de `stage`).
- `promote` (`publicacion.py:51-55`): `renameat2(dirfd, dirfd)` **relativo a los descriptores**; el objetivo se verifica antes con `samestat` (`publicacion.py:53`).
- `failure_report` (`publicacion.py:58-83`): `O_EXCL|dir_fd` → lectura de vuelta desde `/proc/self/fd` → publicación con `renameat2(NOREPLACE)` relativo a `parent_fd` → `unlink(dir_fd)` del temporal propio.
- No existe ninguna operación de publicación por ruta absoluta ni fallback a `os.rename`/`shutil`/`mkdtemp` (verificado por búsqueda en los tres ficheros).

**(2) Sustituir el directorio de destino NO redirige la publicación — VERIFICADO.**
- `verify_parent` se invoca **al inicio del staging** (`sintesis.py:366` contexto, `revisados.py:149`) **y de nuevo en `promote`** (`sintesis.py:371`, `revisados.py:157` → `publicacion.py:51-55`), y exige que el path resuelto sea el mismo inode que el descriptor sostenido.
- Prueba cubierta por `test_f02_destination_parent_changed_after_verification` (nueva) y `test_atomic_promotion_rejects_a_changed_parent` (regresión C5): el path se reemplaza por un directorio distinto **durante** la exportación y la publicación se aborta con `staging_identity_changed`, dejando intacto el directorio sustituto.
- Incluso en la ventana entre verificación y `renameat2`, la operación se emite **contra el descriptor sostenido** (el directorio verificado), nunca contra el path nuevo.

**(3) Sustituir el staging no borra ni publica objetos ajenos — VERIFICADO (límite declarado: proceso hostil del mismo UID).**
- Limpieza: solo `samestat(path.stat(), fd)` **antes** de `rmtree` (`publicacion.py:40-45`); un staging sustituido (nombre reutilizado) deja de coincidir → **no se borra nada**.
- Promoción: `samestat` del token con el descriptor (`publicacion.py:53`) antes de `renameat2`; un token ajeno no coincide → `ValueError staging_identity_changed`.
- Prueba nueva `f02_unavailable_publication_fails_closed` cubre la variante de sustitución del propio token.
- **Límite:** entre el `samestat` y el `renameat2` una **misma máquina con mismo UID hostil** podría colar un token homónimo; esto está **declarado fuera de alcance** por el candidato (`aislamiento_mismo_uid=false` en `sintesis.py:145` y `revisados.py:183`, §6.4 del INFORME). No es una claim refutada porque el candidato no la hace.

**(4) `renameat2(RENAME_NOREPLACE)` impide reemplazar una publicación previa — VERIFICADO.**
- `adaptador_termux.py:128` (`flag=os.RENAME_NOREPLACE`, sin flag alternativo): el dif de C5 ya lo trae y **no se modifica** en este candidato.
- `publicacion.py:57` (`Rejected`) y `publicacion.py:79-81` (`flag=1`, sin fallback ante `ENOSYS`/`EINVAL`; `OSError` crudo si la plataforma no soporta).
- Evidencia: pruebas nuevas `f03_existing_diagnostic_is_preserved` y regresiones `c5_destination_collision_is_not_overwritten`, `test_diagnostic_is_not_overwritten_after_a_termination` — todas OK en mi reproducción (§5).

**(5) Las escrituras `/proc/self/fd/{token}` apuntan al staging abierto — VERIFICADO.**
- La cadena `mkdir/open fd` → `samestat` → symlink mágico por `/proc/self/fd` (`publicacion.py:20-48`) es el mecanismo estándar de Linux (el symlink resuelve al inode sostenido, no al path). Verificado también en runtime: las pruebas de escritura real de WAV dentro de staging pasan (§5) y `revisados._inspect_export` lee `stage / …` con éxito en todas las ejecuciones.
- **Límite:** depende de procfs (`/proc`); si faltara, `staging` falla cerrado con `FileNotFoundError`/`Rejected` antes de cualquier escritura (código en L30/L35/L41) — comportamiento seguro, no probado en una plataforma sin procfs.

**(6) Los fallos de publicación preservan resultados previos y no dejan WAVs parciales en destino — VERIFICADO.**
- El directorio de destino solo puede contener: (a) el resultado previo, más `path.failure.json` publicado con `NOREPLACE` (nunca lo reemplaza), o (b) el inventario completo recién promovido. Un `publish` que falla (`EEXIST`/identidad cambiada) deja el inventario solo en staging, que se limpia en `finally` con guarda de identidad (`publicacion.py:40-45`).
- WAVs a medias: cualquier fallo antes del segundo `write_verified` ocurre dentro de staging; el directorio solo es visible para el consumidor mediante el `renameat2` atómico completo (o nunca). Sin `mkdtemp`, sin `os.rename`, sin hardlinks al destino (búsqueda en los tres ficheros).
- Cubierto por regresiones `test_c5_publication_writes_no_temporary_inventory`, `test_reviewed_publication_is_atomic`, `test_export_failure_does_not_disturb_a_previous_result` — todas OK (§5).

**(7) Falla de forma segura cuando faltan garantías del sistema — VERIFICADO.**
- `rmtree.avoids_symlink_attacks` false → `staging()` bloquea (`publicacion.py:24-25`).
- `/proc/self/fd` no resoluble → `FileNotFoundError`/`samestat` falla → sin staging, sin escrituras (L30, L35, L41).
- `renameat2` ausente o sin flag → `Rejected("required_renameat2_noreplace")` en adaptador; `OSError` sin fallback en `publicacion.py:79-81`.
- Resultado: **bloqueo con diagnóstico o excepción limpia**, nunca publicación degradada por ruta absoluta. Pruebas `f02_unavailable_publication_fails_closed` y `c5_unavailable_rmtree_fails_closed` OK.

### 1.2 Distinción obligatoria (claim explícita del candidato)

| Propiedad | Estado | Evidencia |
|---|---|---|
| Atomicidad de **visibilidad** | **Cubierta** (bajo las precondiciones declaradas) | `renameat2(RENAME_NOREPLACE)` sobre el inventario completo de un directorio verificado |
| **Durabilidad** frente a corte de energía | **No reclamada** (§6.3 del INFORME; `syncfs` no en alcance) | Sin claim que refutar |
| **Aislamiento vs. procesos del mismo UID** | **No reclamado** (`aislamiento_mismo_uid=false`) | §6.4 del INFORME |

### 1.3 Veredicto F-02

**PASS.** Los 7 puntos de refutación no se sostienen: el anclaje al descriptor original está implementado en todas las operaciones de staging/limpieza/escritura/promoción, la sustitución de destino se detecta con `samestat` antes de promover, `RENAME_NOREPLACE` no tiene fallback, y todos los fallos preservan el inventario previo. Los límites (durabilidad, mismo UID, SIGKILL) están declarados correctamente como no reclamados. **Riesgos teóricos no reproducidos:** ver §6.2 R1–R2.

---

## 2. F-03 — Los errores iniciales se detectan antes del DSP y antes del staging

Inspeccionado: `experimentos/integracion_c1_c6/revisados.py`.

### 2.1 Los 7 puntos

**(1) Manifiesto/config/registro/Mix antes del DSP y del staging de WAV — VERIFICADO por código y por prueba.**
- Orden en `run_reviewed` (`revisados.py:121-157`): barrera F-01 (L124-131) → `resolve` (L138) → comprobación de existencia (L138-145) → **`_initialize` (L147)** que lee manifiesto (L64-70), config (L71-74), registro/reseñas (L75-78) y construye el `Mix` (L79-96, con `check_config`) → **después** `staging(fd)` (L149) y `_execute`/DSP.
- Prueba nueva `f03_initial_failures_publish_only_a_diagnostic` parchea `revisados.staging` y `run_reviewed.execute` y exige **no llamadas** en 5 subcasos (manifiesto ausente, config ilegible, registro ausente, revisión ilegible, mix cero) — **OK en mi reproducción**.

**(2) Coherencia de `BLOCKED`/`stage`/`cause`/`reason`/`processing=NOT_EXECUTED`/`C7=NOT_EXECUTED` — VERIFICADO.**
- Dict exacto (`revisados.py:160-166`) con `status="BLOCKED"`, `stage=progress["stage"]` (p. ej. `"manifest"`, `"configuration"`, `"review"`, `"mix"` — las etapas se fijan en L64/71/75/79), `cause="initial_failure"`, `reason=str(exc)`, `processing="NOT_EXECUTED"`, `c7="NOT_EXECUTED"` (L67-72). Idéntico al dict de la prueba (L205-209 del test) — verificado por comparación.
- **Nota semántica (INFO):** para el subcaso `destination`, el error se clasifica como `atomic_publish_failed` (L351 del test, L165 del código). La palabra `destination` no aparece como valor de `stage`; la causa auténtica queda en `reason`. Es una codificación de códigos adoptada por el propio candidato y fijada por su prueba — no invalida la coherencia de los campos, pero el nombre del código es grueso. Clasificado como observación INFO, no defecto (§6.3 O1).

**(3) Diagnóstico publicado sin reemplazar uno preexistente — VERIFICADO.**
- `failure_report` usa `O_EXCL` + lectura de vuelta + `renameat2(NOREPLACE)` (`publicacion.py:58-83`); prueba nueva `f03_existing_diagnostic_is_preserved` OK.

**(4) Fallo al escribir el diagnóstico no oculta el error original — VERIFICADO.**
- El `failure_report` está en un `try` interno cuyo `except _INPUT_ERRORS` añade `diagnostic_write_error` (`revisados.py:167-170`) sin tocar `reason`/`cause`/`stage`; la excepción original se propaga después (L174). Prueba OK con nota verificada (`diagnostic_write_error: [Errno 2]`).

**(5) La barrera F-01 sigue antes de leer/procesar — VERIFICADO.**
- `revisados.py:124-131`: `expected = ReviewedAuthorization.OWNER_APPROVED_THIS_RUN`, comparación con identidad (`is not`), sin dependencias, primer código de la función; `resolve` está en L138 (después). Regresión F-01 `test_authorization_is_per_call_does_not_trust_state_from_a_earlier_run` OK (§5).

**(6) C4 y C6 comparten la misma inicialización — VERIFICADO.**
- `case_type` solo decide `AdmissionC4` vs `AdmissionC6` dentro de `_ReviewedCase.__init__` (L98-116) **dentro de** `_initialize`, con `case.admit(...)` (L112-113) y reseñas reutilizadas (L80, L93-95) **antes** de la rama DSP. El mismo camino de lectura/validación aplica a ambos. Sin bifurcaciones de inicialización distintas en el diff.

**(7) Errores de inicialización no se confunden con DSP/exportación — VERIFICADO.**
- Etapa inicial → dict `BLOCKED` + diagnóstico; etapa `processing`/`destination` → se relanza con `add_note` (L171-173) sin diagnóstico; errores **posteriormente** a la inicialización en los ramos C4/C6 siguen la clasificación existente de `_execute`/`_c4_branch` (`FAIL` si ya hay admisión o etapa DSP/export, `BLOCKED` si es de admisión) — **sin cambios** en este candidato (verificado en el diff: `_execute` solo cambia de firma `parent_fd` a `owned_fd`).

### 2.2 Veredicto F-03

**PASS.** Ningún punto de refutación se sostuvo. Excepciones no contempladas: la ruta de inicialización solo captura `_INPUT_ERRORS = (ValueError, KeyError, TypeError, OSError, LibsndfileError)` (L52); se verificó que el paquete de entrada real `consenso_1.consensus.Blocked` **hereda de `ValueError`** (`consenso_1/consenso.py:48`) y que `parse` envuelve `RecursionError`, por lo que las excepciones realistas de entrada quedan cubiertas. **Riesgo teórico R3** (tipos exóticos sin diagnosticar) en §6.2.

---

## 3. F-04 — El render C4 rechaza entradas inválidas antes de STFT o exportación

Inspeccionado: `experimentos/consenso_4/consenso.py` (`render_admitted_branch`, L356-374), diff vs `e0a94855…`.

### 3.1 Los 8 puntos

| # | Punto | Resultado | Evidencia |
|---|---|---|---|
| 1 | Rama válida | **VERIFICADO** | L358 `require(name in BRANCHES, "invalid_branch")`; sonda: `name="no_existe"` → `Suspended invalid_branch` |
| 2 | Config completa/válida | **VERIFICADO** | L359 `check_config(config)` (L342-354, sin cambios en el diff); sonda: `config={}` → `Suspended required_keys: ['stft', 'window', 'frame', 'hop', 'bands']` |
| 3 | IDs no vacíos, únicos, compatibles con priors | **VERIFICADO** | L360-361 (`invalid_model_ids`), L369-370 `prior_weights` exige `expected_keys` y `K≥3` (`insufficient_models`); sondas: `ids=[]`/`["","b","c"]` → `invalid_model_ids`; `prior` con claves raras → `Suspended expected_keys: ['a','b','c']` |
| 4 | Correspondencia IDs↔guías | **VERIFICADO (conteo)** | L362 `len(ids)==len(guides)` (`guide_count_mismatch`); la correspondencia de identidad i↔guía queda **declarada como responsabilidad del llamador** (docstring L357, “provenance remains the caller's responsibility”). Sin claim de la función que refutar; no es un defecto, es el límite documentado del contrato. |
| 5 | Mix y guías estéreo, flotantes, finitos, geometría idéntica | **VERIFICADO** | L364-367 (`invalid_mix_stereo`/`invalid_guide_stereo`: `ndarray`, `float64`, `ndim==2`, `cols==2`, `shape==mix.shape`, `np.isfinite`); sondas: mix entero, 3 columnas, `(0,2)`; guías `object()`, distinta geometría → todos rechazados |
| 6 | Frecuencia válida | **VERIFICADO** | L363 `integer(rate)` (≥1, `type is int`); sondas: `0` y `44100.0` → `Suspended invalid_sample_rate` |
| 7 | Rechazo previo a STFT/exportación | **VERIFICADO por sonda** | 12 entradas malformadas, **todas** con `STFT=False` y sin escritura (§3.2). El orden en código es literal: guardas L358-370 → STFT L373 → exportación L373-374 |
| 8 | Sin cambios de fórmulas/comportamiento para entradas válidas | **VERIFICADO** | El diff de `consenso_4/consenso.py` **solo añade** el bloque de guardas y docstring (18+/1−); `projected`, `prior_weights`, `stft`, bucle de mezcla, `roundtrip_peak` sin cambios. Entrada válida real (señal tonal sintética, sin mocks): `status SUCCESS`, WAV con forma `(64,2)` escrito — ejecutado por mí (§3.2) |

### 3.2 Sonadas adversarias propias (venv Python 3.11/NumPy 2.4.6)

Todas con `patch.object(consenso_4.STFT)` para demostrar que **no se llega a STFT ni a exportación**:

| Entrada | Resultado | ¿Alcanzó STFT/export? |
|---|---|---|
| `name="no_existe"` | `Suspended invalid_branch` | No |
| `config={}` | `Suspended required_keys: ['stft','window','frame','hop','bands']` | No |
| `rate=0` / `rate=44100.0` | `Suspended invalid_sample_rate` | No |
| `mix` entero / 3 columnas / forma `(0,2)` | `Suspended invalid_mix_stereo` | No |
| guías `object()` | `Suspended invalid_guide_stereo` | No |
| `ids=[]` / `["","b","c"]` | `Suspended invalid_model_ids` | No |
| `prior` con claves ajenas | `Suspended expected_keys: ['a','b','c']` | No |
| **Señal constante** (el primer fallo del fixture) | sin excepción, `status=SUSPENDED`, **sin WAV** | Sí — pero por el mecanismo de falla seguro existente (§4) |

Sondea adicional **sin mock de STFT** (DSP real, mezcla sintética):

- Entrada válida completa → `SUCCESS`, WAV real escrito → los guardas no rompen el camino válido.
- `output` a directorio inexistente → `FileNotFoundError` **tipificada** propagada por `write_verified` (post-DSP) — en producción el destino es staging creado por la propia revisión, y en `_execute` se clasifica como `FAIL` de exportación (regresión `test_reviewed_export_failure` OK). No es una “entrada” del contrato F-04 → observación O2 (§6.3).
- `rate=2**33` → `OSError output_exceeds_wav_container_limits` (límite del contenedor WAV, comprobación explícita de `write_verified`) — tipificada y clasificable → observación O3 (§6.3).

**Búsqueda de entradas malformadas que superen las guardas:** ninguna encontrada en mix/guías/IDs/config/rate. Los dos fallos post-DSP observados corresponden a parámetros de **destino/contenedor** (no a entradas del contrato) y fallan con tipos limpios ya gestionados por la clasificación existente.

### 3.3 Veredicto F-04

**PASS.** Las 8 propiedades se sostienen; ninguna entrada malformada del dominio de entradas supera las guardas para fallar después de forma evitable.

---

## 4. Fixture C4: primer fallo, corrección y posible debilitamiento

**Primer fallo (evidencia del propio candidato, `c456_f02_f04/ejecucion-inicial.log`, línea 53):**
`FAIL: test_f04_admitted_renderer_valid_fixture` → `AssertionError: 'SUSPENDED' not found in {'SUCCESS', 'FALLBACK_PRIOR'}` — el renderer cae en falla segura porque la **señal constante** del fixture no produce observaciones válidas (`no_observations`).

**La guarda que lo provocó NO se tocó:** `projected`/`roundtrip_peak` y las tolerancias no aparecen en el diff (solo se añade el bloque de guardas). Lo que cambió es **solo el fixture** (`test_cierre_c456.py:401-409`): se reemplaza la señal constante por `case.mix` del **fixture histórico canónico** de revisión artificial (mismo que usan el resto de pruebas revisadas), y las guías se derivan como `case.mix * k`.

**Debilitamiento de expectativas: NO.** Verificado por comparación directa del log inicial con el código actual:
- Expectación inicial (traceback, línea 355 del archivo del primer pase): `self.assertIn(report["status"], {"SUCCESS", "FALLBACK_PRIOR"})` — **idéntica** a la del código actual (`test_cierre_c456.py:415-416`): se sigue exigiendo `SUCCESS` o `FALLBACK_PRIOR`, no se admite `SUSPENDED`/`BLOCKED`.
- No se eliminó ninguna aserción; el diff del test solo cambia el fixture y el mock de `promote` (firma con `publisher`).
- Independientemente: verifiqué que el comportamiento de la guarda sigue intacto reproduciendo el caso de la señal constante → `SUSPENDED`, sin WAV (§3.2).

---

## 5. Evidencia de reproducción (pruebas)

### 5.1 Manifiesto de evidencia

- Archivo: `auditorias/integracion_c1_c6/c456_f02_f04/SHA256SUMS` (11 líneas) — extraído con `git archive 5633ffbe | tar -x` (entorno limpio) y verificado:
  ```text
  $ sha256sum -c auditorias/integracion_c1_c6/c456_f02_f04/SHA256SUMS
  … 11 líneas …
  OK  (exit 0)
  ```
  **Resultado: 11/11 correctos** (INFORME, ejecucion-inicial, ejecucion, ejecucion.log, SHA256SUMS, validar.sh, + 5 ficheros de pruebas).

### 5.2 Reproducción de las 6 nuevas y las 11 regresiones

```text
$ git fetch origin coderabbit/c456-f02-f04/a1252bd4   # 5633ffbe
$ git worktree add --detach /tmp/f02wt 5633ffbe       # árbol limpio, verificado con git status --porcelain
$ PYTHON=/tmp/c456/venv/bin/python bash auditorias/integracion_c1_c6/c456_f02_f04/validar.sh
```
(venv preexistente ya verificado en F-01: Python 3.11.2, numpy 2.4.6, soundfile 0.14.0, gmpy2 2.3.2; el `validar.sh` usa el intérprete de `$PYTHON` y pone `experimentos/consenso_1/tests` en `PYTHONPATH`.)

**Nuevas (6):**
```text
test_f02_destination_parent_changed_after_verification ... ok
test_f02_unavailable_publication_fails_closed ... ok
test_f03_initial_failures_publish_only_a_diagnostic ... ok
test_f03_existing_diagnostic_is_preserved ... ok
test_f04_admitted_renderer_rejects_invalid_inputs_before_stft ... ok
test_f04_admitted_renderer_valid_fixture ... ok
Ran 6 tests in 0.494s
OK
```

**Regresiones focales (11):**
```text
test_c4_and_c6_fail_before_staging_when_mix_is_zero ... ok
test_c4_initial_failure_writes_only_a_diagnostic ... ok
test_c5_authorization_is_per_call_without_registry_state ... ok
test_c5_destination_collision_is_not_overwritten ... ok
test_c5_diagnostic_is_not_overwritten_after_a_termination ... ok
test_c5_unavailable_rmtree_fails_closed ... ok
test_reviewed_authorization_is_checked_independently ... ok
test_reviewed_export_failure_is_classified_without_publishing ... ok
test_reviewed_initial_failure_does_not_open_a_staging_directory ... ok
test_reviewed_publication_is_atomic ... ok
test_export_failure_does_not_disturb_a_previous_result ... ok
Ran 11 tests in 6.747s
OK
```

- Log del candidato (`ejecucion.log`): `Ran 6 … OK` + `Ran 11 … OK`, 17 `... ok` — **idéntico** a mi reproducción.
- **EXIT=0** en ambas ejecuciones.
- Incluye la regresión F-01 (`test_authorization_is_per_call…` → OK): **sin regresión de F-01** (§6).

### 5.3 Entorno declarado

Mi reproducción usó Python 3.11.2/NumPy 2.4.6/gmpy2 2.3.2 frente al entorno de entrega Ubuntu 26.04.1/3.14.4/2.5.5/2.2.2 del candidato: **resultado idéntico (17/17 OK)**, lo que refuerza la robustez, pero queda declarada la diferencia.

---

## 6. Diferencias vs. la base, riesgos y limitaciones

### 6.1 Diferencias vs. `e90a6815…` (base = `e90a6815 = 5633ffbe^`, verificado)

12 ficheros, +419/−50:

| Fichero | Cambio | ¿Cambio científico? |
|---|---|---|
| `integracion_c1_c6/publicacion.py` | **Nuevo**: `Rejected`, `verify_parent`, `staging`, `promote`, `failure_report` (anclaje a descriptor) | No (mecanismo de publicación) |
| `consenso_5/sintesis.py` | Publicación C5 reescrita sobre descriptor: `_publish`, cierre de fds propios, diagnóstico `diagnostic_write_error`, códigos de falla; **eliminados** `tempfile`/`ctypes`/`shutil` y el `mkdtemp`/`shutil.rmtree` originales | No (publicación); **ni una línea de DSP**, `cert` ni `ERRORS` modificada |
| `consenso_5/tests/test_sintesis.py` | Mocks de `promote` adaptados a la firma con `publisher` | No |
| `integracion_c1_c6/revisados.py` | `stage` inicial, inicialización antes de staging, `BLOCKED` con diagnóstico, `owned_fd` | No (control de flujo); el cuerpo de `_execute`/`_c4_branch` no cambia |
| `integracion_c1_c6/tests/test_cierre_c456.py` | +6 pruebas, mocks adaptados, barrera F-01 cambiada de excepción a dict `BLOCKED` **con las mismas aserciones** (`assert_not_called`, destino inexistente, mismo `reason`) | No |
| `consenso_4/consenso.py` | Guardas pre-STFT en `render_admitted_branch` (solo adiciones) | No — fórmulas intactas |
| `consenso_1/tests/test_flujo_sintetico.py` | Mock de `promote` con `publisher` | No |
| `consenso_1/tests/test_integracion_avg_wave.py` | Mock idem | No |
| `auditorias/…/c456_f02_f04/` (5 ficheros) | Evidencia: INFORME, 3 logs, validar.sh | — |

No se detectaron cambios ajenos a las funciones F-02/F-03/F-04.

### 6.2 Riesgos teóricos no reproducidos (0 defectos reproducidos)

- **R1 (F-02):** entre el `samestat` y el `renameat2` de `promote`, un **mismo UID hostil** podría intercambiar el token homónimo. Fuera del alcance declarado del candidato (`aislamiento_mismo_uid=false`); no reproducible sin adversario activo.
- **R2 (F-02):** si el `finally` de `staging()` encontrara un `OSError` distinto de `FileNotFoundError` al desvincular (p. ej. EIO), enmascararía la excepción original. Exótico, no reproducible.
- **R3 (F-03):** una excepción de tipo no incluido en `_INPUT_ERRORS` (p. ej. `AttributeError` por una estructura unforeseen) durante la inicialización **no** generaría `path.failure.json`; la excepción original se propaga igual (nada se oculta, no hay staging ni DSP). Cubierto para todos los tipos realistas de entrada (`Blocked ⊂ ValueError`, `RecursionError` envuelto).
- **R4 (F-02):** semántica de `renameat2`/`samestat`/O_PATH tomada del comportamiento estándar de Linux y de las pruebas del candidato; no se re-ejecutó una batería de syscalls adversariales del kernel en esta auditoría.

### 6.3 Observaciones INFO (no bloqueantes)

- **O1 (F-03):** código de causa `atomic_publish_failed` para fallos de configuración del destino; el detalle auténtico vive en `reason`. Fijado por la prueba del candidato.
- **O2 (F-04):** `output` a directorio inexistente falla **post-DSP** con `FileNotFoundError` tipificada en llamadas directas; en producción el destino lo crea la propia revisión antes de `_execute` y `_execute` lo clasifica `FAIL` de exportación.
- **O3 (F-04):** `rate` extremo (> límite del contenedor WAV) falla post-DSP con `OSError output_exceeds_wav_container_limits` (comprobación explícita de `write_verified`).

### 6.4 Limitaciones de alcance/entorno

- Sin audio real, MVSEP, C7, Termux/Android, calibración ni campañas completas (mismo criterio que F-01; el candidato los declara NOT_EXECUTED).
- Sin estáticos (mypy/ruff) ni fuzzing; sin verificación en FS reales (fuse/ext4) más allá de los tests en el FS del worktree.
- Diferencia de entorno declarada (§0); reproducción en el entorno exacto de entrega **no ejecutada por mí**.

---

## 7. Dictamen individual

| Hallazgo | Resultado | Justificación resumida |
|---|---|---|
| **F-02** — publicación anclada al descriptor (7 puntos) | **PASS** | Anclaje completo verificado en código y por pruebas propias; sustitución de destino detectada; `NOREPLACE` sin fallback; fallos preservan inventario previo; garantías faltantes → bloqueo seguro. Durabilidad y mismo UID: no reclamados (declarados). Riesgos R1–R2, R4 |
| **F-03** — diagnóstico inicial (7 puntos) | **PASS** | Detección pre-staging/DSP probada en 5 subcasos; dict coherente; NOREPLACE; diagnóstico no oculta el error; barrera F-01 intacta; C4/C6 comparten inicialización; clasificación por etapa sin cambios. Riesgo R3, obs. O1 |
| **F-04** — contrato de render C4 (8 puntos) | **PASS** | Guardas completas, previas a STFT/exportación (12 sondas propias, todas pre-STFT); fórmulas intactas y camino válido real reproducido (`SUCCESS`); sin entradas del dominio que escapen. Obs. O2–O3 |
| Fixture C4 (primer fallo/corrección) | **PASS** | Solo cambió el fixture; expectación idéntica; guardas intactas (reproduje `SUSPENDED` con la señal constante) |
| Reproducción 6 nuevas + 11 regresiones | **PASS** | 17/17 OK, EXIT=0, entorno distinto declarado |
| Manifiesto SHA256 | **PASS** | 11/11 OK |
| Dif. vs base (cambios científicos ajenos) | **PASS** | Ninguno detectado (§6.1) |
| Regresión F-01 | **PASS (no reabierta)** | Regresión de barrera OK; sin cambios en la barrera |

**Defectos reproducidos: 0. Riesgos teóricos: R1–R4. Observaciones: O1–O3.**

### Recomendación

**Aceptar** los cambios F-02/F-03/F-04 tal como están (los riesgos restantes son teóricos, están declarados por el candidato o son de alcance no reclamado). La aceptación final corresponde a **Cris y al propietario del proyecto**, previa dirección técnica.

---

## 8. Trazabilidad de citas

Todas las líneas citadas verificadas contra el objeto `5633ffbe` (worktree `/tmp/f02wt` limpio) con `sed -n`, `grep -n` o `git show … | cat -n` antes de redactar. Principales: `publicacion.py:20-48, 51-55, 58-83`; `sintesis.py:343-399`; `revisados.py:63-96, 121-174`; `consenso_4/consenso.py:356-374`; `consenso_1/consenso.py:48` (`Blocked(ValueError)`); `adaptador_termux.py:128`.
