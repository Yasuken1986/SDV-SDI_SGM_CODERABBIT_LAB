# Auditoría independiente Arena — C2 v0.1 (piloto sintético de consenso robusto)

**Objeto auditado:** rama `coderabbit/c2-clasificacion-final/a1252bd4`
- **Base:** `3d5b8847e55817c302f82bae2dbb89c3f7846b6c` (C2 v0.4)
- **Final:** `ee065885894db65807f74a01ed898961e0f65a8f` (7 commits adelante,0 atrás)
- **Alcance:** `experimentos/consenso_2/` (4 módulos +4 archivos de pruebas), `auditorias/validacion_c2_{piloto,adaptador,coordinador_mix,robusto_v0_1}/`
- **Dictamen:** **PASS_LIMITED — ACEPTAR C2 v0.1 en alcance sintético** (ver §10-§11)

**Rama de publicación:** `arena/c2v01-auditoria-ee065885`, cuyo padre directo es exactamente `ee065885894db65807f74a01ed898961e0f65a8f`. Este informe es el único archivo que publica; no se modifican el objeto auditado ni sus evidencias.

##0. Método, entorno y trazabilidad

Auditoría estática + reproducción focalizada. Sin WAV/audio real, sin MVSEP, sin modelos, sin Android/Termux, sin C7, sin integración de C2 al motor principal, sin correcciones al objeto. Ninguna campaña completa se repitió.

- **Revisión matemática y de estados:** lectura íntegra de los4 módulos en la punta (`git show ee065885:<archivo>`), contrastada con Investigación 2 (G-mini_v2 `9025a4e9`, §§6.1-6.3), C2 v0.4 (`3d5b884`, `auditorias/continuidad/DISEÑO_OPERATIVO_CONSENSO_2_V0_4.md`) y ficha Antigravity V2 §11.
- **Reproducción focalizada (§9):** worktree aislado en `/tmp/c2wt` sobre `ee065885894db65807f74a01ed898961e0f65a8f` (HEAD verificado, árbol limpio), entorno declarado **Python 3.11.2 / NumPy 2.4.6** (venv propio `/tmp/c2/venv`, distinto del del expediente: Python 3.14.4 / NumPy 2.5.5), `PYTHONPATH=experimentos/consenso_2:experimentos/consenso_2/tests`, `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1`.
- **Citas:** todos los números de línea se verificaron con `git show ee065885:… | cat -n | sed -n '…'` contra la punta auditada.

##1. Integridad de la cadena (objetivo1)

`git log --reverse`, `git rev-list --count`, `merge-base --is-ancestor` y difusión por commit:

| # | Commit | Padre | Archivos | Informe asociado |
|---|---|---|---|---|
|0|`3d5b8847…` (C2 v0.4) | — | base documental | diseño |
|1|`b329800a…` | `3d5b8847…` | A: `mediana_mascaras.py`, `test_mediana_mascaras.py` | — |
|2|`2ee882b1…` | `b329800a…` | A: `validacion_c2_piloto/AUDITORIA_COMPATIBILIDAD_MASK_STFT.md` (auditoría estática, sin código) | propio |
|3|`e3af30f3…` | `2ee882b1…` | A: `adaptador_mascaras.py`, `test_adaptador_mascaras.py` | — |
|4|`c67b5513…` | `e3af30f3…` | A: `coordinador_mix.py`, `test_coordinador_mix.py`; **M:** `adaptador_mascaras.py` | — |
|5|`9318d69b…` | `c67b5513…` | A: `consenso_robusto.py`, `test_consenso_robusto.py`; **M:** `adaptador_mascaras.py`, `test_adaptador_mascaras.py`, `validacion_c2_piloto/INFORME…`, `SHA256SUMS` | piloto + adaptador |
|6|`365605c0…` | `9318d69b…` | **M:** `consenso_robusto.py`, `test_consenso_robusto.py`, `validacion_c2_robusto_v0_1/{INFORME,intento_inicial.log,SHA256SUMS}` | robusto |
|7|`ee065885…` | `365605c0…` | **M:** `consenso_robusto.py`, `test_consenso_robusto.py`, `validacion_c2_robusto_v0_1/{INFORME,SHA256SUMS}` | robusto (corrección de clasificación) |

