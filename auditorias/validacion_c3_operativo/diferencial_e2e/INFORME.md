<!-- coderabbit-ai-generated:v1 -->

# C3 — prueba diferencial sintética E2E

**Resultado de la selección: 13 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED.** Una prueba nueva y 12 regresiones; no es una repetición de la campaña histórica. Base `27c0e1a5bee6c16f42e7c325c5814e374958c29c`, rama `coderabbit/c3-operativo/a1252bd4`. Los datos son exclusivamente sintéticos. No se modificó el motor, la CLI, sus parámetros ni el contrato de admisión.

## Procedimiento

El fixture histórico genera Mix y registros de admisión. Para SDV, se sustituyen en el fixture las tres estimaciones por versiones del mismo Mix con ganancias 0,15, 0,5 y 1,5; se actualizan sus hashes y registros sintéticos. SDI conserva sus dos entradas y su evidencia de complementariedad. Cada señal tiene 4096 muestras estéreo a 44.100 Hz. El manifiesto estático y el adaptativo comparten Mix, estimaciones y expedientes: solo difieren en la presencia de `model_profiles` y `penalty_convex_weights` en SDV. Los dos utilizan prior uniforme, `projected_real`, dos bandas, `tau_config=1e-12`, `sum_tol=1e-8`, radio de suavizado y EMA nulos. El valor de `tau_config` es el perfil experimental anterior, no una calibración.

La prueba llama a `render_consensus`, recorre admisión, indicadores, gating, máscaras, reconstrucción, exportación y `report.json`. Un observador de prueba captura los pesos en el producto real con la máscara, después de los posibles fallbacks; no sustituye la salida del gating. Se incluye un oráculo independiente de softmax e interpolación a partir de los **indicadores calculados por el propio motor**, para cada trama y bin, con error absoluto máximo permitido `2e-15`. La referencia estática se compara además con un oráculo NumPy de proyección, media uniforme y reconstrucción WOLA (`atol=3e-8`, compatible con la cuantización final float32). Se exige que los pesos sean finitos, pertenezcan a `[0,1]` y sumen uno dentro de `sum_tol`. El umbral de diferencia `1e-5` evita aceptar ruido numérico como adaptación.

Se ejecutaron controles adicionales con solo perfiles y solo penalización, manteniendo las mismas señales. En casos de independencia se modificó por separado el canal L o R de la tercera estimación SDV y se actualizaron los registros sintéticos; el otro canal y la rama SDI se compararon exactamente. El escenario adaptativo se repitió con el mismo manifiesto.

## Resultados diferenciales

Pesos efectivos de `sdv0`, `sdv1`, `sdv2`, primera trama L, bin 10:

| Configuración | Vector efectivo |
| --- | --- |
| Prior estático | `[0.3333333333, 0.3333333333, 0.3333333333]` |
| Solo perfiles | `[0.3838320123, 0.2323359753, 0.3838320123]` |
| Solo penalización `e_proj` | `[0.3681165003, 0.3681165003, 0.2637669994]` |
| Perfiles y penalización | `[0.4306933221, 0.2607014263, 0.3086052517]` |

El perfil favorece `sdv0` frente a `sdv1` en el punto comprobado y `e_proj` penaliza `sdv2` frente a `sdv0`. La diferencia máxima de pesos adaptativos frente al prior fue **0,1568472606** y la diferencia máxima de muestras SDV fue **0,0102703124**. El oráculo WOLA de la salida estática difirió como máximo **3,72e-9**, por debajo de `3e-8`. Los informes no registraron fallback en este contraste.

SDI conservó exactamente sus pesos efectivos y muestras al activar la adaptación solo en SDV. Al perturbar únicamente L, cambiaron los pesos L de SDV (máximo 0,0785398743) y su salida (0,0091320500); R y SDI permanecieron idénticos. Al perturbar solo R, cambiaron sus pesos (0,0785602658) y su salida (0,0066704527); L y SDI permanecieron idénticos. La repetición adaptativa conservó exactamente pesos, muestras y diagnósticos por rama y canal.

### Huellas de la ejecución registrada

