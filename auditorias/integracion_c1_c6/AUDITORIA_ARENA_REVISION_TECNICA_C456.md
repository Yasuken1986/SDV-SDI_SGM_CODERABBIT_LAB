# Revisión técnica independiente — Parche C4/C5/C6 (`c456.patch`)

**Proyecto:** SDV-SDI_SGM · **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`
**Auditor:** Arena.ai · **Fecha:** 2026-12-15 (UTC) · **Naturaleza:** auditoría de solo lectura (el parche no se modificó, publicó ni fusionó).
**Objeto de auditoría:**

| Elemento | Identidad |
| :--- | :--- |
| Parche | `auditorias/integracion_c1_c6/evidencias_cierre_c456/c456.patch` — SHA-256 `86e7aa6414367fd99d22076dede5ed5a5019da6ca8b158eb5018c99c706fedb7`, 23 197 B, formato `git format-patch` (candidato local `f492b2bc`) |
| Commit de publicación | `8a942e5fe8108ea6ec4e4320622541b88fefeaac` (padre `634ff11d`, árbol `822a1d68`, rama `coderabbit/respond-spanish-greeting/a1252bd4`) — contiene informe + evidencias, **no** los archivos aplicados |
| Base técnica exacta | `8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d` (árbol `3282823d`, «Añadir adaptador controlado C1 Core-4 para Termux») |
| Árbol esperado | `ba985a4480594d78a80a983a97995248a21c5f54` |
| Evidencia del propio candidato | `SHA256SUMS`, `TRAZABILIDAD.txt`, `validacion_linux.log` (mismo directorio, commit `8a942e5f`) |

**Referencia de líneas:** todas las citas de archivo/línea corresponden al **árbol esperado** `ba985a44` (base + parche), que fue generado y verificado en esta auditoría.

---

## 1. Dictamen general

> ## **PASS_LIMITED**

**Justificación:** las seis revisiones obligatorias se superan; la integridad es exacta (aplicación limpia sobre la base y reproducción byte a byte del árbol esperado); las 8 pruebas nuevas + 2 regresiones se reprodujeron **10 PASS / 0 FAIL en 5,857 s**, idéntico al `validacion_linux.log` publicado. El dictamen es **LIMITADO** por: (a) la validación en Android 16 / Termux aarch64 está **`NOT_EXECUTED`** (declarada por el propio candidato y no ejecutable en este entorno); (b) **3 hallazgos LOW** no bloqueantes; (c) toda la evidencia de funcionamiento es **sintética** — no constituye evidencia de audio real.

| Severidad | Cantidad |
| :--- | ---: |
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 0 |
| **LOW** | **3** |

**Recomendación: ACEPTAR** el candidato (véase §7). La decisión de integración corresponde a la dirección técnica del proyecto y a Will.

---

## 2. Hallazgos

### LOW-1 — Ruta certificada C5: el descriptor de directorio abierto no se usa en la publicación (ventana TOCTOU residual, dentro del modelo declarado)

- **Severidad:** LOW.
- **Archivo y líneas (árbol `ba985a44`):**
  - `experimentos/integracion_c1_c6/consensos.py` **L301–L309** (dispatch C5: `target, fd = _private_output_parent(...)` … `finally: os.close(fd)`).
  - `experimentos/consenso_5/sintesis.py` **L311–L319** (`_publish` usa `renameat2` con `AT_FDCWD`/rutas absolutas), **L365** (`mkdtemp(dir=dest.parent)`), **L371** (`_publish(stage, dest)`).
- **Descripción:** la validación de propiedad/permisos del padre es resistente a carreras (`os.open` con `O_NOFOLLOW|O_DIRECTORY` y `fstat`/chequeo de uid sobre el fd, `consensos.py` L275–L278), pero la operación posterior de creación de staging y publicación re-camina rutas absolutas en lugar de usar el fd como descriptor de directorio. Un proceso **del mismo UID** que renombre el padre entre la validación y la publicación podría desviar la salida.
- **Por qué es LOW:** el propio informe del candidato declara `aislamiento_mismo_uid=false` (`revisados.py` L71) y `TRAZABILIDAD.txt` repite «Aislamiento frente a procesos del mismo UID: false» — la carrera está fuera del modelo de amenaza declarado. La ruta revisada C4/C6 sí usa el fd en la promoción (`revisados.py` L118: `publish(fd, stage.name, fd, path.name)`), por lo que la asimetría queda confinada a la ruta C5.
- **Evidencia:** inspección de código + test `test_c5_certified_dispatch_and_native_atomic_collision` (L189) que confirma comportamiento correcto en el caso nominal y de colisión.

### LOW-2 — `run_reviewed` no emite diagnóstico de fallo en excepciones de entrada (asimetría con la ruta C5)

- **Severidad:** LOW.
- **Archivo y líneas:** `experimentos/integracion_c1_c6/revisados.py` **L98–L121** (`run_reviewed`): un `ValueError`/`OSError` de parseo o validación de manifiesto/configuración (p. ej. `c1.parse` en **L59**) se propaga al llamador **sin** artefacto `<destino>.failure.json`. Contraste: la ruta C5 sí publica diagnóstico de fallo (`experimentos/consenso_5/sintesis.py` **L376–L399**, enlace duro a `<destino>.failure.json`).
- **Impacto:** el llamador obtiene una excepción (fail-closed: staging `.c456-*` limpiado por el contexto `TemporaryDirectory` en L109, fd cerrado en L121, **nada publicado**), pero sin artefacto de diagnóstico persistente. Los fallos **por rama** sí quedan en `report.json` (L79–L91).
- **Por qué es LOW:** no hay pérdida de integridad ni publicación parcial indebida; es una asimetría de superficie de error. Ninguna prueba del candidato cubre esta excepción de entrada (observación de cobertura).
- **Evidencia:** tests `test_rejected_guide_only_leaves_other_valid_branch` (L122) y `test_reviewed_export_failure_preserves_other_branch` (L152) cubren los fallos **dentro** de `_execute`, no excepciones de parseo de entrada.

### LOW-3 — Nueva superficie pública `render_admitted_branch` asume configuración ya validada

- **Severidad:** LOW.
- **Archivo y líneas:** `experimentos/consenso_4/consenso.py` **L356–L359** (`def render_admitted_branch(...)` — docstring «already validated configuration»; ejecuta `prior_weights` pero **no** `check_config`).
- **Descripción:** el parche extrae la fase de renderizado de `render_branch` (L348–L355) en una función nueva exportable. `check_config` queda fuera de la función; solo `prior_weights(config, ids)` se re-ejecuta internamente (defensa en profundidad parcial).
- **Por qué es LOW:** ambos llamadores existentes validan antes — `render_branch` (L349, nativo) y `_c4_branch` (`revisados.py` L23–L26) — y el contrato está declarado en el docstring. Un uso futuro incorrecto (llamada directa sin `check_config`) podría detectarse tarde vía `KeyError`/errores de STFT en lugar de una rechazo limpio.
- **Evidencia:** diff del parche = **+6 líneas, 0 borrados** en este archivo: la refactorización es extractiva y no altera el camino nativo (`run()` → `render_branch` conserva la secuencia check_config → admit → render).

---

## 3. Revisiones obligatorias

### 3.1 C4 — admisión revisada y renderizado con las muestras admitidas · **PASS**

| Comprobación | Resultado | Evidencia |
| :--- | :--- | :--- |
| La admisión revisada valida expedientes | ✅ | `_ReviewedCase.admit` (`preparacion.py` L39–L69): mínimo 3 modelos; `c1.load_branch` verifica SHA-256 por archivo, geometría idéntica al Mix, vínculo `evidence`/registro de revisiones externas, revisión `alignment_and_polarity == consistent` con artefacto identidad exacto (mix sha, estimate sha, rol, desplazamientos 0, polaridad `coherent`), unicidad de `model_id` y de hashes, sin duplicados (`_ReviewedCase.__init__` L24–L31). `admit_c4_manifest` (L196–L219) exige `admission_mode == "reviewed_real"` y devuelve `processing="NOT_EXECUTED"` — admisión sin DSP. |
| El renderizador usa exactamente las muestras admitidas | ✅ | `_c4_branch` (`revisados.py` L22–L40) pasa `guides` (arrays en memoria devueltos por `admit`) a `render_admitted_branch`, que los consume directamente (`consenso.py` L376: `stft.analyze(g[:, i])`) **sin** ninguna recarga de archivo. El Mix se carga una sola vez (`_ReviewedCase.__init__` L31). |
| Sin re-cargar entradas distintas | ✅ | No existe `read_wav`/`sf.read` de guías en el camino de render; la verificación posterior (`_inspect_export`, `consensos.py` L48) relee **la salida** y la compara con `wav_sha256` devuelto por `write_verified` (lectura de retorno idéntica, `consenso.py` L340–L341). |
| Sin debilitar verificaciones | ✅ | Se conservan `check_config` (L23), `prior_weights` (L26 y de nuevo en L359), roundtrip STFT por canal con tolerancia (L373–L375), `write_verified` con lectura de retorno (L326–L345), `_inspect_export` (sha256 + geometría + finitud + subtipo). La admisión revisada es **más estricta** que la nativa (añade registro de revisiones externas). El camino nativo no cambia (parche extractivo, +6/−0). |
| K y configuración | ✅ | `case.admit(name, 3)` exige K≥3; `prior_weights` valida ids vs config; el test usa `CONFIG` nativa de C4 con `qp.max_active_sets=15`. |

**Tests:** `test_c4_admission_distinct_then_real_interface_on_artificial_data` (L68) — parchea `process_channel` para probar que la admisión no ejecuta DSP, ejecuta la interfaz real, verifica hashes de entrada intactos, subtipo `DOUBLE`, canales {L,R}, y aislamiento por perturbación (§3.3).

### 3.2 C5 — certificación, rechazo previo y publicación atómica · **PASS**

| Comprobación | Resultado | Evidencia |
| :--- | :--- | :--- |
| El selector conserva la certificación `log_ratio_geom` | ✅ | El dispatch (`consensos.py` L286–L310) exige conjunto **exacto** de campos (`set(request) == required`, L293–L295), `c5_mode == "certified_synthesis"` (L295) y `synthetic_fixture is True` (L290–L291), y reenvía sin alterar a `sintesis.synthesize`. El parche **no toca** `sintesis.py`, `certificador.py` ni `nucleo_log_ratios.py`: `_plan` sigue exigiendo `fusion_representation == "log_ratio_geom"` (`sintesis.py` L211), los eventos se registran con `mode="log_ratio_geom"` (L229–L232) y cada celda pasa por `cert.certify_cell` (L242) con presupuesto y verificación de prefijo (`L362, L391`). |
| Rechaza recetas incompletas antes de procesar celdas | ✅ | La verificación de alcance sintético ocurre en `SyntheticCase.__init__`/`admit` (L66–L99: `synthetic_provenance` completo, generador `c5_tones_v1`, recetas permitidas, identidad enlazada, **muestras byte a byte** contra la receta) — antes de `_plan`/`_retire`. El test elimina `synthetic_provenance` y prueba `Grid.analyze` con `AssertionError("STFT")`: resultado `synthetic_scope_rejected` con `counts.visited == 0` y destino nunca creado (test L202–L210). `_plan` además valida esquema exacto de receta y pesos antes de las celdas (L201–L227). |
| Publicación atómica de ambos WAV | ✅ | Ambos WAV + `report.json` se escriben en staging (`mkdtemp`, L365) y se promueven con **una sola** operación `renameat2(RENAME_NOREPLACE)` del directorio completo (`_publish` L311–L319; flag `1`): transacción dual indivisible, sin reemplazo, sin paso posterior de limpieza tras el commit. Fallo → `rmtree(staging)` (L374) + `<destino>.failure.json` por enlace duro sin reemplazar diagnósticos previos (L376–L399). El test fuerza colisión tras el primer éxito: `code == "atomic_publish_failed"`, sin clave `outputs`, hashes del destino previo idénticos, y solo `c5-out` + `c5-out.failure.json` en el padre (test L189–L201). |
| **La ruta sigue siendo sintética** (confirmación expresa) | ✅ **CONFIRMADO** | Tres niveles: (1) `run_synthetic` rechaza todo request sin `synthetic_fixture is True` (`consensos.py` L287); (2) la ruta certificada exige además esquema exacto y `certified_synthesis` (L288–L291); (3) `SyntheticCase` verifica que **Mix y guías son bytes sintéticos exactos** (tonos/silencio y escalas deterministas, `sintesis.py` L33–L41, L66–L99) — audio real fallaría en `synthetic_scope_rejected`. El informe de éxito lleva `scope="synthetic"`, `synthetic_provenance` y `C7="NOT_EXECUTED"` (L353–L356, L268). |

**Tests:** `test_c5_certified_dispatch_and_native_atomic_collision` (L189), `test_c5_selector_refuses_inactive_unproved_guide_before_cells` (L202), `test_c5_intermediate_only` (regresión: la ruta intermedia sin síntesis sigue bloqueada).

### 3.3 C6 — H3 explícito, diagnósticos nativos, sin cruces L/R ni SDV/SDI · **PASS**

| Comprobación | Resultado | Evidencia |
| :--- | :--- | :--- |
| H3 requiere selección explícita | ✅ | `run_reviewed` solo acepta `(c4, variant=None)` o `(c6, variant == "h3")` (`revisados.py` L100–L101): sin `variant="h3"` lanza `reviewed_requires_c4_or_explicit_experimental_h3` **antes** de crear staging (test L97–L100 verifica que el destino no existe). Además `_c6` rechaza `branch` embebido en args (`consensos.py` L164–L165) y exige `stage_domain == "soft_mask_proj"` (L166–L167) — contrato nativo de H3. |
| Conserva los diagnósticos nativos | ✅ | El parche **no modifica** `experimentos/consenso_6/h3.py` (ni `sintesis.py`, `certificador.py`, `nucleo_log_ratios.py`, `preparacion.py`, `consenso_1/2/3/5`). `state["consensus"]` = retorno nativo de `h3_des_bounded_aggregation` incl. `synthesis_status="NOT_EXECUTED"` (`h3.py` L178, L279); se añaden `state["preparation"]` (diagnóstico de preparación con `roundtrip_lr`, `grid_id`, configuración — `preparacion.py` L115–L117), `state["inputs"]` (registros de arrays), `state["h3_parameters"]` y `grid_id` (`revisados.py` L41–L53, `consensos.py` L173–L178). El test exige `consensus.synthesis_status == "NOT_EXECUTED"` por rama (L115–L116). |
| Sin cruces L/R ni SDV/SDI | ✅ | **Código:** `_bind_identity` ata cada rama a su scope, Mix sha, grid y orden de canales `["L","R"]` (`consensos.py` L149–L160); `_render_mask` procesa `for c in range(2)` en bucles independientes sin estado compartido (L184–L197); `_execute` itera ramas con estados y staging compartidos pero guías/`case` de solo lectura por rama (`revisados.py` L76–L91). **Pruebas:** perturbación de la guía SDV en el canal L → cambia **solo** `SDV.wav` canal L; `SDI.wav` byte a byte idéntico y canal R idéntico (`assertIsolated`, L90–L95, usada en tests L86–L87 y L117–L121); repetición determinista (`hashes(rep) == hashes(dest)`, L112–L113). |

### 3.4 Publicación — colisiones, enlaces, staging, conservación y fallos parciales · **PASS** (con LOW-1/LOW-2)

| Comprobación | Resultado | Evidencia |
| :--- | :--- | :--- |
| Colisiones | ✅ | Doble barrera en ambas rutas: pre-chequeo `os.lexists` (`revisados.py` L107–L108) y `renameat2(RENAME_NOREPLACE)` en la promoción (`adaptador_termux.py` L107–L118 para C4/C6; `sintesis.py` L311–L319 para C5) — falla también sobre directorio existente (vacío o no). Test L133–L150: destino ocupado → `FileExistsError`, contenido previo (`previous`) intacto. |
| Enlaces simbólicos y solape | ✅ | `_private_output_parent` (`consensos.py` L265–L284): nombre de destino nuevo exigido; padre debe resolver idéntico (`resolve(strict=True)` con `absolute()` previo → rechaza componentes enlazados); sin solape con entradas (mutuo `is_relative_to`); `os.open` con `O_NOFOLLOW|O_DIRECTORY` y chequeo `fstat` de uid + permisos sin grupo/otros (`& 0o077`). Test L170–L179: padre enlazado y destino dentro de `case_root` rechazados en C4 y C5. |
| Limpieza de staging | ✅ | C4/C6: `TemporaryDirectory(prefix=".c456-", dir=parent)` con cierre garantizado (`revisados.py` L109, L121); C5: `mkdtemp` + `rmtree` en toda excepción (`sintesis.py` L365, L374). Tests verifican `assertFalse(glob(".c456-*"))` tras colisión y fallo de exportación (L149, L168). |
| Conservación de resultados anteriores | ✅ | `RENAME_NOREPLACE` en ambas rutas (nunca sustituye); test de colisión conserva el inventario previo byte a byte (L143–L149); la ruta C5 conserva hashes completos del destino previo tras fallo (L196–L197). |
| Fallos parciales | ✅ | Guía rechazada → rama `BLOCKED`, su WAV desvinculado (`unlink(missing_ok=True)`, `revisados.py` L91), la otra rama se publica, `report.json` refleja `BLOCKED` global (test L122–L131: destino = solo `SDI.wav` + `report.json`). Fallo de exportación tras escribir WAV → rama `FAIL` con su WAV eliminado, la otra preservada, staging limpio (test L152–L168). Estado global: `FAIL` > `PASS_LIMITED` > `BLOCKED` (L93–L94). |

### 3.5 Integridad — base exacta y árbol esperado · **PASS**

Ver §4. Aplicación **limpia** (`git apply --check` sin ambigüedades) y **árbol resultante idéntico byte a byte** a `ba985a4480594d78a80a983a97995248a21c5f54`.

### 3.6 Compatibilidad Android 16 / Termux aarch64 · **RIESGOS IDENTIFICADOS — NO VALIDADO**

**Estado: `NOT_EXECUTED`** (coherente con `TRAZABILIDAD.txt`: «Revisión Android/Termux de estas conexiones: NOT_EXECUTED»). No se ejecutó nada en Android/Termux; lo siguiente es análisis estático de riesgo, **no** una validación:

| ID | Riesgo específico | Archivo/línea | Análisis |
| :--- | :--- | :--- | :--- |
| A1 | Símbolo `renameat2` vía `ctypes.CDLL(None)` | `adaptador_termux.py` L110–L112; `sintesis.py` L313 | bionic lo expone desde API 30; Android 16 (API 36) debería tenerlo. **Si falta:** adaptador falla cerrado con `Rejected(«libc no expone renameat2; publicación cancelada»)`; sintesis falla cerrado vía `except Exception` → `atomic_publish_failed` + failure report. No validado en dispositivo. |
| A2 | `renameat2` con `RENAME_NOREPLACE` en el fs del dispositivo | ídem L316 | ext4/f2fs (almacenamiento privado de la app) lo soportan; FUSE/`/sdcard` puede devolver `ENOTSUP`/`EPERM` → fallo cerrado, no corrupción. No medido. |
| A3 | Chequeo de padre privado `uid == getuid()` y `& 0o077 == 0` | `consensos.py` L275–L278 | En Termux, `/data/data/com.termux/files/home` suele cumplir (0700, uid de la app); `/sdcard` (FUSE, uid distinto, 0777) es **rechazado por diseño**. Restricción operativa: destinos solo en almacenamiento privado de la app. No verificado en dispositivo. |
| A4 | Hardlinks (`os.link`, `path.hardlink_to`) | `sintesis.py` L397; `consenso_4/consenso.py` L344 | Disponibles en ext4/f2fs privados; en almacenamiento compartido típicamente `EPERM` (falla cerrada). No verificado. |
| A5 | `gmpy2` (certificador C5) en aarch64 | `certificador.py` L7 | En este entorno se instaló wheel x86_64 (2.3.2). En Termux existe paquete nativo, pero si falta → import falla y la ruta C5 no arranca (fail-closed). **No instalado ni probado en aarch64.** |
| A6 | `soundfile`/libsndfile en aarch64 | tests y rutas de audio | Paquete Termux disponible; la validación C1 previa en Termux (`f8d296c`) es de **otro** conjunto de conexiones. Para **este** parche: `NOT_EXECUTED`. |
| A7 | Requisitos de Python ≥3.10 (`removeprefix`, `is_relative_to`, `zip(strict=)`) | `revisados.py` L90; `consensos.py` L271; `sintesis.py` L97 | Cumple Termux (Python ≥3.12). Sin riesgo específico aarch64 identificado. |
| A8 | Rendimiento/energía de STFT + celdas certificadas con gmpy2 en móvil | `sintesis.py` L238–L257 | Sin medir; no afirmar. |

**Conclusión Android:** sin bloqueos estructurales identificados por inspección (todos los caminos de fallo conocidos fallan cerrados), pero **ninguna de estas conexiones está validada en Android 16 / Termux aarch64**. La prueba en ese entorno queda como pendiente explícito.

---

## 4. Comprobación de base y árbol esperado (evidencia reproducible)

**Entorno de reproducción:** Linux x86_64, Python 3.11 (venv), `numpy 2.4.6`, `soundfile 0.14.0`, `gmpy2 2.3.2`. Nada se ejecutó sobre el checkout de la rama de Arena; se usó un worktree desprendido en `/tmp` (ya retirado).

```bash
# 0) Adquisición de fuentes (lectura)
git fetch origin coderabbit/respond-spanish-greeting/a1252bd4
git fetch origin 8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d
git show 8a942e5f:auditorias/integracion_c1_c6/evidencias_cierre_c456/{c456.patch,SHA256SUMS,TRAZABILIDAD.txt,validacion_linux.log} > /tmp/c456/…

