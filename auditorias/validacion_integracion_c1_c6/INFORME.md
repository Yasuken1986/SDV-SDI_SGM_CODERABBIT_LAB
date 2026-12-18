<!-- coderabbit-ai-generated:v1 -->

# C1–C6 — Integración sintética de consensos independientes

**Resultado: cinco pares SDV/SDI exportados en casos sintéticos; C5 comprobado como núcleo intermedio, con exportación bloqueada.** Esta rama es candidata para auditoría de Cris. Sus resultados no autorizan evaluación musical ni acreditan procedencia, alineación o calidad perceptual. C7: `NOT_EXECUTED`.

## Base, fuentes y divergencias

Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`. Rama: `coderabbit/integracion-sintetica-c1-c6/a1252bd4`. Base y padre directo: `70565b5c56bcd904e5f1aa055aa8cacf1de43d42`. El commit de publicación se identifica en el historial de este archivo; el manifiesto de hashes fija los bytes probados sin una referencia circular al commit.

| Fuente | Revisión importada | Alcance |
|---|---|---|
| C1 CR-02 | [70565b5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/70565b5c56bcd904e5f1aa055aa8cacf1de43d42) | Base directa, motor sin cambios; ambas variantes Core-4. |
| C2 | [365605c](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/365605c35a8cbb2b526339f4fec9ba573174feac) → [ee06588](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/ee065885894db65807f74a01ed898961e0f65a8f) | El segundo commit es descendiente del primero y corrige el estado de métodos inválidos. Se conservan consenso robusto, adaptador, coordinador y mediana. Se agregan imports relativos para uso como paquete en dos módulos, preservando los imports históricos en el contexto original. |
| C3 operativo | [d2090cc](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/d2090ccef57b2ba2b1968e215efc9584f564a719) | CLI, motor operativo y dependencias existentes de lectura, verificación y WOLA. C1 no se sustituye por código del módulo histórico. |
| C3 S08 y fallback | [6a102b0](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/6a102b02f101dd531cd097b0a0bc40bd9aada1b8) | Núcleo y [evidencia complementaria](../validacion_c3_s08_fallback/INFORME.md) preservados como línea auxiliar. La reducción local S08 registró exactamente 0.5; la prueba API alcanzó el fallback porque un riesgo igual a 1 está fuera del intervalo de la ruta normal. La limitación histórica se conserva. |
| C4-1B | [19132a9](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/19132a9a103cc83daec5c67ce1a066ce33580263) | Piloto de QP, verificación de definitud positiva de R_reg y reporte de desacuerdo; conserva exigencia de fixture sintético. |
| C5 | [e8a083b](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/e8a083bcf2594347a76d559b6565e23a73e44212) | Núcleo con blob `5c040b1cf9c9cf5647ca764ee89f84aad7e8e0c3`, idéntico a [f03c64c](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/f03c64c64c918b5e7ecb18229ea463249a0589e5); campaña N01–N16 conservada como evidencia histórica. |
| C6 H3 v0.1.2 | [031bc68](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/031bc6896256f902fbc40464a8e8110ae56ba598) | DES, agregación lineal o Huber según soporte, K global ≥ 3; núcleo y evidencia sin cambios. |

[Inventario exacto de fuentes y hashes](fuentes.json): 92 rutas cotejadas (incluido el motor C1 de la base), 90 idénticas y dos cambios limitados a imports. Los manifiestos históricos siguen referidos a sus campañas y commits, con los SHA antiguos de los dos módulos C2 preservados. El [SHA256SUMS de integración](SHA256SUMS) identifica la copia actual. No se importaron archivos de audio. Las pruebas y los artefactos nuevos se encuentran en `experimentos/integracion_c1_c6/` y `auditorias/validacion_integracion_c1_c6/`.

## Contrato del flujo común

La función [run_synthetic](../../experimentos/integracion_c1_c6/consensos.py) recibe `method` (`c1` a `c6`), un diccionario `request` y un destino nuevo con padre existente. Exige `synthetic_fixture=True`: es una declaración del expediente y no prueba el origen. Las invocaciones son independientes; no se agregan métodos. El informe común devuelve `branch_sdv` y `branch_sdi`; cada rama exitosa identifica su WAV, frecuencia de muestreo, frames, canales, subtipo, SHA-256 del contenedor y SHA-256 de las muestras decodificadas con layout intercalado float64 little endian. El estado global es `PASS_LIMITED` si ambas ramas entregan un WAV verificable, `BLOCKED` si alguna no puede entregar audio, o `FAIL` ante una verificación de exportación fallida o un fallo del ejecutor identificado. Para las CLI se conserva el informe nativo en `native/report.json`, con hash y código de salida. No se altera la política nativa de salida parcial o conjunta. El selector no presupone que SDV + SDI = Mix.

| Método | Entrada adicional de `request` | Ruta |
|---|---|---|
| C1 | `config` Core-4 con una variante explícita y `trusted_review` | CLI de CR-02. El informe común registra variante solicitada, despachada y exportada. |
| C3 | `manifest` operativo con `tau_config` explícito por rama | CLI operativa. No sustituye el cálculo por el núcleo de pruebas S08. |
| C4 | `config` y `manifest` del piloto C4-1B | CLI de C4, con exportación y estados propios. |
| C2, C5, C6 | `case_root`, descriptor `mix` comprobado por el cargador C1 y mapa `branches` | Un Mix en común; cada rama recibe solo sus propios datos. La ausencia o el rechazo de una rama no invalida automáticamente la otra. |

**C2/C6.** Cada rama declara `stft_params` completos (FFT, hop, convención de padding, ventanas de análisis y síntesis) y `context` con rama, alcance (`instrumental_full` para SDV o `full_vocal_with_reverb` para SDI), hash del Mix, orden `["L","R"]` e identidad de rejilla calculada por `mask_grid`. La rejilla cubre geometría, forma `(2,T,F)` y perfil STFT; coincidencia de dimensiones no basta. C2 recibe `guides`, `method`, `params` y el contexto completo del adaptador existente, que comprueba hashes de las máscaras y homogeneidad. C6 recibe `values` con forma `(K,2,T,F)`, `total_scores` con forma `(K,2,T,B)` y `h3` con las opciones nativas e IDs en orden; el primer eje de ambos arrays tiene ese orden. El puente H3 se limita a `soft_mask_proj`; el núcleo importado conserva su soporte propio. No se impone igualdad de rejilla entre ramas si cada una concuerda con su STFT.

Tras verificar COLA/NOLA y el roundtrip mediante `Transform`, la síntesis por canal es `iSTFT((1 − máscara_consensuada) · STFT(Mix))`. Es la ruta documentada para [I2 §6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L258-L299) y aplica la resta independiente y el contrato de máscara real de [I6 §§2–3, 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md). Reutiliza STFT, iSTFT y exportación de C1; no cambia la extracción ni introduce valores por defecto, clipping o corrección de fase. El informe conserva el diagnóstico de C2 y de H3. El campo nativo `synthesis_status=NOT_EXECUTED` de H3 se refiere a su núcleo; la síntesis externa consta por separado en `export`.

**C5.** Cada rama aporta solo `L` y `R`, cada uno con los argumentos nativos `log_ratios` y `weights`. El resultado estructurado por canal y los errores provienen del núcleo v0.2. Aunque los cuatro sean válidos, el informe registra `c5_log_aggregate_without_synthesis_contract` y no escribe WAV.

## Evidencia de ejecución

Linux x86_64/glibc 2.43, Ubuntu 26.04.1; Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Sin servicios externos. Los WAV se generaron artificialmente en directorios temporales y no se publicaron. Las comparaciones de muestras repetidas no exigen identidad de todo el contenedor RIFF: C3 ya documenta históricamente D06 (contenedor variable con muestras iguales). D06 no se reejecutó ni se contabilizó. La regresión C1 se limitó al despacho de ambos métodos y al escenario de salida parcial; la de C2, a su interfaz de reporte en el modo de importación anterior.

Comandos desde la raíz del repositorio (la ruta del intérprete pertenece al sandbox; para reproducir fuera, usar un entorno con las versiones enumeradas):

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_1/tests /tmp/c1-avg-integ-venv/bin/python -m unittest -v experimentos.integracion_c1_c6.tests.test_consensos
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_1/tests:experimentos/consenso_2:experimentos/consenso_2/tests /tmp/c1-avg-integ-venv/bin/python -m unittest -v test_integracion_unificada.C1UnifiedTests.test_selects_avg_wave test_integracion_unificada.C1UnifiedTests.test_selects_projected_real test_integracion_unificada.C1UnifiedTests.test_local_failure_before_and_after_dispatch test_consenso_robusto.ReporteCorrectivoTest.test_compatibilidad_admision_configuracion_y_coordinador test_consenso_robusto.ReporteCorrectivoTest.test_metodo_o_configuracion_rechazados_no_clasifican
sha256sum -c auditorias/validacion_integracion_c1_c6/SHA256SUMS
```

