<!-- coderabbit-ai-generated:v1 -->

# C1 — Especificación de implementación controlada

Base: [ficha CR-02.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/bd183d395b3188996bfe26d973bbd09b277bd558/auditorias/continuidad/CR_02_1_FICHA_TECNICA_INVESTIGACION_1.md), especialmente §§C, E, G–K, y diseño operativo CR01 v0.1 (adjunto, SHA-256 `234d1027ea97b0998e0dd524e2e665d0a44fbee52f69f2a8f84c6b7de8140d3e`), §§3–11, con las decisiones técnicas posteriores de Cris transcritas abajo. La ficha admite más variantes; esta entrega implementa exclusivamente las dos referencias aritméticas. No usa el piloto anterior como base.

## Decisiones técnicas de Cris incorporadas

1. **Alineación (§6.1):** ambas vías exigen trazabilidad al mismo Mix, identificación de los trabajos, frecuencia, frames y duración coincidentes y evidencia de ausencia de recortes, desplazamientos, eliminación de silencios u otras alteraciones temporales. El contrato local utiliza la opción SHA-256 del Mix. Sin evidencia suficiente se bloquea la rama dependiente; nunca se corrige la señal.
2. **Round-trip (§6.3):** por canal, RMS del error dividido por RMS del original ≤ `1e-6` y máximo absoluto del error dividido por pico absoluto del original ≤ `1e-5`. Verificar COLA/NOLA, bordes, padding y recuperación de N muestras antes de transformar stems. Un canal original nulo solo admite reconstrucción exactamente nula; si ambos cocientes serían 0/0 se registra cero por identidad exacta en ese caso. Un fallo bloquea la rama de Vía B afectada sin invalidar Vía A. Las métricas no miden calidad perceptual.
3. **Procedencia (§9.1):** vincular identidad del Mix, solicitud, trabajo, modelo, configuración, respuesta original, identificador o etiqueta de salida y SHA del archivo local. Se admite un registro equivalente inequívoco. La validación es documental; no acredita por sí sola calidad, autenticidad frente a un tercero ni alineación acústica independiente.

## Interfaz local

`experimentos/consenso_1/consenso.py` expone `render(config_path, output_dir)`. Dependencias: NumPy y python-soundfile. Las rutas declaradas son relativas al padre de la configuración y deben permanecer dentro de ese directorio. El destino debe ser nuevo. La operación solo lee datos locales y no contiene integración ni cliente MVSEP.

- Configuración JSON: `profile` (`core4` o `custom`), `mix_original`, `branch_sdv` y `branch_sdi`. Los descriptores de audio contienen `file_path`, `sha256`, `channels`, `frames`, `sample_rate`, `subtype` y `duration_seconds`; para duración se usa el cociente numérico frames / sample rate, sin redondeo decimal adicional.
- Cada rama contiene `manifest` (descriptor `file_path` + `sha256` de un JSON con lista `estimates`) y `config` (configuración efectiva de la rama). Cada estimación extiende su descriptor de audio con `id`, `branch` (`sdv`/`sdi`), `role` (`instrumental`/`vocal`), `domain_origin: waveform_file`, `model_id`, `model_name`, `model_family`, `mvsep_job_id`, `mvsep_config`, `source_output_name` y `evidence` (ruta y SHA del registro). `mvsep_config` registra `mvsep_sep_type` y los `add_opt1`, `add_opt2`, `add_opt3` realmente aplicables, sin asignarles valores predeterminados.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5f18c9fb9a6efdb1923c0cb29184ab32d69a61c1a2ec110bf1264e790b33e46c -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:cf8219e975085f3c947ad6582527772cf48d47b252cf97b5824c3160fa015204 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4e7928a4a234789934d19dc188538182bcac7b18fc4ce05660b42047c932fc58 -->

