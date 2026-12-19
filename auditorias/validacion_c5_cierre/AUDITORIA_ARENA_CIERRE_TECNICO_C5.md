<!-- arena-ai-generated:v1 -->

# Auditoría independiente de cierre técnico de C5 (Investigación 5)

**Repositorio de trabajo:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` · **Rama de publicación:** `arena/60e5f1f0-sdv-sdi-sgm-coderabbit-lab` · **Rama examinada:** `coderabbit/c5-nominal-termux-test/a1252bd4`
**Commit auditado:** `524e9bbd78d9f112e7ec048fe1cc154b42079a7d` («Separar las métricas de entorno del fixture nominal C5», punta de la rama examinada) · **Commit base exacto (padre directo):** `5ca4cef2ef2cfa85393098aa282e8832e12abe43`
**SHA-256 del test auditado:** `a65d292786b0adcc7f4c3575372d4f04627abe174efb6070b35561ce22f44a49` · **SHA-256 del fixture `report.json`:** `6cb2787b695c9512df2f380fc711e83ca527bb7326f3e6cc62f8c6a42ea93d88`
**WAV históricos declarados:** SDI `6814dc22c8d7078939618bb239ff1044e177115c976ccffe28f3b510bd7fe4e7` · SDV `77b1af20b57aa89ae851f64b6034f6ec208c5f1442f3d96f97fb5a4515def9ff`
**Commit de publicación:** se registra en el mensaje de commit (junto al SHA-256 de este informe) y en la entrega final de Arena; por auto-referencia no puede constar dentro del propio archivo.

**Dictamen global: PASS_LIMITED — C5 puede considerarse cerrada en su alcance sintético actual, sin autorización de audio real y con las limitaciones abiertas preservadas.** La decisión final de cierre es de la dirección técnica del proyecto; esta auditoría es revisión independiente y no aprueba nada por sí sola.

## 1. Método y comandos reproducibles

Todo el cuerpo factual de este informe se verificó con los siguientes comandos (entorno de la auditoría, 2026-12-13 UTC):

```bash
git fetch origin coderabbit/c5-nominal-termux-test/a1252bd4
git log --format='%H %P' FETCH_HEAD -1        # 524e9bbd… 5ca4cef2… (padre directo exacto)
git diff --stat 5ca4cef2… 524e9bbd…           # 1 archivo: test_alcance_sintetico.py, +30/−1
git show 524e9bb:experimentos/consenso_5/tests/test_alcance_sintetico.py | sha256sum   # a65d2927…
git show 524e9bb:auditorias/validacion_c5_integral/report.json | sha256sum             # 6cb2787b…
git worktree add --detach /tmp/c5/wt 524e9bbd…   # checkout limpio del commit auditado
```

Evidencias consultadas (refs en el laboratorio): rama examinada; rama de diagnóstico `coderabbit/c5-nominal-termux-diagnosis/a1252bd4` (`a980986`, hijo de la misma base `5ca4cef`); rama umbrela `coderabbit/respond-spanish-greeting/a1252bd4`; [issue #2 (linkat, OPEN)](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/issues/2); [informe de cierre operativo C4–C6](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/634ff11d0a82c7a19841030cee6dfe919e43ebb8/auditorias/integracion_c1_c6/INFORME_CIERRE_OPERATIVO_C4_C5_C6.md) (`634ff11`); checks, statuses y comentarios de commit del commit auditado (ninguno); repositorio `Yasuken1986/G-mini_v2` (el commit auditado no existe allí; ver hallazgo F-02).

## 2. Apartado A — Integridad del parche · **PASS**

1. **Cambio confinado.** `git diff --stat 5ca4cef… 524e9bb…` = un único archivo, `experimentos/consenso_5/tests/test_alcance_sintetico.py`, **+30/−1**. Cero archivos de producción tocados; el fixture `auditorias/validacion_c5_integral/report.json` no aparece en el diff y su SHA-256 en `524e9bb` es `6cb2787b…`, idéntico al registrado en la base por [SHA256_FUENTES del diagnóstico](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a9809860cbd391c758a4367acfe2f85925054652/auditorias/validacion_c5_integral/diagnostico_nominal_termux/SHA256_FUENTES). Núcleo `log_ratio_geom` intacto (no se introducen ratios aritméticos, `logit_mask` ni familias alternativas: el diff no toca `sintesis.py` ni ningún módulo de producción).
2. **Identidad de hashes declarados.** SHA-256 del test en `524e9bb` = `a65d2927…` ✓; SHA-256 del fixture = `6cb2787b…` ✓ (ambos recalculados con `git show COMMIT:RUTA | sha256sum`).
3. **`first == second` preservado.** [test_alcance_sintetico.py L58](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/experimentos/consenso_5/tests/test_alcance_sintetico.py#L58): `self.assertEqual(first, self.run_case("second"))` — reproducibilidad bit a bit dentro del mismo entorno.
4. **Exclusiones acotadas a la comparación histórica.** [L60–L79](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/experimentos/consenso_5/tests/test_alcance_sintetico.py#L60-L79): `deepcopy`, `del synthetic_provenance`, y solo se retiran `delta_stft` y `roundtrip.error` por rama (`branch_sdi`/`branch_sdv`) × canal (`L`,`R`) en `subTest` (L72). Es exactamente el juego de ocho campos que el diagnóstico Termux identificó como sensible al entorno ([diagnóstico L13–L19](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a9809860cbd391c758a4367acfe2f85925054652/auditorias/validacion_c5_integral/diagnostico_nominal_termux/INFORME.md#L13-L19)); el resto del informe se exige **igualdad exacta** (`assertEqual(historical_comparison, old)`, L79).
5. **Finitud y tolerancia del roundtrip.** L75–L78: `type in (int, float)`, `math.isfinite`, y `error <= 1e-10` solo para `roundtrip.error`. El diagnóstico justifica el criterio (señal no silenciosa: finito y ≤ 1e-10) y prohíbe usar 1e-10 como tolerancia de las demás métricas — el test lo respeta.
6. **Identidad binaria.** L81–L82: cada archivo de `first` byte idéntico al de `second`; L83–L89: `SDI.wav`/`SDV.wav` con SHA-256 exacto frente a las constantes históricas embebidas (`6814dc22…`, `77b1af20…`).
7. **Alcance del cambio.** Únicamente la prueba nominal reescrita (L56–L89) más los imports `hashlib.sha256` y `math` (L3, L5). Las seis pruebas de regresión del archivo (L91–L129) no se tocaron.

## 3. Apartado B — Validez de las pruebas Linux · **PASS_LIMITED**

**Resultado comunicado:** nominal 1 PASS + seis regresiones 6 PASS, ambos exit 0, trazables al `524e9bb`.
**Estado de la trazabilidad publicada:** los logs correspondientes **no están publicados** en ninguna sede comprobable (búsqueda documentada en §1: árbol de la rama examinada y de la rama umbrela, todos los `*.log` del laboratorio, issue #2, PRs, check-runs/statuses y comentarios de commit — vacíos). Conforme al criterio «no se aceptan resultados sin trazabilidad de ejecución», los resultados comunicados **no se aceptan como publicados** (hallazgo F-01).
**Verificación independiente de esta auditoría:** ambas corridas se **reprodujeron** en un worktree limpio de `524e9bb` (HEAD verificado, árbol limpio tras las corridas) con entorno: Python 3.11.2, NumPy 2.4.6, SoundFile 0.14.0, gmpy2 2.3.2, `PYTHONPATH=.:experimentos/consenso_1:experimentos/consenso_1/tests:experimentos/integracion_c1_c6/tests`:

```bash
python -B -s -m unittest experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_nominal_repetition -v
# → Ran 1 test in 0.273s / OK / exit 0   (log completo SHA-256 41c80c69f7c58ae015b40c246c6042ab88251ebb54e44572069143e1b7e2860d)