- Cadena **lineal,7 commits,0 atrás**; ningún commit toca audio, WAV ni integración con el motor.
- **Correspondencia con los informes:** piloto declara base `b329800a…` (commit del kernel) ✓; adaptador declara base `e3af30f3…` ✓; coordinador declara base/padre `365605c0…` ✓; robusto declara padre directo `9318d69b…` y corrección `ee065885…` ✓.
- **Correcciones posteriores (`365605c→ee065885`, `9318d69→365605c`):** revisadas diff a diff → solo añaden/separan los tres campos de clasificación (`admission_status`, `consensus_execution_status`, `irls_convergence_status`) y su regla de `NOT_APPLICABLE`; **sin cambios de fórmulas ni de lógica numérica**.
- Difusión global `git diff 3d5b884 ee065885 --stat`: **25 archivos, +2193/−0**.

##2. Revisión matemática de los cinco estimadores (objetivo2)

Referencias: `experimentos/consenso_2/mediana_mascaras.py` y `consenso_robusto.py` @`ee065885`.

###2.1 Mediana (`mediana_mascaras.py`)
- Forma `(K,2,T,F)`, `K≥3`, `T,F>0`, dtype entero/flotante (`kind in "iuf"`): L15-23.
- Ordena por el eje K (`np.sort`), centro impar = elemento central; **K par = media central en `float64` o dtype más ancho** (`result_type(dtype, float64)`): L28-33. Coincide con I2 §6.1 (impar exacto, par promedio central) y con la nota del INFORME piloto (preservación de dtype para impar).
- Salida sin compartir memoria con la entrada: docstring L10-11.

###2.2 `trimmed_mean` y `winsorized_mean` (`consenso_robusto.py`)
- `_config` L31-34: `p_low`/`p_high` enteros ≥0 y **núcleo `k − p_low − p_high ≥ 2`** → C2 v0.4 §9.4 ✓.
- Orden global por K en `float64`/dtype más ancho L148; núcleo `values[lo:hi]` L149-150.
- **Trim:** media del núcleo L151-152.
- **Winsorized:** núcleo + `p_low·y_(p_low)` al principio + `p_high·y_(p_high)` al final, dividido entre **K total** (no entre el núcleo): L153-154. Fórmula exacta de I2 §6.3.A y de la regla de la investigación (`recortes`, `winsor`) ✓; denominador correcto.

###2.3 Escala MAD y prior
- θ₀ = mediana por celda L157; **MAD = mediana de `|x − θ₀|`** L160; **σ = max(1.4826·MAD, sigma_min)** con `sigma_min>0` obligatorio (`_config` L38-47) L161 → I2 §6.3.A ✓ (MAD de desviaciones, cte 1.4826, suelo positivo).
- Prior uniforme `1/K` documentado en `prior="uniform_1_over_k"` L164 (los pesos se normalizan por masa L93-94) ✓ I2 §6.2.

###2.4 Pesos, función objetivo y actualización
- `_weights` L50-60: Huber `w =1/max(|r|, ε)` (1 fuera de la escala); Tukey `w =(1−(r/c_T)²)²` si `|r|≤c_T`, `0` si `|r|>c_T` (peso cero individual) ✓.
- `_objective` L62-78: Huber `ρ =½·min(|r|/δ,1)²`; Tukey `ρ =r²/6` si `|r|≤c_T`, `c_T²/6` si no ✓ I2 §6.3.A.
- `_update` L80-82: `Σwr / Σw`; no finito → `invalid_objective` ✓.
- Convergencia por celda: `|θ_{t+1} − θ_t| < tol` estricto (`tol>0`, `_config` L38-47) → `converged` L105-106; iteraciones acotadas por `max_iters≥1` (entero) L36-37, bucle L89.