- **Integridad y trazabilidad:** `evidence` apunta por ruta y SHA a un registro de referencias. Cada bloque `request` y `response` señala un `artifact` por `file_path` y `sha256` y aporta `locators` (caminos JSON no vacíos, con claves de objeto o índices de lista desde cero). El SHA-256 comprueba que los bytes corresponden al hash declarado. Después se lee el JSON de esos bytes y se cotejan `job_id`, `model` (los tres campos de identidad) y `mvsep_config` de ambos, y `mix_sha256` de la solicitud. En la respuesta, `locators.output` selecciona un único objeto y `output_locators` ubica `name`, `role` y `download_sha256` dentro de él. El cotejo vincula los valores con los datos usados por C1 y conserva los tipos JSON de las opciones.
- **Autenticidad de origen:** ni un SHA-256 coincidente ni un JSON coherente prueban que la solicitud se envió a MVSEP o que la respuesta provino de MVSEP. C1 exige que el par exacto de hashes de solicitud y respuesta figure en `APPROVED_MVSEP_ORIGINS`, un registro de confianza externo al manifiesto y controlado por revisión independiente. Cada entrada debe señalar evidencia verificable del origen de ambos artefactos (`request_origin_reference` y `response_origin_reference`) y su revisión (`approval_reference`). Antes de registrar el par, la revisión debe vincular los bytes exactos con una fuente auténtica que acredite el intercambio. Una transcripción manual, una referencia de texto aportada por el operador o dos archivos locales autocertificados no constituyen esa evidencia. El motor coteja los hashes con el registro revisado; no verifica en línea ni implementa autenticación criptográfica de MVSEP.
- **Formatos no legibles o campos no expuestos:** se bloquea la entrada. Una vía equivalente requeriría un extractor que interprete los bytes conservados de un formato documentado, o una fuente externa autenticada que vincule inequívocamente los hashes y campos faltantes. Esta revisión no admite una transcripción local como sustitución.
- **Acreditación temporal:** se conserva un segundo control independiente, `APPROVED_TEMPORAL_SOURCES`, indexado por el SHA de solicitud, respuesta y fuente temporal (`temporal_source`). La revisión fija los localizadores de procedencia y alineación. La fuente debe acreditar el mismo Mix, trabajo, salida, rol, SHA de descarga, SR, frames y duración, y declarar falso explícitamente para `cuts`, `shifts`, `silence_removal` y `other_temporal_changes`. Ninguna ausencia de campo equivale a un negativo. Este respaldo es documental y no mide alineación acústica.
- **Condición de bloqueo actual:** no se dispone de evidencia independiente verificada para poblar los registros de origen y alineación, que permanecen vacíos. La falta de acreditación bloquea la entrada y su rama en cualquiera de las dos vías. No se infiere alineación, no se corrige la señal ni se afirma que MVSEP ofrezca o no esos datos.
- **Manifiestos incompletos:** los campos obligatorios ausentes, de tipo incorrecto o con estructura inválida generan un diagnóstico `BLOCKED` en `report.json`. Si el problema se limita al manifiesto o a una entrada de una rama, queda bloqueada esa rama; si impide leer la configuración común o admitir el Mix, se bloquean ambas. El destino de salida debe seguir siendo nuevo y escribible.

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->
- Core-4 usa `M01_BS124`, `M02_MEL`, `M03_POLAR124` y `M04_SUB` con los nombres de §3.2. Exige cuatro entradas por rama y, cuando las dos se admiten, compara trabajo, modelo y configuración tipada para cada uno de los cuatro modelos. Los hashes de los artefactos se verifican por entrada: las respuestas de dos stems de un trabajo pueden ser distintas. `custom` permite K ≥ 2 por rama. Los candidatos y etiquetas del diseño no se promocionan a constantes verificadas de catálogo. IDs y hashes duplicados bloquean las ramas implicadas, sin elegir un ganador por orden.

<!-- /coderabbit-ai-generated:v1 -->

## Procesamiento y salidas

- **Vía A:** `fusion_domain: waveform`, `weighting_scheme: arithmetic`. Resta al Mix la media aritmética de las estimaciones de la rama. **Vía B:** `fusion_domain: mask_stft`, `mask_extraction_mode: projected_real`, `weighting_scheme: arithmetic`; usa la fórmula de §6.2, con recorte individual antes de promediar e iSTFT del complemento de la máscara sobre el Mix.
- Vía B declara `epsilon` positivo en unidades de potencia de la FFT sin normalizar y `stft_params`: `n_fft`, `hop_length`, `analysis_window`, `synthesis_window` y `center_padding: zero`. Se admiten Hann y raíz de Hann, en versión simétrica (`hann`, `sqrt_hann`) o periódica (sufijo `_periodic`), sin seleccionar valores de oficio. El salto divide la FFT. Se aplica padding cero igual a ambos lados, solapamiento con normalización por el producto de ventanas, comprobación COLA/NOLA y recorte explícito a N. La comprobación de constancia permite únicamente redondeo de coma flotante escalado por longitud; los límites del round-trip son los de Cris. `4096/1024` siguen siendo candidatos sin validación en esta entrega.
- Procesamiento separado L/R y pesos aritméticos iguales para ambos canales. Sin downmix, ganancia, EQ, limitación, remuestreo ni dither. WAV estéreo admite `PCM_16`, `PCM_24` o `FLOAT` según cabecera real. Se preservan SR y subtipo del Mix. Si la salida excede el rango representable se bloquea la rama en vez de saturar. La exportación PCM redondea a la rejilla del formato, sin dither.
- `SDV.wav` y `SDI.wav` se escriben solo para ramas que concluyen. `report.json` registra configuración, procedencia, hashes, geometría, pesos, motivos de bloqueo y, en Vía B, métricas de reconstrucción. Si ambas salidas existen, informa RMS y pico de `Mix − (SDV + SDI)` por canal sobre muestras exportadas; no genera `residual.wav` ni obliga a residuo cero. Se registra correlación L/R (nula si indefinida). La salida previa no se sobrescribe. Un fallo fatal de escritura retira el directorio nuevo propio; no se anuncia un lote exitoso antes de escribir el informe.
- En una ejecución futura, `PASS_LIMITED` indicaría únicamente que se completó el procesamiento conforme a las guardas del motor; `BLOCKED` identifica una rama no procesable. Un Mix inválido impide continuar ambas ramas. En esta entrega: **pruebas sintéticas, motores, MVSEP, audio real y C7 no ejecutados**. Pendiente auditoría independiente de Cris.
