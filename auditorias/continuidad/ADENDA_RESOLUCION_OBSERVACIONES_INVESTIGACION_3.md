ADENDA_RESOLUCION_OBSERVACIONES_INVESTIGACION_3

Proyecto: G-mini_v2
Módulo: "experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py"
Documentos relacionados:

- "DECISIONES_OPERATIVAS_PILOTO_INVESTIGACION_3.md"
- "OBSERVACIONES_DECISIONES_OPERATIVAS_PILOTO_INVESTIGACION_3.md"
- "MATRIZ_RESOLUCION_HALLAZGOS_INVESTIGACION_3_V2.md"

Estado: resolución técnica propuesta para el piloto.

1. Alcance

Esta adenda resuelve las cinco observaciones O-01 a O-05 de la revisión de consistencia.

Complementa las decisiones operativas ya publicadas. No modifica ni sustituye la Investigación 3 aprobada ni altera retroactivamente los requisitos de su contrato.

Las decisiones que concretan aspectos no definidos expresamente en el contrato se consideran políticas operativas del piloto.

2. O-01 — Ausencia de hash y acreditación por sesión

Se establece la siguiente precedencia:

1. Hash válido y coincidente: permite acreditar identidad del Mix si no existe evidencia contradictoria.
2. Hash ausente: no constituye por sí solo un motivo de rechazo. Se admite la alternativa de sesión común cuando el Mix y el registro disponen de identificadores de sesión comparables y coincidentes, y el expediente permite corroborarlos.
3. Hash inválido o discrepante: rechazo obligatorio. Una coincidencia de sesión no puede rescatar un hash declarado que sea inválido o distinto.
4. Hash coincidente con sesiones contradictorias: rechazo por contradicción de identidad.
5. Sin hash y sin sesión común acreditable: rechazo por procedencia insuficiente.

Si el Mix no declara sesión, no se inventará una sesión de referencia ni se utilizará una coincidencia aislada entre documentos secundarios como sustituto automático.

Cuando existan descriptor, origen y evidencia, se comprobará la coherencia entre las declaraciones disponibles. Una contradicción explícita impide admitir la entrada, aunque otro identificador coincida.

Los diagnósticos distinguirán:

- "mix_hash_absent"
- "mix_hash_invalid"
- "mix_hash_mismatch"
- "session_match_verified"
- "session_conflict"
- "provenance_insufficient"

La ausencia de hash solo se registra como información contextual cuando existe una vía alternativa válida; no se contabiliza como rechazo en ese caso.

Esta decisión concreta la alternativa SHA o sesión común del contrato sin convertir ambas vías en requisitos simultáneos.

3. O-02 — Unicidad, identidad y orden de admisión

3.1 Identidades diferentes

No se deben confundir estos campos:

- ID de estimación: identificador lógico del registro de estimación.
- SHA-256 del archivo de estimación: identidad de los bytes del archivo de audio.
- ID de raíz de procedencia: identificador de la fuente original declarada en el linaje.
- SHA-256 del Mix: identidad del Mix de referencia.

No son intercambiables. Cada campo debe validarse y diagnosticarse por separado.

3.2 Duplicidad estructural

Un ID de estimación repetido dentro de una misma lista de procedencia constituye un error estructural del manifiesto.

No se resolverá seleccionando silenciosamente la primera o la última aparición.

La lista debe rechazarse como estructura inválida antes de la admisión de sus candidatos.

3.3 Colisiones entre candidatos

Para las colisiones entre candidatos de las dos ramas se conserva la política del piloto:

1. Procesar SDV antes que SDI.
2. Dentro de cada rama, respetar el orden explícito de los registros en el manifiesto.
3. Admitir el primer candidato que supere todas las validaciones.
4. Rechazar candidatos posteriores que colisionen con una identidad ya admitida.
5. Un candidato rechazado por otra causa no reserva ID, hash ni raíz.

