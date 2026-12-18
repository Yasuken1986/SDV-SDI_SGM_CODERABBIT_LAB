<!-- coderabbit-ai-generated:v1 -->

# Contrato común de integración C1–C6 v0.1.1

**Estado: RECOMMENDATION; pendiente de nueva auditoría de Cris, sin aprobación ni autorización de implementación.** Revisión acotada a las tres observaciones del dictamen «APTO CON OBSERVACIONES PARA APROBACIÓN DOCUMENTAL». Base: [contrato v0.1](CONTRATO_COMUN_INTEGRACION_C1_C6_V0_1.md), commit `9f3a5fb2d58f04f0ca91801270a2d2521a58ae75`. Autoridad documental: [Matriz Maestra V1.1](MATRIZ_MAESTRA_INTEGRACION_C1_C6_V1_1.md). Esta propuesta define una envolvente para elegir una familia por ejecución, conservar sus fronteras y comparar posteriormente alternativas sobre guías compatibles. No define un tensor universal ni modifica un motor. **C7: NOT_EXECUTED.**

### Clasificación y autoridad

- **DOCUMENTED_FACT:** comportamiento constatado en la matriz, código o informe citado; no implica aprobación experimental.
- **OWNER_DECISION:** instrucción del propietario comunicada en el encargo o documentada por la fuente identificada, dentro de su alcance.
- **RECOMMENDATION:** interfaz o política propuesta para implementación posterior; requiere revisión.
- **INFERENCE:** consecuencia razonada de los contratos, no validación independiente.
- **UNKNOWN:** estado que las fuentes examinadas no determinan.
- **PENDING_EXPERIMENTAL_VALIDATION:** requiere la fase y autorización experimental correspondientes.

**OWNER_DECISION:** preservar el propósito de seis opciones seleccionables para distintas canciones, la independencia estéreo y de ramas, y no declarar superioridad acústica por las campañas sintéticas. Las referencias Core-4 y Core-5 y sus reservas se conservan según [Matriz V1.1 §1–2](MATRIZ_MAESTRA_INTEGRACION_C1_C6_V1_1.md); no autoriza escoger variantes o un banco nuevo. **DOCUMENTED_FACT:** la V1.1 atribuye a Cris el cierre de la observación de alcance sintético C5 `07ddcc2` con `PASS_LIMITED`. Esta propuesta preserva la barrera.

## 1. Principios y frontera del contrato

**RECOMMENDATION:** la envolvente contiene referencias y resultados tipados por método; los adaptadores traducen a las interfaces nativas sin sustituir sus fórmulas, validaciones o publicación. Una invocación elige **un** consenso `c1` a `c6`; no dispara automáticamente otras familias. `none_single_family` es la política predeterminada de elección de una familia simple. No es un consenso adicional ni una ruta ejecutable demostrada por el selector. H3 solo se ejecuta con selección experimental explícita de C6. C7 no es opción del selector.

**OWNER_DECISION:** un Mix estéreo común alimenta SDV con guías instrumentales y SDI con guías vocales completas. Cada rama y canal se procesa por separado; un método puede imponer pesos iguales L/R sin mezclar muestras. No se exige `SDV + SDI = Mix`. El residuo es diagnóstico si existen ambas salidas válidas.

**RECOMMENDATION:** validar identidad y precondiciones pertinentes antes de iniciar el DSP de cada rama. Un fallo global impide iniciar ambas. Un fallo local puede permitir la otra solo si lo permite el método. **INFERENCE:** exigir que ambas ramas sean válidas antes de ejecutar cualquiera cambiaría políticas de salida parcial de C1/C2/C4; exigir publicación parcial a C5 cambiaría su transacción. No adoptar ninguno de esos cambios por esta envolvente.

No remuestrear, realinear, invertir polaridad, normalizar, cambiar ganancia, aplicar EQ, limitar o introducir dither automáticamente. Cada operador documentado conserva sus recortes, pisos y restricciones matemáticas: por ejemplo, el clipping inherente a la extracción proyectada no es una reparación general de entrada.

## 2. Interfaces conceptuales propuestas

