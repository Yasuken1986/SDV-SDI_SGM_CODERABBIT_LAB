# Auditoría independiente Arena — Paquete de campaña sintética C456 para Termux (`74d9e7b8`)

- **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`
- **Commit auditado:** `74d9e7b8d8f3de526c05caf17ec1dd0817718272`
- **Padre directo verificado:** `74d9e7b8^ = 5633ffbea8ed20a992a0db51ad44d451dea225d9` (**exacto** = la base exigida)
- **Árbol base verificado:** `git rev-parse 5633ffbe^{tree} = 864b16cc21221a5ce5fe5b966b4b8b4f6024c615` ✓
- **Rama:** `coderabbit/c456-termux-synthetic-campaign/a1252bd4` (punta = `74d9e7b8`, `git ls-remote` ✓; base ancesto ✓)
- **Dictamen:** **PASS_LIMITED** (§8)
- **Alcance:** identidad Git, runner, 13 casos, gmpy2, políticas C5/C4-C6, reproducción Linux; **sin** ejecución Android/Termux, audio, MVSEP ni C7.

## 1. Identidad y alcance Git — VERIFICADO

```text
$ git diff --name-status 5633ffbe 74d9e7b8
A  auditorias/integracion_c1_c6/c456_termux_synthetic_campaign/INFORME.md
A  auditorias/integracion_c1_c6/c456_termux_synthetic_campaign/SHA256SUMS
A  auditorias/integracion_c1_c6/c456_termux_synthetic_campaign/casos.py
A  auditorias/integracion_c1_c6/c456_termux_synthetic_campaign/resultados-linux.json
A  auditorias/integracion_c1_c6/c456_termux_synthetic_campaign/runner.py
5 files changed, 473 insertions(+)   (0 eliminaciones, 0 modificaciones)
```

- **Solo los cinco archivos nuevos indicados**, todos en el directorio de la campaña; **cero cambios productivos, cero cambios en C1–C6** (ningún fichero fuera del dir; `git diff` sin `M`/`D`).
- **Manifiesto `SHA256SUMS`:** `sha256sum -c` → **4/4 OK** (`runner.py 4d6eee61…`, `casos.py e4ec6b18…`, `resultados-linux.json 6451e240…`, `INFORME.md 08b49a52…`), exit 0. Excluye a sí mismo (estándar).
- El mensaje del commit ("Preparar campaña sintética C456 para Termux", autor Yasuken1986) es coherente con el alcance.

## 2. Revisión técnica del runner (`runner.py`, 196 líneas)

| Requisito del encargo | Evidencia (línea) | Resultado |
|---|---|---|
| Fijación de la fuente al commit base | `BASE`/`TREE` constantes L19-20; `rev-parse BASE^{tree} == TREE` **antes** de archivar (L93, `base_tree_mismatch`) | ✓ SHA completo = objeto por contenido; un `.git` manipulado no puede cambiar el contenido de un SHA completo |
| Uso de `git archive` | L94 `git archive --format=tar BASE *SOURCES` — solo objetos, **nunca** el árbol de trabajo | ✓ |
| Validación del árbol esperado | L93 (igualdad exacta con `TREE`) | ✓ |
| Extracción segura | L95-98: solo dirs o ficheros `.py/.txt/.md/.json` (`archive_contains_unexpected_member`) + `extractall(..., filter="data")` (protección de rutas) | ✓ en Python ≥3.11.4/3.12; **defecto H-1** en inferiores |
| Aislamiento del directorio temporal | L166-169: `TemporaryDirectory(prefix="c456-campaign-", dir=parent)`; `parent` = `/tmp` (desarrollo) o **HOME privado de Termux**; `tempfile.tempdir` redirigido; `os.chdir(scratch)` | ✓ |
| Detección Linux-desarrollo vs Android/Termux | L157-159: `--development` exige `Linux` **y** `not getandroidapilevel` (`development_requires_linux_not_android`); L163-165: modo por defecto exige HOME con regex `/data/(data|user/\d+)/com.termux/files/home` + propietario = uid + `aarch64` (`private_aarch64_termux_home_required`) | ✓ no ejecuta en Android el modo desarrollo ni en Linux el modo Termux |
| Restauración de `cwd`, `sys.path`, tempdir | `finally` interno L178-180: `os.chdir(cwd)`, `tempfile.tempdir = tmp_setting`, `sys.path[:] = old_paths` | ✓ |
| Clasificación de errores y códigos | `KeyboardInterrupt`→`BLOCKED` (L181-182); `(AttributeError, ImportError, OSError, RuntimeError, ValueError, CalledProcessError)`→`reason` con status `BLOCKED` (L183-184); salida `{PASS_LIMITED:0, FAIL:1, BLOCKED:2}` (L191); informe inicial con todos los casos en `NOT_EXECUTED` y `C7: NOT_EXECUTED` | ✓ con **laguna H-1** (`TypeError`, `tarfile.TarError` no capturados) |
| Limpieza incluso ante excepciones | `finally` externo L186-189: `scratch_cleanup` con `os.path.lexists`; residuo → `status=FAIL` + `retained_scratch` | ✓ **verificado empíricamente**: tras el crash de H-1 no quedó ningún `/tmp/c456-campaign-*` |
| Sin acceso a archivos personales ni rutas de audio del usuario | Único uso del HOME = padre del temporal; los casos usan fixtures artificiales extraídos + scratch; ninguna ruta de audio de usuario ni destino del usuario (INFORME lo declara) | ✓ |

**¿Podría ejecutar código de una fuente distinta de la base fijada?** No para los motores: `experimentos.*`, `auditorias/validacion_c1/sintetico.py` se resuelven desde `scratch` **insertado en la cabeza de `sys.path`** (L173) y proceden del archive del objeto de SHA completo; la raíz del checkout **no** está en `sys.path` (modo script, `-I`, `sys.path[0]` = dir del paquete). `runner.py`/`casos.py` sí viven en el checkout (son el paquete, no existen en la base): su integridad descarga del manifiesto `SHA256SUMS` y de las instrucciones de verificación previa (INFORME) — dependencia declarada y mitigada. **No depende accidentalmente del árbol de trabajo mutable** para el código bajo prueba.

## 3. Los 13 casos — las aserciones detectan lo que afirman

Fuentes: 10 heredados de `experimentos/integracion_c1_c6/tests/test_cierre_c456.py` (vía `Campaign(Cierre)`), 1 de `consenso_5/tests/test_sintesis.py::test_isolation` (`NativeC5`, L196), 3 definidos en `casos.py` (1 es el propio runner). **Cada nombre de `CASES` existe** (los que no existieran lanzarían `ValueError` de `unittest` → `BLOCKED`, no PASS silencioso).

| # | Caso | Qué afirma | Por qué la aserción detecta el fallo | Mutación (copia efímera /tmp) |
|---|---|---|---|---|
| 1 | `test_dependency_negative` | Rechazo de gmpy2 ausente/versión no admitida | `assertRaisesRegex` con los códigos exactos `dependency_missing_or_unloadable` y `gmpy2_version_requires_2.2.2` (runner L57-70), contra `dependencies()` real | — (código del runner, negativo leído) |
| 2 | `test_authorization_is_per_call…` | La admisión documental no autoriza DSP; el permiso es por invocación | Con autorización: `PASS_LIMITED` + dict `authorization`; sin ella: `assert_authorization_blocked`; `admission_mode` manipulado → `BLOCKED reviewed_manifest_required` + `dsp.assert_not_called()` + destino inexistente | **M3:** barrera `if owner_authorization is not expected:` → `if False:` ⇒ **FAIL** (`AssertionError: entrada a DSP`) |
| 3 | `test_c4_admission_distinct…` | Admisión sin DSP; ejecución real con 2 WAV; perturbación aislada | `process_channel` parcheado a `AssertionError` durante la admisión (si hubiera DSP → error); `processing == NOT_EXECUTED`; hashes de exportación = informe; entradas intactas; `assertIsolated` | — (estático + control PASS) |
| 4 | `test_c6_default_policy_does_not_dispatch` | Sin variante o `none_single_family` no despacha H3 | `ValueError explicit_experimental_h3` + `_execute` parcheado a `AssertionError("unexpected DSP")` + destino no creado (casos.py L15-24) | **M4:** quitar el gate de variante (revisados L131) ⇒ **FAIL** (`unexpected DSP`) |
| 5 | `test_c6_explicit_h3_reuses_scores…` | H3 explícito, scores variables, sin cross-talk, repetible | `_c6` contado (`call_count==2`), scores no constantes, `synthesis_status NOT_EXECUTED`, repetición byte a byte (`hashes(rep)==hashes(dest)`), `assertIsolated` | — |
| 6 | `test_rejected_guide_only_leaves_other_valid_branch` | Guía inválida → solo se conserva la otra rama | Para `c4` **y** `c6`: global `BLOCKED`, `branch_sdv BLOCKED`, `branch_sdi PASS_LIMITED`, destino = `{SDI.wav, report.json}` exacto | — (estático; aserciones de estado exacto) |
| 7 | `test_c5_repeat_and_verify_exports` | Repetibilidad, validación WAV, identidad con retirada nula | 2 ejecuciones: informes iguales + hashes iguales; cabecera PCM_16/estéreo/frames/rate; SHA-256 del informe = fichero; `assert_array_equal(audio, mix)` en identidad (orden L/R); entradas intactas; sin `.c456-*` | — |
| 8 | `test_c5_channel_and_branch_isolation` (`test_isolation`) | Perturbación SDV/L o SDI/R no contamina | Rama **otra** idéntica `assert_array_equal`; canal no perturbado idéntico; canal perturbado **difiere** | — (estático) |
| 9 | `test_c5_certified_dispatch_and_native_atomic_collision` | 2ª publicación no sobrescribe | 1ª: `PASS_LIMITED`+verify; 2ª: `code == atomic_publish_failed`, sin `outputs`, **hashes del destino intactos**, raíz = `{c5-out, c5-out.failure.json}` | **M2:** `promote` elimina el destino previo antes de publicar (simula publicador sobreescritor) ⇒ **FAIL** (`KeyError: 'code'` — la 2ª ejecución tuvo éxito) |
| 10 | `test_c5_selector_refuses_inactive_unproved_guide_before_cells` | Rechazo previo a STFT, cero celdas, sin WAV | `Grid.analyze` parcheado a `AssertionError("STFT")` (si se llegara → error); `code == synthetic_scope_rejected`; `visited == 0`; destino inexistente; raíz = solo `failure.json` | **M1:** retirar el `raise SyntheticScopeError` de provenance (sintesis L41) ⇒ **FAIL** |
| 11 | `test_c5_second_writer_abort` | Fallo del 2º WAV: sin destino, sin salidas, destino previo conservado | Ambos escritores invocados; `status BLOCKED` + `code output_verification_failed`; `assertNotIn("outputs")`; destino no creado; `failure.json == report`; hashes del destino previo intactos; sin `.c456-*` (casos.py L66-92) | — (estático; inyecta el fallo en el 2º `encode`) |
| 12 | `test_reviewed_export_failure_preserves_other_branch` | Fallo local C6 tras escribir SDI: global `FAIL`, solo SDV publicado | `_render_mask` parcheado para fallar tras el temporal de SDI; `status FAIL`, `stage export` de SDI, destino = `{SDV.wav, report.json}` exacto, sin staging residual | — (estático) |
| 13 | `test_f02_unavailable_publication_fails_closed` | Sin primitiva de limpieza relativa → bloqueo sin WAV | `rmtree.avoids_symlink_attacks=False` → `code atomic_publish_failed` + `reason descriptor_relative_cleanup_unavailable` + raíz = solo `failure.json` | — (estático + control PASS) |

**Evidencia de que las aserciones muerden (mutaciones):** 4 mutaciones puntuales en una copia efímera de `/tmp` (fuentes re-extraídas de `5633ffbe` antes de cada una; **el paquete y el repo no se tocaron**; control sin mutación = PASS en los 4):

| Mutación | Caso objetivo | Resultado |
|---|---|---|
| M1 — retirar rechazo de provenance | #10 | **FAIL (detectada)** |
| M2 — `promote` sobrescribe destino | #9 | **FAIL (detectada)** |
| M3 — retirar barrera F-01 | #2 | **FAIL (detectada)** |
| M4 — retirar gate de variante C6 | #4 | **FAIL (detectada)** |

Los4 controles sin mutación → PASS; `/tmp/mut` eliminado tras las pruebas.

## 4. Punto crítico: `gmpy2 == 2.2.2` (runner L59)

**Evidencia:**
1. **El pin no lo inventa el runner:** es idéntico al contrato científico de la **base** — `experimentos/consenso_5/requirements-certificacion.txt:1` = `gmpy2==2.2.2`, con el que se certificó C5 (MPFR 4.2.1, extremos dirigidos 128–4096 bits: `auditorias/validacion_c5_certificada/INFORME.md:16`). El runner replica ese contrato.
2. **La capacidad se comprueba además de forma funcional** (L62-67): redondeo dirigido real (`RoundDown`/`RoundUp` sobre `mpq(1,3)` acotado estrictamente) + `binary64` (`nmant==52`) + PCM_16. Un gmpy2 distinto que ofreciera la misma capacidad **funcional** pasaría estas pruebas; el pin es sobre la **configuración validada**, no sobre una necesidad de API de MPFR.
3. **¿Versiones posteriores satisfacen las mismas garantías?** En PyPI hay 2.3.0/2.3.1/2.3.2 (posteriores). Mis propias ejecuciones de F-01/F-02-F-04 corrieron con **2.3.2** con resultados idénticos en esas suites, y la MPFR subyacente sería la misma — pero **la equivalencia no está certificada** para las decisiones del certificador (paridad/búsqueda binaria en el filo). Afirmar equivalencia sin re-certificación sería un claim sin evidencia.
4. **¿Bloquea el entorno Termux conocido sin necesidad?** No de forma diferencial: gmpy2 2.2.2 publica wheels `cp314`/`aarch64` pero son manylinux/musllinux (glibc/musl) — en Termux (Bionic) **cualquier** versión se instalaría desde sdist (`gmpy2.tar.gz` disponible) requiriendo toolchain + `libgmp/libmpfr/libmpc` de Termux; 2.3.2 está en la misma situación. El pin no añade bloqueo propio. Riesgo real: **preparar** gmpy2 2.2.2 en el Poco antes de autorizar (el runner no instala nada, por diseño).
5. **¿Modificarlo es cambio de contrato o mejora de compatibilidad?** **Cambio de contrato** si se relaja solo el runner (divergiría de `requirements-certificacion.txt` sin evidencia nueva); relajarlo exige re-certificación o aceptación explícita de alcance reducido.

**Recomendación (sin modificar el runner):** mantener `==2.2.2` para esta campaña (fidelidad al contrato certificado y coherencia con `requirements-certificacion.txt`); añadir a la lista de pre-autorización la verificación de que gmpy2 2.2.2 instala en el Poco; si esa preparación fallara, abrir una **revisión de contrato aparte** (rango validado + re-certificación), no un relax silencioso del runner.

## 5. Políticas de publicación

**C5 (transaccional dual):**
- **Publicación dual o ninguna:** verificado en #7 (destino siempre `{SDV.wav, SDI.wav, report.json}`), #9 (colisión sin sobrescritura: hashes intactos + solo diagnóstico nuevo), #11 (segundo escritor: **destino no creado**, `assertNotIn("outputs")` — ninguna parcialidad declarada como completa), #13 (primitiva ausente → solo `failure.json`).
- **Conservación de destinos anteriores:** #9 (hashes previos) y #11 (`hashes(previous)` intactos) lo afirman y verifican explícitamente.

**C4/C6 (política nativa, sin exigir dualidad C5):**
- **Conservación de la rama válida ante fallo local:** #6 (SDI conservado, SDV bloqueado) y #12 (SDV conservado cuando SDI falla) — con listados **exactos** del destino.
- **Estado global correcto sin éxito engañoso:** #6 exige `BLOCKED` global pese a publicar SDI; #12 exige `FAIL` global pese a publicar SDV. Ninguna aserción admite `PASS` global con rama fallida.
- El INFORME declara correctamente que **no** se exige la transaccionalidad dual de C5 para C4/C6.

## 6. Reproducción independiente (Linux, sin Android)

**Sistema:** Linux x86_64, kernel 6.1.158+ (sandbox Arena). **Python 3.11.2**, NumPy 2.4.6, SoundFile 0.14.0/libsndfile 1.2.2, **gmpy2 2.2.2 / MPFR 4.2.1 / GMP 6.3.0 / MPC 1.3.1** (idénticos a la entrega salvo Python/NumPy/kernel). Ejecución: worktree limpio de `74d9e7b8`, `python -I -B runner.py --development`.

**Desviaciones declaradas:**
1. Ejecución **nativa** sin shim → reprodujo el **H-1** (`TypeError` en L98, Python 3.11.2 < 3.11.4): sin JSON, exit=1, traceback; limpieza OK. **Este es el defecto del §7.**
2. Reproducción de los 13 casos con **shim documentado** de un solo kwarg (`extractall(filter=…)` eliminado — emula ≥3.11.4; el archivo viene de `git archive` validado, la semántica `data` es stdlib, no SUT). Sin tocar el paquete.
3. NumPy 2.5.5 sin wheel para cp311 → 2.4.6 (el runner solo exige `nmant==52`).

**Resultado (exit=0, JSON controlado):**

| Caso | Estado | Caso | Estado |
|---|---|---|---|
| test_dependency_negative | PASS | test_c5_selector_refuses… | PASS |
| test_authorization_is_per_call… | PASS | test_c5_second_writer_abort | PASS |
| test_c4_admission_distinct… | PASS | test_reviewed_export_failure_preserves… | PASS |
| test_c6_default_policy_does_not_dispatch | PASS | test_f02_unavailable_publication_fails_closed | PASS |
| test_c6_explicit_h3_reuses… | PASS | test_rejected_guide_only_leaves… | PASS |
| test_c5_repeat_and_verify_exports | PASS (con `wav`) | test_c5_certified_dispatch… | PASS |
| test_c5_channel_and_branch_isolation | PASS | | |

- **`status: PASS_LIMITED`, `scratch_cleanup: PASS`, `C7: NOT_EXECUTED`** — idéntico a `resultados-linux.json`.
- **Diferencias vs `resultados-linux.json`:** estados **idénticos** (13 PASS); **los 6 SHA-256 de WAV idénticos** (`3a4b8766…` ×2 identidad, `6814dc22…`/`77b1af20…` nominal=repeat) a pesar de Python/NumPy distintos; diferencias solo en `python` (3.11.2 vs 3.14.4), `numpy` (2.4.6 vs 2.5.5) y `kernel`. gmpy2/MPFR/GMP/MPC/libsndfile y referencias `reference_commit/tree` **idénticos**.
- Limpieza: sin residuos `/tmp/c456-campaign-*` tras ninguna ejecución (incluido el crash).

**Comandos (reproducibles):**
```text
git fetch origin 74d9e7b8d8f3de526c05caf17ec1dd0817718272
git worktree add --detach /tmp/campwt 74d9e7b8
cd /tmp/campwt/auditorias/integracion_c1_c6/c456_termux_synthetic_campaign && sha256sum -c SHA256SUMS   # 4/4
python3 -m venv /tmp/campvenv && /tmp/campvenv/bin/pip install "gmpy2==2.2.2" numpy soundfile
# nativo (reproduce H-1):  /tmp/campvenv/bin/python -I -B runner.py --development   → TypeError, exit 1
# con shim del kwarg filter (ver §6): 13/13 PASS, exit 0
# mutaciones: driver efímero /tmp/mut (re-extract por mutación), controles PASS, 4/4 FAIL detectadas
```

## 7. Hallazgos por severidad

**Críticos: 0. Altos: 0.**

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **H-1** | **Media** | En Python **< 3.11.4 / < 3.12** (sin `filter` en `tarfile.extractall`), `runner.py:98` lanza `TypeError`, **no incluido** en el `except` de `main` (L183) → **sin JSON por stdout**, salida con traceback y **exit=1** (colisión semántica con "1 = fallo de caso o de limpieza" del INFORME) en lugar de `BLOCKED` con `reason`. Afecta a un intérprete plausible en desarrollo (p. ej. Debian 12, Python 3.11.2 = el de esta sandbox); **los entornos declarados (Termux 3.14.6 / desarrollo 3.14.4) no se afectan**. La limpieza SÍ se ejecuta (verificado: sin residuos) y el resto de la clasificación de errores funciona. | Reproducido nativamente (§6); traceback en `runner.py:98→172` |
| **I-1** | Informativa | **gmpy2 `==2.2.2`:** pin justificado por el contrato de certificación de la base; capacidad probada funcionalmente; no bloquea Termux de forma diferencial; relajarlo = cambio de contrato. Recomendación en §4. | §4 |
| **I-2** | Informativa | Reproducción con desviaciones declaradas (shim de 1 kwarg, Python 3.11.2, NumPy 2.4.6); hashes WAV idénticos a la entrega pese a ello. | §6 |
| **I-3** | Informativa | Integridad de `runner.py`/`casos.py` dentro del checkout: depende de `SHA256SUMS` + instrucciones de verificación previa (por diseño; los motores sí están fijados por SHA completo). | §2 |
| **I-4** | Informativa | "Dos arranques preliminares BLOCKED y su corrección" (INFORME): **no verificable** (commit único); sin impacto en el alcance auditado. | — |
| **I-5** | Informativa | `TypeError` comparte raíz con otras excepciones no cubiertas (`tarfile.TarError`…): misma recomendación de endurecer la taxonomía o exigir `sys.version_info` mínimo → `BLOCKED`. | §7 H-1 |

**NOT_EXECUTED (por restricción, no por defecto):** ejecución en Android/Termux del Poco; audio real/evaluación acústica; MVSEP; C7; campañas históricas completas; integración productiva.

## 8. Dictamen

**PASS_LIMITED.**

**PASS en lo esencial:** identidad y alcance Git exactos (padre/árbol/5 ficheros/sin cambios C1–C6); manifiesto 4/4; runner fija la fuente por SHA completo y extrae con `git archive`, detecta entorno, aísla temporales, restaura `cwd`/`sys.path`/tempdir y limpia incluso ante excepciones (verificado empíricamente); los 13 casos **reproducidos 13/13 PASS con exit=0** y hashes WAV idénticos a `resultados-linux.json`; las aserciones **detectan** los fallos que declaran (**4/4 mutaciones detectadas + 4/4 controles PASS**); políticas C5 (dual o nada, sin sobrescritura, sin parcialidad declarada) y C4/C6 (conservación de la rama válida, estado global honesto, sin exigir dualidad) verificadas; gmpy2 analizado con recomendación (§4).

**LIMITADO por:** **H-1** (control de errores incompleto en Python <3.11.4: sin JSON/exit correcto — no afecta a los entornos declarados); ejecución Termux **no realizada** (restricción); reproducción en entorno con desviaciones declaradas (§6 I-2); equivalencia de versiones gmpy2 posteriores **no certificada** (§4).

**Límites de este dictamen:** no cubre ejecución en el dispositivo de Will, validación acústica, audio real, MVSEP, C7, campañas históricas completas ni integración productiva; no modifica el paquete ni C1–C6; sin merges ni operaciones Git destructivas. Arena **no** autoriza ejecuciones en Android.

## 9. Recomendación

**El paquete está técnicamente preparado para que Cris y Will consideren autorizar una ejecución controlada en Android/Termux**, condicionada a:

1. **Preparación previa en el Poco** (con autorización propia): Python 3.14.6, gmpy2 **2.2.2** instalable (sdist + toolchain — §4), NumPy/SoundFile con WAV PCM_16, y preflight de `/proc/self/fd`, descriptores y `renameat2(RENAME_NOREPLACE)` en el montaje privado (el runner los comprueba y fallará en `BLOCKED` si faltan).
2. **Endurecer o documentar H-1** antes de ofrecer el runner a entornos de desarrollo arbitrarios: comprobar `sys.version_info >= (3, 11, 4)` al inicio → `BLOCKED` con `reason`, o ampliar el `except` de `main` — **recomendación, no implementada** (la auditoría no modifica el paquete).
3. Mantener el pin `gmpy2==2.2.2` (contrato) salvo revisión de contrato explícita (§4).
4. Respetar el propio protocolo del INFORME: verificación de manifiesto, ejecución solo tras autorización, y lectura de `scratch_cleanup` en la recuperación.

La aceptación final corresponde a **Cris y al propietario del proyecto**; la ejecución en Termux requiere la autorización expresa de Cris y Will.

## 10. Trazabilidad de citas

Líneas verificadas contra `74d9e7b8`/`5633ffbe` con `grep -n`, `sed -n`, `git show` y lectura completa antes de redactar: `runner.py` L19-20, L49-69, L89-98, L101-105, L145-191 (L98 y L172 confirmadas por traceback real); `casos.py` L14-24, L26-64, L66-92; `test_cierre_c456.py`@`5633ffbe` (7 cuerpos leídos íntegros); `test_sintesis.py`@`5633ffbe` L196-217; `publicacion.py`@`5633ffbe` L51-56; `revisados.py`@`5633ffbe` L121-133; `sintesis.py`@`5633ffbe` L39-45, L375-376; `requirements-certificacion.txt:1`; `validacion_c5_certificada/INFORME.md:16`; PyPI `gmpy2` (2.2.2 y 2.3.2, listas de wheels consultadas en `https://pypi.org/pypi/gmpy2/…/json`).