[Integración](ejecucion_integracion.log): 8 PASS. [Regresión focalizada](ejecucion_regresion.log): 5 PASS. Ambos comandos terminaron en 0, sin casos seleccionados fallidos, bloqueados o sin ejecutar. [Resultados individuales](resultados.json). El [primer intento](intento_inicial.log) tuvo dos errores de preparación dentro del mismo caso C1: la fixture histórica necesitaba un `ROOT` en el módulo cargado. El arnés lo suministra en forma temporal. La [corrida intermedia](ejecucion_intermedia.log) pasó antes del ajuste final de trazabilidad de variantes y serialización del reporte; no se acumulan intentos ni campañas históricas.

| Consenso | Estado de la integración | Evidencia y límites |
|---|---|---|
| C1 | PASS_LIMITED | Las dos variantes Core-4 coinciden con su salida nativa y respetan geometría, despacho y repetición. Regresión focalizada de salida parcial. |
| C2 | PASS_LIMITED | Mediana contrastada con ganancias analíticas; Huber conserva diagnóstico de convergencia. Cambiar solo SDV-L no cambia SDV-R ni SDI; el hash contradictorio bloquea solo la rama afectada. Otros estimadores siguen disponibles en el núcleo; no se reejecutó su campaña. |
| C3 | PASS_LIMITED | CLI operativa produce ambos WAV; identidad de muestras en repetición. Perturbar SDV-L conserva SDV-R y SDI exactos. Se preservan S08 y D06 con sus limitaciones históricas. |
| C4 | PASS_LIMITED | Piloto C4-1B produce ambos WAV sintéticos; geometría, repetición e independencia ante perturbación de SDV-L comprobadas. El piloto todavía exige su expediente sintético. |
| C5 | BLOCKED | Cuatro valores intermedios exactos y reporte byte a byte reproducible; un error de masa queda aislado al canal. Sin WAV por falta del contrato de síntesis. La prueba pasa precisamente si cumple ese límite. |
| C6 | PASS_LIMITED | Máscara H3 lineal contrastada con ganancias analíticas; ruta Huber comprobada a soporte tres, conservando evidencia del empate y retorno a la inicialización. Pruebas de independencia, rejilla inválida y salida parcial. |