Los nombres son **RECOMMENDATION**, no claves ya implementadas ni valores predeterminados. Cada campo debe estar presente, o ser explícitamente `null` con motivo cuando la etapa no se haya ejecutado. Una serialización, esquema JSON, reglas de incompatibilidad y límite de tamaño requieren decisión en una implementación posterior.

### 2.1 `RunRequest`

| Campo conceptual | Condición |
|---|---|
| `contract_version`, `run_id` | Versión identificable del contrato e ID único de ejecución, generado o aportado por el llamador; la unicidad no permite sobrescribir un destino existente. |
| `method`, `variant`, `method_config` | Una sola familia, variante explícita cuando aplique y configuración nativa por rama, identificable por bytes/hash. Variante ausente se distingue de la elección explícita; no inventar defaults. C1 unificado requiere misma variante `avg_wave` o `projected_real` en ambas ramas. |
| `scope` | Ámbito declarado y evidencia de verificación asociada; **una declaración por sí sola no acredita procedencia sintética ni real**. Las rutas sintéticas o reales mantienen sus propias autorizaciones y reglas. |
| `mix`, `branches`, `trusted_review` | Un `AudioRef`; referencias SDV/SDI con listas, roles y configuraciones nativas; fuente de revisión escogida por el operador, fuera de la autoridad autocertificada del expediente. |
| `destination` | Destino relativo o autorizado por el llamador según adaptador, previamente inexistente y con padre válido. La publicación nativa determina quién crea el directorio y cómo se conservan errores. |

### 2.2 `AudioRef`

| Campo conceptual | Condición |
|---|---|
| `relative_path`, `container_sha256` | Ruta regular bajo raíz verificada del expediente; hash SHA-256 de **bytes del archivo**. Resolver rutas sin permitir escapes/symlinks fuera de raíz. |
| `format`, `subtype`, `sample_rate_hz`, `frames` | Comparar con cabecera y soporte de la ruta; duración derivada de `frames / sample_rate_hz`, sin inventar tolerancias. |
| `channel_count`, `channel_order` | Dos canales ordenados `[L,R]`; validar forma de datos, no deducir identidad L/R de la cabecera por sí sola. |
| `sample_finiteness`, `decoded_sample_sha256` | Comprobación explícita en muestras decodificadas; admitir silencio conforme a la ruta (C5 contempla Mix cero). Si se registra hash de muestras, declarar dtype, endian, intercalado y orden; no compararlo como si fuera hash del contenedor. |

**DOCUMENTED_FACT:** `_inspect_export` del selector calcula `sample_sha256_f64le` sobre muestras decodificadas float64 little endian intercaladas, además del hash de contenedor. Otras APIs no generan necesariamente ese hash de muestras; es un campo **propuesto**, no evidencia ya existente para todos los métodos. No transformar audio incompatible para que pase.

### 2.3 `GuideRef`

| Campo conceptual | Condición |
|---|---|
| `guide_id`, `audio` | Identificador único y `AudioRef` con SHA del WAV; comprobar duplicados según el método y entre manifiestos cuando corresponda. |
| `provider`, `job_id`, `model_id`, `model_name`, `model_family` | Vincular la identidad verificable al registro externo y a solicitud/respuesta. No derivar independencia estadística del nombre de familia. |
| `effective_config`, `effective_config_sha256` | Configuración efectiva y hash de su representación identificada. Conservar los bytes originales; si se usa JSON canónico, registrar la regla antes de hashearlo y no equiparar hashes con serializaciones diferentes. |
| `source_stem`, `role`, `mix_sha256` | Stem y función instrumental/vocal correctos y enlace al Mix exacto. Distinguir voz completa, apoyos de karaoke y voces secas. |
| `provenance`, `external_review` | Referencias y hashes de solicitud, respuesta, descarga y revisión; controles de tiempo, transformación, alineación y polaridad aplicables. C5 añade prueba de receta del Mix y de todas las guías, también las inactivas. |

