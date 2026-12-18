<!-- coderabbit-ai-generated:v1 -->

# CR-01 — Revisión de la arquitectura unificada de C1

**Decisión recomendada para Cris:** conservar un solo motor y añadir una selección explícita de variante para la ejecución unificada Core-4. La selección rige SDV y SDI; cada rama mantiene su manifiesto, controles, parámetros aplicables y resultado independiente. **No se identificó un impedimento material para avanzar con esta propuesta** en la inspección estática. La ausencia actual de una política común de selección sí es una brecha que el siguiente encargo debe cerrar antes de ofrecer la interfaz unificada.

**Estado:** propuesta para revisión; no es aprobación de Cris ni del propietario. Rama de referencia `coderabbit/c1-integracion-projected-real/a1252bd4`, base remota verificada y padre directo: `8a7966e0c65e84e4a539aba1e5061c52370ccdb1`. Rama documental: `coderabbit/c1-revision-arquitectura-cr01/a1252bd4`. Árbol inicial limpio.

## 1. Qué existe y qué se puede reutilizar

| Componente | Comportamiento comprobado en la base |
| --- | --- |
| Entrada y carga | [`render`](../../experimentos/consenso_1/consenso.py#L545) lee una vez la configuración, registra su SHA-256, carga un Mix estéreo y lee ambos manifiestos. Cada guía se admite mediante el mismo cargador. El registro externo se lee en forma diferida y se cachea por ejecución. |
| Integridad y procedencia | [`local_bytes` y `audio`](../../experimentos/consenso_1/consenso.py#L111) validan ruta contenida, hash, cabecera WAV, subtipo, geometría y muestras. [`evidence` y revisión externa](../../experimentos/consenso_1/consenso.py#L190) cotejan solicitud, respuesta, descarga, configuración, identidad y controles de línea temporal. La procedencia no certifica alineación acústica, polaridad ni autenticidad del proveedor. |
| Core-4 | [`duplicates` y `load_branch`](../../experimentos/consenso_1/consenso.py#L293) aplican las mismas guardas de ID/hash, cuatro guías en orden de manifiesto, modelos, opciones, stem, rol y trabajos. SDV consume guías instrumentales y SDI, vocales. Si ambas son admitidas, se cotejan sus trabajos por modelo; colisiones y conflictos comunes bloquean las ramas implicadas. |
| Selección y DSP | [`render_branch`](../../experimentos/consenso_1/consenso.py#L470) ya es el punto de despacho de las dos estrategias. Las guías y el Mix llegan como arrays estéreo, sin cruzar canales. No hay dos motores ni dos cargadores que fusionar. |
| Exportación y estados | [`encode`](../../experimentos/consenso_1/consenso.py#L497) verifica finitud, geometría y rango, cuantiza según subtipo del Mix, comprueba la cabecera y calcula SHA-256. El bucle común conserva el WAV de una rama válida ante un `Blocked` local. El estado global es `PASS_LIMITED` solo si ambas se exportan; con una o ninguna, `BLOCKED`. La CLI devuelve 0/2 cuando el motor completa con informe, respectivamente. Una excepción inesperada de escritura puede retirar el directorio nuevo y propagarse; no equivale a un bloqueo ordinario con informe. |
| Reporte | [`render` y diagnósticos](../../experimentos/consenso_1/consenso.py#L529) producen un solo `report.json`: hash de configuración, perfil, Mix, configuración y hash de manifiesto por rama cuando están disponibles, procedencia, pesos, motivos, diagnósticos y hash por WAV exportado. El residuo se calcula con ambas salidas exportadas; no obliga a complementariedad ni causa bloqueo. |

### Diferencias deliberadas

| Estrategia | Configuración y ejecución existentes | Guardas específicas que se conservan |
| --- | --- | --- |
| `waveform / avg_wave` | `fusion_domain: waveform`, `weighting_scheme: arithmetic`. [`waveform`](../../experimentos/consenso_1/consenso.py#L463) acumula las guías en orden de manifiesto, divide por K y resta al Mix por muestra y canal. | Rechazo de campos de máscara/STFT y otros esquemas; orden de reducción y pesos 1/4 iguales para ambos canales bajo Core-4. |
| `mask_stft / projected_real` | `fusion_domain: mask_stft`, `mask_extraction_mode: projected_real`, `weighting_scheme: arithmetic`, `epsilon` explícito y `stft_params`. [`Transform`](../../experimentos/consenso_1/consenso.py#L373) proyecta, recorta cada máscara a [0,1], promedia y sintetiza el residual con la fase del Mix. | Ventanas y rejilla, padding, COLA/NOLA, roundtrip del Mix y recorte a N; verificación de denominador, numerador y cociente antes del clipping. Geometría STFT y métricas por canal en el informe. |

El archivo del Mix se lee una vez; Vía B vuelve a calcular sus espectros dentro de los recorridos de roundtrip y proyección, por rama y con su configuración. Esa repetición de cálculo es distinta de duplicar motores. No se recomienda cachearla ni mover el roundtrip en este encargo: afectaría orden, memoria, reutilización de parámetros y atribución de errores. Unificar variante tampoco obliga por sí mismo a igualar ε o geometría STFT **entre** ramas; el contrato Vía B exige misma rejilla para Mix y guías **dentro** de cada rama, simétrica en L/R.

## 2. Selección explícita y flujo propuesto

**Brecha actual.** La configuración raíz acepta `profile`, `mix_original`, `branch_sdv` y `branch_sdi`; no reconoce un selector de ejecución. Cada `branch_*.config` decide por separado. El modo general acepta una pareja mixta, incluso en Core-4. [La CLI](../../experimentos/consenso_1/consenso.py#L649) ofrece el selector `--core4-avg-wave`, que exige perfil Core-4 y comprueba dominio por rama, pero no ofrece contrato simétrico para Vía B. La configuración histórica mixta **es un caso de cobertura compatible**, como muestran [las pruebas de flujo](../../experimentos/consenso_1/tests/test_flujo_sintetico.py) y [el oráculo histórico](../validacion_c1/sintetico.py). Se preserva para no romper expedientes ni regresiones. Esta capacidad del motor general no demuestra una necesidad contractual de mezclar variantes en una ejecución unificada. Para contrastar las dos referencias se recomiendan ejecuciones separadas sobre el mismo expediente, con sus propios directorios y reportes.

**Propuesta concreta:** incorporar al modo unificado un único campo raíz `variant` con enum exacto `avg_wave` / `projected_real` y exigir `profile: core4`. El campo selecciona; los bloques existentes de rama se cotejan y conservan sus parámetros. No se reescribe ni completa una rama a partir de la otra. El CLI sigue tomando el JSON y el registro de revisión; no se añade un segundo selector que compita. En el modo legado sin el nuevo campo, preservar la selección actual por rama y el comportamiento de `--core4-avg-wave` y de su argumento Python. Si se suministran campo y flag a la vez, rechazar por conflicto de fuentes, incluso si coinciden. No elegir método por defecto en el modo unificado.

Antes de invocar DSP, resolver la selección una sola vez y cotejar las declaraciones de rama que tengan un método reconocible. Un selector raíz inválido, perfil incompatible en el modo unificado, conflicto con el flag o declaración de **otra variante reconocida** es un error común de configuración: `BLOCKED` en ambas, sin WAV ni fallback a la otra vía. Para un bloque ausente, una guía inadmisible o un parámetro local inválido de la misma vía seleccionada, conservar el bloqueo de esa rama y dejar avanzar la otra si está acreditada; una rama que no llega a ejecutarse no activa otro método. Mantener el cotejo de los trabajos y el conjunto actual de manifiestos para detección de duplicados; una validación temprana de opciones locales no debe ocultar un conflicto común ya observable. La precedencia detallada de diagnósticos concurrentes debe fijarse en el siguiente encargo con casos concretos, sin reinterpretar los estados congelados.

```mermaid
flowchart TD
    A["JSON + registro externo elegido por operador"] --> B["Resolver variante y cotejar declaraciones"]
    B -->|"conflicto común"| X["Reporte BLOCKED sin WAV"]
    B -->|"selección válida"| C["Cargar Mix una vez y admitir guías por rama"]
    C --> D["Duplicados y cotejo Core-4 cuando correspondan"]
    D --> E["SDV: guías instrumentales, L/R separados"]
    D --> F["SDI: guías vocales, L/R separados"]
    E --> G["Mismo despacho: avg_wave o projected_real"]
    F --> G
    G --> H["Exportar cada resultado válido en su subtipo"]
    H --> I["report.json: selección, estados, parámetros, hashes y residuo"]
```

El nodo de despacho representa dos llamadas independientes a la misma estrategia, no una combinación entre SDV y SDI. Los bloqueos locales continúan hacia el reporte aunque una rama no llegue al DSP.

## 3. Trazabilidad de variante y cambios mínimos

Hoy `branches.<rama>.variant` se asigna en `render_branch`, **antes** de completar DSP y exportación; puede aparecer en una rama bloqueada por roundtrip o rango, o faltar si no se llegó al despacho. El SHA-256 del JSON identifica su contenido, pero por sí solo no identifica el flag con que se invocó. El campo de rama no debe interpretarse como prueba de WAV válido.

Para el modo unificado se propone conservar el hash de los bytes sin reserializar y añadir al informe raíz el **modo de selección** (configuración unificada) y la **variante solicitada**; no se registra como ejecutada una selección rechazada. Conservar `branches.*.variant` como etiqueta del despacho efectivamente alcanzado, con su estado, motivo, configuración y métricas existentes. Solo la presencia del WAV, su hash y el estado de rama acreditan exportación. En una salida parcial, la raíz debe conservar la selección aunque falte la etiqueta de despacho de la rama bloqueada. Los reportes históricos se conservan; para el legado, mantener el formato y comportamiento existentes durante esta fase.

| Archivo futuro | Cambio mínimo recomendado |
| --- | --- |
| `experimentos/consenso_1/consenso.py` | Validar el selector raíz y exclusión mutua en la capa de configuración; comprobar compatibilidad de las declaraciones de rama antes del DSP; añadir trazabilidad de selección en `render`. Mantener la firma actual, el flag legado y sus códigos; aclarar el texto de ayuda si hace falta. Reutilizar `render_branch`; si se extrae un resolver de variante, limitarlo a configuración y delegar las guardas locales ya existentes, sin repetir DSP ni validadores de parámetros. |
| Prueba nueva en `experimentos/consenso_1/tests/` | Cubrir ambas selecciones unificadas, configuración mixta, selector inválido/ausente y conflicto con flag; incluir salida parcial, cotejo de trabajos, reporte antes del despacho y fallo posterior al despacho. Reusar generadores sintéticos; no modificar las expectativas de las pruebas congeladas. |
| Guía nueva o de uso no contractual, si Cris lo autoriza | Ejemplos declarativos mínimos y migración desde configuraciones existentes. No editar los dos contratos aprobados ni sustituir los expedientes o resultados de campaña. |

**Superficies congeladas:** `waveform`, `Transform.projected` y guardas de finitud antes de clip, ventanas/COLA/NOLA/roundtrip/recorte, admisión y mapeo Core-4, orden de reducción, independencia L/R, `encode` y diagnósticos. Mantener hashes y estados, así como las reglas de respaldo o bloqueo existentes. No modificar fórmulas, recalibrar ε, adoptar 4096/1024, relajar validaciones, ni abrir D-12 / `prior_weights`.

## 4. Riesgos, límites y alcance de un siguiente encargo

- **Riesgo principal:** una selección ambigua puede producir un par de WAV de métodos diferentes o dar a una rama bloqueada la apariencia de haber exportado. Contenerlo con el prechequeo común y la distinción selección/despacho/exportación. Preservar compatibilidad legado y atribución correcta de fallos locales.
- **Numeración y rendimiento:** la Vía B requiere parámetros explícitos y sus guardas; no congelar 4096/1024 ni ε. Un roundtrip del Mix no demuestra consistencia de espectros modificados. El costo de retener guías y recalcular espectros es una limitación conocida del diseño, no un impedimento demostrado para la unificación sintética. No se estimó capacidad para audio largo.
- **Evidencia examinada, no reproducida:** [contrato avg_wave](CONTRATO_INTEGRACION_SINTETICA_C1_AVG_WAVE_V0_1.md), [contrato projected_real](CONTRATO_INTEGRACION_SINTETICA_C1_MASK_STFT_PROJECTED_REAL_V0_1.md), [pruebas y campaña avg_wave](../validacion_c1_avg_wave/INFORME.md) y [auditoría, campaña B01–B10 y regresión](../validacion_c1_projected_real/INFORME.md). Los registros documentan 14 casos de avg_wave y 10 métodos nuevos de projected_real; B10 incluyó 38 regresiones, entre ellas las 14 de avg_wave. No se acumulan recuentos como evidencia adicional de ejecución unificada. La inspección no encontró un bloqueo de DSP, y tampoco establece un PASS de la interfaz futura.
- **Siguiente encargo, sujeto a aprobación:** implementar solo el borde de configuración/reporte y sus pruebas sintéticas. Comprobar equivalencia de salida para expedientes válidos del mismo método (muestras, subtipos, estados y diagnósticos pertinentes), que las mezclas estén bloqueadas **solo en la modalidad unificada**, que el legado conserve resultados y que una incidencia local preserve el WAV válido. Sin nueva estrategia, nuevos parámetros DSP ni procesamiento de audio real.

Se revisaron estáticamente [los casos de integración avg_wave](../../experimentos/consenso_1/tests/test_integracion_avg_wave.py), [projected_real](../../experimentos/consenso_1/tests/test_integracion_projected_real.py), [flujo común](../../experimentos/consenso_1/tests/test_flujo_sintetico.py), las fuentes anteriores y la [ficha C1-CR02](CR_02_1_FICHA_TECNICA_INVESTIGACION_1.md). Este encargo termina al publicar el informe: no se inició implementación, no se modificaron código, pruebas, fixtures o contratos, ni se ejecutaron campañas, WAV reales, MVSEP o modelos externos. **C7: NOT_EXECUTED.**
