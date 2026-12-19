<!-- arena-ai-generated:v1 -->

# Auditoría independiente final de C1 — resolución contractual D-12 (commit `3a8ce532`)

**Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` · **Rama de publicación:** `arena/60e5f1f0-sdv-sdi-sgm-coderabbit-lab`
**Commit auditado:** [`3a8ce5326ce8f2e98ecda267ebf456838e09db4a`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/3a8ce5326ce8f2e98ecda267ebf456838e09db4a) («Documentar resolución contractual D-12 de C1», punta de `coderabbit/c1-d12/a1252bd4`) · **Base exacta (padre directo):** [`89da16f94680a37c0290e87568afbacfcc9506b8`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/89da16f94680a37c0290e87568afbacfcc9506b8)
**Diff:**5 archivos, **+141/−0**, todos `A` (altas): `experimentos/consenso_1/tests/test_d12_contract.py` (+30) y `auditorias/cierre_c1_d12/{INFORME.md,SHA256SUMS,comandos.sh,ejecucion.log}` (+111). Cero modificaciones, cero borrados.
**Informe principal auditado:** [auditorias/cierre_c1_d12/INFORME.md @3a8ce532](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/auditorias/cierre_c1_d12/INFORME.md)
**SHA-256 de los archivos del expediente (recalculados,4/4 = `SHA256SUMS`):** test `b482bb29…`, INFORME `48bdaa25…`, comandos `b4216b60…`, log `1acec62b…`.

**Dictamen global: PASS.** **Recomendación: SÍ — C1 puede cerrarse en su alcance técnico-sintético**, con las limitaciones explícitas de §9. Ningún hallazgo bloquea; no se ha declarado validación perceptual ni acústica (no ejecutada).

## 1. Método

```bash
git fetch origin 3a8ce5326ce8f2e98ecda267ebf456838e09db4a 89da16f94680a37c0290e87568afbacfcc9506b8
git log --format='%H %P' -1 3a8ce532…        # padre = 89da16f9… exacto
git diff --name-status 89da16f9… 3a8ce532…   #5×A, cero M/D
git worktree add --detach /tmp/d12 3a8ce532…
PYTHON=/tmp/d12/venv/bin/python bash auditorias/cierre_c1_d12/comandos.sh   # reproducción focalizada
sha256sum -c auditorias/cierre_c1_d12/SHA256SUMS                            #4/4 OK
```

Reproducción ejecutada por esta auditoría (Python 3.11.2, NumPy 2.4.6, SoundFile 0.14.0, libsndfile 1.2.2, Linux x86_64): **`Ran 1 test … OK` + `Ran 7 tests … OK`, exit 0** — idéntico en resultado al `ejecucion.log` publicado (entorno del expediente: Python 3.14.4, NumPy 2.5.5, Linux 6.18.67/glibc 2.43). No se repitieron suites completas: solo la prueba nueva y las siete regresiones focalizadas del propio expediente.

## 2. Objetivo 1 — D-12 resuelta sin `prior_weights` en C1 y sin alterar I4 · **PASS**

- **C1 no contiene `prior_weights`:** `git grep prior_weights 3a8ce532 -- experimentos/consenso_1` devuelve **solo** el test nuevo `test_d12_contract.py` (que lo rechaza). `experimentos/consenso_1/consenso.py` no lo declara, lo acepta como alias, lo convierte ni lo deriva.
- **I4 intacto:** el diff no incluye ningún archivo de `experimentos/consenso_4/` (donde `prior_weights` sí existe, preexistente y fuera de alcance).
- **La prueba demuestra el rechazo en las cuatro rutas:** [`test_d12_contract.py` L14–L30](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/experimentos/consenso_1/tests/test_d12_contract.py#L14-L30) — `4 rutas × 3 configuraciones = 12 subcasos`, todos con `assertRaisesRegex(c1.Blocked, …)`:
  1. `arithmetic` + `prior_weights` → cerrado por conjunto de claves («configuración incompatible»);
  2. `static` + `weights` válido + `prior_weights` → ídem (mismo motivo);
  3. `static` sin `weights` + `prior_weights` → «vector explícito» (el alias no suple el vector).
- **Trazas de código verificadas en la base:** el validador [`static_weights` L531–L541](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py#L531-L541) se invoca al inicio de [`render_branch` L665](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py#L665) **antes** del despacho de dominios (cardinalidad/dominio/suma idénticos en las cuatro rutas), y los conjuntos cerrados [`L680`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py#L680) (waveform) y [`L692–L693`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py#L692-L693) (complex/mask) rechazan cualquier clave extra, `prior_weights` incluido.
- **Discriminación correcta:** si `prior_weights` se convirtiera en alias, los subcasos 2 y 3 dejarían de lanzar `Blocked` y la prueba fallaría; el subcaso 1 solo probaría la ruta cerrada, por lo que la carga de la garantía recae — correctamente — en 2 y 3.

## 3. Objetivo 2 — Coherencia con I1 y con la ficha consolidada C1 V2 · **PASS**

- **I1 §6.2, L274–287** (verificado en G-mini_v2 @`9025a4e9`): define `weighting_scheme` (los cinco valores), `weights` por esquema, `fusion_domain` y el invariante «no negativos, suma unitaria, igualdad L/R»; **no existe ningún campo general `prior_weights`**. La decisión «sin equivalencia» reproduce exactamente lo que I1 declara.
- **Ficha consolidada C1 V2, §9, [L110–L117](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md#L110-L117)** (SHA verificado = `ac28b869…`): registra `[DOCUMENTED_FACT] Sin equivalencia prior_weights… la remisión de I4 permanece abierta en CR-01.2 D-12 (sin resolver, sin inventar prior ni fallback)`. El expediente cierra ese punto **sin contradecir** la ficha (la ficha ya documentaba la ausencia de equivalencia; lo abierto era la remisión) y **sin modificarla** — coherente con la inmutabilidad del historial, tal como el propio informe declara.
- **Matriz CR-01, [D-12, L101](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md#L101)** (verbatim verificado): la evidencia ya constataba que «I1 §6.2 … no define `prior_weights`» y que la matriz «no establece una equivalencia contractual general»; la pendiente («definir el referente y su correspondencia») se responde con «no hay referente en I1/C1». La suspensión alternativa de I4 no queda condicionada (la matriz ya lo advertía).
- **Instrucción de Will / alcance declarado:** el informe limita la resolución a C1 («separación contractual en C1»), declara no modificar I4 ni resolver sus decisiones operativas, y se presenta como expediente «para dictamen técnico de Cris y aprobación final de Will» — sin autoaprobación.

## 4. Objetivo 3 — Los cinco esquemas y sus dominios en la matriz · **PASS**

Matriz del informe contrastada rama a rama contra `render_branch` @base y contra la evidencia citada:

| Esquema | waveform | complex_stft | mask (proj/mag) | Verificación |
|---|---|---|---|---|
| `arithmetic` | Sí · B | Sí · B | Sí/Sí · B/F | `waveform()` sin pesos = 1/K; rechazo de vector explícito por conjunto cerrado; B incluye `test_selects_projected_real` (render `arithmetic×projected` vía [`verify_variant` L37 → `C1ProjectedReal.fixture` L45–L51](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/experimentos/consenso_1/tests/test_integracion_projected_real.py#L45-L51)); F aporta `test_arithmetic_static_phase_clipping_and_epsilon` (mag, ambos esquemas) |
| `static` | Sí · B+F | Sí · B | Sí/Sí · F en ambas | `static_weights` L531; B: `test_waveform`; F: `test_projected_real` (L27) + mag estático + `test_unified…` (pesos por rama compartidos L/R) |
| `frequency_bands` | No admitido | Sí · B | Sí/Sí · **H1** | `require(scheme != "frequency_bands", …)` en waveform; H1 @`42696f95`: `test_both_modes_against_independent_dft_and_stereo … ok` (7 PASS) |
| `time_smooth` | No admitido | Sí · B | Sí/Sí · **H2** | `require(… requiere mask_stft)`; H2 @`e9471c32`: `test_both_modes_against_dft_and_stereo … ok` |
| `time_frequency` | No admitido | Sí · B | Sí/Sí · **B** | B: `test_render_both_modes_against_dft_and_stereo_independence … ok` |

- **B** = log en la base exacta ([`validacion_c1_complex_stft/ejecucion.log` @89da16f](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/auditorias/validacion_c1_complex_stft/ejecucion.log)): **7 pruebas (Ran 7, OK) + 5 regresiones (Ran 5, OK)** — coincide con «7 complejas y 5 regresiones, salida exitosa»; las cinco regresiones son las descritas (selector en dos variantes, rechazo de selección mixta, `time_frequency` ambos modos con pesos conjuntos, `static/waveform`).
- Los **NO admitidos** de waveform coinciden con los `require` de rechazo en código. Todas las celdas «Sí» tienen ruta de código y evidencia citada existente; no detecté celdas sin respaldo.

## 5. Objetivo 4 — Prueba nueva de12 subcasos y siete regresiones · **PASS**

- **Evidencia publicada:** [`ejecucion.log`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/auditorias/cierre_c1_d12/ejecucion.log): línea de entorno (6.18.67/glibc2.43, 3.14.4, 2.5.5, 0.14.0, 1.2.2), `test_prior_weights_is_not_an_alias … ok`, `Ran 1 test`, `OK`; luego las siete regresiones `… ok`, `Ran 7 tests`, `OK`, `Código de salida: 0`. Totales «8 PASS, 0 FAIL, 0 BLOCKED» coherentes; los subcasos no se cuentan como métodos (declarado explícitamente;4×3=12 se sigue del código).
- **[`comandos.sh`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/auditorias/cierre_c1_d12/comandos.sh):** `set -euo pipefail`, una prueba nueva + exactamente siete regresiones nombradas (las mismas del log), `PYTHONPATH=experimentos/consenso_1/tests`. Reproducido por esta auditoría: **mismo resultado, exit 0** (§1); `sha256sum -c SHA256SUMS` → **4/4 OK**.
- Las siete regresiones cubren lo que el informe afirma: estático en `projected_real` y en `waveform` unificado con pesos distintos por rama, rechazo de vectores inválidos, tolerancia sin normalización y admisión de cero, rechazo de `arithmetic` con pesos explícitos, y máscara `magnitude_ratio` con ambos esquemas + configuraciones independientes por rama con WAV.
- Entorno del expediente no reproducible bit-a-bit aquí (versión de Python/NumPy/kernel distintos) — ver F-02.

## 6. Objetivo 5 — Integridad de módulos, CR-02, Core-4 y adaptador Termux · **PASS**

`git diff --name-status 89da16f9… 3a8ce532…` = **5×A**. No se modifican: `experimentos/consenso_1/consenso.py` (motor, selector global `variant` con las dos variantes CR-02 `avg_wave`/`projected_real` sin ampliar despacho), ningún módulo de Core-4, `test_adaptador_termux.py`, el adaptador Termux, contratos, CR-02, ni ninguna prueba existente. El commit **solo añade** la prueba D-12 y los cuatro archivos de evidencia, como declara su informe.

## 7. Objetivo 6 — Defectos contractuales, contradicciones, omisiones o excesos · **PASS con hallazgos menores**

- **Sin contradicciones ni excesos de validación detectados en el expediente:** cada afirmación comprobada resultó exacta (12 subcasos; validador previo al despacho; conjuntos cerrados; «sin equivalencia» = I1; matriz fiel; B/H1/H2 existentes con los resultados citados; ficha y matriz intactas). El informe delimita correctamente su alcance: «No constituye cierre global de C1», lista `NOT_EXECUTED` (campaña histórica de34, demás suites, Android/Termux, audio real, MVSEP, C7, integración productiva) y `NOT_EVALUATED` (calidad perceptual, alineación acústica, calibración acústica), y advierte que ni `static` ni `frequency_bands` tienen calibración acústica empírica acreditada — coherente con la ficha (`[PENDING_EXPERIMENTAL_VALIDATION]`).
- **F-01 (LOW) — Residuo documental en I4 no registrado por el expediente.** I4 §6.1 [L376–L382] sigue diciendo que, con K<3 en modo ciego, la rama «degrada determinísticamente a `prior_weights` **de Inv. 1**»; tras la decisión «sin equivalencia», esa atribución de procedencia queda sin respaldo en I1 (I4 conserva su propia clave y la suspensión alternativa, así que I4 sigue siendo operativo). El informe declara que no modifica I4, pero **no anota explícitamente este residuo** de atribución, que es la tensión contractual exacta que D-12 dejaba registrada en la matriz (L101, evidencia E). No bloquea el cierre de C1; se documenta aquí para constancia.
- **F-02 (INFO) — Entorno no bit-a-bit reproducible.** El expediente reporta Python 3.14.4/NumPy 2.5.5/Linux 6.18.67; la reproducción de esta auditoría (3.11.2/2.4.6/6.1.158) obtiene los mismos resultados, lo que refuerza la robustez del conjunto, pero la línea exacta del entorno publicado solo es verificable como registro.
- **F-03 (INFO) — Línea «Código de salida: 0» del log sin envoltorio publicado.** `comandos.sh` no emite esa línea (la añade el capturador); con `set -euo pipefail`, llegar al final implica exit 0, y esta auditoría reprodujo exit 0, por lo que la sustancia es verificable pese a que el anotador exacto no está publicado.

## 8. Objetivo 7 — Evidencia ejecutada / histórica reutilizada / no ejecutada

| Categoría | Contenido | Fuente |
|---|---|---|
| **Ejecutada en este encargo (expediente)** |1 prueba nueva (12 subcasos) + 7 regresiones, 8 PASS, exit 0 | `ejecucion.log` @3a8ce532 |
| **Ejecutada por esta auditoría (reproducción focalizada)** | Las mismas1+7, exit 0, en entorno distinto; `sha256sum -c` 4/4 OK; verificación estática de trazas de código y de las12 trazas de rechazo | §1, §2, §5 |
| **Histórica reutilizada (no re-ejecutada)** | Log B @base (7+5 OK); H1 @`42696f95` (7 OK); H2 @`e9471c32` (4+12 OK); ficha V2 @`ac28b869…`; matriz @`3b11d63b…`; I1/I4 @`9025a4e9` (G-mini_v2) | enlaces en §3–§5 |
| **NO ejecutado / NO evaluado** | Campaña histórica completa de34, demás suites completas, Android/Termux, audio real, MVSEP, C7, integración productiva; calidad perceptual, alineación y calibración acústica | `INFORME.md` del expediente (declarado) + confirmado: no se ejecutó nada de esto en esta auditoría |

## 9. Diferencias con el dictamen de Cris

**No existe dictamen previo de Cris publicado para este expediente:** sin comentarios de commit, sin checks con resultado, sin issues/PRs ni ramas de dictamen (búsqueda verificada). El propio informe se declara «expediente para dictamen técnico de Cris» — es decir, esta auditoría constituye la primera revisión independiente del commit; no hay un dictamen previo con el que diferir. Diferencias con revisiones anteriores de C1 (CR-01.1/CR-01.2, ficha V1→V2): ninguna relevante para este commit, que no toca lo que esas revisiones cubrieron.

## 10. Matriz de dictámenes

| Objetivo | Dictamen |
|---|---|
|1 · D-12 sin `prior_weights` en C1, I4 intacto | **PASS** |
|2 · Coherencia con I1 y ficha C1 V2 | **PASS** |
|3 · Cinco esquemas y dominios en la matriz | **PASS** |
|4 · Prueba de12 subcasos +7 regresiones | **PASS** |
|5 · Sin cambios en módulos/CR-02/Core-4/adaptador | **PASS** |
|6 · Defectos contractuales / excesos | **PASS** (F-01 LOW, F-02/F-03 INFO — no bloqueantes) |
|7 · Separación de evidencias | **PASS** |
| — | **Global: PASS** |

## 11. Recomendación inequívoca

**SÍ: C1 puede cerrarse en su alcance técnico-sintético.** La resolución D-12 es coherente con I1 y con la ficha consolidada C1 V2, introduce `prior_weights` en ninguna ruta de C1, deja I4 y todo módulo/CR-02/Core-4/adaptador intactos, y su prueba más sus regresiones quedan verificadas por reproducción independiente. Condiciones del cierre:

1. El alcance cerrado es **contractual-sintético**: no incluye ni declara validación perceptual ni acústica, calibración de pesos, ni calidad audible (todo `NOT_EVALUATED`/`PENDING_EXPERIMENTAL_VALIDATION`).
2. Siguen fuera del cierre: campaña musical (`READY_FOR_REAL_AUDIO` es una puerta aparte), Android/Termux como entorno de campaña, audio real, MVSEP y **C7 = NOT_EXECUTED**; la compatibilidad de fase real en `avg_wave` y la calibración `static`/`frequency_bands` permanecen pendientes conforme a la ficha.
3. F-01 queda como deuda documental de bajo riesgo: si se toca I4 en el futuro, corregir allí la atribución «`prior_weights` de Inv. 1» conforme a esta decisión (recomendación, no implementada por esta auditoría).

La decisión final de cierre pertenece a la dirección técnica (Will). Esta auditoría no implementa correcciones, no modifica archivos ni ramas del objeto auditado, no repitió suites completas y no ejecutó audio real, MVSEP, C7 ni pruebas Android.

## 12. Referencias

- Commit auditado: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/3a8ce5326ce8f2e98ecda267ebf456838e09db4a (padre `89da16f94680a37c0290e87568afbacfcc9506b8`; rama `coderabbit/c1-d12/a1252bd4`)
- Test D-12: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/experimentos/consenso_1/tests/test_d12_contract.py
- Expediente: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/tree/3a8ce5326ce8f2e98ecda267ebf456838e09db4a/auditorias/cierre_c1_d12
- Motor C1 @base: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py
- I1 §6.2: https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287 · I4 §6.1: https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L376-L382
- Ficha C1 V2: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md · Matriz CR-01 (D-12): https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md
- Auditorías Arena previas: C456 @`a2647c4…`, C5 @`04faa67…` (misma rama de publicación).