**DOCUMENTED_FACT:** `_ReviewedCase.admit` verifica que un artefacto externo de alineación y polaridad esté ligado a hashes y rol y declare residuos cero y polaridad coherente. El hash prueba identidad de bytes bajo la revisión seleccionada; no autentica por sí mismo al proveedor ni demuestra alineación acústica perfecta o polaridad física.

### 2.4 `PreparedBranch`

| Campo conceptual | Condición |
|---|---|
| `branch`, `target_scope`, `mix` | `branch_sdv` → instrumental a retirar; `branch_sdi` → vocal completa a retirar; ambos ligados al SHA del mismo Mix. |
| `declared_guides`, `admitted_guides`, `rejected_guides`, `K` | Orden e identidad sin reasignación posicional silenciosa; distinguir K declarado, admitido y soporte efectivo local. Conservar motivos, no quitar guías automáticamente fuera de las reglas nativas. |
| `domain`, `representation`, `dtype`, `shape`, `units` | Tipo propio de ruta: muestras temporales, máscara real [0,1], espectro complejo, logits DES o log-agregado; registrar ejes y escala. No tratar una máscara, un estimado, una retirada y un residual como el mismo objeto. |
| `native_config`, `grid_identity`, `admission` | Parámetros y hash, estado/evidencia de admisión. Para STFT: SR, longitud, NFFT, hop, ventanas, escala, padding, bordes, canales, número de tramas/bins y origen del Mix; diferenciar extractor y unidad de ε. |

**DOCUMENTED_FACT:** `mask_grid` identifica configuración STFT, geometría, canales y forma; `_bind_identity` coteja aparte el hash del Mix, rama y alcance. **RECOMMENDATION:** exigir como identidad completa ambos componentes y el extractor/ε. Forma idéntica no justifica reutilizar una máscara o puntaje.

### 2.5 `BranchResult`

| Campo conceptual | Condición |
|---|---|
| `admission_status`, `processing_status`, `synthesis_status`, `export_status` | Estados independientes con etapa y motivo; no inferir una etapa de otra. Conservar estado nativo y traducción propuesta. |
| `method`, `requested_variant`, `dispatched_variant`, `exported_variant` | Registrar lo realmente solicitado, despachado y publicado, con `null` si no ocurrió. No declarar un archivo por tener únicamente un agregado. |
| `inputs`, `native_diagnostics`, `fallbacks` | IDs/hash/orden admitidos, referencias versionadas y hash de informes nativos, eventos y motivos por rama/canal. C2 conserva `irls_convergence_status`; C4 conserva `FALLBACK_PRIOR`. |
| `result` | Unión etiquetada: `estimate_wave`, `mask`, `spectral_retirement`, `log_aggregate` o `final_wav`; incluir forma/unidades/huella y etapa que lo produjo. Un WAV final exige ruta, hash de archivo y geometría verificadas; hash de muestras si está disponible con su codificación definida. |

### 2.6 `RunResult`

**RECOMMENDATION:** `run_id`, `contract_version`, método y configuración/hash, identidad del Mix, resultados SDV/SDI, estado global, versión de código/dependencias, diagnósticos, reporte nativo y hash, inventario de artefactos verificados, etapas realmente ejecutadas/no ejecutadas y `C7=NOT_EXECUTED`. Sin archivo válido no añadir una entrada de WAV publicado. Marcar explícitamente resultados parciales. El alcance y la evidencia viajan con cada resultado; no proclamar éxito global por una sola rama.

## 3. Flujo y estados

```mermaid
flowchart LR
  R[Solicitud y alcance declarado] --> A[Admisión Mix y guías por rama]
  A --> P[Preparación propia: onda, máscaras, espectros o logits]
  P --> E[Un consenso seleccionado]
  E --> S[Síntesis según ruta]
  S --> V[Verificar salida y publicar según política nativa]
  A --> D[Diagnóstico de rechazo]
  E --> D
  S --> D
  V --> D
```

**RECOMMENDATION:** el adaptador verifica el Mix común y precondiciones de cada rama elegible antes de su DSP; transmite la configuración nativa, inspecciona resultado/exportación y registra cada etapa. La disponibilidad de un resultado intermedio no dispara síntesis si no está definida y autorizada. La lectura/validación del expediente no equivale a procesar el audio para consenso. No existe una fórmula de síntesis universal.

