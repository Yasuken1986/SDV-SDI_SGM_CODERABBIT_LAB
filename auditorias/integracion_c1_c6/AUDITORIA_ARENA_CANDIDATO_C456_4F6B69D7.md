# Auditoría Arena — Candidato C4/C5/C6 (integración controlada)

**Objeto:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`, commit `4f6b69d726342af25b43a6e0e6af88b60b71cab7`
**Base técnica y padre directo:** `8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d` (verificado: `git rev-parse4f6b69d7^` = base exacta; `rev-list --count base..commit` = 1)
**Rama del candidato:** `coderabbit/publicacion-controlada-c456/a1252bd4` (tip `4f6b69d7…`; un commit posterior `86945532…` añade solo `INFORME_PUBLICACION_CONTROLADA_C456.md`, +36, sin tocar el objeto)
**Árbol del candidato:** `ba985a4480594d78a80a983a97995248a21c5f54`
**Dictamen global:** **PASS_LIMITED** — aceptable en alcance sintético; **NO aceptado para activación de audio real** hasta cerrar F-01 (§8).

##1. Alcance revisado e integridad

**Archivos del candidato (los4 del encargo, diff `+379/−0`, nada más):**

| Archivo | Cambio | Líneas |
|---|---|---:|
| `experimentos/consenso_4/consenso.py` | M | +6 |
| `experimentos/integracion_c1_c6/consensos.py` | M | +41 |
| `experimentos/integracion_c1_c6/revisados.py` | A | +121 |
| `experimentos/integracion_c1_c6/tests/test_cierre_c456.py` | A | +211 |

- **C1, C2, C3 y las investigaciones no se alteran:** el diff toca exclusivamente esos4 archivos (`git diff --name-status base..commit`); los motores `consenso_1/2/3`, `consenso_5/{sintesis,certificador,nucleo_log_ratios}.py` y `consenso_6/h3.py` permanecen **idénticos a la base** (verificado por ausencia en el diff) — por tanto el núcleo `log_ratio_geom`, el certificador y la barrera de alcance **no se debilitan** (§3).
- **Integridad del parche reproducida de forma independiente:** `c456.patch` (SHA-256 `86e7aa6414367fd99d22076dede5ed5a5019da6ca8b158eb5018c99c706fedb7`, evidencia en `8a942e5f…/evidencias_cierre_c456/`) aplicado con `git apply` sobre un worktree limpio en `8e13a4a5` → `git write-tree` = **`ba985a4480594d78a80a983a97995248a21c5f54` = árbol del candidato** ✓.
- **Relación con la auditoría previa de Arena (`a2647c4`, PASS_LIMITED,3 LOW):** el contenido es el mismo parche que esa auditoría revisó sobre esta base; los3 LOW siguen presentes (F-02/F-03/F-04 de este informe). Este informe añade el examen §5 (autorización de audio real) que la previa no trató como hallazgo material.
- Ningún merge/rebase/reset/force-push; el candidato no toca la rama LAB (`arena/…` sigue en `c4551a3`).

##2. Revisión C4 — **PASS_LIMITED**

| Requisito | Evidencia | Estado |
|---|---|---|
| Admisión y ejecución estadística diferenciadas | `revisados.py` `_c4_branch` L22-38: `case.admit(name,3)` → `state["admission"]="PASS_LIMITED"` (L27) **antes** de `render_admitted_branch` (L29-30); `preparacion.py` `admit_c4_manifest` devuelve `processing="NOT_EXECUTED"` (L205) sin invocar DSP; test `test_c4_admission_distinct…` parchea `process_channel` para probar que la admisión corre sin DSP (test L68-77) | ✅ |
| `render_admitted_branch()` usa exactamente las muestras admitidas | `consenso_4/consenso.py` L348-353 (`render_branch` = `check_config` → `admit` → paso directo) y L356-411: la función nueva consume `ids`/`guides` recibidos sin re-admitir ni sustituir (`prior_weights(config, ids)` L359; `spectra` desde `guides` L376); `_c4_branch` pasa los mismos objetos devueltos por `case.admit` (revisados L24→L29) | ✅ |
| Comprobaciones de configuración, prior, K, QP y definitud positiva | `check_config` L74-101 (modos, parámetros positivos, perfil STFT, bordes de banda, ajustes QP enteros/positivos L98-101); `prior_weights` L104-122 (`k>=3` «insufficient_models» L107, `0<min_model_weight<1/k`, claves exactas, normalización por banda dentro de `sum_tol`, uniforme por defecto); definitud en `process_channel` L226-251 (`regularized_correlation_not_positive_definite`, `solve_qp` con certificado y respaldo a prior) | ✅ |
| Ramas independientes | `revisados.py` L76-91: `try/except` por rama dentro del bucle; el fallo de una rama no interrumpe la otra; test `test_rejected_guide_only_leaves_other_valid_branch` (L122-131): guía con hash inválido → rama SDV `BLOCKED`, SDI `PASS_LIMITED`, inventario destino = solo `SDI.wav`+`report.json` | ✅ |
| Fallos sin WAV parciales presentados como válidos | `render_admitted_branch` solo escribe WAV tras cero fallos (L401-410; `write_verified` L326-345 con staging + readback + `hardlink_to` sin reemplazo L344); `revisados` elimina el WAV de la rama fallida (L90-91) y retira `export` del informe (L86); test export-failure (L152-168): estado `FAIL`, solo `SDV.wav`+`report.json`, sin staging `.c456-*` | ✅ |
| Salidas/informes con hashes y geometría verificables | `_inspect_export` (`consensos.py` L48-65): SHA-256 del contenedor, geometría (frames/SR/canales), hash de muestras `f64le`, finitud; `render_admitted_branch` publica `wav_sha256` (L409); informe global lleva `mix.sha256`, `manifest_sha256`, `config_sha256` (revisados L72-73); test verifica `hashes(dest)[path]==export.sha256` y geometría (L62-65, L82) | ✅ |

Nota (F-04): la nueva superficie pública `render_admitted_branch` asume configuración ya validada (docstring L357); ambos llamadores existentes validan antes — LOW heredado.

##3. Revisión C5 — **PASS_LIMITED**

| Requisito | Evidencia | Estado |
|---|---|---|
| `certified_synthesis` solo con configuración exacta | `consensos.py` L292-296: si `c5_mode` está presente → `c5_mode=="certified_synthesis"` **y** `set(request)=={synthetic_fixture,c5_mode,case_root,mix,wav_estimates,trusted_review,branches,output_subtype}` exacto; cualquier campo de más/faltante o modo distinto → `invalid_c5_certified_synthesis_request` | ✅ |
| `SyntheticCase` verifica recetas y guías inactivas antes de STFT | `sintesis.py`: prueba del Mix en `__init__` (receta `tones/silence` L69, `_verify_samples` L83-84); guías: `model_family=="synthetic"` (L97-98), prueba con binding exacto `mix_sha256/branch/guide_id/job_id/model_id` (L99-101), verificación de muestras por guía (incluida la inactiva `scaled_left/right`, L104-109) — todo antes de cualquier celda; test L202-211 parchea `Grid.analyze` para fallar si la STFT arranca: rechazo con `counts.visited==0`, destino inexistente | ✅ |
| Núcleo `log_ratio_geom`, certificador y barrera de alcance no debilitados | Los archivos `nucleo_log_ratios.py`, `certificador.py`, `sintesis.py` **no aparecen en el diff**; el despacho sin `c5_mode` sigue siendo solo intermedio (`consensos.py` L224-234: `status="BLOCKED", reason="c5_log_aggregate_without_synthesis_contract"` — nunca presenta síntesis); regresión `test_c5_intermediate_only` PASS | ✅ |
| Transacción de publicación dual: WAV previos ante colisión, aborte sin salidas incompletas | `sintesis.py` L364-375: staging `mkdtemp` → export + `report.json` con readback → **una sola** `renameat2(RENAME_NOREPLACE)` del directorio (`_publish` L311-318, flag1); colisión → `OSError` → `atomic_publish_failed` (L346, L377), `outputs` eliminado del diagnóstico (L385), staging `rmtree` (L374), WAV previos intactos vía `<destino>.failure.json` por enlace duro sin reemplazo (L392-397); test L189-201: hashes del destino idénticos tras la colisión | ✅ |
| Fallo `linkat`/enlaces en Termux explícitamente abierto | **Sin literal `linkat` en el árbol**; la primitiva afectada es el enlace duro (`os.link` `sintesis.py` L397; `hardlink_to` `consenso_4` L344) y `renameat2`. Permanece **ABIERTO**: `TRAZABILIDAD.txt` (evidencia `8a942e5f…`) declara «Revisión Android/Termux de estas conexiones: NOT_EXECUTED»; el informe de cierre declara «Nuevas pruebas en Termux: NOT_EXECUTED» y condiciona la campaña; `VIABILIDAD_ANDROID_16_TERMUX…` L5 mantiene sin demostrar «publicación de directorio sin reemplazo»; el propio candidato no añade ningún reclamo de resolución (su diff es solo código+tests). Falla cerrada en código (`Rejected`/`OSError`) | ✅ (abierto, no resuelto) |

Condición propia de C5: el informe de la entrega clasifica **C5 = `BLOCKED`** por «falta aprobar un contrato separado de admisión real» — coherente con F-01.

##4. Revisión C6 — **PASS_LIMITED**

| Requisito | Evidencia | Estado |
|---|---|---|
| H3 solo con activación explícita `variant="h3"` | `revisados.py` L100-101: `(method=="c4" and variant is None) or (method=="c6" and variant=="h3")`, si no `reviewed_requires_c4_or_explicit_experimental_h3`; test L100-102 (variante `None` → excepción y destino inexistente); en la ruta sintética, H3 exige spec `h3` explícita (`_c6` L162-181) | ✅ |
| `none_single_family` sigue siendo la opción predeterminada | Política documentada **sin entrada ejecutable** (contratos `CONTRATO_COMUN…V0_1_1` L20/L138: «no se propone implementarlo como método ni despachar a H3 por defecto»); no existe código que despache H1/H2 ni selección automática: `h3.py` solo expone `h3_des_bounded_aggregation` con `TOPOLOGY="h3_des_bounded_aggregation"` (L10) y `MODES=("linear_within_des","huber_within_des")` (L11) | ✅ |
| Logits anteriores a softmax y en la misma rejilla que las máscaras | `preparacion.py` `_DES.score` L172-174: `_, logits = i3._total_score(…)` con `logits = log(prior)+β·score` (`consenso_inv3.py` L693-700, **sin softmax**) guardados en `scores`; `h3.py` docstring L185-186 «I3 total logits, before margin selection»; la normalización exp ocurre dentro de H3 (`_instant_des` L45-58); rejilla: `scores.shape==(K,2,T,B)` exige que cada bin tenga banda y las bandas cubran todos los bins (`h3.py` L220-227) y `preparacion.py` L146-149 comprueba `h3_and_des_band_partitions_disagree` contra los cortes DES; test L110-111 verifica K≥3 y logits no constantes | ✅ |
| K global ≥3 y distinción K vs soporte local | `h3.py` L209-210 (`K>=3` global) + L212-215 (IDs únicos, dominios homogéneos); soporte local: `active=base>0` → Huber solo si `len(data)>=3` (L257-266), si no ruta lineal (L269-270) — «K global ≥3 y soporte efectivo 1–2 lineal» (contrato `CONTRATO_COMUN…V0_1_1` L138) | ✅ |
| Huber y ruta lineal conservan reglas y diagnósticos | Huber exige `HuberConfig` explícito con `max_iters≥1` y parámetros >0 (L194-199); la ruta lineal rechaza parámetros Huber (L201-202); `h3_huber_init_mode` limitado a `des_weighted_mean` (L192-193); trazas por celda (`route`, `irls`, `projection_fallback`, conteos L260-275) y `synthesis_status="NOT_EXECUTED"` (L279) | ✅ |
| Sin H1/H2 ni híbridos automáticos | `MODES` y la única función de agregación no admiten otras topologías (L11, L190); ninguna ruta del candidato invoca H1/H2 | ✅ |

##5. Seguridad de ejecución y publicación de `run_reviewed()`

**5.1 ¿Procesa audio real?** **Sí.** `_execute` construye `_ReviewedCase`/`WavPreparation` que leen el WAV del Mix declarado (`preparacion.py` L31 `c1.audio`) y las guías (`c1.load_branch` L45); `_c4_branch` ejecuta DSP real (`render_admitted_branch` → `process_channel`) y `_c6_branch` calcula STFT sobre el mix y exporta WAV (`_render_mask`). Las pruebas usan WAV artificiales, pero **la misma ruta acepta cualquier WAV real** que aparezca en un manifiesto revisado.

**5.2 ¿Barrera de autorización del propietario?** **No hay barrera explícita separada.** La única puerta es **documental**:
- `manifest["admission_mode"] == "reviewed_real"` (`revisados.py` L62) — un campo que el propio manifiesto declara;
- consistencia del registro de revisión externa (`_ReviewedCase.admit` L39-68: revisión `alignment_and_polarity == consistent`, artefacto de alineación con identidad exacta, `registry_sha256`) — **revisión de procedencia externa, no autorización de ejecución**;
- forma del destino (`_private_output_parent`) y `variant`/`method`.

No existe parámetro, firma, token ni registro de autorización del propietario distinto de esa admisión documental. El informe de la entrega lo reconoce (`READY_FOR_REAL_AUDIO` «no equivale a … una autorización de ejecución»; «No se autoriza la campaña»), pero **el código no lo impone**: cualquier llamada con un manifiesto `reviewed_real` y su registro procesa audio real hoy.

**→ F-01 (ALTA, material): la ruta revisada puede procesar WAV reales sin autorización explícita del propietario separada de la admisión documental.** **Protección mínima recomendada:** exigir en `run_reviewed()` un parámetro de autorización explícito e independiente (p. ej. `owner_authorization=` con valor literal/credencial verificable contra el registro de revisión), registrar su presencia en `report.json`, y rechazar por defecto (`BLOCKED`) sin él; mantener `admission_mode` como condición necesaria pero no suficiente.

**5.3 Publicación (destino, enlaces, solape, colisiones, staging, limpieza, sin sobrescritura):**
- Destino privado: padre resuelto sin enlaces (`resolve(strict=True)` vs `absolute()`), `os.open(O_RDONLY|O_DIRECTORY|O_NOFOLLOW)`, `fstat` exige uid propio y `&0o077==0` (`consensos.py` L265-283); test L170-179 (destino tras symlink y dentro de entradas → rechazo en C4 y C5).
- Sin solape mutuo con entradas (L272-274), nombre nuevo exigido (L268-269) y `FileExistsError` si el destino existe (revisados L107-108).
- Staging adyacente (`TemporaryDirectory(dir=parent)` L109) y **una** promoción sin reemplazo `publish(fd, stage.name, fd, path.name)` vía `renameat2(RENAME_NOREPLACE)` por descriptores (`adaptador_termux.py` `publish` L107-118; sin fallback a sobrescritura); readback byte a byte del `report.json` (L115-116); limpieza del temporal en `finally`/contexto (test: cero `.c456-*` tras colisión y fallo).
- Colisión preserva el destino previo (test L133-150: `previous` intacto, sin staging); la ruta C5 publica su propio diagnóstico sin reemplazar nada (§3).

**5.4 Clasificación de errores, estados por rama e informe global (`_execute` L56-95):**
- `FAIL` si falla tras admisión/como DSP (`stage` en processing/export, `admission` ya `PASS_LIMITED`, o `ArithmeticError`); `BLOCKED` si el rechazo es previo a DSP/preparación; por rama, con `reason` (L83-87).
- Fallo de una rama → WAV de esa rama eliminado, `export` retirado del informe, la otra rama conservada (test L122-131, L152-168).
- Global: `FAIL` si alguna rama `FAIL`; `PASS_LIMITED` solo si **ambas** `PASS_LIMITED`; si no `BLOCKED` (L92-94). `C7="NOT_EXECUTED"`, `aislamiento_mismo_uid=false` declarados (L71).

##6. Pruebas

- **Inspeccionadas (no repetidas):** evidencia de la entrega `validacion_linux.log` (SHA-256 `151b01cb600539c98be65751003603aaf520892953df8dd36af239fcd920d410` verificado): `Ran10 … OK` =8 nuevas (`test_cierre_c456.Cierre`)+2 regresiones (`test_c4_operational_dispatch_and_independence`, `test_c5_intermediate_only`),5,857 s, Python3.14.4/NumPy2.5.5/gmpy2 2.2.2.
- **Reproducidas (focalizado autorizado por el encargo):** las **mismas10 pruebas** en worktree aislado sobre `4f6b69d7` (árbol limpio), **Python 3.11.2 / NumPy 2.4.6 / SoundFile 0.14.0 / gmpy2 2.3.2 (MPFR)** — entorno distinto al de la entrega, declarado: `Ran 10 tests in 7.506s … OK`, exit0. Sin audio real, MVSEP, modelos, C7, Termux ni suites globales; no se repitieron campañas C1–C3.

##7. Hallazgos por severidad

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **F-01** | **ALTA (material)** | `run_reviewed` procesa WAV reales sin barrera de autorización del propietario separada de la admisión documental (`admission_mode="reviewed_real"` + registro de revisión = procedencia, no autorización). Protección mínima: §5.2 | `revisados.py` L62, L98-111; `preparacion.py` L31, L45, L56-64 |
| **F-02** | LOW | Ruta C5: el descriptor de padre validado no se reutiliza en `mkdtemp`/`_publish` (re-camino absoluto; ventana TOCTOU de mismo UID, fuera del modelo declarado `aislamiento_mismo_uid=false`; la ruta C4/C6 sí publica por fd) | `sintesis.py` L365, L371 vs `revisados.py` L118; heredado de `a2647c4` |
| **F-03** | LOW | `run_reviewed` propaga errores de entrada (parse/validación de manifiesto/configuración) sin emitir `<destino>.failure.json`, asimétrico con la ruta C5; ninguna prueba cubre esa excepción | `revisados.py` L102-104 (fuera del `try`); heredado de `a2647c4` |
| **F-04** | LOW | `render_admitted_branch` (superficie pública nueva) asume `check_config` ya ejecutado; contrato solo en docstring (ambos llamadores actuales validan) | `consenso_4/consenso.py` L356-359; heredado de `a2647c4` |
| **F-05** | INFO | La rama del candidato avanzó a `86945532…` con un informe de publicación (+36, solo documentación) posterior al objeto auditado; el árbol del candidato no cambia | `git diff 4f6b69d7 86945532` =1 archivo |

Sin hallazgos CRITICAL/MEDIUM: los seis bloques de revisión de §2-§4 pasan y la evidencia se reprodujo.

##8. Dictámenes

| Componente | Dictamen | Fundamento |
|---|---|---|
| **C4** | **PASS_LIMITED** | Admisión/ejecución diferenciadas, muestras exactas verificadas, config/prior/K/QP/definitud intactos, ramas independientes, sin WAV parciales, hashes/geometría verificables; límites: F-04 y condición F-01 para uso real |
| **C5** | **PASS_LIMITED** | Gate `certified_synthesis` exacto, recetas/guías verificadas pre-STFT, núcleos intactos, transacción dual conserva destinos y aborta sin salidas incompletas; `linkat`/enlaces en Termux **abiertos** y no reclamados como resueltos; límites: F-02 y contrato de admisión real pendiente (la entrega ya la clasifica `BLOCKED`) |
| **C6** | **PASS_LIMITED** | H3 solo con `variant="h3"`, `none_single_family` sin entrada ejecutable, logits pre-softmax en rejilla común, K global ≥3 con soporte local distinto, Huber/lineal con sus reglas/trazas, sin H1/H2 automáticos; límite: F-01 para su ruta revisada |
| **GLOBAL** | **PASS_LIMITED** | Integridad exacta,10/10 pruebas reproduciendo la evidencia, cero CRITICAL/MEDIUM |

**Recomendación inequívoca:** **ACEPTAR el candidato C4/C5/C6 en su alcance sintético** (artificiales/fixtures, `NOT_EXECUTED` de audio real/MVSEP/C7 declarado), **NO aceptar la activación de audio real** hasta implementar la protección mínima de F-01; mantener `NOT_READY/BLOCKED` de la entrega y el `NOT_EXECUTED` de Termux.

**Siguiente acción mínima (sin nueva investigación):** añadir la barrera de autorización explícita de F-01 en `run_reviewed()` (un parámetro verificable distinto de `admission_mode`, registrado en el informe y `BLOCKED` por defecto). Opcionales no bloqueantes: cerrar F-02/F-03/F-04; la validación Android/Termux sigue como pendiente explícito ya declarado.

##9. Comandos de verificación

```bash
git rev-parse 4f6b69d726342af25b43a6e0e6af88b60b71cab7^        # = 8e13a4a5…
git rev-list --count 8e13a4a5…4f6b69d7…                         # 1
git diff --name-status 8e13a4a5…4f6b69d7…                       # solo los 4 archivos
git rev-parse 4f6b69d7…^{tree}                                   # ba985a44…
# Integridad del parche:
git show 8a942e5f…:…/c456.patch > /tmp/c456.patch                # sha256 = 86e7aa64…
git worktree add --detach /tmp/w 8e13a4a5… && cd /tmp/w && git apply /tmp/c456.patch && git add -A && git write-tree
# = ba985a44… (árbol del candidato)
git show 8a942e5f…:…/validacion_linux.log | sha256sum           # 151b01cb…d410
# Reproducción focalizada (venv Python3.11.2/NumPy2.4.6/gmpy2 2.3.2):
PYTHONPATH=<raíz>:<raíz>/experimentos/integracion_c1_c6/tests:<raíz>/experimentos/consenso_1/tests \
python -m unittest experimentos.integracion_c1_c6.tests.test_cierre_c456 \
  experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c4_operational_dispatch_and_independence \
  experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c5_intermediate_only
# → Ran 10 tests … OK (exit 0)
```

---
*Auditoría independiente Arena — candidato C4/C5/C6. Dictamen = revisión técnica; la decisión final (incluida la protección F-01 y cualquier activación de audio real) corresponde a la dirección técnica.*