## Conexiones pendientes antes de audio real

1. **C5, bloqueo de salida.** C5-NÚCLEO v0.2 solo agrega log-ratios precomputados. No define qué valor corresponde a cada celda STFT ni cómo convertir el resultado en retirada. Solución mínima para revisión: especificar un único camino del tipo log-ratio para el primer piloto de síntesis, fijar la rejilla y el productor de log-ratios, declarar pisos y compuertas aplicables, definir reconstrucción de magnitud con referencia de fase y tratamiento explícito de desbordamiento/techo antes de usar el Mix. Esto requiere ratificación y pruebas focalizadas propias. No se aplica exponenciación, reinterpretación como máscara ni fallback por analogía.
2. **C2/C6, preparación externa.** Las máscaras y, en H3, los logits llegan preparados. La identidad de rejilla y los hashes son verificables para el expediente sintético, pero no acreditan cómo fueron extraídos. Para abrir una ruta real hacen falta entradas acreditadas y el productor aprobado de máscaras y puntajes H3, sin inferir que la traza de C3 es intercambiable con el tensor de logits requerido.
3. **C4, admisión.** El motor importado limita su manifiesto al piloto sintético. Un futuro modo con audio real necesita su expediente y su autorización; no debe activarse cambiando una etiqueta en el manifiesto. C1 y C3 también conservan sus requisitos documentados de procedencia y admisión.
4. **C7, audio, modelos, MVSEP, escucha y comparación perceptual: NOT_EXECUTED.** No se hicieron merges ni se cambió la rama principal, las ramas fuente, las fórmulas, las investigaciones o parámetros calibrados. La decisión para cualquier fase posterior corresponde a Cris y al propietario.