| Estado común propuesto | Significado y transición |
|---|---|
| `NOT_EXECUTED` | La etapa no se inició. Si una etapa anterior la detuvo, registrar el motivo. |
| `BLOCKED` | Una precondición, una entrada o una autorización es insuficiente para iniciar o continuar la etapa. Puede aplicarse sin invocar al motor; conservar el impedimento explícito. |
| `FAIL` | Fallo operativo o incumplimiento de una verificación obligatoria durante la ejecución. Identificar etapa y causa. |
| `PASS_LIMITED` | El resultado es válido dentro del alcance declarado y comprobado. |
| `PASS` | Se cumplieron todas las obligaciones del contrato aplicable, con evidencia suficiente. |

**RECOMMENDATION:** calcular el estado global frente al objetivo declarado, conservando los estados separados de admisión, procesamiento, síntesis y exportación. Si hay un fallo operativo o de verificación obligatoria durante la ejecución, prevalece `FAIL` sobre cualquier bloqueo. En ausencia de fallo, un impedimento para iniciar o completar una obligación del objetivo determina `BLOCKED`, aunque existan resultados parciales válidos. Si el objetivo no se inició y no hay impedimento registrado, informar `NOT_EXECUTED`. Cuando se satisfagan todas las obligaciones del objetivo, usar `PASS_LIMITED` si la validez se restringe al alcance comprobado, o `PASS` si se acredita su cumplimiento completo. Una sola salida no satisface un objetivo de dos WAV.

### Ejemplos de estados de la envolvente propuesta

| Objetivo y caso | Admisión | Procesamiento | Síntesis | Exportación | Estado global |
|---|---|---|---|---|---|
| C4: solo admisión revisada, expediente aceptado dentro de su alcance | `PASS_LIMITED` | `NOT_EXECUTED` | `NOT_EXECUTED` | `NOT_EXECUTED` | `PASS_LIMITED` únicamente para el objetivo de admisión. No acredita render ni WAV. |
| C5: se solicitan dos WAV al selector actual y los agregados son válidos | Precondiciones del agregado satisfechas; no acredita admisión para `synthesize()` | `PASS_LIMITED` para el agregado intermedio | `BLOCKED`: el selector no conecta la ruta de síntesis | `BLOCKED`: no hay WAV para exportar | `BLOCKED`, con motivo nativo `c5_log_aggregate_without_synthesis_contract`. Síntesis y exportación quedan sin invocar. |
| Dos WAV en un método que admite salida parcial: SDV válida, SDI bloqueada en admisión | SDV aceptada; SDI `BLOCKED` | SDV completado en su alcance; SDI `NOT_EXECUTED` | SDV completada según su ruta; SDI `NOT_EXECUTED` | Conservar WAV verificado de SDV como parcial; SDI `NOT_EXECUTED` | `BLOCKED`: falta SDI. Si hubiera un fallo operativo durante la ejecución, prevalecería `FAIL`. |

Conservar siempre los campos, estados, motivos e informes nativos junto con el estado común. Los ejemplos no redefinen los reportes históricos ni establecen equivalencias automáticas. Una etapa `BLOCKED` por un impedimento explícito puede quedar sin invocar.

**DOCUMENTED_FACT:** selector `run_synthetic` hoy usa `PASS_LIMITED` con dos ramas de salida, `FAIL` si alguna rama está en FAIL y `BLOCKED` en los demás casos. C1 puede preservar una salida de rama con global BLOCKED; C3 solo llama síntesis si ambas están admitidas; C4 tiene `SUCCESS/FALLBACK_PRIOR/SUSPENDED/FAILED` y reporte nativo; C5 puede devolver resultado intermedio y global BLOCKED aunque sus log-agregados sean válidos. No convertir `SUCCESS` ni `OUTPUTS_WRITTEN` automáticamente en PASS global sin verificar archivo y alcance.

## 4. Responsabilidades y mapa de código

