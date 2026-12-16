<!-- coderabbit-ai-generated:v1 -->

# C2 — Contrato operativo de entradas y salidas

Referencia: [CLI C2](../consenso.py), [validadores de C1 reutilizados](../../consenso_1/consenso.py) y [fixture sintético](../tests/test_consenso.py).

## Entradas y configuración

- La CLI recibe `config output_dir [--trusted-review-path RUTA]`. El registro externo es opcional en la sintaxis, pero sin él no se acredita ninguna guía. Debe ser elegido por el operador y quedar en un árbol separado del caso, sin que el directorio del registro sea ancestro del caso.
- `config`: objeto JSON con `profile: "core5"`, `mix_original`, `branch_sdv` y `branch_sdi`. Cada rama requiere exactamente `manifest` y `config`. Una rama ausente se bloquea; no hay ramas válidas por omisión. No se aceptan claves de raíz desconocidas.
- Todo descriptor de archivo requiere `file_path` relativo dentro de la raíz correspondiente y `sha256` de 64 dígitos hexadecimales sobre los bytes exactos. Por defecto, la raíz del caso es el directorio real de la configuración. No se admiten rutas absolutas, escapes de raíz ni archivos no regulares. Los JSON deben ser objetos donde lo exige el esquema, sin claves duplicadas ni valores no finitos.
- Los descriptores WAV, tanto del Mix como de las guías, añaden `channels`, `frames`, `sample_rate`, `duration_seconds` y `subtype`. Deben concordar con el archivo; la duración se compara con `frames / sample_rate`. Se acepta WAV estéreo PCM_16, PCM_24 o FLOAT, con muestras finitas y sin silencio digital completo. Cada guía debe igualar frecuencia y longitud del Mix; el subtipo de entrada de la guía no tiene que igualar el del Mix.

La configuración de rama exige exactamente `fusion_domain: "mask_stft"`, `mask_extraction_mode: "projected_real"`, `robust_method`, `epsilon` positivo y finito, y `stft_params`. Los métodos admitidos son `median`, `huber_irls` y `tukey_biweight`. Solo Huber y Tukey requieren la clave adicional `sigma_min` positiva y finita, sin valor por defecto. No hay parámetros CLI de acoplamiento L/R. `stft_params` exige `n_fft` y `hop_length` enteros positivos (el salto divide la FFT), `analysis_window`, `synthesis_window` y `center_padding: "zero"`. Ventanas admitidas: `hann`, `sqrt_hann`, `hann_periodic` y `sqrt_hann_periodic`. La combinación debe pasar COLA, NOLA, cobertura de bordes y round-trip del Mix; una ventana reconocida no garantiza que cualquier salto sea válido.

## Manifiestos y procedencia

Cada manifiesto contiene solo `estimates`, una lista de cinco entradas. Cada fila requiere el descriptor WAV y los campos `id`, `branch`, `role`, `target_scope`, `domain_origin: "waveform_file"`, `model_id`, `model_name`, `model_family`, `mvsep_job_id`, `mvsep_config`, `source_output_name` y el descriptor `evidence`. SDV declara `branch: "sdv"`, `role: "instrumental"`, `target_scope: "instrumental_full"`; SDI declara `branch: "sdi"`, `role: "vocal"`, `target_scope: "full_vocal_with_reverb"`.

| ID de modelo | Nombre declarado | `mvsep_sep_type` | `add_opt1` | Opciones adicionales exigidas |
| --- | --- | ---: | --- | --- |
| `M01_BS124` | BS Roformer 124 bands | 40 | 171 | `add_opt2: "2"`, `add_opt3: "0"` |
| `M02_MEL` | MelBand Roformer | 48 | 11 o 4, una sola por rama | `add_opt2: "2"` |
| `M03_POLAR124` | BS PolarFormer 124 bands | 123 | 163 | `add_opt2: "2"` |
| `M04_SUB` | Sub Roformer | 146 | 189 | Ninguna |
| `M05_HYPERACE` | HyperACE v2 en el fixture; el motor exige un nombre no vacío coherente con la evidencia | 40 | 142 en SDV; 143 en SDI | Ninguna |

`mvsep_sep_type` debe ser entero JSON; las opciones admiten entero o cadena equivalente, pero sus tipos deben coincidir entre configuración, artefactos y revisión. No se permiten opciones adicionales. Estos son identificadores locales de admisión; el motor no consulta el catálogo ni verifica sus etiquetas vigentes. Cada rama exige cinco IDs, hashes WAV, modelos y trabajos distintos. Los IDs o SHA compartidos entre ramas bloquean a todas las implicadas. Una guía con el mismo SHA que el Mix también se rechaza.

El JSON de `evidence` contiene `request` y `response`, cada uno con descriptor `artifact` y `locators`. Los localizadores son listas no vacías de claves o índices JSON. La solicitud localiza `job_id`, `model`, `mvsep_config` y `mix_sha256`; la respuesta localiza `job_id`, `model`, `mvsep_config` y `output`, más `output_locators` para `name`, `role` y `download_sha256` dentro de la salida seleccionada. `model` contiene `model_id`, `model_name` y `model_family`. El motor comprueba los bytes y coteja la identidad observada con el manifiesto, el Mix y el WAV.

El registro externo tiene `version: 1` y lista `reviews`. Cada entrada se indexa por `request_sha256`, `response_sha256`, `download_sha256` en minúsculas. Requiere `reviewer_id`, `review_reference`, `reviewed_at`, `binding`, `artifact_locators`, `geometry` y `checks`. El vínculo coteja trabajo, modelo, configuración, Mix, etiqueta/rol de salida y SHA de descarga. Los localizadores deben coincidir con los del expediente; la geometría con la cabecera verificada, incluido `format: "WAV"`. Los cinco controles `request_origin`, `response_and_download_origin`, `timeline_bounds`, `timeline_continuity` y `processing_history` exigen `result: "consistent"`, un descriptor `artifact` de respaldo relativo al registro y una `reference`. El fixture genera un ejemplo íntegro. Las etiquetas de salida no tienen un valor universal inferible del código: deben concordar entre la fila, la salida observada y su revisión.

## Salidas y bloqueos

| Resultado | Interpretación |
| --- | --- |
| `SDV.wav` / `SDI.wav` | Solo se escribe el WAV de una rama válida. Conserva frecuencia, longitud, dos canales y subtipo del Mix, con el complemento de la máscara proyectada aplicado al espectro del Mix por canal. Una salida fuera de rango se bloquea; no se aplica limitación. |
| `report.json` | Identifica C2/Core-5, estado general y por rama, SHA de configuración y manifiestos procesados, datos del Mix, entradas admitidas y su revisión, parámetros y métricas aplicables, SHA de salida y motivo de bloqueo cuando existe. El residual es diagnóstico; no certifica que las salidas sean complementarias. |
| `PASS_LIMITED` / código 0 | Ambas ramas completaron y exportaron. La acreditación es documental, no una prueba de alineación acústica ni de calidad musical. |
| `BLOCKED` / código 2 | El flujo generó un informe, pero al menos una rama no completó. Una rama válida conserva su WAV. MIX inválido, manifiesto incompleto, datos o evidencia discordantes, configuración incompatible o fallos STFT/exportación controlados pueden bloquear. |
| Otros errores operativos | Un directorio de salida ya existente o un fallo al crear/escribir el informe puede abortar sin un informe utilizable. El código 2 también puede corresponder a un error de argumentos de argparse; comprobar el contexto y la existencia de `report.json`. |