###2.5 Fallback, denominadores, empates y no finitos (`_irls_cell` L84-120)
| Situación | Comportamiento | Línea |
|---|---|---|
| residuo/ pesos no finitos (intermedio) | `invalid_intermediate` → **ninguna salida**, BLOCKED | L91-96, L101-104, L181-183 |
| `masa ≤ den_eps` | retorno de **θ₀** + `all_weights_zero`/`denominator_insufficient` (contador `irls_fallback_zero_weight`) | L97-99, L171-172 |
| último iterado no finito | retorno de **θ₀** + `last_iterate_nonfinite` (no finito nunca se propaga) | L102-103, L173-176 |
| objetivo no finito al evaluar | `invalid_objective` → BLOCKED | L113-114 |
| sin convergencia: Huber con empate | conserva θ₀ + `non_converged_initial` (no degrada) | L117-120, L173-176 |
| sin convergencia: empate Tukey | `tukey_objective_tie` → **BLOCKED** (regla pendiente: §9.6 la exige bloquear hasta resolver) | L115-116, §9.6 de C2 v0.4 |
| sin convergencia: mejora | candidato acotado a [0,1] (`np.clip`) + `non_converged_candidate[_bounded]` | L109-119 |
| salida fuera de [0,1] o no finita | `invalid_output` → BLOCKED | L185-187 |

La comparación de objetivo se hace **solo tras agotar `max_iters`** entre θ₀ y el último candidato acotado L109-112, con comentario que remite a I2 §6.3.A.3 L109 ✓. Celdas con `output None` abortan la rama completa (nunca una mezcla parcial) L181-183.

##3. Separación de estados (objetivo4)

Tres campos + status global, todos en el reporte de `consensuar_rama` (`consenso_robusto.py`):

- `admission_status` = estado del adaptador (`PASS_LIMITED`/`BLOCKED`), copiado sin tocar L130-132.
- `consensus_execution_status`: `BLOCKED` por defecto L131; `COMPLETED` **solo** si la ejecución terminó con salida válida L188.
- `irls_convergence_status`: `None` inicial L132; tras completar: `FULL_CONVERGENCE` **solo si todas las celdas convergieron** (`counts["converged"] == result.size`) y `PARTIAL_FALLBACK` en cualquier fallback/no-convergencia L189-192; `NOT_APPLICABLE` únicamente para estimadores no-IRLS completados (mediana/trim/winsor) L193-194.
- **Fallback válido nunca se presenta como convergencia completa** ✓ (regla L189-192; reproducción §9: `test_fallback_valido`, `test_convergencia_completa`).
- **Configuración/método inválido nunca con éxito:** `_config` lanza (`robust_method`, `parameter_keys`, `insufficient_k_for_tukey`, `invalid_trim_counts`, `max_iters`, claves con valor ≤0 o no finito; L15-47) y el llamador lo captura → `status=BLOCKED` con el motivo, `irls_convergence_status` permanece `None`, sin `COMPLETED` L135-139. Corrección `ee065885` verificada: `NOT_APPLICABLE` solo se asigna al completar (diff365605c→ee065885, L193-194); el informe robusto actualiza esa afirmación ✓.
- Dominio/modo no soportados (`fusion_domain != "mask_stft"` o `mask_extraction_mode != "projected_real"`) → excepción **antes** de clasificar (L127-128), nunca un éxito.
- `coordinar_ramas` delega en `coordinar_mix` L198-200: `PASS_LIMITED` exige `mix_identity=VALIDATED` **y** ambas ramas `PASS_LIMITED` (coordinador L77-78); si falta una rama → `NOT_VALIDATED` → `BLOCKED` L72-78.

##4. Frontera de admisión (objetivo5)

`adaptador_mascaras.py` @`ee065885` — entrada exacta y lote estricto:

1. **Identidad de contexto:** claves exactas `CONTEXT_KEYS` (L15-16) — extra faltante o sobrante rechaza (`context_fields`, L38-40).
2. **Identidad Mix/rama/target_scope:** `branch ∈ SCOPES` con parejas `branch_sdv/instrumental_full`, `branch_sdi/full_vocal_with_reverb` (L13, L41-45); `mix_sha256` y `branch_config_sha256` con formato SHA-256 real (64 hex, `_sha`, L48-49); `grid_id` no vacío (L50-51).
3. **Dimensiones/canales:** `frames,bins ≥1` enteros (L52-53); canales exactamente `["L","R"]` (L54-57); dtype declarado canónico `i/u/f` (L58-65).
4. **Por guía — identidad y unicidad:** claves exactas `GUIDE_KEYS` (L17, L80-83); `guide_id` no vacío y **sin duplicados** (L84-88); `model_id` no vacío, `model_config_sha256`/`source_sha256`/`mask_sha256` SHA-256 (L89-93); **igualdad declarada de la guía con el contexto en todas las claves** (`type` y valor idénticos: branch, scope, modo, shas, rejilla, frames, bins, channels, dtype — L94-103).
5. **Máscara — tipo/rango/finitud/SHA real:** `ndarray` real sin máscaras (L105-106); dtype idéntico al del contexto (L107-108); forma exacta `(2, frames, bins)` (L109-110); todos finitos (L111-112); rango `[0,1]` sin clipping (L113-114); **`mask_sha256` declarado == SHA-256 real calculado** (`mask_sha256(mask)`, L29, L115-116).
6. **Lote completo o rechazo:** `policy="synthetic_strict_batch"` (L126); cualquier guía rechazada o `K<3` → lote completo rechazado, sin subconjunto automático, sin reducción de K (`k_withheld` registra las retenidas; L139-145); motivo único `invalid_guide_in_batch`/`insufficient_k` (L140). Nada de `clip`/`resample`/`transpose` silenciosos (rechazos en L104-116).

C2 v0.4 §8.1/§8.2/§8.3: identidad/correspondencia ✓, cardinalidad ✓, dimensiones/representación ✓, NaN/Inf ✓, ausencia de transformación silenciosa ✓, causa del rechazo identificada ✓, ramas independientes ✓ (cada llamada valida por separado; el coordinador no recalcula nada). **Brechas declaradas:** frecuencia de muestreo/longitud de audio y procedencia verificable de archivos no son comprobables en un lote de solo-máscaras — el reporte lo declara con `provenance_scope="synthetic_declared_not_authenticated"` (L137) y el INFORME adaptador lo lista como pendiente.

##5. El coordinador ¿autentica la identidad común del Mix? (objetivo6)

**Respuesta: no autentica — solo coteja declaraciones sintéticas, y así está etiquetado.** `coordinador_mix.py` @`ee065885`:

- `_read_branch` valida la estructura por rama: estado del adaptador `PASS_LIMITED/BLOCKED` y coherencia máscara-estado (L21-24), `branch` declarada == esperada (L30-33), `mix_sha256` con forma SHA-256 (L34-38), canales `["L","R"]` (L39-44), `sample_rate`/`sample_count` opcionales enteros >0 (L45-51).
- La "identidad común" se reduce a **igualdad de campos declarados entre ramas** (`mix_sha256`, `channels`, y `sample_rate`/`sample_count` solo si ambos la declaran): L63-71. **No existen bytes del Mix en el piloto**: un mismo digest falso declarado por ambas ramas pasaría el cotejo.
- `mix_identity.scope = "synthetic_declared_not_authenticated"` lo declara explícitamente (L80). `identity`: `NOT_VALIDATED` si falta una rama (L72-73), `REJECTED` si hay incidencias, `VALIDATED` si no (L74-75).
- Hallazgo de precisión (F-02, §8): `identity=REJECTED` se dispara con **cualquier** incidencia de rama (p. ej. `invalid_adapter_status`), no solo con desajustes de identidad; y un campo opcional presente solo en una rama no se compara ni genera incidencia (L65-71). Es más estricto en un caso y más laxo en el otro, pero nunca produce un falso `PASS_LIMITED`.

##6. Contraste con Investigación 2, C2 v0.4 y ficha Antigravity (objetivo7)