| Ruta | Reutilización comprobada en base `f38b62d` | Adaptador propuesto y brecha |
|---|---|---|
| Común | [`run_synthetic(method, request, destination)`](../../experimentos/integracion_c1_c6/consensos.py) selecciona una familia, exige `synthetic_fixture=True`, reporta ramas y coteja geometría/hash de WAV. El flag declara, no prueba procedencia. [`WavPreparation`](../../experimentos/integracion_c1_c6/preparacion.py) admite expedientes y produce para C2/H3. | Envolver sin cambiar esquemas nativos: objetos de §2, `run_id`, tipos de representación, trazabilidad de alcance y verificaciones de etapa aún no son API común existente. Confirmar autorización y proveniencia por ruta; el destino debe ser nuevo. |
| C1 | [`render` y CLI](../../experimentos/consenso_1/consenso.py): Core-4, variante global y controles de integridad/manifiesto, trabajos apareados, STFT o onda y exportación. | Traducir `RunRequest` a `config` y `trusted_review`; conservar el selector global y compatibilidad histórica, sin forzar variantes mezcladas. `avg_wave` retorna salida temporal; proyectada produce la retirada en máscara y sintetiza según propio contrato. |
| C2 | [`consensuar_rama`](../../experimentos/consenso_2/consenso_robusto.py) → `(mask, report)`, [adaptador](../../experimentos/consenso_2/adaptador_mascaras.py) y [coordinador](../../experimentos/consenso_2/coordinador_mix.py). La preparación usa `projected_real`. El [puente](../../experimentos/integracion_c1_c6/consensos.py) aplica la máscara al Mix y exporta. | Mantener K≥3, restricciones por método (Tukey ≥4 y núcleo central ≥2), estado de admisión y convergencia, rechazo de empate y fallback. El coordinador coteja identidad declarada, no sustituye los archivos/evidencia. |
| C3 | [`c3_cli.py`](../../experimentos/v2_evaluaciones/elis/motor/c3_cli.py) llama `render_consensus`; [motor operativo](../../experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py) admite, calcula soft gating y sintetiza. Usa su propia rejilla, perfiles, fallbacks y geometría. | Adaptar manifiesto nativo y leer su reporte, preservando diagnóstico. No sustituir el cálculo por un promedio común ni identificar sus pesos suavizados con los logits previos a softmax que consume H3. Sin ambas ramas admitidas, el motor puede publicar solo diagnóstico. |
| C4 | [CLI 1B](../../experimentos/consenso_4/consenso.py) y módulos estadísticos son piloto sintético; [`admit_c4_manifest`](../../experimentos/integracion_c1_c6/preparacion.py) revisa expediente y configuración, devuelve `processing=NOT_EXECUTED` y no produce máscaras ni WAV. | El adaptador puede exponer admisión revisada separadamente del piloto sintético. Un renderer para otro alcance necesita especificación, integración y autorización independientes; una etiqueta sintética no acredita ese alcance. Conservar estados de QP, R_reg y fallback al prior. |
| C5 | [`aggregate_log_ratios`](../../experimentos/consenso_5/nucleo_log_ratios.py) devuelve log-agregado o error. El selector actual termina en `c5_log_aggregate_without_synthesis_contract` si los agregados son válidos, sin WAV. [`synthesize`](../../experimentos/consenso_5/sintesis.py), fuera del selector, usa [certificador](../../experimentos/consenso_5/certificador.py) y `SyntheticCase` que coteja recetas/hash/muestras del Mix y todas las guías. | Un futuro adaptador sintético debe llamar la API con sus requisitos reales; no conectar en esta fase. Mantener barrera y transacción dual intactas. Ninguna conexión de recetas sintéticas autoriza música real. La admisión, procedencia y validación de una ruta real requieren contrato y aprobación separados. |
| C6 | [`h3_des_bounded_aggregation`](../../experimentos/consenso_6/h3.py) recibe `values(K,2,T,F)`, `total_scores(K,2,T,B)`, IDs y configuración; entrega máscara/diagnóstico con `synthesis_status=NOT_EXECUTED`. El puente externo cubre `soft_mask_proj`, el núcleo admite también `soft_mask_mag`. Productor WAV reutiliza indicadores de C3. | H3 solo por selección experimental explícita; K global ≥3 y soporte efectivo 1–2 lineal. `none_single_family` expresa la política predeterminada de elección simple; no se propone implementarlo como método ni despachar a H3 por defecto. H1/H2 no son ejecutables en el alcance examinado. |