La unicidad de IDs, hashes de estimación y raíces admitidas se mantiene global entre ramas en este piloto.

No se ordenarán alfabéticamente los candidatos para resolver colisiones. Tampoco se utilizará el orden accidental de diccionarios, conjuntos o resultados de lectura.

El orden del manifiesto es una decisión operativa deliberada: cambiarlo puede cambiar el candidato admitido, K, el prior y la suspensión de una rama.

Cada colisión debe registrar:

- clave y tipo de identidad en conflicto;
- candidato rechazado;
- candidato previamente admitido;
- rama y posición de ambos;
- motivo de rechazo.

Esta política no se presenta como una obligación general de la Investigación 3.

4. O-03 — Huella de bytes y huella semántica

Se conservan dos identidades distintas del manifiesto.

4.1 Huella de bytes

Mantener el SHA-256 de los bytes exactos del archivo original.

Esta huella permite identificar el archivo concreto, incluidos espacios, saltos de línea, codificación y orden textual.

No se elimina, sustituye ni redefine.

4.2 Huella semántica

Añadir una huella semántica versionada para identificar el contenido estructurado relevante del manifiesto.

La canonicalización debe cumplir:

- ordenar de forma determinista las claves de los objetos;
- conservar el orden de las listas;
- conservar las diferencias de tipos y valores que afecten al significado;
- utilizar una representación numérica y textual determinista;
- incluir todos los campos que puedan modificar admisión, configuración, pesos, cálculo o resultados;
- identificar explícitamente la versión del esquema y de la canonicalización.

No se deben excluir metadatos relevantes para la procedencia o la reproducibilidad.

La huella semántica no reemplaza a la huella de bytes ni demuestra que dos ejecuciones producirán audio idéntico en entornos diferentes.

Se recomienda identificar los campos de salida como:

- "manifest_sha256": huella histórica de bytes.
- "manifest_semantic_sha256": huella del contenido canonicalizado.
- "manifest_canonicalization_version": versión del procedimiento.

Si la implementación existente no permite calcular una huella semántica completa y verificable, deberá conservar únicamente la huella histórica hasta que la nueva definición esté implementada y probada.

5. O-04 — Clasificación de errores y alcance del rechazo

La clasificación se determina en el punto donde se detecta el problema, no por el tipo de excepción genérica ni por el bloque que finalmente la captura.

5.1 Errores globales y fatales

Ejemplos:

- manifiesto global mal formado;
- configuración global inválida;
- estructura de listas incompatible;
- IDs duplicados estructuralmente dentro de una misma lista;
- parámetros globales fuera de dominio.

Deben impedir el procesamiento antes de abrir o sintetizar el Mix cuando la validación previa sea suficiente para detectarlos.

I3-01 e I3-02 se incorporan expresamente al plan de corrección:

- I3-01: validación estructural y tipada de perfiles antes de iterar sus elementos.
- I3-02: validación numérica sin conversiones que puedan provocar "OverflowError" no controlado, sin aceptar booleanos ni coerciones de cadenas.

5.2 Rechazos individuales de candidatos

Ejemplos:

- procedencia no acreditada;
- hash discrepante;
- sesión contradictoria;
- longitud incompatible;
- offsets, recortes o metadatos temporales incompatibles;
- evidencia de alineación que no acredita el mismo Mix y la misma estimación.

Deben producir un rechazo individual con código, etapa y contexto, sin convertir automáticamente el caso en fallo global.

5.3 Fallos de formato, lectura e infraestructura

Un archivo de evidencia ilegible, corrupto o de formato incompatible impide acreditar esa entrada, pero no demuestra por sí mismo que esté desalineada.

Se distinguirán:

- "provenance_rejection";
- "length_rejection";
- "temporal_metadata_rejection";
- "reference_or_format_error";
- "evidence_read_error";
- "infrastructure_failure".