python -B -s -m unittest -v \
  experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_mix_missing \
  experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_guide_missing_even_at_zero_weight \
  experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_declared_real_and_mixed \
  experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_unknown_and_incomplete \
  experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_cross_bundle_claim \
  experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_false_claim_with_consistent_hashes_even_at_zero_weight
# → Ran 6 tests in 0.123s / OK / exit 0  (log completo SHA-256 035c7b3d5a7a0e419cf203169026811d9fd42a9a788d5acec86f7d1cff5043f9)
```

Extractos (la salida verbose `SCOPE_JSON` se omite; los archivos íntegros se regeneran con los comandos anteriores):

```text
CMD: PYTHONPATH=.:experimentos/consenso_1:experimentos/consenso_1/tests:experimentos/integracion_c1_c6/tests python -B -s -m unittest …ScopeTests.test_nominal_repetition -v
HEAD: 524e9bbd78d9f112e7ec048fe1cc154b42079a7d
PY: Python 3.11.2 numpy=2.4.6 soundfile=0.14.0 gmpy2=2.3.2
test_nominal_repetition (experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_nominal_repetition) ... SCOPE_JSON {case: first, …}
SCOPE_JSON {case: second, …}ok
----------------------------------------------------------------------
Ran 1 test in 0.273s

