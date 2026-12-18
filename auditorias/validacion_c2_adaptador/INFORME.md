<!-- coderabbit-ai-generated:v1 -->

# C2 — Adaptador sintético de máscaras

**Estado: piloto sintético, pendiente de auditoría de Cris.** Base y padre de la entrega: `2ee882b5e09ec36695a283fb39ea8e8356355e43`; rama `coderabbit/c2-mask-adapter/a1252bd4`. El SHA final se obtiene de `git log -1 --format=%H -- auditorias/validacion_c2_adaptador/INFORME.md`.

## Fuentes y precisiones

Contraste: [auditoría anterior](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/2ee882b5e09ec36695a283fb39ea8e8356355e43/auditorias/validacion_c2_piloto/AUDITORIA_COMPATIBILIDAD_MASK_STFT.md), [C2 v0.4 §§2.2, 3–4, 6, 8 y 11](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3d5b8847e55817c302f82bae2dbb89c3f7846b6c/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_4.md), [I2 §§6.1–6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L231) y [I1 §2.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L89).

- **A1 — K efectivo:** C2 v0.4 §3.1 pide reevaluar K después de rechazar una guía; si K<3 la mediana no tiene consenso válido. La admisión parcial y la elegibilidad de Core-5 siguen pendientes. Este piloto usa la opción estricta autorizada: si alguna guía falla, bloquea el lote completo aunque queden tres válidas; no reduce, sustituye ni aplica fallback. Las guías numéricamente válidas quedan `WITHHELD`, no admitidas.
- **A2 — clipping:** las fórmulas de extracción de I1 contienen `clip(...,0,1)` para cada máscara individual. Esa operación pertenece a la extracción documentada. El adaptador recibe máscaras ya generadas y rechaza valores fuera del rango; no las recorta, normaliza, repara ni reinterpreta.
- **A3 — Mix:** ambas ramas se derivarían de la STFT del mismo Mix Original. SDV emplea `X_Mix_L` y `X_Mix_R` en la rejilla SDV; SDI emplea `X_Mix_L` y `X_Mix_R` en la rejilla SDI. Las rejillas pueden ser distintas por configuración; cada contexto debe representar el mismo Mix Original. No se aplica ninguna máscara a SDV o SDI previos. Este piloto no calcula STFT, multiplicación ni iSTFT.

```mermaid
flowchart LR
    MIX["Mix Original · una identidad"] --> X1["STFT Mix: X_Mix_L, X_Mix_R · rejilla SDV"]
    MIX --> X2["STFT Mix: X_Mix_L, X_Mix_R · rejilla SDI"]
    I["Máscaras instrumentales + metadatos"] --> A["Admisión estricta SDV"]
    V["Máscaras vocales + metadatos"] --> B["Admisión estricta SDI"]
    A --> M["Mediana M_inst · L/R"]
    B --> N["Mediana M_voc · L/R"]
    X1 --> S["Etapa posterior: (1−M_inst) X_Mix"]
    M --> S
    X2 --> T["Etapa posterior: (1−M_voc) X_Mix"]
    N --> T
```

## Contrato implementado para matrices sintéticas

`adaptar_mascaras(contexto, guias)` es una llamada por rama y devuelve `(máscara | None, informe)`. Un contexto mal formado lanza `ValueError`; una guía inválida produce `BLOCKED` para el lote. Las claves del piloto son un esquema local, no un formato aprobado de manifiestos ni una afirmación sobre proveedores.

El contexto exige: `branch`, `target_scope`, `mask_extraction_mode`, `mix_sha256`, `grid_id`, `frames`, `bins`, `channels`, `branch_config_sha256` y `dtype`. Los alcances son `branch_sdv/instrumental_full` y `branch_sdi/full_vocal_with_reverb`; los canales declarados son `["L","R"]`. El modo debe ser uno de los dos documentados y ser homogéneo dentro del lote. `grid_id` es un identificador **opaco del fixture**, no una fórmula STFT ni un conjunto de parámetros; se coteja junto con dimensiones. `dtype` es una cadena canónica NumPy elegida explícitamente por el fixture. El piloto exige un dtype idéntico por lote para evitar conversiones implícitas.