## 5. Síntesis, publicación y errores

**DOCUMENTED_FACT:** C1/C3/C4 tienen procesamiento y exportación propios en sus pilotos; C2/H3 retornan máscaras y el puente [`_render_mask`](../../experimentos/integracion_c1_c6/consensos.py) usa `iSTFT((1−M)X)` para su perfil. C5 agrega log-ratios como intermedio en el selector, y su sintetizador independiente calcula retirada con fase del Mix, iSTFT de la retirada y resta temporal. No tratar esas salidas como equivalentes.

**RECOMMENDATION:** el adaptador debe comprobar finitud, geometría, integridad y hash de cada WAV antes de inventariarlo, preservar los diagnósticos en éxito y error, rechazar destinos ya existentes y conservar errores nativos. Cuando un contrato admita salida de una rama, reportarla como parcial y mantener estado global bloqueado si falta la otra. **DOCUMENTED_FACT:** C5 prepara ambas salidas y reporte en área privada y publica conjunto mediante renombrado de directorio sin reemplazo; ante aborto entrega diagnóstico y ningún WAV final. No precrear su destino, no envolverla en una política parcial y no afirmar garantía frente a apagón o caída abrupta que su informe no acredita.

Un rechazo puede dejar una etapa anterior completada: conservar `admission_status`, `processing_status`, `synthesis_status` y `export_status` con su propia evidencia. Identificar `stage`, `code`, `reason`, rama/canal/coordenada cuando existan. No convertir un fallback válido en convergencia completa ni presentar `NOT_EXECUTED` como `PASS`. Los errores de producción se distinguen de la expectativa de una prueba negativa que los ejercita.

## 6. Disponibilidad y siguientes etapas propuestas

**DOCUMENTED_FACT:** [integración `1574dfe`](../validacion_integracion_c1_c6/INFORME.md) reporta cinco rutas con WAV sintéticos y C5 intermedio; [preparación `661082e`](../preparacion_operativa_c1_c6/INFORME.md) añade productores C2/H3 y admisión C4; [síntesis `2c07f92`](../validacion_c5_integral/INFORME.md) y [barrera `07ddcc2`](../validacion_c5_alcance/INFORME.md) son posteriores y separadas del selector. Estas son evidencias históricas en sus alcances: no se han reejecutado ni sumado en esta entrega.

**RECOMMENDATION:** fases de un posible encargo posterior: (1) definir serialización versionada, destinatario, esquema y adaptador de informes, (2) conectar C1 sin cambiar su CLI ni DSP, (3) adaptar C2/C3, (4) separar admisión C4 de su piloto sintético, (5) estudiar un adaptador sintético C5 preservando su transacción, (6) exponer H3 experimental sin activar híbridos por defecto. Verificar cada frontera que cambie con pruebas focalizadas. Esta secuencia no autoriza desarrollar ni ejecutar esas fases.

**UNKNOWN:** serialización definitiva, claves y precedencia global aprobadas para una futura implementación; disponibilidad de un mecanismo común que preserve exactamente todas las políticas de publicación; memoria/tiempo para canciones; evidencia independiente de alineación física y correlación real de errores. **PENDING_EXPERIMENTAL_VALIDATION:** calibración, evaluación auditiva, comparación por canción y calidad de separación; `PASS_LIMITED` sintético no las demuestra.

**Decisiones para Cris/Will:** revisar esquema y estados propuestos, aislamiento de fallos y destino C5; definir si y cuándo autorizar futuros adaptadores y contratos de acceso a música real. Las opciones de banco y variantes, cuotas y costos continúan a decisión de Will conforme a la matriz. Mantener D-12 y otros parámetros abiertos hasta que una ruta los requiera. No se modifica la matriz ni se convierte esta propuesta en aprobación.