Los errores inesperados de infraestructura no deben ocultarse como simples rechazos de alineación.

5.4 Vista derivada de alineación

"rejected_unaligned_inputs" debe contener únicamente rechazos cuya causa demuestre un problema de procedencia o alineación temporal conforme a los criterios establecidos.

Los errores de lectura, formato o referencia se mantienen en el reporte general y no se contabilizan como desalineación sin evidencia.

La clasificación final de excepciones debe verificarse mediante pruebas sintéticas.

6. O-05 — Trazabilidad y reconstrucción de pesos

Se distinguen dos niveles de trazabilidad.

6.1 Nivel A — Localización y auditoría de incidencias

Este nivel es obligatorio para el piloto.

Cada evento de fallback o sustitución debe permitir localizar la incidencia e identificar qué pesos se aplicaron finalmente.

Como mínimo registrar:

- rama SDV o SDI;
- canal L o R;
- trama;
- banda afectada, cuando corresponda;
- bin individual o intervalo de bins afectados;
- etapa de procesamiento;
- causa del fallback;
- tipo de peso aplicado: adaptativo, interpolado o prior;
- identificador o referencia de la configuración de origen.

Los eventos de banda y los bins sustituidos deben contabilizarse por separado.

Si varias causas afectan a un mismo bin, las métricas de cantidad de bins sustituidos deben utilizar la unión de ubicaciones, sin doble conteo.

Los pesos de decisión instantáneos, suavizados por EMA, interpolados y finalmente aplicados deben permanecer diferenciados. No se debe etiquetar como aplicado un peso que solo fue calculado en una etapa anterior.

No se exige almacenar todas las matrices completas por bin.

6.2 Nivel B — Reconstrucción numérica exacta

Este nivel requiere más información y no se impone como requisito general de almacenamiento del reporte.

Para reproducir exactamente un cálculo deben conservarse o poder recuperarse:

- entradas y evidencias con sus huellas;
- Mix de referencia;
- manifiesto y configuración;
- versión exacta del código;
- versiones de dependencias relevantes;
- parámetros efectivos;
- orden de procesamiento;
- política de fallback;
- datos intermedios necesarios o una ruta determinista para recalcularlos.

La mera presencia de conteos, promedios o ubicaciones no demuestra que sea posible reconstruir exactamente cada peso.

La prioridad de esta fase es garantizar el Nivel A, manteniendo viable el Nivel B mediante los artefactos y las huellas del experimento.

7. Incorporación al plan de corrección

El plan único de corrección deberá incluir expresamente:

Área| Hallazgos
Validación estructural y numérica| I3-01, I3-02
Prior y convexidad| I3-03, I3-04
Identidad y admisión| I3-05, I3-07
Rechazos y clasificación| I3-06, I3-09
Pesos y trazabilidad| I3-08
Huellas y reproducibilidad| I3-10
Publicación robusta| I3-11
Métricas y denominadores| I3-12

Cada corrección debe incluir:

1. comportamiento anterior caracterizado;
2. comportamiento esperado;
3. criterio de aceptación;
4. prueba sintética correspondiente;
5. impacto sobre compatibilidad y diagnósticos;
6. confirmación de que no modifica la investigación aprobada.

8. Estado y restricciones

- Investigación 3: aprobada documentalmente, intacta.
- Matriz V2: revisada.
- Decisiones operativas: publicadas como propuesta.
- Observaciones O-01 a O-05: resueltas en esta adenda propuesta.
- Implementación: no autorizada.
- Pruebas sintéticas: "NOT_EXECUTED".
- Procesamiento de audio: "NOT_EXECUTED".
- C7: "NOT_EXECUTED".

La publicación de esta adenda no autoriza modificar código, ejecutar pruebas, ejecutar motores ni procesar audio.

Cierre: esta adenda consolida las decisiones necesarias para preparar un único plan de corrección del piloto. No reabre la investigación documental aprobada.