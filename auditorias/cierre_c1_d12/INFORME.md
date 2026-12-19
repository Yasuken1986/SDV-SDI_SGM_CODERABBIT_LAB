<!-- coderabbit-ai-generated:v1 -->

# C1 — Resolución contractual D-12 y auditoría sintética focalizada

**Estado:** D-12 resuelta por separación contractual en C1 conforme a la instrucción de Will. Expediente para dictamen técnico de Cris y aprobación final de Will. No constituye cierre global de C1.

- **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`.
- **Base exacta y padre directo:** [`89da16f94680a37c0290e87568afbacfcc9506b8`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/89da16f94680a37c0290e87568afbacfcc9506b8).
- **Rama:** `coderabbit/c1-d12/a1252bd4`. El commit de este expediente se identifica en la entrega de publicación.

## Decisión

[I1 §6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287) define `weighting_scheme` y `weights`, sin un campo general `prior_weights`. La [ficha consolidada C1 V2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md#L110-L117) y [CR‑01.2 D-12](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md#L101) registraban como abierta la equivalencia con la referencia de [I4 §6.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L376-L382).

Se resuelve **sin equivalencia**: `weights` permanece en I1/C1. C1 no declara, acepta como alias, convierte ni deriva `prior_weights`; tampoco depende de I4. La ficha y la matriz históricas conservan el estado de sus respectivas revisiones. Este expediente registra la decisión posterior y no modifica I4 ni resuelve decisiones operativas de I4.

Se conservan los cinco esquemas. `arithmetic` aplica `1/K` implícito y rechaza un vector explícito. `static` exige una lista de exactamente K pesos numéricos, finitos y no negativos; admite cero y verifica `abs(math.fsum(weights) - 1.0) <= 1e-12`. No repara ni normaliza el vector aceptado. Cada rama aplica sus propios pesos de forma idéntica a L y R, sin mezclar señales de ambos canales. Ni la ponderación estática ni la frecuencial tienen calibración acústica empírica acreditada.

## Auditoría del estado conjunto

El [validador común de static](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py#L531-L541) precede al [despacho de dominios](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/experimentos/consenso_1/consenso.py#L665-L734). Por ello, cardinalidad, dominio numérico y suma se validan igual en las cuatro rutas. Los conjuntos cerrados de claves rechazan parámetros desconocidos. La prueba nueva verifica `prior_weights` con `arithmetic`, con `static` y vector válido adicional, y con `static` sin `weights`: 12 subcasos (4 rutas × 3 configuraciones).

| Esquema | `waveform` | `complex_stft` | `mask_stft` (projected_real / magnitude_ratio) |
| --- | --- | --- | --- |
| `arithmetic` | Sí · base B | Sí · base B | Sí / Sí · base B / focalizada F |
| `static` | Sí · base B + F | Sí · base B | Sí / Sí · F en ambas |
| `frequency_bands` | No admitido | Sí · base B | Sí / Sí · H1 |
| `time_smooth` | No admitido | Sí · base B | Sí / Sí · H2 |
| `time_frequency` | No admitido | Sí · base B | Sí / Sí · base B |

- **F:** casos existentes repetidos de forma focalizada en este encargo. Véase el inventario abajo.
- **B:** evidencia reutilizada del [registro publicado en la base exacta](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/89da16f94680a37c0290e87568afbacfcc9506b8/auditorias/validacion_c1_complex_stft/ejecucion.log): 7 pruebas complejas y 5 regresiones, salida exitosa. `test_all_five_schemes_against_full_dft` verifica los cinco esquemas; `test_phase_cancellation_and_stereo_independence` y `test_core4_branch_configs_geometries_and_wav` cubren independencia y configuración separada. Las cinco regresiones cubren el selector en las dos variantes históricas, el rechazo de selección mixta, ambos modos de máscara con pesos conjuntos y `static/waveform`. No se vuelven a contabilizar como ejecuciones nuevas.
- **H1/H2:** evidencia histórica anterior consultada para otros pesos en máscara: [frequency_bands (caso DFT para ambos modos)](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/42696f95dcc16800d0a32abf780e337befedc40c/auditorias/validacion_c1_frequency_bands/pruebas_nuevas.log) y [time_smooth (caso DFT para ambos modos)](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/e9471c3259274deb183b29de2237f556a57ce3a0/auditorias/validacion_c1_time_smooth/ejecucion.log). El despacho de ambas modalidades se inspeccionó en la base exacta; esas dos pruebas de máscara no se repitieron.

El selector global `variant` mantiene las dos variantes de CR-02 (`avg_wave` y `projected_real`), sin ampliar su despacho. No se modificaron `consenso.py`, el adaptador Termux, CR-02, Core-4, contratos, otros motores ni pruebas existentes. El diff añade únicamente la prueba D-12 y cuatro archivos de evidencia.

## Verificación ejecutada en este encargo

Ubuntu 26.04.1, Linux 6.18.67 x86_64, glibc 2.43, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Fixtures artificiales, sin servicios externos.

| Tipo | Prueba | Estado |
| --- | --- | --- |
| Nueva | `D12ContractTests.test_prior_weights_is_not_an_alias` (12 subcasos) | PASS |
| Regresión | `StaticWeightsTests.test_projected_real` | PASS |
| Regresión | `StaticWeightsTests.test_unified_different_branch_weights_shared_by_both_channels` | PASS |
| Regresión | `StaticWeightsTests.test_invalid_vectors` | PASS |
| Regresión | `StaticWeightsTests.test_tolerance_does_not_normalize_and_zero_is_allowed` | PASS |
| Regresión | `StaticWeightsTests.test_arithmetic_rejects_explicit_weights` | PASS |
| Regresión | `MagnitudeRatioTests.test_arithmetic_static_phase_clipping_and_epsilon` | PASS |
| Regresión | `MagnitudeRatioTests.test_independent_branch_configs_and_wav` | PASS |

**Totales actuales:** 1 prueba nueva y 7 regresiones, 8 PASS, 0 FAIL, 0 BLOCKED; código de salida 0 en la primera ejecución. Los subcasos no se contabilizan como métodos adicionales.

Desde la raíz, con Python 3.14 y las dependencias indicadas:

```bash
python -m venv /tmp/a1252-d12
/tmp/a1252-d12/bin/pip install 'numpy==2.5.5' 'soundfile==0.14.0'
PYTHON=/tmp/a1252-d12/bin/python bash auditorias/cierre_c1_d12/comandos.sh
sha256sum -c auditorias/cierre_c1_d12/SHA256SUMS
```

[Comandos exactos](comandos.sh) · [Registro íntegro de resultados](ejecucion.log) · [Inventario SHA-256](SHA256SUMS) (el manifiesto excluye su propio hash).

**NOT_EXECUTED:** campaña histórica completa de 34 pruebas, demás suites completas, Android/Termux, audio real, MVSEP, C7 e integración productiva. **NOT_EVALUATED:** calidad perceptual, alineación acústica y calibración acústica. La evidencia se limita al contrato y la cobertura sintética identificada.