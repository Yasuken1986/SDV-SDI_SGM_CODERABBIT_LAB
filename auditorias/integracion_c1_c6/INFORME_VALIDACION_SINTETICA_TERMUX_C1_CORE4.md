<!-- coderabbit-ai-generated:v1 -->

# Validación sintética C1 Core-4 en Termux

## Identificación y alcance

- Repositorio: [Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB).
- Código identificado por el usuario como probado: [commit `8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d), en la rama [`coderabbit/adaptador-termux-c1-core4`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/tree/coderabbit/adaptador-termux-c1-core4).
- Suite: [`test_adaptador_termux.AdaptadorTermuxTests`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d/experimentos/consenso_1/tests/test_adaptador_termux.py).
- Alcance: exclusivamente fixtures y pruebas sintéticas del adaptador C1 Core-4.

**Fuente de la ejecución:** información aportada por Will en el encargo de esta tarea. CodeRabbit no ha ejecutado la campaña en el teléfono ni ha inspeccionado sus archivos. No se proporcionó un log completo adjunto, un hash de resultados ni un hash del código presente en el teléfono. El commit probado se registra según la identificación aportada por el usuario, sin afirmar una verificación independiente del checkout del dispositivo.

## Entorno y comando comunicados

| Campo | Valor comunicado |
|---|---|
| Dispositivo | Poco X6 Pro |
| Android | API 36 |
| Arquitectura | aarch64 |
| Python | 3.14.6 |
| NumPy | 2.5.4 |
| SoundFile | 0.14.0 |

Comando exacto comunicado:

```sh
python -m unittest -v test_adaptador_termux.AdaptadorTermuxTests
```

No se aportaron en el encargo los valores de las variables de entorno ni la versión de libsndfile; se dejan sin verificar.

## Resultado comunicado

**10 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED** según el usuario. La ejecución comunicada terminó con `Ran 10 tests in 5.803s`, `OK` y código de salida `0`.

| Caso | Resultado comunicado |
|---|---|
| `test_avg_wave_real_cli` | PASS |
| `test_cambio_de_contenido_en_copia` | PASS |
| `test_colision_entre_preflight_y_publicacion` | PASS |
| `test_destino_vacio_existente` | PASS |
| `test_hash_guia_incorrecto_con_resultado_parcial` | PASS |
| `test_informe_con_exito_incoherente_no_se_publica` | PASS |
| `test_mix_hash_incorrecto_sin_wav` | PASS |
| `test_projected_real_cli` | PASS |
| `test_sustitucion_con_bytes_identicos_en_revision` | PASS |
| `test_wav_alterado_no_se_publica` | PASS |

CodeRabbit cotejó por lectura estática que los diez nombres existen en el archivo del commit fijado y verificó que la rama publicada apuntaba a ese commit al elaborar el informe. Esas comprobaciones no sustituyen un registro de ejecución del teléfono y no demuestran por sí solas los resultados comunicados.

## Interpretación y límites

Esta es evidencia comunicada de ejecución sintética en el dispositivo, separada de las pruebas previas realizadas por CodeRabbit en Linux y descritas en el [informe original del adaptador](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d/auditorias/integracion_c1_c6/INFORME_ADAPTADOR_TERMUX_C1_CORE4.md). No se transforma el resultado Linux en prueba Android.

La ejecución no demuestra aislamiento frente a procesos hostiles con el mismo UID: **`aislamiento_mismo_uid=false`** sigue siendo un límite del modelo operativo declarado. La validación sintética no autoriza procesamiento de música real ni acredita calidad perceptual. No se ejecutaron pruebas adicionales, audio real, modelos ni MVSEP por CodeRabbit durante la elaboración de este informe. **C7: `NOT_EXECUTED`.**

El informe documenta lo comunicado y queda sujeto a auditoría independiente de Cris.