# 1) Integridad de la evidencia
cd /tmp/c456 && sha256sum -c SHA256SUMS
#   c456.patch: OK · validacion_linux.log: OK · TRAZABILIDAD.txt: OK

# 2) Aplicación sobre la base exacta y árbol esperado
git worktree add --detach /tmp/c456/wt 8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d
cd /tmp/c456/wt
git apply --check /tmp/c456/c456.patch     # → CHECK OK (sin avisos)
git apply --stat  /tmp/c456/c456.patch     # → 4 archivos, +379 (0 borrados)
git apply         /tmp/c456/c456.patch
git add -A && git write-tree
#   TREE_RESULTADO=ba985a4480594d78a80a983a97995248a21c5f54
#   TREE_ESPERADO =ba985a4480594d78a80a983a97995248a21c5f54  → ARBOL COINCIDE: SI

# 3) Pre-imágenes del parche en la base (coinciden con los índices del diff)
git rev-parse 8e13a4a5:experimentos/consenso_4/consenso.py
#   3ba06355ab297480e529deaceea1f99bdfc98898   (== index pre-image del parche)
git rev-parse 8e13a4a5:experimentos/integracion_c1_c6/consensos.py
#   f7ace93d8e4c57321bdc797c89087624acf789ac   (== index pre-image del parche)
git cat-file -e 8e13a4a5:experimentos/integracion_c1_c6/revisados.py
#   fatal: path does not exist  (correcto: archivo nuevo)
git cat-file -e 8e13a4a5:experimentos/integracion_c1_c6/tests/test_cierre_c456.py
#   fatal: path does not exist  (correcto: archivo nuevo)

