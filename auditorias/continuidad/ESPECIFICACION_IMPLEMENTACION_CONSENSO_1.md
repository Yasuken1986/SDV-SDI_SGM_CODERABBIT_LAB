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
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:9cd87e3e43505114e3aacebb6f97208266198ea5f7bd33d36b04cda8c41e1f0c -->

- **Origen:** ni un SHA-256 coincidente ni un JSON coherente prueban el origen. El operador conserva la captura del intercambio y los bytes descargados; un revisor independiente recupera o contrasta el expediente del trabajo en una fuente a la que accede por su cuenta (por ejemplo, un historial de trabajos o un registro de captura bajo custodia independiente, si está disponible). Verifica desde esa fuente la carga del Mix, solicitud, identificador de trabajo, modelo, opciones, respuesta y etiqueta o ID de salida, y comprueba que el archivo descargado corresponde a esa salida y al SHA revisado. Un nombre de archivo, una transcripción o una copia autocertificada por el operador no bastan. No se exige que MVSEP firme o certifique artefactos. El cotejo directo de los campos extraídos de los bytes originales sigue siendo obligatorio; si no se pueden leer o vincular los campos de identidad requeridos, C1 bloquea la entrada. No se declara compatible un formato de MVSEP sin comprobarlo.
- **Temporalidad:** contrastar cabeceras del Mix y descarga (frecuencia, frames, duración y canales) y revisar la línea temporal con evidencia que no dependa solo de esa geometría. Se admiten registros del trabajo que evidencien límites y continuidad, o una comprobación independiente documentada en la que referencias identificables en el Mix y el stem, cercanas a ambos extremos y en puntos interiores, se ubiquen en una rejilla común. Conservar la ubicación de las referencias, posiciones observadas, resolución, tolerancia justificada y observaciones sobre eventuales desplazamientos, recortes, huecos o saltos, incluida supresión de silencios. Revisar el recorrido de archivos y los registros disponibles para descartar ediciones, conversiones o ajustes intermedios no documentados. Si no se distinguen referencias o los registros no permiten decidir, no marcar el control como consistente. No hacen falta cuatro campos negativos del proveedor. Estos controles no demuestran alineación acústica perfecta ni descartan cambios internos por debajo de la resolución de la evidencia. C1 comprueba la geometría y la vinculación de la revisión; no mide desplazamientos ni corrige señales.
- **Custodia y operación:** el revisor guarda el registro y sus respaldos en un directorio separado del caso, con permisos de escritura reservados al rol de revisión. El integrador de confianza selecciona la ruta de esa copia mediante el argumento opcional `trusted_review_path` de `render(config_path, output_dir, *, trusted_review_path=None)`. La ruta nunca procede del manifiesto, ni se permite que apunte (tampoco mediante un enlace) dentro del directorio del caso. La independencia depende de esa custodia y de la revisión, no de un texto de identidad ni del SHA por sí solos. El integrador no debe aceptar una ruta ni un registro controlados por el operador del caso. No se modifica código al añadir un expediente revisado. C1 lee el registro local y verifica los SHA de sus respaldos; no consulta MVSEP.
- **Formato del registro externo:** JSON con `version: 1` y una lista `reviews`. Cada fila describe una descarga:

  | Campo | Contenido obligatorio |
  | --- | --- |
  | `request_sha256`, `response_sha256`, `download_sha256` | Huellas de los bytes exactos en hexadecimal minúsculo. El trío identifica una sola fila; un trío duplicado invalida el registro. |
  | `reviewer_id`, `review_reference`, `reviewed_at` | Identidad verificable del revisor distinto del operador, referencia de su expediente y fecha de revisión (registrar en ISO 8601). |
  | `binding` | `mix_sha256`, `job_id`, `model` (objeto con `model_id`, `model_name`, `model_family`), `mvsep_config` (mismas claves, tipos y valores), `source_output_name`, `download_sha256` y `role`. |
  | `artifact_locators` | Mapas `request`, `response` y `response_output` con las rutas JSON exactas que revisó el revisor. |
  | `geometry` | `channels`, `sample_rate`, `frames`, `duration_seconds`, `format` y `subtype` de la descarga; la duración se expresa como número de coma flotante derivado de frames / SR. |
  | `checks` | Los cinco controles listados abajo. Cada uno tiene `result: "consistent"` solo si está acreditado, `artifact: {file_path, sha256}` de un respaldo dentro del directorio del registro, y `reference` para ubicar la conclusión en ese respaldo (página, entrada o intervalo, por ejemplo). Un respaldo puede documentar varios controles. |

  | Control | Evidencia que debe poder localizar el revisor |
  | --- | --- |
  | `request_origin` | Vínculo entre la carga del Mix, la solicitud capturada, el trabajo, modelo y configuración efectivamente usados. |
  | `response_and_download_origin` | Respuesta asociada al mismo trabajo y vínculo entre su salida, rol y descarga exacta. |
  | `timeline_bounds` | Inicio y fin compatibles; respaldo independiente para detectar desplazamiento o recorte en los extremos. |
  | `timeline_continuity` | Continuidad verificable en el interior; evidencia que permita detectar saltos, recortes o supresión de intervalos. |
  | `processing_history` | Recorrido de los archivos desde carga y descarga hasta el caso; revisión de operaciones intermedias o alteraciones conocidas. |

  Si falta el registro, el trío no coincide, un respaldo es ilegible o tiene un SHA distinto, o cualquier control es insuficiente o contradictorio, la entrada y su rama quedan `BLOCKED` en ambas vías. C1 registra quién revisó, la referencia, el hash del registro y los hashes de los respaldos admitidos. Ya no se consulta el antiguo campo `temporal_source`; un caso anterior requiere una revisión conforme a este procedimiento. No se entrega ningún registro poblado.



<!-- /coderabbit-ai-generated:v1 -->- **Manifiestos incompletos:** los campos obligatorios ausentes, de tipo incorrecto o con estructura inválida generan un diagnóstico `BLOCKED` en `report.json`. Si el problema se limita al manifiesto o a una entrada de una rama, queda bloqueada esa rama; si impide leer la configuración común o admitir el Mix, se bloquean ambas. El destino de salida debe seguir siendo nuevo y escribible.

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