| Corrida | SHA-256 manifiesto | SHA-256 muestras SDV float32 LE | SHA-256 muestras SDI float32 LE |
| --- | --- | --- | --- |
| Estática | `0e69add45626744c64026524a92eec98918166a06daebd8e40ea918567f1c14f` | `cc2901c607607a1ec8415ce05b8bbe4dfecbcca7efbe09bd77330d8baea3e771` | `bcf7e14ccf93c2531f5d6e720e9cf3df2d1aeee2322016b93f4d870948ad68d0` |
| Adaptativa | `8dd88fcbee3c36d9247c23fcb495e0853ac044a301107dea6ce2997fd2c6487d` | `e90d3b8f79e82e2dead43de079c5a07ecc84ad5d0eb2e07c7bae797a5394e057` | `bcf7e14ccf93c2531f5d6e720e9cf3df2d1aeee2322016b93f4d870948ad68d0` |
| Repetición | `8dd88fcbee3c36d9247c23fcb495e0853ac044a301107dea6ce2997fd2c6487d` | `e90d3b8f79e82e2dead43de079c5a07ecc84ad5d0eb2e07c7bae797a5394e057` | `bcf7e14ccf93c2531f5d6e720e9cf3df2d1aeee2322016b93f4d870948ad68d0` |

Los SHA de archivos WAV y de los informes figuran en el [log íntegro](ejecucion.log). Se conservaron los `report.json` de las corridas [estática](static_report.json), [adaptativa](adaptive_report.json) y [repetida](repeat_report.json); sus rutas absolutas de `/tmp` identifican únicamente el temporal ya eliminado. Las muestras se comparan por su contenido, no se exige identidad binaria del contenedor WAV. D06 sigue siendo un **FAIL histórico** del criterio adicional de identidad de contenedores RIFF/PEAK con muestras coincidentes; no se repitió ni se presenta como un fallo nuevo o incumplimiento contractual.

## Pruebas ejecutadas

Entorno: Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Desde la raíz, usando un entorno virtual con los requisitos fijados del motor:

```bash
C3_DIFF_EVIDENCE_DIR=auditorias/validacion_c3_operativo/diferencial_e2e \
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-operativo-venv/bin/python -m unittest -v \
  auditorias.validacion_c3_operativo.test_diferencial_e2e \
  auditorias.validacion_c3_operativo.test_operativo.TestRegression.test_C01 \
  auditorias.validacion_c3_operativo.test_operativo.TestRegression.test_D02 \
  auditorias.validacion_c3_operativo.test_operativo.TestRegression.test_AD_C1 \
  auditorias.validacion_c3_operativo.test_fallback_trace \
  auditorias.validacion_c3_operativo.test_tau_config \
  auditorias.validacion_c3_operativo.test_operativo.TestConfiguration
```

| Prueba | Resultado |
| --- | --- |
| Diferencial E2E, repetición, canales y ramas | PASS |
| C01 — pesos y fallback | PASS |
| D02 — ejecución sintética completa | PASS |
| AD-C1 — independencia L/R | PASS |
| Fallback: matriz de bandas no aceptada como bins | PASS |
| Fallback: interpolación inválida | PASS |
| Fallback: suavizado inválido | PASS |
| Fallback: softmax inválido | PASS |
| `tau_config`: masa admisible | PASS |
| `tau_config`: siguiente valor rechazado antes de leer Mix | PASS |
| Configuración: borde inclusivo y separación de `sum_tol` | PASS |
| Configuración: perfiles y penalizaciones por rama | PASS |
| Configuración: campo explícito e inválidos | PASS |

La selección final se ejecutó con `set -o pipefail` y `tee` para conservar el log; código de salida 0. Para guardar los tres informes en otra ubicación, cambiar `C3_DIFF_EVIDENCE_DIR` a un directorio escribible. El log incluye las configuraciones completas de SDV, los diagnósticos, hashes de WAV e informes y el contraste de los tres fallbacks.

## Alcance y limitaciones

La prueba demuestra una diferencia reproducible para este fixture y configuración; no calibra perfiles ni penalizaciones, ni acredita calidad o ventaja perceptual. No se repitieron las campañas históricas completas de 56, 61 o siete pruebas; tampoco CI. Audio real, modelos de separación, MVSEP, escucha, evaluación perceptual y **C7: `NOT_EXECUTED`**. DES, Top-M, Viterbi, histéresis y Vocal Gate siguen fuera de alcance. C3 queda pendiente de revisión independiente; este resultado no declara su cierre global.
