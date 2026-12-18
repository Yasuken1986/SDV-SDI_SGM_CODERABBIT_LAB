<!-- coderabbit-ai-generated:v1 -->

# CR-02 — Selector global Core-4 en C1

**Resultado:** PASS en el alcance sintético seleccionado: 10 pruebas nuevas y 6 regresiones focalizadas. Entrega pendiente de auditoría independiente de Cris. **C7: NOT_EXECUTED.**

Base exacta y padre directo: `d9f9d92b8f62d227a8398600f61dbaa90540eff2` ([CR-01](../continuidad/CR_01_REVISION_ARQUITECTONICA_INTEGRACION_C1.md)); padre de CR-01: `8a7966e0c65e84e4a539aba1e5061c52370ccdb1`. Rama: `coderabbit/c1-motor-unificado-cr02/a1252bd4`, repositorio LAB. Árbol inicial limpio. El SHA de la entrega se identifica con `git log -1 --format=%H -- auditorias/validacion_c1_unificado/INFORME.md`.

## Contrato implementado y compatibilidad

El modo unificado se activa añadiendo al JSON de un expediente `profile: core4` el campo raíz `variant: avg_wave` o `variant: projected_real`. Se conservan `branch_sdv.config` y `branch_sdi.config` con las claves y los parámetros propios del método; el selector no los modifica. La comprobación común ocurre antes de leer el Mix o despachar DSP. No se acepta una variante reconocida distinta en ninguna rama, incluso si esa rama tiene además un manifiesto inválido. Los validadores existentes de opciones locales, carga, duplicados, trabajos Core-4, DSP y exportación permanecen compartidos. No se añadieron valores por defecto ni se cambió la fórmula.

| Entrada | Comportamiento |
| --- | --- |
| Sin `variant` | Legado: selección por rama y comportamiento del flag sin cambios. El esquema histórico del informe no recibe campos del modo unificado. |
| `variant` válida, Core-4, ambas ramas compatibles | Se selecciona un método común. Cada rama ejecuta su estrategia sobre sus propias guías y parámetros. Una falla local no obliga a retirar un WAV válido de la otra rama. |
| `variant` con `--core4-avg-wave` | Se rechazan tanto el conflicto como la coincidencia, por exclusión mutua según CR-01. No hay despacho ni WAV; CLI devuelve 2. |
| Selector inválido, perfil ajeno a Core-4 o rama con otra variante reconocida | Bloqueo común sin DSP ni WAV, con motivo en ambas ramas. |

Orden de precedencia agregado: tras verificar las claves raíz, se comprueban selector, exclusión del flag, perfil y declaraciones reconocibles en orden SDV–SDI. Si ese prechequeo pasa, se mantiene el orden legado de admisión, cotejo cruzado y guardas locales. No se adelantan validaciones de ε, ventanas o manifiesto que puedan ocultar un duplicado. No hay desviaciones de CR-01; esta precedencia concreta un punto que ese informe dejó abierto.

**Reporte unificado:** `selection_mode: unified` y `requested_variant` en la raíz (null si el selector no es válido). Cada rama conserva `status` y `variant` cuando alcanza el despacho específico. `exported_variant` aparece solo tras exportación válida, junto a `output` y `output_sha256`. Un fallo de NOLA retiene la etiqueta de despacho, pero no genera campos de exportación. Una falla previa a despacho no recibe ninguna de las dos etiquetas por rama. La selección solicitada se conserva ante bloqueos. El SHA-256 de configuración sigue calculado sobre los bytes originales.

## Validación

Desde la raíz, con `/tmp/c1-avg-integ-venv/bin/python`: Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2. Usar `python` del entorno equivalente:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_1/tests -p test_integracion_unificada.py -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_1/tests -v -k test_01_nominal -k test_12_parcial -k test_B03_independence_direction -k test_B07_nonfinite_before_clip -k test_B09_blocking -k test_via_b_wav_reporte_bordes_e_independencia_lr
sha256sum -c auditorias/validacion_c1_unificado/SHA256SUMS
```

| Suite | PASS | FAIL | BLOCKED | NOT_EXECUTED en selección |
| --- | ---: | ---: | ---: | ---: |
| [Integración unificada](campana.log) | 10 | 0 | 0 | 0 |
| [Regresión focalizada](regresion.log) | 6 | 0 | 0 | 0 |

Los bloqueos esperados son resultados del motor que las pruebas comprobaron, no pruebas bloqueadas. Las nuevas comprueban: ambas selecciones (WAV byte a byte y diagnósticos iguales a legado en el expediente comparado), selector inválido, perfil inválido, mezcla, conflicto y coincidencia del flag, esquema legado y pareja mixta, dos momentos de fallo local, colisiones y cotejo de trabajos. Se reutilizan generadores sintéticos publicados. Las seis regresiones usan exactamente los casos existentes de nominal/CLI, parcial, independencia, finitud antes del recorte, fallo común y reporte STFT de bordes: protegen la frontera descubierta por la nueva selección sin repetir la campaña completa de 48 casos. Los casos históricos no seleccionados **no se reejecutaron** ni se presentan como resultados nuevos.

**Archivos:** se modifica solo `experimentos/consenso_1/consenso.py` en producción; se añade `experimentos/consenso_1/tests/test_integracion_unificada.py` y este directorio de evidencia (informe, dos logs y [manifiesto SHA-256](SHA256SUMS)). No se cambió DSP, fórmulas, guardas numéricas, D-12, ε, FFT/hop, suites existentes, expedientes históricos ni contratos. No se usó audio real o MVSEP, no hubo modelos externos, integración C2–C6, evaluación perceptual, modificación de repositorios oficiales ni merge. **C7: NOT_EXECUTED.**