| Requisito | Fuente | Estado en el código |
|---|---|---|
| Mediana: K≥3, impar exacto/par promedio central | I2 §6.1, §6.3.A | ✓ (§2.1) |
| `p_low+p_high` enteros, núcleo ≥2 | C2 v0.4 §9.4 | ✓ (`_config` L31-34) |
| Tukey K≥4 | C2 v0.4 §9.6 (bloquear insuficiencia); ficha Antigravity: K≥3 con **K≥4 recomendado** | ✓ implementa el más estricto (`_config` L29-30), declarado en INFORME adaptador |
| IRLS: θ₀ mediana, MAD·1.4826 con suelo, prior uniforme, `tol>0`, `den_eps>0`, `max_iters≥1`, parámetros exactos | I2 §6.2-6.3.A | ✓ (§2.3-§2.5) |
| Denominador bajo → θ₀ + contador | I2 §6.3.A, C2 §9.6 | ✓ L97-99, L171-172 |
| Último iterado no finito → θ₀ + contador | C2 §9.6 | ✓ L102-103 |
| Intermedio inválido → pendiente | C2 §9.6 | ✓ → BLOCKED sin salida (§2.5) |
| Empate Tukey → **bloquear** hasta resolver | C2 §9.6 (literal) | ✓ `tukey_objective_tie` → BLOCKED (L115-116). Nota: I2 §6.3.A.3 proponía "elegir el menor"; la decisión posterior (§9.6) manda y está implementada |
| Huber sin convergencia/empate → conservar θ₀ | I2 §6.3.A | ✓ L117-120 |
| Modo conjunto `joint_lr_distance` (acoplamiento L/R) | I2 §6.3.B, C2 §6.2 | **No implementado** — documentado como alternativa con **regla de parada pendiente de especificación** (C2 v0.4 §6.2); no implementar una regla incompleta es correcto. Anotado en §9 |
| Estilos de estimador declarados (mean/winsor/geometric/median/huber/tukey) | I2 §6.1 | C2 v0.1 implementa **mediana, trimmed, winsorized, Huber, Tukey**; `mean`, `geometric`, `joint_lr` no implementados (alcance del piloto) |
| Campos de manifiesto §11.2 (número de iteraciones, etc.) | C2 §11.2 | Parcial: `iterations` por celda en `irls_events` (L178-180); `sha256_config`, `sha256_dataset`, `sha256_code`, `git_commit` no reclamados (pendiente declarado en INFORME piloto) |
| Estado del proyecto `Investigación 2` aprobado | I2 línea27 | **Pendiente de edición en G-mini_v2** (fuera del LAB; ya anotado en los INFORMEs C2; ver F-03) |

##7. Alcance limitado explícito (objetivo8)

Verificado en código, no solo en declaraciones:

1. **Consenso robusto acepta solo `mask_stft` + `projected_real`:** `consensuar_rama` lanza `requires_mask_stft_projected_real` y clasifica `BLOCKED` sin ejecutar para cualquier otro par (L127-132).
2. **Adaptador contempla `magnitude_ratio` pero eso no demuestra procesamiento:** `MODES = {"projected_real", "magnitude_ratio"}` (L14) lo admite en admisión; sin embargo el consenso lo rechaza (punto1) — coherente con el INFORME adaptador ("ambos modos… no autoriza a mezclarlos"; el procesamiento robusto de `magnitude_ratio` queda pendiente). Test `test_sdi_magnitude_valido` solo acredita admisión, no consenso.
3. **`complex_stft` y `waveform` NO implementados:** el gate L127-128 los bloquea; `I2` los lista como métodos de fusión (§6.1) — diferencia declarada, no oculta.
4. **Core-5 y MVSEP no ejecutados/validados:** ninguna ejecución, descarga de modelo ni referencia de elegibilidad Core-5 en los logs o scripts (solo lectura documental); el piloto usa K=4 sintético. `melband11/4` sigue abierto según el propio expediente.
5. **Política estricta = piloto sintético, no producción:** `policy="synthetic_strict_batch"` (adaptador L126), docstrings "SYNTHETIC PILOT" (mediana L1, adaptador L1, robusto L1), `provenance_scope="synthetic_declared_not_authenticated"` (L137). Ningún archivo del piloto afirma aprobación para producción.