Cada guía contiene el mismo contexto y `guide_id`, `model_id`, `model_config_sha256`, `source_sha256`, `mask_sha256` y `mask`. Los IDs de guía deben ser únicos en la rama; un nombre de modelo repetido no se rechaza por sí solo. El SHA de máscara se comprueba contra `mask.tobytes(order="C")`; dtype y forma se comprueban por separado. Se verifica sintaxis SHA-256 de origen/configuración, coincidencia de contexto y dimensiones, ndarray real no enmascarado, finitud y rango. No se accede a archivos de audio.

**Límite de evidencia:** los hashes de fuente, Mix y configuración, el ID de rejilla y el orden L/R son declaraciones sintéticas cotejadas entre sí. El adaptador verifica el digest de los bytes de la máscara, no autentica el origen de una guía, la alineación, la corrección de una etiqueta L/R ni que dos IDs de rejilla describan realmente las mismas coordenadas. La identidad común del Mix entre dos llamadas independientes es responsabilidad del llamador; no existe coordinador de ramas en este piloto. La forma física de evidencia real, la asociación verificable máscara–rejilla, la política de duplicados por fuente/modelo y el mecanismo de validación entre ramas requieren decisión posterior.

Al bloquear: `k_received = k_rejected + k_validated`, `k_admitted=0`, `k_withheld=k_validated`; `decisions` conserva índice, ID, estado y motivos. `k_validated` es el K candidato tras rechazos, no un K procesado. Incluso cuando ese valor es ≥3, un rechazo bloquea el lote. Con menos de tres guías válidas sin otras incidencias, el motivo es `insufficient_k`. En éxito, `k_admitted=k_validated`, `k_withheld=0`, estado `PASS_LIMITED`, IDs en el mismo orden de apilado, metadatos declarados y salida `(2,T,F)`. Los arrays originales no se modifican; el núcleo existente realiza la mediana.

## Validación de esta entrega

Ubuntu 26.04.1 LTS, Python 3.14.4, NumPy 2.5.5; sin servicios. Comando ejecutado en la raíz del worktree:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_2 OPENBLAS_NUM_THREADS=1 \
  /tmp/c3-operativo-venv/bin/python -m unittest discover -s experimentos/consenso_2/tests \
  -p test_adaptador_mascaras.py -v
```

**11 PASS / 0 FAIL / 0 BLOCKED / 0 NOT_EXECUTED** entre los métodos nuevos. El [log](ejecucion.log) registra cada resultado; los subcasos negativos incluyen ámbito, modo, Mix, rejilla, orden L/R, dimensión, dtype, NaN/Inf, rango, digest, IDs y K. Se comprueban independencia de ramas y canales, no mutación, invocación del núcleo, ausencia de invocación ante bloqueo y repetición exacta de datos y metadatos. Los bloqueos esperados son resultados comprobados, no pruebas bloqueadas.

[Resultado sintético reproducible](resultado_ejemplo.json): se usó la función `fixture` del archivo de pruebas para SDV/projected y SDI/magnitude, cada una con tres matrices y semillas/datos fijos; se ejecutó cada llamada dos veces y se comprobaron igualdad de bytes de máscara e informe antes de escribir el JSON ordenado. Las 13 pruebas históricas del núcleo no se repitieron: el núcleo permanece idéntico y se ejercitó desde la nueva frontera.

## Pendientes y límites

Pendientes de Cris: admisión parcial y política de Core-5, procedencia verificable, vínculo de rejilla y modo con valores, y un coordinador que garantice el Mix común entre ramas. El piloto no demuestra que los metadatos declarados sean verdaderos, ni que las máscaras correspondan a señales reales o tengan calidad perceptual. La mediana no se declara ganadora; MelBand 11/4 no se selecciona.

No se procesaron WAV, canciones ni audio real; no se ejecutaron MVSEP, modelos, iSTFT ni C7, ni se descargaron modelos. Núcleo de mediana y motores existentes intactos. **C7: NOT_EXECUTED.**
