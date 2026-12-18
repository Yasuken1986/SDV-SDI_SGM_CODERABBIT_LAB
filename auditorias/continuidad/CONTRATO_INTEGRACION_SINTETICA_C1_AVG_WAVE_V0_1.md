<!-- coderabbit-ai-generated:v1 -->

# Contrato de integración sintética C1 / avg_wave v0.1

**Estado:** especificación documental para revisión. No declara implementación, ejecución ni validación nueva. Base de publicación: `main` en `ec10758c6e31a559250b4280205c94877f0f9f0b`. El motor de referencia se consulta en su commit publicado; esta base documental no incorpora esa rama de implementación.

## 1. Referencias y alcance

- **Comportamiento existente:** [motor C1 en a470107](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a470107d80a8fbc07f1a6e3bc57f041d55e61985/experimentos/consenso_1/consenso.py) y [expediente Core-4 en 814cc5a](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/814cc5ab3957c981843ec3d0de9b194721e25a89/experimentos/consenso_1/README.md). Los ejemplos del expediente son plantillas sin acreditar; no son entradas listas para ejecutar.
- **Decisiones documentadas:** [I1 §§6–8](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L259), [C1-CR02](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/bd183d395b3188996bfe26d973bbd09b277bd558/auditorias/continuidad/CR_02_1_FICHA_TECNICA_INVESTIGACION_1.md) y [ficha consolidada C1 V2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md). La ficha distingue las decisiones anteriores de su propio estado de revisión.
- **Contexto:** [Matriz Maestra corregida en 6bc7b15](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/6bc7b15ae6ccc5dd7e2f4e070e229088e394fccd/auditorias/continuidad/MATRIZ_MAESTRA_INTEGRACION_C1_C6_V0_1.md) y [Antigravity V2, ficha C1 en d2cf9bb](https://github.com/Yasuken1986/Antigravity-G-mini/blob/d2cf9bb720850d5f75c0c72647aa78d0da0dbc38/informes/02_FICHAS_INDIVIDUALES_C1_C2_C3_V2.md). Las recomendaciones arquitectónicas no son decisiones de adopción.

**Decisión de este slice:** perfil `core4`, cuatro guías por rama, `waveform`, variante `avg_wave` y media aritmética uniforme. `mask_stft/projected_real` queda como vía posterior, sin declarar un ganador. Quedan fuera C2–C6, híbridos, fusión entre dominios y selección adaptativa.

## 2. Frontera de integración propuesta

Una futura capa sintética entrega al motor fijado el expediente admitido, el registro externo seleccionado por el operador y una ruta de salida nueva. Reutiliza la entrada existente `render(config_path, output_dir, *, trusted_review_path=...)` o su CLI con `--trusted-review-path`. Consume el informe y los WAV disponibles por rama. Esta elección de frontera es una propuesta de integración: conserva el motor como autoridad para admisión, cálculo y exportación; no crea una API de arrays que omita controles.

En la configuración actual, `profile` vale `core4`; `mix_original` es el descriptor compartido. Cada clave `branch_sdv` y `branch_sdi` contiene `manifest` (ruta y hash) y `config` con exactamente `fusion_domain: "waveform"` y `weighting_scheme: "arithmetic"`. `avg_wave` es el nombre de la variante registrada, no un campo extra de configuración. El manifiesto de cada rama tiene la lista `estimates`; dentro de cada guía, `branch` es `sdv` o `sdi`, `role` es `instrumental` o `vocal`, respectivamente, y `domain_origin` es `waveform_file`.

## 3. Admisión, identidad y procedencia

| Control existente | Aplicación al contrato |
| --- | --- |
| WAV y geometría | Mix y guías: WAV de dos canales, frames y frecuencia positivos; subtipo de entrada admitido `PCM_16`, `PCM_24` o `FLOAT`. Se cotejan cabecera, descriptor y lectura; duración declarada igual a `frames / sample_rate`. Frecuencia, frames y duración de cada guía deben coincidir con el Mix. El subtipo de cada entrada debe coincidir con su descriptor; no se exige que todas las guías compartan subtipo con el Mix. |
| Integridad de muestras | Lectura completa con forma `(frames, 2)`, valores finitos y rechazo de silencio digital completo inesperado de un archivo. Un canal nulo con el otro activo no equivale a archivo completamente silencioso. |
| Identidad | Se verifica SHA-256 de los bytes del Mix, guías, manifiestos y artefactos referenciados. Se rechaza una guía cuyo hash coincide con el Mix. IDs y hashes de guías se cotejan dentro de cada manifiesto y entre los manifiestos cargados; una colisión bloquea las ramas implicadas, sin elegir una ganadora. |
| Core-4 | Cuatro modelos y cuatro trabajos distintos en cada rama, con configuración, modelo y stem observados compatibles. Si ambas ramas pasan la admisión individual, se cotejan por modelo el trabajo, la identidad del modelo incluida la familia y la configuración. Una discrepancia bloquea ambas. Las salidas y sus hashes son propios de cada guía; no se exige una misma respuesta o descarga para las dos ramas. |
| Procedencia y revisión externa | Cada guía enlaza la evidencia de solicitud y respuesta, el localizador de salida y el hash de descarga ligados al Mix, trabajo, modelo, configuración y rol. El registro externo verifica origen de solicitud y respuesta/descarga, límites y continuidad temporal e historial de procesamiento, con respaldos identificados. Se exige concordancia, no se sustituye evidencia ausente por confirmaciones sintéticas de origen real. |

Rutas de los descriptores del caso: relativas a la configuración. Rutas de los respaldos externos: relativas al registro, en ubicación separada según el expediente. La tabla exacta de configuración de modelos está en el expediente; para identificar stems:

| Modelo | Referencia | SDV instrumental | SDI vocal |
| --- | --- | --- | --- |
| `M01_BS124` | `40:171` | `other` | `vocals` |
| `M02_MEL` | `48:11` o `48:4`, variante efectivamente acreditada | `other` | `vocals` |
| `M03_POLAR124` | `123:163` | `instrumental` | `vocals` |
| `M04_SUB` | `146:189` | `instrum` | `vocals` |

Los hashes y los historiales respaldan la identidad y la trazabilidad de la procedencia declarada y revisada. El motor coteja evidencia local; no autentica por sí mismo al proveedor. Ni el hash ni la geometría coincidente prueban alineación acústica perfecta, polaridad correcta ni calidad perceptual. No se introduce tolerancia de desfase ni corrección automática.

## 4. Representación, agregación y exportación

El motor lee cada señal en `float64` con forma `(frames, 2)`: eje temporal común, índice 0 = L, índice 1 = R. No hay conversión mono, remuestreo ni cruce entre canales. Para cada canal c y frame n, con el mismo Mix y pesos 1/4 compartidos por L/R:

```text
SDV[n,c] = Mix[n,c] - (I1[n,c] + I2[n,c] + I3[n,c] + I4[n,c]) / 4
SDI[n,c] = Mix[n,c] - (V1[n,c] + V2[n,c] + V3[n,c] + V4[n,c]) / 4
```

I son estimaciones instrumentales de `branch_sdv`; V son estimaciones vocales de `branch_sdi`. El motor suma en orden del manifiesto y divide por la cantidad de guías. La representación es operativa; no introduce tolerancias nuevas ni exige equivalencia bit a bit bajo permutaciones. La ponderación uniforme es el baseline de este slice. D-12 / `prior_weights` permanece abierto y no se añade esa clave a la configuración.

No se aplica normalización, ganancia, EQ, limitación, dither ni inversión de polaridad. Se comprueban finitud y geometría antes de exportar. La salida respeta el formato WAV, subtipo, frames, frecuencia y canales del Mix y se verifica la cabecera escrita. `FLOAT` comprueba representabilidad en float32 antes de convertir; PCM redondea la muestra escalada y verifica el rango entero del subtipo. La conversión de exportación no autoriza clipping: ante salida fuera de rango se bloquea la rama. No se predetermina subtipo para casos futuros; lo dicta el Mix.

## 5. Estados y trazabilidad

| Estado | Significado |
| --- | --- |
| `PASS_LIMITED` | La rama terminó y exportó su WAV dentro del alcance del motor. Global si se exportaron ambas ramas. El CLI devuelve 0 en ese caso. No acredita aceptación de audio real ni validación perceptual. |
| `BLOCKED` | No hay salida para la rama afectada. Si solo una rama termina, su WAV y estado se conservan y el global es `BLOCKED`; si ninguna termina, no hay WAV. El CLI devuelve 2 cuando concluye con informe bloqueado. Duplicados compartidos, Mix inválido o trabajos contradictorios pueden afectar ambas. |
| `NOT_EXECUTED` | Estado inicial por rama y marcador de verificaciones no realizadas. No es un resultado de fallo ni de aprobación. Se conserva explícitamente para C7, audio real y las pruebas no ejecutadas de este encargo. |

Cuando completa, el motor devuelve y escribe `report.json`: perfil, hash de configuración, Mix, manifiesto y configuración por rama, entradas acreditadas y sus respaldos, pesos compartidos, variante, diagnósticos, estado, motivo si se bloquea y hash de WAV cuando existe. El residuo `Mix − (SDV + SDI)` se mide sobre las muestras exportadas y se informa por canal como RMS y pico; es nulo si falta una salida. Que las dos salidas no sumen el Mix no constituye fallo ni prueba de complementariedad. Un destino existente se rechaza; un error inesperado puede retirar el directorio nuevo y propagar la excepción, sin garantía de informe o salida parcial.

## 6. Matriz sintética futura — NOT_EXECUTED

Precondición común: expediente sintético conforme al contrato salvo el defecto aislado indicado, con hashes coherentes para que un rechazo temprano no oculte el control bajo examen. Usar valores analíticos representables cuando se requiera igualdad exacta; distinguir el cálculo de la cuantización de salida. No se fijan tolerancias nuevas.

| Objetivo | Precondición del caso | Resultado esperado | Riesgo detectado |
| --- | --- | --- | --- |
| Caso nominal | Mix estéreo, cuatro guías válidas por rama y trabajos coincidentes por modelo | Dos WAV, estados por rama y global `PASS_LIMITED`, cabeceras y hashes coherentes | Expediente o exportación incompatibles |
| Fórmula en L/R | Guías distintas por modelo y canal, con oráculo manual representable | Cada frame exportado coincide con Mix menos la media correcta tras la conversión del subtipo | Divisor, signo o eje erróneo |
| Independencia L/R | Cambiar solo muestras L de una guía y actualizar su evidencia | R inalterado; L cambia según el oráculo | Acoplamiento entre canales |
| Dirección SDV/SDI | Medias instrumental y vocal deliberadamente diferentes | SDV resta la instrumental; SDI resta la vocal | Inversión de ramas |
| ID duplicado | Igual ID y distintos hashes, incluso entre manifiestos | Se bloquean las ramas implicadas por ID | Pérdida de identidad |
| SHA-256 duplicado | IDs distintos y mismos bytes de guía | Se bloquean las ramas implicadas por hash | Doble contribución de un archivo |
| Geometría | Guía estéreo y descriptor veraces, con frecuencia o frames distintos del Mix | Rama bloqueada por incompatibilidad; sin remuestreo ni recorte | Alineación geométrica asumida |
| Finitud/silencio | Dos subcasos: WAV FLOAT legible con valor no finito; WAV completamente nulo | Rama bloqueada en ambos por la guarda correspondiente | Propagación de NaN/Inf o guía vacía |
| Procedencia | Falta un respaldo o hay discrepancia de solicitud, respuesta, descarga o revisión temporal | Rama bloqueada; no se inventa acreditación | Entrada sin vínculo verificable |
| Trabajos compartidos | Ambas ramas válidas individualmente, pero trabajo, modelo o configuración difieren por modelo | Ambas bloqueadas por cotejo Core-4 | Emparejamiento incorrecto |
| Salida parcial | Fallo local de una sola rama y otra apta; destino nuevo | Una salida válida, otra rama `BLOCKED`, global `BLOCKED`, residuo nulo | Pérdida de salida válida o falso verde global |
| Fuera de rango | Entradas PCM válidas cuya resta rebasa el rango al cuantizar | Rama bloqueada sin WAV recortado ni normalizado | Clipping silencioso |
| Residuo no nulo | Medias que producen SDV + SDI distinto del Mix, con salidas representables | Ambas salidas válidas; RMS/pico del residuo no nulo sin bloqueo | Complementariedad impuesta indebidamente |

## 7. Límites para revisión

Siguen pendientes D-12, la comparación `avg_wave` frente a `projected_real`, la alineación y polaridad acústicas reales, y la evaluación perceptual. Este contrato no autoriza WAV reales, MVSEP ni integración C2–C6. No se modificó el motor, no se generaron fixtures y no se ejecutaron scripts del proyecto ni campañas. **C7: `NOT_EXECUTED`.**