##8. Hallazgos por severidad

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **F-01** | **LOW** | `auditorias/validacion_c2_adaptador/SHA256SUMS` quedó **desactualizado en la punta**: su entrada de `adaptador_mascaras.py` (`a91e81a41a1ad44ccd1ac8338eac9fd8f1fefcff7b624c4729d0902d9261385c`) corresponde a `e3af30f3…`; el archivo fue modificado en `9318d69b…` (+9/−4: extracción de `admitir_mascaras`, conducta preservada). `sha256sum -c` → **FAIL en1 de11 entradas** en `ee065885`. Mitigación: el manifiesto del INFORME robusto **sí** cubre el hash vigente y verifica11/11 ✓. Corrección recomendada sin tocar el objeto (§11). | manifiestos `validacion_c2_{piloto,adaptador,coordinador_mix,robusto_v0_1}/SHA256SUMS`; `git show` de ambos commits |
| **F-02** | INFO | `mix_identity.status` puede quedar `REJECTED` por incidencias que no son de identidad (p. ej. `invalid_adapter_status`) y un campo opcional (`sample_rate`/`sample_count`) presente en solo una rama no se compara ni se señala: el cotejo es de **declaraciones** (sección5). Sin impacto sobre el gate de éxito (`PASS_LIMITED` sigue exigiendo `VALIDATED` + ramas `PASS_LIMITED`). | `coordinador_mix.py` L21-24, L65-75 |
| **F-03** | INFO | Trazabilidad de autorización: C2 v0.4 §1.3 exige que la aprobación documental **no autorice por sí sola** la implementación; el registro de esa autorización (encargo a la rama CodeRabbit) reside fuera del repositorio, como en C1/C456. La edición del estado `Investigación 2` en G-mini_v2 sigue pendiente (§6, última fila). | C2 v0.4 §1.3; INFORMEs C2 ("pendiente de auditoría de Cris") |

No hay hallazgos MEDIUM/CRITICAL: las matemáticas, la clasificación de estados y la frontera de admisión están correctas y fueron reproductions verificadas (§9).

##9. Evidencia: reproducida vs solo inspeccionada (objetivo9)

###9.1 Reproducida (focalizada, entorno declarado §0)
- **27 de60 pruebas actuales** (`Ran 27 tests … OK`, exit0) en `ee065885`/Python 3.11.2/NumPy 2.4.6:
  - `ConsensoRobustoTest` (9): identidad de los5 estimadores, cardinalidad par/impar, recorte/winsor frente a C1, Huber MAD=0, Huber sin convergencia no es éxito iterativo, Tukey converge+peso cero individual, Tukey fallback θ₀, denominador en el límite, Tukey empate bloqueado.
  - `ReporteCorrectivoTest` (8): no_irls, convergencia_completa, fallback_valido, tukey_empate, intermedio_invalido, ultimo_iterado_no_finito, compatibilidad_admision, metodo_o_config_rechazados_no_clasifican — cubren el objetivo4 completo.
  - `AdaptadorTest` (5): incompatibilidades de metadatos, forma/dtype/no-finitos/rango, K insuficiente y duplicados, sin reducción automática de K, contexto inválido/guía incompleta.
  - `CoordinadorTest` (5): mismo_mix, hash_distinto, ramas_intercambiadas, sdv_bloqueada, mascara_ausente_en_resultado_valido.
- Entorno distinto al del expediente (Py3.14.4/NumPy2.5.5) — declaración exigible; sin efecto sobre los resultados.

###9.2 Solo inspeccionada (sin re-ejecutar, sin justificación de repetición)
- Campañas históricas: **13** (piloto), **11** (adaptador), **13** (coordinador), **52** (robusto) — verificadas por sus `ejecucion.log` (cada uno con `Ran N … OK`) y sus manifiestos; el `intent_inicial.log` del robusto confirma `Ran 51 … FAILED (failures=1)` con el fallo documentado (`test_tukey_converge_y_peso_cero_individual`) ✓.
- Manifiestos: `sha256sum -c` en los4 directorios → piloto ✓, coordinador ✓, robusto ✓ (11), adaptador **1 FAIL (F-01)**.
- Diffs de correcciones posteriores, INFORMEs (4), `AUDITORIA_COMPATIBILIDAD_MASK_STFT.md`, I2 §§6.1-6.3, C2 v0.4 (1739 líneas), ficha Antigravity V2 §11.

