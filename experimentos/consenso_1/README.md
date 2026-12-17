<!-- coderabbit-ai-generated:v1 -->

# C1 — Preparar un expediente Core‑4

> **EXAMPLE_ONLY — UNVERIFIED — NOT VALID FOR REAL EXECUTION**
> Los JSON de [examples/](examples/) son plantillas. Tienen las claves y tipos del CLI, pero contienen rutas y datos sin acreditar. Los marcadores de SHA‑256 son deliberadamente inválidos y `UNVERIFIED` no es un dictamen aceptado. No ejecutes los ejemplos ni sustituyas los marcadores por valores inventados.

C1 procesa archivos locales ya obtenidos. Las dos ramas parten del mismo Mix Original estéreo: `branch_sdv` retira el consenso **instrumental** para producir SDV; `branch_sdi` retira el consenso **vocal** para producir SDI. L y R se procesan por separado, con los mismos pesos aritméticos `1/K` en ambos canales de cada rama. El cálculo no mezcla canales ni exige que las dos salidas sumen el Mix.

Esta guía describe [`consenso.py` en `a470107d80a8fbc07f1a6e3bc57f041d55e61985`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a470107d80a8fbc07f1a6e3bc57f041d55e61985/experimentos/consenso_1/consenso.py), la [ficha C1 V2 §6.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md#L75-L84) y el [contrato C1-CR02](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/bd183d395b3188996bfe26d973bbd09b277bd558/auditorias/continuidad/CR_02_1_FICHA_TECNICA_INVESTIGACION_1.md).

## 1. Reunir archivos y preparar manifiestos

Usa una carpeta para el caso, con la configuración en su raíz y dentro de ella el Mix, los manifiestos, las guías, los registros de referencias de cada guía y los artefactos originales de solicitud y respuesta. Pon el registro de revisión y sus respaldos en **otra carpeta**, fuera del caso y cuyo directorio tampoco contenga al caso. El directorio de salida debe ser nuevo.

1. Parte de [config.example.json](examples/config.example.json). Su raíz contiene `profile: "core4"`, `mix_original`, `branch_sdv` y `branch_sdi`. Cada rama contiene únicamente `manifest` (ruta y hash) y `config` (modo de cálculo).
2. Usa [manifest-sdv.example.json](examples/manifest-sdv.example.json) y [manifest-sdi.example.json](examples/manifest-sdi.example.json). Cada manifiesto contiene una lista `estimates` de cuatro entradas. Las claves de rama de la configuración son `branch_sdv` y `branch_sdi`; dentro de cada entrada, el campo `branch` es literalmente `sdv` o `sdi`. El `role` correspondiente es `instrumental` o `vocal`; `domain_origin` es `waveform_file`.
3. En el Mix y cada guía, rellena `file_path`, `sha256`, `channels`, `frames`, `sample_rate`, `subtype` y `duration_seconds` desde el archivo real: `frames` cuenta muestras por canal y la duración se compara exactamente con `frames / sample_rate`. Se admite WAV estéreo `PCM_16`, `PCM_24` o `FLOAT`. Frecuencia y longitud deben coincidir con el Mix. El motor rechaza archivos no finitos, incompletos o totalmente silenciosos y guías con el mismo hash del Mix.
4. Usa un `id` distinto por entrada y no repitas el hash de una guía dentro de un manifiesto ni entre ambos. Las rutas de todos los descriptores del caso, incluidas las de los artefactos de procedencia, son **relativas a la carpeta de la configuración**, no a la carpeta del JSON que las menciona. Usa SHA‑256 en hexadecimal minúsculo, de los bytes definitivos. Por ejemplo, calcula el hash del manifiesto después de completar sus entradas.

### Identidad Core‑4

| `model_id` | `model_name` | `mvsep_sep_type` | `add_opt1` | Otras opciones exigidas | SDV: `source_output_name` | SDI |
| --- | --- | --- | --- | --- | --- | --- |
| `M01_BS124` | BS Roformer 124 bands | 40 | `"171"` | `add_opt2: "2"`, `add_opt3: "0"` | `other` | `vocals` |
| `M02_MEL` | MelBand Roformer | 48 | `"11"` o `"4"` | `add_opt2: "2"` | `other` | `vocals` |
| `M03_POLAR124` | BS PolarFormer 124 bands | 123 | `"163"` | `add_opt2: "2"` | `instrumental` | `vocals` |
| `M04_SUB` | Sub Roformer | 146 | `"189"` | Ninguna | `instrum` | `vocals` |

Cada rama debe acreditar cuatro trabajos distintos, uno por modelo. Si ambas ramas se admiten, deben coincidir **por modelo** el `mvsep_job_id`, la identidad del modelo (incluida `model_family`) y `mvsep_config`; cada rama conserva su propia salida. El ejemplo muestra MelBand 11 como ilustración: conserva la opción efectivamente acreditada, sin elegirla por defecto. `mvsep_sep_type` es entero JSON; las opciones admiten el entero o la cadena decimal exacta, pero para el cotejo debes conservar los tipos observados en los artefactos. La configuración local no admite opciones extra, incluido `output_format`.

## 2. Acreditar procedencia y revisión independiente

Cada entrada enlaza su registro JSON de referencias mediante `evidence: {"file_path": "...", "sha256": "..."}`. El registro identifica los artefactos originales, no reemplaza lo que contienen:

| Campo del registro por entrada | Contenido |
| --- | --- |
| `request.artifact`, `response.artifact` | Cada uno es un descriptor `{file_path, sha256}` del JSON original comprobable. |
| `request.locators` | Mapa con claves exactas `job_id`, `model`, `mvsep_config`, `mix_sha256`. Cada localizador apunta al campo observado, no contiene su valor. |
| `response.locators` | Mapa con claves exactas `job_id`, `model`, `mvsep_config`, `output`. `output` localiza el objeto de la salida concreta observada. |
| `response.output_locators` | Mapa con claves exactas `name`, `role`, `download_sha256`. Sus rutas parten del objeto `output` ya seleccionado, no de la raíz de la respuesta. |

Un localizador es una lista JSON no vacía de claves de objeto e índices de lista (enteros desde cero), por ejemplo `["outputs", 0]` **solo si** esa ruta existe en el original. `model` debe resolver al objeto con `model_id`, `model_name` y `model_family`; `mvsep_config` debe resolver al objeto con las opciones admitidas. La resolución navega por el documento, sin renombrar ni construir objetos. Si el original no permite acreditar el vínculo en esta forma, registra la incompatibilidad y no fabriques una copia que simule la respuesta del proveedor.

El revisor independiente completa [registro-externo.example.json](examples/registro-externo.example.json) en su propia carpeta. La plantilla desarrolla **una** entrada; en un caso completo debe haber una revisión por guía (ocho en total). Para cada una:

- Indicar `reviewer_id`, `review_reference` y `reviewed_at`. Identificar la entrada por el trío `request_sha256`, `response_sha256`, `download_sha256`, sin duplicados.
- En `binding`, acreditar el hash del Mix, trabajo, modelo, configuración, etiqueta, rol y hash de la descarga. La rama se verifica mediante el rol y la entrada del manifiesto; no se añade `branch` a `binding`. En `artifact_locators`, registrar exactamente los mapas revisados como `request`, `response` y `response_output`. En `geometry`, registrar los datos del WAV comprobado, incluido `format: "WAV"`; conservar tipos JSON, especialmente la duración como número de punto flotante.
- Revisar origen de solicitud y respuesta/descarga, límites y continuidad temporales, e historial de procesamiento. Cada control aporta `result`, `artifact` (ruta y hash del respaldo) y `reference`. Las rutas de esos respaldos son relativas al **directorio del registro externo**. El motor solo admite `result: "consistent"` cuando el revisor lo ha documentado con respaldo auténtico; no convertir una falta de evidencia en una confirmación.

El registro lo selecciona el operador mediante el argumento del CLI. El motor comprueba hashes y concordancia con el registro; no autentica al proveedor ni mide por sí solo la alineación acústica o la polaridad.

## 3. Elegir modo y usar el CLI

El ejemplo muestra un modo diferente en cada rama para ilustrar los dos esquemas. Son alternativas disponibles; no hay un ganador demostrado.

| Vía | Claves exactas de `config` | Qué hace |
| --- | --- | --- |
| `avg_wave` | `fusion_domain: "waveform"`, `weighting_scheme: "arithmetic"`. | Resta al Mix la media aritmética de las estimaciones temporales de esa rama. |
| `mask_stft / projected_real` | `fusion_domain: "mask_stft"`, `weighting_scheme: "arithmetic"`, `mask_extraction_mode: "projected_real"`, `epsilon` finito y positivo en unidades de potencia espectral, y `stft_params`. | Calcula máscaras de proyección real sobre el Mix, las acota individualmente a [0,1] y promedia. Reconstruye la señal residual a partir de `(1 − máscara media) · STFT(Mix)`. |

`stft_params` contiene exactamente `n_fft`, `hop_length` (enteros positivos; el salto divide `n_fft`), `analysis_window`, `synthesis_window` y `center_padding: "zero"`. Nombres de ventana admitidos: `hann`, `sqrt_hann`, `hann_periodic`, `sqrt_hann_periodic`. La pareja y el salto deben pasar las guardas COLA/NOLA y el control de reconstrucción del Mix por canal (RMS relativo ≤ `1e-6`, pico normalizado ≤ `1e-5`). Se recorta a la longitud original. Los valores del ejemplo provienen del fixture sintético y no son defaults ni parámetros calibrados.

Desde la raíz del repositorio, con las [dependencias](requirements.txt) de C1 disponibles, solo cuando tengas un caso acreditado y autorización para procesarlo:

```bash
python experimentos/consenso_1/consenso.py /ruta/caso/config.json /ruta/salida-nueva \
  --trusted-review-path /ruta/revision-externa/registro.json
```

## 4. Interpretar el resultado

El CLI escribe `SDV.wav` y/o `SDI.wav` en estéreo, con frecuencia, longitud y subtipo del Mix; rechaza una salida no finita, de geometría incorrecta o fuera del rango de exportación, sin limitarla. No aplica normalización, EQ, dither ni remuestreo. `report.json` incluye perfil, hash de configuración, información del Mix, estado y motivo por rama, manifiestos, entradas acreditadas y sus respaldos, pesos, variante, métricas de reconstrucción cuando aplique, y hashes de los WAV producidos. La correlación L/R se informa cuando está definida; el residuo `Mix − (SDV + SDI)` es diagnóstico y queda nulo si falta una salida.

| Situación | Qué verás |
| --- | --- |
| Ambas ramas generan sus WAV | Código `0`; estado global y por rama `PASS_LIMITED`. No acredita calidad acústica. |
| Una sola rama genera su WAV | Código `2`; estado global `BLOCKED`; la rama válida conserva `PASS_LIMITED` y su WAV. Consulta el `reason` de la otra rama. No existe un estado literal `PARTIAL`. |
| Mix inválido, o conflicto común que bloquea ambas ramas | Código `2` al completar el informe; sin WAV. Un ID o SHA‑256 repetido entre manifiestos puede bloquear ambas ramas implicadas; los trabajos Core‑4 contradictorios también pueden bloquear ambas. |
| Destino existente o error inesperado de escritura | El destino existente se rechaza; un fallo inesperado después de crear el destino puede abortar y retirar ese directorio nuevo, incluso si ya se produjo un WAV. No se garantiza un informe parcial en ese caso. |

## Límites e incompatibilidades

El contrato de Investigación 1 contempla más vías y esquemas de ponderación que este piloto: la CLI de esta base admite únicamente las dos vías anteriores con media aritmética. Usa `estimates` en cada manifiesto, `model_family` en las entradas y `epsilon` en la Vía B. No agregues campos conceptuales como `inst_estimates`, `voc_estimates`, `weight_spec` o `prior_weights` para configurar esta CLI.

El round-trip de la STFT comprueba el Mix sin modificar; no garantiza reconstrucción exacta del stem enmascarado. Siguen pendientes la validación con fuentes reales, el comportamiento con archivos largos y la evaluación perceptual. La [evidencia existente de admisión Core‑4](../../auditorias/validacion_c1_motor/ADMISION_STEMS_CORE4.md) registra 24 pruebas sintéticas en su alcance. Esta guía no reejecuta esas pruebas ni valida los ejemplos como expediente. **C7: `NOT_EXECUTED`.**