OK

EXIT_NOMINAL=0
```

```text
HEAD: 524e9bbd78d9f112e7ec048fe1cc154b42079a7d
test_mix_missing … ok · test_guide_missing_even_at_zero_weight … ok · test_declared_real_and_mixed … ok
test_unknown_and_incomplete … ok · test_cross_bundle_claim … ok · test_false_claim_with_consistent_hashes_even_at_zero_weight … ok
(el «ok» de cada prueba cierra su línea; en algunas va tras su SCOPE_JSON verbose, omitido aquí)
----------------------------------------------------------------------
Ran 6 tests in 0.123s
OK
EXIT_REG=0
```

Los siete tests del archivo son exactamente 1 nominal + 6 de regresión (`def test_` en L56, L91, L96, L103, L110, L118, L123), coherente con «1 PASS + 6 PASS». El resultado comunicado queda **reproducido y trazado** por esta auditoría; el hueco de trazabilidad publicada queda como F-01 (MED). Dictamen: **PASS_LIMITED**.

## 4. Apartado C — Validez de la prueba nominal en Android 16 / Termux · **PASS_LIMITED**

**Evidencia comunicada:** log del dispositivo `$HOME/c5-nominal-termux.ZaNS21.log` (Poco X6 Pro, ARM64, Android 16/Termux): `test_nominal_repetition … ok`, `Ran 1 test in 0.475s`, `OK`, `EXIT_CODE=0`; checkout desde la base, fast-forward a `524e9bb`, HEAD final = `524e9bbd…`; SHA-256 de test y fixture correctos.

**Evaluación:**
- El log del dispositivo **no es accesible** desde esta auditoría (reside en el teléfono; no está publicado en el repositorio — F-03), por lo que su contenido se toma como evidencia comunicada y se contrasta por coherencia interna.
- Coherencia verificada: el [diagnóstico Termux](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a9809860cbd391c758a4367acfe2f85925054652/auditorias/validacion_c5_integral/diagnostico_nominal_termux/INFORME.md) (L9) documenta que en la base `5ca4cef` la suite de **23 pruebas daba 22 PASS y 1 FAIL**, con el fallo exactamente en la comparación histórica por los ocho campos `delta_stft`/`roundtrip.error`. El commit auditado excluye precisamente esos ocho campos de la igualdad exacta (manteniendo finitud y `≤1e-10`), de modo que la prueba nominal focalizada **debe** pasar en el dispositivo — y el log comunicado lo confirma. Además, la reproducción de §3 en un **tercer** entorno (Python 3.11.2/NumPy 2.4.6, distinto del histórico 3.14.4/2.5.5 y del del dispositivo 3.14.6/2.5.4) refuerza la robustez transversal del fix (F-04).
- **No se afirma** que la suite completa (23 pruebas) haya corrido en el dispositivo con `524e9bb`: la evidencia de 23 pruebas pertenece a la base `5ca4cef` (22 PASS/1 FAIL) y **la suite completa en el dispositivo con el commit auditado queda NOT_EXECUTED**.

Dictamen: **PASS_LIMITED** (la prueba nominal focalizada queda acreditada como comunicada + coherente + reproducida en Linux; el log del dispositivo no es verificable desde aquí y la suite completa no corrió allí).

## 5. Apartado D — Integridad de los WAV históricos · **PASS**

- Los hashes declarados coinciden con el fixture: `outputs.branch_sdi.sha256 = 6814dc22…` y `outputs.branch_sdv.sha256 = 77b1af20…` dentro de `report.json` (`6cb2787b…`), verificados campo a campo, y con el listado independiente del [diagnóstico Termux (L38–L40)](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a9809860cbd391c758a4367acfe2f85925054652/auditorias/validacion_c5_integral/diagnostico_nominal_termux/INFORME.md#L38-L40).
- El repositorio **no contiene archivos WAV** (0 en el árbol de `524e9bb`): la integridad se verifica por la cadena de aserciones — el test exige en cada corrida nominal que los WAV generados reproduzcan exactamente esos SHA-256 (L83–L89) además de la identidad binaria `first`/`second` (L81–L82). La corrida nominal independiente de §3 **pasó esas aserciones**, es decir: en el entorno de la auditoría los WAV regenerados son idénticos byte a byte a los históricos.
- **Identidad binaria ≠ perceptual ≠ validación acústica:** este apartado acredita únicamente identidad de archivo; no dice nada sobre calidad percibida ni constituye validación acústica de la síntesis.

Dictamen: **PASS**.

## 6. Apartado E — Limitaciones que siguen abiertas · **PASS**

Las seis limitaciones exigidas permanecen abiertas en el estado examinado, con evidencia citable:

| # | Limitación | Evidencia de que sigue abierta |
|---|---|---|
| 1 | Contrato de admisión de audio real | [Cierre C4–C6 L24](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/634ff11d0a82c7a19841030cee6dfe919e43ebb8/auditorias/integracion_c1_c6/INFORME_CIERRE_OPERATIVO_C4_C5_C6.md#L24): «Pendiente: aprobar un contrato separado de **admisión real**»; matriz L41: C5 `BLOCKED` «Falta aprobar un contrato separado de admisión real». El test rechaza todo lo no sintético (L42–L45: `synthetic_scope_rejected`, `stage=admission`) — no existe puerta de admisión para audio real. |
| 2 | Autoridad/procedencia de originales | Cierre L24 («autoridad»); [INFORME C5 L11](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/auditorias/validacion_c5_integral/INFORME.md#L11): «Los registros son ficticios… No se contacta a proveedores». |
| 3 | Vinculación verificable originales↔Mix | Cierre L24: «vínculo de originales con el Mix» pendiente de contrato. |
| 4 | Alineación y polaridad | Cierre L24; INFORME L11: «el cotejo no mide alineación acústica» (los residuales cero y polaridad coherente del fixture son sintéticos, no acústicos). |
| 5 | Invariantes de componentes activos/inactivos | Cierre L24: «invariantes de todos los activos e inactivos» pendientes. |
| 6 | Calibración acústica de `num_eps`, `den_eps_amp`, `mix_energy_floor`, `Mmax` | [INFORME C5 L13](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/auditorias/validacion_c5_integral/INFORME.md#L13): «Parámetros de fixture sin calibración musical»; cierre L24: «ni reutilizar parámetros sintéticos como valores operativos». Valores vigentes en fixture (sintéticos, sin calibrar): `num_eps=3.725290298461914e-09`, `den_eps_amp=9.313225746154785e-10`, `mix_energy_floor=9.094947017729282e-13`, `Mmax=2.0`. |

Adicional (no exigido, abierto): [issue #2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/issues/2) — EACCES de `linkat` en Termux, `BLOCKED`, «no declarar cerrado ni habilitar audio musical» mientras no se resuelva; **este cierre no lo cierra**.

Núcleo `log_ratio_geom` sin cambios; no se proponen ratios aritméticos, `logit_mask` ni familias alternativas (el diff no toca producción).

Dictamen: **PASS**.

## 7. Apartado F — Alcance exacto del cierre · **PASS_LIMITED**

- **Dentro del alcance (cerrable):** síntesis certificada sintética de C5 — recetas `c5_tones_v1`, fixture nominal reproducible, transacción dual de WAV con diagnóstico, barrera de alcance (rechazo de reclamos no sintéticos), métricas de entorno separadas de la igualdad histórica, identidad binaria de salidas. Con las pruebas de §3 y la evidencia de §4, este alcance queda **técnicamente cerrado**.
- **Fuera del alcance (NO cerrado):** audio real, MVSEP y **C7 = NOT_EXECUTED**; admisión real (limitación 1); `READY_FOR_REAL_AUDIO` para la campaña musical (matriz del cierre L41: C5 `BLOCKED`); linkat/Termux (issue #2); suite completa en el dispositivo (NOT_EXECUTED en `524e9bb`); C1/C2/C3 no se reabren; el motor **no** queda habilitado para uso real.
- El cierre no cambia parámetros sintéticos a operativos ni modifica producción/fixtures.

Dictamen: **PASS_LIMITED**.

## 8. Matriz de resultados

| Apartado | Elemento | Dictamen |
|---|---|---|
| A | Integridad del parche `524e9bb` (diff, hashes, aserciones) | **PASS** |
| B | Validez de las pruebas Linux (1 nominal + 6 regresión, exit 0) | **PASS_LIMITED** (F-01: logs publicados no localizados; reproducción independiente satisfactoria) |
| C | Validez nominal Android 16/Termux | **PASS_LIMITED** (F-03: log no verificable desde aquí; suite completa NOT_EXECUTED en dispositivo) |
| D | Integridad WAV históricos SDI/SDV | **PASS** |
| E | Las 6 limitaciones siguen abiertas | **PASS** |
| F | Alcance exacto del cierre (sintético) | **PASS_LIMITED** |
| — | **Global** | **PASS_LIMITED** |

## 9. Hallazgos

- **F-01 (MED)** — Los resultados Linux comunicados (1 PASS + 6 PASS, exit 0) no tienen logs publicados en ninguna sede comprobable; sin trazabilidad publicada no se aceptan como tales. Mitigado por la reproducción independiente de §3. *Recomendación (no implementada):* publicar junto a evidencias futuras el log con HEAD, versión de entorno y código de salida.
- **F-02 (LOW)** — El encargo nombra `Yasuken1986/G-mini_v2` como repositorio, pero el commit `524e9bb`, la rama `coderabbit/c5-nominal-termux-test/a1252bd4` y todos los artefactos C5 auditados residen en `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`; en G-mini_v2 no existen (404 verificado). Localizador a corregir en futuros encargos.
- **F-03 (LOW)** — El log Android reside solo en el dispositivo (`$HOME/c5-nominal-termux.ZaNS21.log`); no hay copia publicada. *Recomendación (no implementada):* archivar el log (o su SHA-256) con la evidencia de cierre.
- **F-04 (INFO)** — La reproducción en un tercer entorno (Python 3.11.2/NumPy 2.4.6) refuerza que el fix separa correctamente métricas sensibles al entorno sin relajar el resto.

Ningún hallazgo CRÍTICO/ALTO; ninguno bloquea el cierre sintético.

## 10. Conclusión general

**Sí: C5 puede considerarse cerrada en su alcance sintético actual, sin autorización de audio real**, con dictamen global **PASS_LIMITED** y bajo las condiciones:

1. el cambio está confinado al test autorizado (producción y fixture intactos, `log_ratio_geom` intacto);
2. las pruebas Linux 1+6 con exit 0 quedan **reproducidas y trazadas** por esta auditoría, pese a no estar publicadas (F-01);
3. la prueba nominal en Android/Termux queda acreditada como evidencia comunicada y coherente, **sin** afirmar la suite completa en el dispositivo;
4. los WAV históricos conservan identidad binaria verificada (≠ perceptual ≠ acústica);
5. las seis limitaciones permanecen abiertas, más el bloqueo linkat (issue #2);
6. **C7 = NOT_EXECUTED**; audio real, MVSEP y campaña musical siguen sin autorización; el motor no queda habilitado para uso real.

La decisión final de cierre es de la dirección técnica del proyecto. Esta auditoría no crea parches correctivos, no modifica código ni fixtures, no reabre C1/C2/C3 y no ejecuta audio real, MVSEP ni C7.

## 11. Referencias

- Commit auditado: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/524e9bbd78d9f112e7ec048fe1cc154b42079a7d (padre `5ca4cef2ef2cfa85393098aa282e8832e12abe43`; rama `coderabbit/c5-nominal-termux-test/a1252bd4`)
- Test auditado: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/experimentos/consenso_5/tests/test_alcance_sintetico.py
- Fixture: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/auditorias/validacion_c5_integral/report.json (`6cb2787b…`)
- Diagnóstico Termux (8 campos): https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a9809860cbd391c758a4367acfe2f85925054652/auditorias/validacion_c5_integral/diagnostico_nominal_termux/INFORME.md
- INFORME C5: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/524e9bbd78d9f112e7ec048fe1cc154b42079a7d/auditorias/validacion_c5_integral/INFORME.md
- Cierre operativo C4–C6: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/634ff11d0a82c7a19841030cee6dfe919e43ebb8/auditorias/integracion_c1_c6/INFORME_CIERRE_OPERATIVO_C4_C5_C6.md
- Issue linkat: https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/issues/2
- Auditoría previa C456 (publicada): https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a2647c4fd2d90a547c3c2b0b6e4e99e534298a17/auditorias/integracion_c1_c6/AUDITORIA_ARENA_REVISION_TECNICA_C456.md