##10. Implementado vs falta

**Implementado y verificado:** kernels (mediana, trim, winsor, Huber, Tukey IRLS), clasificación de estados completa, frontera de admisión estricta por lote, cotejo coordinador de declaraciones, trazabilidad por rama/guía, reportes + manifiestos + logs de las4 validaciones, correcciones de clasificación `365605c/ee065885`.

**Falta (declarado o acotado, sin impacto en el dictamen):** `mean`/`geometric`/`joint_lr_distance` (esta última con parada pendiente de especificación), consenso de `magnitude_ratio`/`complex_stft`/`waveform`, validaciones de SR/longitud/audio y procedencia auténtica (imposibles en lote sintético de máscaras), campos §11.2 `sha256_config/dataset/code/git_commit`, elegibilidad Core-5, política de admisión parcial, edición del estado de Investigación 2 en G-mini_v2, e iSTFT/etapa posterior `(1−M)·X` (fuera de C2 v0.1).

##11. Dictamen y recomendación

**Dictamen global: PASS_LIMITED.**

**Recomendación inequívoca: SÍ — C2 v0.1 puede aceptarse en alcance sintético** (piloto de máscaras declaradas, lote estricto, sin audio). Las cinco matemáticas, la separación de estados (fallback ≠ convergencia completa; configuración inválida nunca como éxito) y la frontera de admisión son correctas; la cadena de7 commits es íntegra y coherente con sus informes;27 pruebas focalizadas se reprodujeron con éxito. El único defecto (F-01) es de documentación de evidencia, con manifiesto alterno íntegro, y no afecta el código ni los resultados.

**Condiciones:** la aceptación **no** se extiende a producción, audio real, MVSEP, Core-5 ni integración al motor (§7); el alcance queda limitado a `mask_stft/projected_real` y al lote sintético estricto.

**Siguiente acción mínima (sin nueva investigación):** corregir o anotar la entrada obsoleta de `auditorias/validacion_c2_adaptador/SHA256SUMS` para que verifique `sha256sum -c` en la punta vigente (o retirar ese manifiesto y dejar el hash vigente cubierto por el manifiesto del robusto, que ya verifica11/11). Todo lo demás queda como está.

##12. Comandos de verificación

```bash
git fetch origin coderabbit/c2-clasificacion-final/a1252bd4 3d5b8847e55817c302f82bae2dbb89c3f7846b6c
git log --reverse --format='%H %P' 3d5b8847e55817c302f82bae2dbb89c3f7846b6c..ee065885894db65807f74a01ed898961e0f65a8f
git rev-list --count 3d5b8847e55817c302f82bae2dbb89c3f7846b6c..ee065885894db65807f74a01ed898961e0f65a8f   # 7
git diff --stat 3d5b8847e55817c302f82bae2dbb89c3f7846b6c ee065885894db65807f74a01ed898961e0f65a8f        # 25 +2193/−0
git show ee065885894db65807f74a01ed898961e0f65a8f:experimentos/consenso_2/consenso_robusto.py | cat -n
git worktree add --detach /tmp/c2wt ee065885894db65807f74a01ed898961e0f65a8f
cd /tmp/c2wt && PYTHONPATH=experimentos/consenso_2:experimentos/consenso_2/tests \
  python3 -m unittest -v <27 pruebas seleccionadas>     # Ran 27 tests … OK (exit0)
cd auditorias/validacion_c2_adaptador && sha256sum -c SHA256SUMS    # 1 FAIL (F-01); idem en los otros3 → OK
```

---
*Auditoría independiente Arena (C2 v0.1). Sin aprobaciones propias: el dictamen es una revisión; la decisión final corresponde a la dirección técnica.*