# 4) Reproducción de la validación publicada (10 pruebas)
cd /tmp/c456/wt
PYTHONPATH=$PWD/experimentos/consenso_1/tests /tmp/c456/venv/bin/python -m unittest \
  experimentos.integracion_c1_c6.tests.test_cierre_c456.Cierre \
  experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c4_operational_dispatch_and_independence \
  experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c5_intermediate_only -v
#   Ran 10 tests in 5.857s  →  OK   (idéntico a validacion_linux.log publicado)
```

**Resultado de integridad: PASS.** El parche aplica sobre la base exacta y produce exactamente el árbol esperado.

**Nota estructural (observación, no defecto):** la publicación `8a942e5f` contiene el `.patch` y las evidencias, **no** los cuatro archivos ya aplicados (`git ls-tree` sobre `revisados.py` en `8a942e5f` → vacío); la base `8e13a4a5` **no** es ancestro de la publicación (divergen en `68c472a`; 9 commits del lado de la publicación). Esto coincide con `TRAZABILIDAD.txt`: «Publicación del código: pendiente de publicador autorizado en una rama nueva verificada desde la base técnica». La verificación de esta auditoría se hizo por aplicación directa sobre la base, como indica el propio candidato.

**Alcance de archivos del parche (4, +379/−0):** `experimentos/consenso_4/consenso.py` (+6), `experimentos/integracion_c1_c6/consensos.py` (+41), `experimentos/integracion_c1_c6/revisados.py` (nuevo, +121), `experimentos/integracion_c1_c6/tests/test_cierre_c456.py` (nuevo, +211).

---

## 5. Restricciones cumplidas

| Restricción | Estado |
| :--- | :--- |
| No modificar C1, C2 ni C3 | ✅ El parche no toca `consenso_1/`, `consenso_2/`, `consenso_3/`, `v2_evaluaciones/` (verificado por `git apply --stat`); la auditoría solo leyó. |
| No modificar fórmulas aprobadas ni núcleos matemáticos | ✅ Intactos: `consenso_5/sintesis.py`, `consenso_5/certificador.py`, `consenso_5/nucleo_log_ratios.py`, `consenso_6/h3.py`, `consenso_4` DSP (`process_channel`), `consenso_2`. El +6 en `consenso_4/consenso.py` es extractivo (0 borrados). |
| No ejecutar canciones, modelos ni MVSEP | ✅ `NOT_EXECUTED`. Las únicas ejecuciones fueron pruebas unitarias sintéticas con WAVs generados en directorios temporales. |
| No ejecutar C7 | ✅ `NOT_EXECUTED` — los reports de las pruebas afirman `C7 == "NOT_EXECUTED"` (asserts en `verify`, test L61). |
| No publicar ni fusionar el parche | ✅ El parche no se copió al repositorio, no se fusionó, no se abrió PR. Solo se publica **este informe** en la rama de Arena. |
| No convertir resultados sintéticos en evidencia de audio real | ✅ Todos los resultados citados se declaran explícitamente sintéticos («on artificial data», «All input WAVs are generated in temporary directories»). |
| Sin modificar el parche | ✅ SHA-256 del parche leído = `86e7aa64…` idéntico al de `SHA256SUMS` verificado antes y después de la auditoría. |

---

## 6. Limitaciones no verificadas

1. **Android 16 / Termux aarch64: `NOT_EXECUTED`** (riesgos A1–A8, §3.6). Ninguna afirmación de este informe valida funcionamiento en ese entorno.
2. **Audio real / MVSEP / modelos / C7: `NOT_EXECUTED`.** No se ejecutó ninguna campaña real; los 10 PASS son sintéticos.
3. **Aislamiento frente a procesos del mismo UID: `false`** (declarado por el candidato). La ventana TOCTOU de LOW-1 está en esa clase.
4. **Entorno de reproducción difiere parcialmente del publicado:** se reprodujeron conteo y duración exactos (10 PASS, 5,857 s) con numpy 2.4.6/gmpy2 2.3.2 en x86_64; el entorno exacto del log original no está declarado en las evidencias.
5. **Comportamiento en los llamadores reales de producción** (integradores futuros de `run_reviewed`/`run_synthetic`) no se evaluó: solo se auditaron las rutas y sus pruebas.
6. **El historial de la rama `coderabbit/…` no se auditó** más allá de lo necesario para fijar publicación/base (divergencia documentada en §4).
7. **Rendimiento/energía en móvil** y **casos de borde de disco lleno/quota** durante transacciones no fueron ensayados.

---

## 7. Recomendación

> **ACEPTAR** el candidato `c456.patch` (árbol `ba985a44`) para su integración, sometida a la decisión de la dirección técnica y de Will.

**Fundamento:** los seis controles obligatorios pasan; integridad exacta; evidencia sintética reproducida de forma independiente; 0 hallazgos CRITICAL/HIGH/MEDIUM; los 3 LOW son no bloqueantes (dos son asimetrías de superficie ya fail-closed, uno está fuera del modelo de amenaza declarado).

**Condiciones/pendientes que acompañan la aceptación:**
1. Registrar como **pendiente explícito** la validación en Android 16 / Termux aarch64 (A1–A8) antes de declarar soporte de esa plataforma para estas conexiones.
2. Correcciones **opcionales no bloqueantes** (si la dirección técnica desea iterar): usar el fd abierto también en `mkdtemp`/`_publish` de la ruta C5 (LOW-1); alinear el manejo de excepciones de `run_reviewed` con un diagnóstico persistente análogo a `<destino>.failure.json` (LOW-2); considerar ejecutar `check_config` dentro de `render_admitted_branch` o mantener el contrato solo por docstring de forma explícita (LOW-3).
3. La publicación del **código** debe hacerla un publicador autorizado en una rama nueva verificada desde la base `8e13a4a5` (tal como declara `TRAZABILIDAD.txt`); este informe no la sustituye.
4. Mantener la separación declarada: resultados sintéticos ≠ evidencia de audio real; C7 `NOT_EXECUTED`.

**La decisión de integración corresponde a la dirección técnica del proyecto y a Will.** Este informe no modifica C1, C2, C3, el parche, las fórmulas aprobadas ni ninguna decisión previa.

---

### Anexo — Comandos clave ejecutados (resumen)

| # | Comando | Resultado |
| :--- | :--- | :--- |
| 1 | `gh api …/commits/8a942e5f…` y `…/8e13a4a5…` | Publicación y base localizadas (padre `634ff11d`; árboles `822a1d68` / `3282823d`) |
| 2 | `git fetch origin coderabbit/respond-spanish-greeting/a1252bd4` + `git fetch origin 8e13a4a5…` | Objetos disponibles localmente |
| 3 | `git show 8a942e5f:…/c456.patch` (+ SHA256SUMS, TRAZABILIDAD, log) | Extraídos a `/tmp/c456/` |
| 4 | `sha256sum -c SHA256SUMS` | 3/3 `OK` |
| 5 | `git worktree add --detach /tmp/c456/wt 8e13a4a5…` | Base exacta materializada |
| 6 | `git apply --check /tmp/c456/c456.patch` | `CHECK OK` |
| 7 | `git apply --stat` | 4 archivos, +379 |
| 8 | `git apply` + `git add -A` + `git write-tree` | `ba985a4480594d78a80a983a97995248a21c5f54` == esperado |
| 9 | `git rev-parse <base>:<archivo>` ×2 + `cat-file -e` ×2 | Pre-images coinciden; archivos nuevos confirmados |
| 10 | `python -m unittest …test_cierre_c456.Cierre + 2 regresiones -v` | **10 tests, OK, 5,857 s** |
| 11 | `git merge-base --is-ancestor 8e13a4a5 8a942e5f` / `merge-base` | Base no ancestro; divergencia `68c472a` (documentada §4) |
| 12 | `git ls-tree 8a942e5f …/revisados.py` | Vacío (el código aplicado no está en la publicación) |
| 13 | `git worktree remove --force /tmp/c456/wt` | Worktree temporal retirado; checkout de Arena intacto |
