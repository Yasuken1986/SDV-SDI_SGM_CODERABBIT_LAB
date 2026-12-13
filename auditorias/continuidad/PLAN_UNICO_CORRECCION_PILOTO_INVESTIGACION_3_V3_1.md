<!-- coderabbit-ai-generated:v1 -->

# Plan único de corrección del piloto — Investigación 3

**V3.1 — precisiones editoriales**

Proyecto: SDV-SDI_SGM
Módulo: "experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py"
Repositorio de trabajo: "Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB"

Estado: Propuesta técnica consolidada, pendiente de aprobación del usuario y de Cris.

---

## 1. Objetivo

Establecer un plan único, verificable y acotado para corregir los hallazgos I3-01 a I3-12 identificados en la auditoría estática del módulo piloto de Investigación 3.

Esta versión incorpora:

- Investigación 3 aprobada.
- Matriz de resolución V2.
- Decisiones operativas del piloto.
- Observaciones O-01 a O-05.
- Adenda de resolución de observaciones.
- Revisión de consistencia de la adenda.
- Revisión técnica de CodeRabbit, commit "8396a07612a839a59ba0eaf78b5835535c856846".
- Auditoría independiente de Cris sobre dicha revisión.

El propósito no es rediseñar Investigación 3 ni ampliar el alcance experimental. Es corregir el piloto para que su comportamiento sea coherente con el contrato aprobado y las decisiones operativas que se autoricen.

## 2. Fuentes de autoridad y jerarquía

Se conservará esta jerarquía:

1. Investigación 3 aprobada: contrato técnico principal. No se modifica.
2. Decisiones operativas aprobadas para el piloto: concretan aspectos que el contrato no determina completamente.
3. Matriz de resolución V2 y observaciones O-01 a O-05: identifican problemas y precisiones necesarias.
4. Este plan: organiza las correcciones, dependencias y criterios de aceptación.
5. Código del piloto: debe adaptarse a las decisiones finalmente aprobadas; no puede redefinir unilateralmente el contrato.

Las decisiones operativas solo concretan el piloto y no son requisitos literales nuevos de Investigación 3. Base conservada para esta consolidación: V2, SHA-256 `db3d7685401f29cfe5fefe6e634405d921ddfe269ee4fe68070fac226ab51f68`.

- [Investigación 3 aprobada](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md).
- [Matriz V2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/37fdb89530582452dc87b51c1c2ced2cf1f4dd09/auditorias/continuidad/MATRIZ_RESOLUCION_HALLAZGOS_INVESTIGACION_3_V2.md).
- [Decisiones operativas](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/394a4e23862ce2d483866bb821677f4c014c4627/auditorias/continuidad/DECISIONES_OPERATIVAS_PILOTO_INVESTIGACION_3.md).
- [Observaciones O-01 a O-05](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/394a4e23862ce2d483866bb821677f4c014c4627/auditorias/continuidad/OBSERVACIONES_DECISIONES_OPERATIVAS_PILOTO_INVESTIGACION_3.md).
- [Adenda](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ced5d150d09048b9954aeff7cad5afca277d8a40/auditorias/continuidad/ADENDA_RESOLUCION_OBSERVACIONES_INVESTIGACION_3.md).
- [Consistencia de la adenda](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ced5d150d09048b9954aeff7cad5afca277d8a40/auditorias/continuidad/REVISION_CONSISTENCIA_ADENDA_INVESTIGACION_3.md).
- [Revisión final V2 (R01–R09)](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/de0ea756b1a9dfd088329a7b6c4415dd4ca6c3e8/auditorias/continuidad/REVISION_FINAL_PLAN_UNICO_CORRECCION_INVESTIGACION_3_V2.md).

## 3. Principios obligatorios

1. No modificar la Investigación 3 aprobada.
2. No alterar audio ni introducir alineación automática, inversión de polaridad o procesamiento no contemplado.
3. Mantener la independencia de los canales L/R.
4. No admitir entradas que incumplan las condiciones de procedencia, identidad o estructura.
5. No normalizar silenciosamente configuraciones inválidas.
6. No convertir errores inesperados de lectura o infraestructura en rechazos ordinarios de alineación.
7. Mantener trazabilidad entre los pesos calculados y los realmente aplicados.
8. Preservar la reproducibilidad del comportamiento determinista.
9. No declarar resultados experimentales sin ejecutar las pruebas correspondientes.
10. Mantener C7 como "NOT_EXECUTED" hasta autorización expresa.

## 4. Correcciones obligatorias

### I3-01 — Validación estructural de perfiles

Problema

La validación de "model_profiles" puede intentar iterar o acceder a estructuras de tipos incorrectos antes de comprobar su forma.

Corrección

Validar de manera escalonada:

1. Tipo del contenedor general.
2. Identificadores de modelos declarados.
3. Tipo de cada perfil.
4. Número esperado de bandas.
5. Estructura de cada fila.
6. Número esperado de afinidades.
7. Tipos numéricos y finitud.
8. Dominio y convexidad de los valores.

La ausencia de un perfil conservará el comportamiento contractual de afinidad cero. Una estructura explícitamente inválida deberá producir un error controlado y contextualizado.

Criterios de aceptación

- Perfil omitido: comportamiento de afinidad cero.
- Perfil válido: conserva sus valores.
- Perfil "null", escalar o con filas inválidas: rechazo controlado.
- ID no declarado: error controlado.
- No se debe abrir ni procesar el Mix antes de finalizar la validación global de configuración.
- No debe producirse un "TypeError" inesperado.

Pruebas sintéticas propuestas

- Perfil válido.
- Perfil omitido.
- Contenedor general nulo.
- Perfil individual nulo.
- Perfil escalar.
- Fila nula.
- Número incorrecto de bandas.
- Número incorrecto de afinidades.
- Identificador no declarado.

### I3-02 — Seguridad de conversiones numéricas

Problema

Algunas conversiones pueden producir excepciones inesperadas antes de que el validador rechace un valor fuera de rango.

Corrección

- Validar los tipos admitidos antes de convertir.
- Rechazar booleanos como valores numéricos de configuración.
- Evitar conversiones susceptibles de desbordamiento.
- Comprobar finitud y dominio.
- Aplicar una política uniforme a todos los campos numéricos que utilicen el validador común.

Criterios de aceptación

- Enteros extremadamente grandes no producen "OverflowError" sin controlar.
- "NaN" e infinitos se rechazan.
- Cadenas numéricas no se aceptan mediante coerción implícita.
- Los límites válidos de cada parámetro se conservan.
- El error identifica el campo y la causa.

Pruebas sintéticas propuestas

- Entero de magnitud extrema, por ejemplo "10^400".
- Booleanos.
- "NaN".
- "+Inf" y "-Inf".
- Valores negativos donde no estén permitidos.
- Valores en los límites permitidos.

### I3-03 — Prior uniforme por defecto y suspensión

Problema

El piloto exige una configuración explícita en situaciones donde la Investigación 3 aprobada establece un prior uniforme por defecto.

Corrección

- Si "prior_weights" está ausente, utilizar prior uniforme entre las estimaciones admitidas: "1/K".
- Un prior explícito por ID cubre exactamente los candidatos declarados y todas las bandas; sus valores son finitos, estrictamente positivos y suman uno por banda dentro de la guarda de validación del prior del piloto. Preservar la guarda existente `min(sum_tol, 1e-12)` para el prior, sin convertirla en decisión sobre `τ_config` de perfiles/penalizaciones. Validar antes de abrir el Mix; `null`, cero, no finitos, IDs faltantes/adicionales o dimensiones inválidas son error de configuración. No sustituirlos por un uniforme.
- Tras rechazos, seleccionar por ID y renormalizar por banda la masa del subconjunto admitido; verificar representabilidad del resultado. Para A/B/C=(0.2,0.3,0.5) y admitidos en orden C/A, el oráculo es (5/7,2/7), con comparación numérica acorde con la guarda del prior, no por posición ni por reasignación uniforme.
- Con K<2, suspender la rama con motivo; nunca evaluar 1/K con K=0. El fallback adaptativo utiliza el prior validado.
- **Salvaguarda preexistente del piloto (R01; no es una exigencia literal nueva de §6.1):** si K=2 después de toda la admisión de I3-07, comprobar evidencia de complementariedad para los dos IDs exactos (sin importar el orden), preservando el control documental vigente. En el escenario 3→2, evidencia ausente o de otro par suspende con motivo; evidencia válida para ese par permite continuar con la rama. Si cualquiera queda suspendida, la operación válida emite solo report.json, sin SDV.wav ni SDI.wav; con ambas habilitadas y finalización exitosa, el conjunto previsto incluye ambos WAV y report.json. La pérdida constatada de integridad se trata como fallo global por I3-09, no como mera carencia de evidencia.
- Casos adicionales: prior explícito con cero, null, no finitos y mapa de cobertura incompleta; cada uno produce error controlado antes de la apertura del Mix.

Criterios de aceptación

- Campo ausente: prior uniforme.
- Campo explícito válido: se respeta.
- Campo explícito inválido: error controlado.
- K menor que dos: suspensión diagnóstica.
- No hay división por cero.
- No se sintetizan salidas de una rama suspendida.

Pruebas sintéticas propuestas

- Tres modelos con prior ausente.
- Retirada de un modelo y comprobación del prior del subconjunto admitido.
- Prior explícito válido.
- Prior con pesos negativos.
- Prior no finito.
- K igual a cero.
- K igual a uno.
- K igual o superior a dos.
- **R01 — Admisión 3→2:** partir de A/B/C, rechazar B mediante la admisión y comprobar que los IDs usados para revisar la complementariedad son exactamente A/C.
- **R01 — Evidencia ausente:** en el caso 3→2, comprobar que la rama se suspende con diagnóstico de falta de evidencia para A/C.
- **R01 — Evidencia de otro par:** aportar evidencia para A/B; comprobar que la rama se suspende con diagnóstico porque B no forma parte del par admitido.
- **R01 — Evidencia válida del par efectivo:** aportar evidencia válida para C/A; comprobar que la rama puede continuar aunque el orden de los IDs en el documento difiera.
- **R01 — Artefactos con suspensión:** con una rama suspendida y la otra habilitada, comprobar que una operación válida emite solo `report.json` con el motivo, sin `SDV.wav` ni `SDI.wav`.
- **R02 — Cero explícito:** declarar un peso cero en una banda y comprobar error controlado de configuración antes de abrir el Mix, sin reemplazo por uniforme ni normalización.
- **R02 — Valor `null`:** declarar `prior_weights: null` y, en una variante separada, un peso `null` en una fila; comprobar error controlado antes de abrir el Mix, sin tratarlo como campo omitido.
- **R02 — Cobertura incompleta:** omitir del mapa un ID declarado (por ejemplo, C, que sería admitido con una configuración válida). Comprobar que la validación de cobertura respecto de los IDs declarados rechaza el mapa antes de la admisión, sin rellenar pesos ni normalizar el mapa incompleto.

### I3-04 — Separación de tolerancias de convexidad

Problema

La tolerancia operativa "sum_tol" no debe utilizarse indiscriminadamente para validar perfiles y pesos de penalización.

Corrección

Separar:

- "τ_config": tolerancia de validación de configuraciones convexas.
- "sum_tol": tolerancia operativa de normalización y comprobación de pesos durante el gating.

**Decisión operativa pendiente antes de implementar:** la dirección técnica y el responsable deberán fijar y registrar el valor efectivo de `τ_config` (o su fuente versionada). `1e-12` es solo referencia candidata sin aprobación. No heredar `sum_tol` ni activar un valor implícito mientras se resuelve.

Para cada fila declarada aplicable, comprobar forma, tipos, finitud y dominio; luego calcular una suma finita positiva S y admitir si `abs(S−1) ≤ τ_config` (borde incluido). Fijar la representación efectiva en el caso de prueba; comparar el valor representado, con casos por debajo, exactamente en y por encima del borde. Solo tras admitir se permite la normalización existente por S, registrando el ajuste si lo hubo. Una fila fuera del límite se rechaza sin normalizar: con `sum_tol=0.875`, la fila (0.125,0,0) no pasa si `τ_config<0.875`. La regla se aplica a perfiles y penalizaciones; el prior explícito se valida según I3-03.

En fase A, antes de abrir el Mix, coordinar I3-01/02/04 para validar toda configuración declarada. En fase C, tras transformación/interpolación, preservar guardas de normalización y comprobar que cada vector operativo efectivamente aplicado (incluido fallback) es finito, está en [0,1] y su suma cumple `sum_tol`. No rescatar configuraciones inválidas con esa tolerancia operativa.

Criterios de aceptación

- Perfiles de afinidad validados con "τ_config".
- Pesos de penalización validados con "τ_config".
- Pesos operativos comprobados con "sum_tol".
- Cada tolerancia tiene ámbito y finalidad documentados.
- Los valores inválidos se rechazan antes de las normalizaciones operativas.
- No se cambia la fórmula de consenso aprobada.

Pruebas sintéticas propuestas

- Sumas dentro y fuera de "τ_config".
- Sumas dentro y fuera de "sum_tol".
- Pesos negativos.
- Pesos no finitos.
- Configuraciones que solo serían aceptadas al utilizar indebidamente la tolerancia más permisiva.
- Comprobación de que la validación no renormaliza configuraciones inválidas.

### I3-05 — Identidad y coherencia de procedencia del Mix

Problema

La presencia simultánea de hash y sesión puede generar contradicciones que no deben resolverse aceptando una coincidencia parcial.

Corrección

Aplicar estas reglas:

1. Si se declara hash, debe ser válido y coincidir exactamente con el SHA-256 del Mix de referencia.
2. Si se declara sesión, debe ser coherente con la sesión de referencia cuando ambas estén disponibles.
3. Si hash y sesión están declarados y existe contradicción entre las sesiones, rechazar el vínculo, aunque el hash coincida.
4. Si no se declara hash, puede admitirse una sesión común verificable y corroborada por el expediente.
5. Un hash inválido o discrepante nunca puede sustituirse por una coincidencia de sesión.
6. Si no existe hash ni sesión común verificable, rechazar la entrada.
7. Si la evidencia del expediente es contradictoria o insuficiente, no acreditar la procedencia.

La ausencia de hash no constituye por sí sola un rechazo cuando existe una sesión común acreditada.

Criterios de aceptación

Cada rechazo debe identificar una causa inequívoca:

- Hash ausente sin alternativa acreditada.
- Hash inválido.
- Hash distinto.
- Sesión contradictoria.
- Evidencia insuficiente.
- Procedencia no verificable.

Una coincidencia de hash no debe anular una contradicción de sesión cuando ambas identidades hayan sido declaradas.

Pruebas sintéticas propuestas

- Hash correcto y sesión coherente.
- Hash ausente con sesión común acreditada.
- Hash ausente sin sesión verificable.
- Hash inválido con sesión coincidente.
- Hash distinto con sesión coincidente.
- Hash correcto con sesión contradictoria.
- Evidencia contradictoria entre registros del expediente.
- Mix sin sesión de referencia y registros con declaraciones incompatibles.

### I3-06 — Clasificación de entradas rechazadas

Problema

La falta de procedencia, los problemas de alineación, los registros ilegibles y los errores de formato no deben confundirse.

Corrección

Distinguir expresamente:

A. Rechazo por procedencia o alineación

Incluye causas que demuestran incumplimiento de las condiciones de acreditación:

- Procedencia no acreditada.
- Identidad del Mix incompatible.
- Longitud incorrecta.
- Offset declarado no nulo.
- Trim declarado no nulo.
- Latencia residual conocida no nula.
- Polaridad declarada invertida.
- Metadatos temporales incompatibles.

Los rechazos primarios de procedencia o alineación constatados conforme a esta tabla se incluyen obligatoriamente una sola vez en `rejected_unaligned_inputs`. La vista se deriva del reporte general; no añade un segundo rechazo ni afirma alineación acústica. Un hash omitido con sesión corroborada no genera rechazo.

| Código | Etapa de detección | Regla de pertenencia |
| --- | --- | --- |
| `provenance_missing` | Descriptor, origen o evidencia legibles | Sí: falta verificable de enlace al Mix, sin alternativa acreditada. |
| `provenance_conflict` | Descriptor, origen o evidencia legibles | Sí: SHA válido discrepante o sesión contradictoria; conservar el detalle I3-05. |
| `length_mismatch` | Comprobación de guía | Sí: cabecera válida, coherente con su descriptor, pero N difiere del Mix. |
| `temporal_metadata_missing` | Evidencia legible | Sí: falta verificación o dato temporal exigido y no consta en una declaración complementaria válida. |
| `temporal_metadata_conflict` | Evidencia legible | Sí: offset, recorte o latencia residual no nulos, polaridad invertida o declaraciones temporales incompatibles. |
| `record_reference_invalid` | Resolución de referencia | No: referencia mal tipada, fuera de ámbito o que no identifica un archivo regular. |
| `record_read_error` | Apertura/lectura del registro | No: referencia admisible pero archivo inexistente, inaccesible o lectura fallida. |
| `record_format_error` | Decodificación/validación del registro | No: JSON/esquema incompatible, SHA sintácticamente inválido o campo temporal de tipo incorrecto. |
| `audio_format_or_read_error` | Apertura/comprobación de guía | No: error recuperable de lectura, cabecera inválida o discrepancia cabecera/descriptor. |

**Motivo primario:** primer fallo comprobable por este orden: descriptor y vínculo → origen y vínculo → linaje/duplicados → evidencia de alineación → guía. En cada registro: referencia → lectura → formato → semántica; dentro de semántica comprobar procedencia, estado de acreditación, offset, trim, latencia y polaridad cuando apliquen. Registrar ID, rama, etapa, código y detalle. No inferir causas de etapas no alcanzadas; el fallo de integridad de operación se rige por I3-09. En futuro fixture mixto, con una causa por candidato, comparar el conjunto exacto de IDs y códigos de la vista con las cinco clases afirmativas, sin duplicados, y exigir los errores restantes solo en reporte general. Añadir un caso con dos fallos para verificar el motivo primario.

B. Fallo de lectura o formato

Un archivo ilegible, una referencia inexistente o un registro de evidencia con formato inválido impiden acreditar la entrada, pero no demuestran por sí solos desalineación.

Deben registrarse en su categoría de error correspondiente, sin atribuirles automáticamente una causa temporal.

C. Duplicados estructurales de procedencia

Los duplicados dentro de listas principales de estimaciones del manifiesto se tratan como errores estructurales globales.

Los duplicados en listas anidadas de registros de procedencia invalidan el registro afectado y los candidatos que dependan de él, sin provocar automáticamente un error estructural global.

Criterios de aceptación

- Cada incidencia conserva código, causa y etapa.
- Una causa de alineación no se duplica en categorías incompatibles.
- Un error de lectura no se etiqueta como desalineación.
- La vista "rejected_unaligned_inputs" contiene únicamente causas que demuestran incumplimiento de procedencia o alineación.
- La suspensión por menos de dos entradas acreditadas conserva el motivo.

Pruebas sintéticas propuestas

- Hash incompatible.
- Longitud incorrecta.
- Offset no nulo.
- Trim no nulo.
- Latencia residual.
- Polaridad invertida.
- Evidencia ilegible.
- Referencia inexistente.
- Formato inválido.
- Duplicado en lista principal.
- Duplicado en registro anidado.
- Candidato dependiente de registro inválido.

### I3-07 — Unicidad, colisiones y orden de admisión

Problema

La política de unicidad debe diferenciar las identidades de modelos, las huellas de archivos, las raíces de procedencia y el propio Mix.

Corrección

Definir por separado:

- ID de registro de estimación (`id`).
- Nombre del modelo (metadato descriptivo).
- SHA-256 del archivo de estimación.
- ID de raíz de procedencia.
- SHA-256 reservado del Mix de referencia.

Aplicar:

1. Unicidad global de IDs de registro de estimaciones admitidas.
2. Unicidad global de hashes de estimaciones admitidas.
3. Unicidad global de IDs de raíz de procedencia de estimaciones admitidas. El nombre del modelo no es una clave de unicidad; registros distintos pueden compartirlo.
4. El hash del Mix queda reservado y no puede admitirse como archivo de estimación.
5. Una colisión con el hash reservado del Mix tiene diagnóstico propio, distinto de una colisión entre estimaciones.
6. Un ID repetido dentro de una misma lista principal constituye error estructural.
7. Un candidato rechazado por una causa independiente no reserva ID, hash ni raíz.
8. Solo un candidato que supera las validaciones y es admitido reserva sus claves.
9. El orden de evaluación será primero "branch_sdv" y después "branch_sdi".
10. Dentro de cada rama se conservará el orden explícito del manifiesto. No se utilizará el orden accidental de iteración de diccionarios ni una ordenación alfabética añadida.

Ante una colisión entre candidatos válidos, prevalece el primero admitido conforme al orden anterior.

Criterios de aceptación

- Las claves de identidad están diferenciadas.
- El hash del Mix no se admite como estimación.
- Los duplicados estructurales se detectan antes de la admisión.
- Los candidatos inválidos no bloquean candidatos posteriores válidos.
- El ganador de una colisión es reproducible.
- Cada rechazo registra ID de registro, rama, posición y causa. En colisión, identificar la clave exacta (tipo y valor) y el candidato admitido asociado, con rama y posición, cuando exista; ante varias claves, enumerarlas en orden fijo ID, SHA y raíz (raíces en orden lexicográfico). La reserva del SHA del Mix se distingue y no tiene ganador previo.
- La política de unicidad global queda identificada como decisión operativa del piloto, no como requisito literal añadido a la Investigación 3.

Pruebas sintéticas propuestas

- ID duplicado dentro de una lista principal.
- ID duplicado entre ramas.
- Hash de estimación duplicado.
- Raíz duplicada.
- Hash de estimación igual al hash reservado del Mix.
- Colisión entre dos candidatos válidos.
- Primer candidato rechazado y segundo válido.
- Colisión entre ramas.
- Variación del orden explícito del manifiesto.
- Verificación del orden SDV antes de SDI.

### I3-08 — Trazabilidad de pesos realmente aplicados

Problema

Los diagnósticos no deben confundir pesos calculados, interpolados y finalmente aplicados.

Corrección

Distinguir:

1. Pesos calculados por banda.
2. Pesos suavizados o transformados.
3. Pesos interpolados a bins.
4. Pesos finalmente aplicados después de normalización, fallback o sustitución.

El Nivel A de trazabilidad será obligatorio.

Cada incidencia debe poder localizarse mediante:

- Rama.
- Canal.
- Trama.
- Banda y bin o intervalo afectado.
- Etapa del procesamiento.
- Causa.
- Tipo de peso utilizado.
- Referencia inequívoca al vector de pesos efectivamente aplicado.
- Referencia a la configuración de origen.

La referencia al vector efectivo podrá apuntar a un registro deduplicado. No es obligatorio almacenar indiscriminadamente todas las matrices por bin.

Los eventos de banda y los bins sustituidos deben contabilizarse por separado. Si sus ubicaciones se solapan, el total de bins afectados debe calcularse como unión, sin doble conteo.

El Nivel B —reconstrucción numérica exacta— no será requisito mínimo de esta corrección. Si se pretende ofrecerlo posteriormente, deberá contar con entradas, Mix, manifiesto, configuración, versión de código, dependencias, parámetros, orden y política de fallback suficientes.

Criterios de aceptación

- El informe permite localizar exactamente una incidencia.
- El vector referenciado es el que se aplicó realmente, después del fallback.
- Los pesos calculados e interpolados no se etiquetan como pesos efectivos.
- Se identifican las sustituciones por prior.
- No se duplican conteos de bins afectados.
- Se preserva el cálculo aprobado del gating.

Pruebas sintéticas propuestas

- Fallback de una banda.
- Fallo de interpolación en un bin.
- Sustitución por prior.
- Solapamiento entre incidencias de banda y bin.
- Verificación de la referencia al vector efectivo.
- Verificación de pesos convexos finalmente aplicados.
- Perturbación exclusiva del canal L para comprobar que no altera el resultado del canal R.

### I3-09 — Clasificación de errores recuperables y fatales

Problema

La política de excepciones debe distinguir fallos globales, rechazos individuales y fallos de infraestructura.

Corrección

Establecer tres categorías:

A. Errores globales fatales

- Configuración general inválida.
- Esquema global del manifiesto inválido.
- Estructuras principales incompatibles.
- Configuración convexa inválida.
- Errores que impiden garantizar la integridad del procesamiento.

Deben detener el proceso antes de producir resultados.

B. Rechazos individuales

- Identidad incompatible.
- Procedencia no acreditada.
- Desalineación demostrada.
- Metadatos temporales incompatibles.
- Registro individual inválido cuando su alcance no invalide globalmente el manifiesto.

Deben excluir el candidato afectado y registrar su motivo.

C. Fallos de lectura, escritura o infraestructura: clasificar por etapa y alcance, con la siguiente tabla como criterio de acción.

| Etapa | Causa | Alcance | Acción |
| --- | --- | --- | --- |
| Prevalidación | Configuración global, esquema o lista principal inválidos | Operación | Diagnóstico fatal; detener antes de abrir el Mix. |
| Admisión | Evidencia local ilegible o registro anidado inválido | Candidatos dependientes | Rechazar esos candidatos; continuar con independientes válidos; reportar lectura/formato o defecto estructural local, fuera de la vista de alineación salvo causa contractual independiente constatada como primaria. |
| Apertura o lectura del Mix | Mix ilegible o inválido | Operación dependiente del Mix | Abortar con diagnóstico fatal; no sintetizar ni publicar resultado válido. |
| Verificación de integridad | Huella previamente registrada cambia durante la operación | Operación | Abortar y diagnosticar la pérdida de integridad, aunque se detecte al leer evidencia local o comprobar complementariedad. |
| Procesamiento | Fallo inesperado de infraestructura o estado interno | Operación | Abortar con etapa y causa; no reclasificar como rechazo de candidato. |
| Escritura o publicación | Falla una escritura o no puede publicarse el conjunto | Operación | Diagnóstico fatal; ningún conjunto nuevo incompleto se acepta como válido. Limpiar solo artefactos propios cuando sea posible. No eliminar ni sobrescribir un destino anterior; preservar no reemplazo. No exige la mejora opcional I3-11. |

Los casos futuros deben comprobar acción y artefactos, con un candidato independiente válido junto a uno dependiente de evidencia ilegible, un Mix ilegible, cambio de huella y fallo de escritura con destino previo intacto.

Los casos I3-01 e I3-02 deben quedar incluidos en la política de errores controlados.

Criterios de aceptación

- Cada clase tiene una acción definida.
- Los errores globales detienen el procesamiento.
- Los rechazos individuales no invalidan automáticamente candidatos independientes.
- Los errores de infraestructura no se presentan como desalineación.
- No se publican resultados parciales no autorizados.
- Los errores conservan contexto suficiente para su diagnóstico.

Pruebas sintéticas propuestas

- Configuración inválida.
- Manifiesto estructuralmente inválido.
- Registro individual ilegible.
- Entrada con hash incompatible.
- Entrada con longitud incorrecta.
- Error simulado de lectura.
- Error simulado de escritura.
- Error inesperado de infraestructura.
- Verificación de que no se publican resultados incompletos.

### I3-10 — Reproducibilidad y huellas deterministas

Problema

La reproducibilidad requiere distinguir identidad binaria de identidad semántica y controlar el orden de las operaciones numéricas.

Corrección obligatoria

1. Conservar SHA-256 de los bytes originales del manifiesto.
2. No sustituir ni eliminar la huella histórica.
3. Identificar separadamente las huellas de configuración, manifiesto, Mix y artefactos.
4. Definir un orden determinista para las reducciones numéricas cuya acumulación dependa del orden de iteración.
5. En particular, la acumulación de "penalty_convex_weights" debe seguir un orden explícito y estable, no depender del orden accidental de inserción del diccionario.
6. Registrar las versiones y parámetros que puedan afectar el resultado.

Huella semántica: especificación previa obligatoria, implementación aplazable

Antes de implementar una nueva huella semántica se deberá documentar:

- Versión del esquema.
- Versión de la canonicalización.
- Campos incluidos y excluidos.
- Representación determinista de números.
- Representación de textos.
- Tratamiento de valores nulos y tipos.
- Orden de claves de objetos.
- Orden de listas con significado semántico.
- Tratamiento de listas cuya posición no tenga significado.
- Inclusión de todos los campos que afectan admisión, configuración, pesos o resultados.
- Casos de equivalencia semántica y casos que deben producir huellas diferentes.

La nueva huella semántica no sustituirá la SHA-256 de bytes originales.

Criterios de aceptación

- La reducción de penalizaciones tiene orden determinista.
- Las huellas existentes se conservan.
- Configuración y manifiesto se identifican separadamente.
- Las diferencias de entorno relevantes quedan registradas.
- La especificación de huella semántica está completa antes de implementar esa funcionalidad.
- No se afirma equivalencia semántica sin criterios documentados.

Pruebas sintéticas propuestas

- Configuraciones equivalentes con distinto orden de claves.
- Configuraciones con listas en distinto orden semántico.
- Diferencias de tipos numéricos.
- Diferencias de valores relevantes.
- Diferencias de parámetros.
- **S08, permutación de claves únicamente:** fijar CPython/NumPy, arquitectura y entorno concretos en el expediente futuro (misma versión, `float64`, redondeo al más cercano con empates al par). Acumular las contribuciones de penalización en orden lexicográfico ascendente de sus claves admitidas, preservando la operación de acumulación del piloto; conservar el orden de listas de candidatos.
- Fixture local de reducción: asociar a las tres claves válidas, en ese orden, pesos (1/2, 1/4, 1/4) y riesgos (1, 2⁻⁵², 2⁻⁵²) en una celda. Los sumandos binarios exactos son (1/2, 2⁻⁵⁴, 2⁻⁵⁴). En el orden definido, ambos empates se redondean a 1/2; si se suman primero los dos términos pequeños, el resultado es 1/2+2⁻⁵³. Exigir igualdad exacta de la reducción binary64 al valor 1/2 y de la decisión observable (ruta normal/fallback y, donde proceda, dominante diagnóstico) entre ambos JSON. Mantener constantes valores, orden de candidatos y demás entradas; el SHA-256 de bytes difiere y `config_sha256` coincide. No usar tolerancia que oculte la diferencia de un ulp.
- Caso separado: permutar dos candidatos válidos en conflicto dentro de la misma lista; el ganador sigue el orden explícito, y la huella histórica de bytes cambia. No se exige invarianza de admisión para listas. El cierre de S08 no depende de una huella semántica.
- Verificación de conservación de SHA-256 de bytes.

### I3-12 — Unidades, denominadores y métricas

Problema

El informe debe permitir interpretar cada métrica sin ambigüedades.

Corrección

Documentar para cada métrica:

- Nombre.
- Unidad.
- Dominio y rango esperado.
- Denominador.
- Tratamiento de entradas rechazadas.
- Tratamiento de celdas inválidas.
- Comportamiento cuando el denominador sea cero.
- Condición en la que la métrica no está definida.

Revisar expresamente el uso de "den_eps" para evitar que una protección numérica se interprete como un cambio de definición de la métrica.
### Referencia de interpretación y aceptación (R07)

**Dos usos de `den_eps`.** En el indicador HPSS se suma a `hp + pp`, que acumula magnitudes espectrales elevadas a `hpss_gamma` por banda; en esa expresión actúa en la escala de dichas magnitudes elevadas. En normalización, softmax y comprobaciones de masa de pesos actúa como piso de denominadores adimensionales, no como unidad de medida ni como tolerancia de convexidad. Se documentan ambos usos del mismo parámetro histórico sin cambiar operadores, introducir pisos nuevos ni redefinir métricas.

En la tabla, T es el número de tramas medidas, K el número de estimaciones admitidas, y N el número de muestras por canal. Las métricas de pesos se registran por rama/canal/banda salvo que se indique otro ámbito. No entran candidatos rechazados. Una celda inválida se distingue por su causa y etapa; un fallback válido aporta el vector realmente usado a los diagnósticos de pesos efectivos. Los campos históricos por banda mantienen su etapa y no se infieren de ellos los vectores efectivos por bin.

| Métrica | Numerador o agregado | Etapa | Unidad y rango | Denominador | Elegibilidad y valor indefinido |
| --- | --- | --- | --- | --- | --- |
| `mean_weight_by_model_band` | Suma temporal de pesos por modelo y banda | Medición por banda en gating | Adimensional, [0,1] | T | T>0; si no, null o campo ausente con motivo explícito. |
| `mean_entropy_by_band` | Suma temporal de −Σ w log(w), con 0 log(0)=0 | Medición por banda en gating | Adimensional, [0,1] teórico | T·log(K) | T>0 y K≥2; si no, indefinida. |
| `mean_temporal_l1_by_band` | Σ de diferencias L1 entre tramas consecutivas | Medición por banda en gating | Adimensional, [0,2] teórico | T, no T−1 | T>0; T=1 da cero válido por ausencia de cambios; T=0 indefinida. |
| `dominant_weight_changes_per_second_by_band` | Conteo de cambios del índice dominante entre tramas consecutivas; empate diagnóstico: primer índice en orden de admitidos | Medición por banda en gating | Cambios/s, de 0 a (T−1)/(T·hop/SR) | T·hop/SR | T>0 y geometría válida; T=1 da cero válido; T=0 indefinida. |
| `adaptive_fallback_to_prior`, `fallbacks_by_stage_band` | Conteo histórico de eventos, total y por etapa/banda según campo | Diagnóstico de gating | Eventos, enteros ≥0 | No aplica | Cero si se midió y no hubo eventos; si no se evaluó, no disponible. No equivale a frecuencia ni a bins únicos. |
| Bins sustituidos (I3-08) | Cardinalidad de la unión de ubicaciones (rama, canal, trama, bin) sustituidas | Después del fallback | Bins, de 0 al número de bins evaluados en el ámbito | No aplica | Deduplicar causas superpuestas sin borrar sus eventos; distinguir cero observado de etapa no evaluada. |
| `roundtrip_max_error_lr`, `roundtrip_rms_error_lr` | Máximo absoluto y suma de cuadrados del error por canal | Verificación de identidad de reconstrucción | Amplitud, ≥0 | No aplica al máximo; N y raíz para RMS | N>0 y verificación válida; sin evaluación, no disponible. |
| `roundtrip_limit_lr`, `min_ola_denominator` | Límite de identidad ya calculado; mínimo del peso de solapamiento | Verificación de reconstrucción | Amplitud, >0 para el límite; peso de ventana, >0 en reconstrucción válida | No aplica | Solo para reconstrucción evaluada. |
| `residual.peak_lr`, `residual.rms_lr` | Máximo absoluto y suma de cuadrados del residual Mix−SDV−SDI | Verificación de exportación | Amplitud, ≥0 | No aplica al máximo; N y raíz para RMS | Ambos productos verificados, N>0; sin exportación, no disponible. |
| `correlation_lr.*.value`, `peak_lr` | Suma de productos centrados L/R; máximos absolutos por canal | Verificación de exportación (Mix y salidas) | Correlación adimensional [−1,1]; picos en amplitud ≥0 | Producto de raíces de sumas de cuadrados centrados; no aplica a los picos | Varianza cero: correlación null con motivo, no cero; picos válidos si hay muestras. |
| `alignment_ncc_diagnostic` | No calculado por este incremento | Diagnóstico auxiliar | Adimensional [−1,1] si existiera una medición válida | No aplica en el piloto actual | null con motivo de no disponibilidad; nunca decide admisión. |

**Oráculo futuro:** con T=2 y una diferencia L1=1 se espera 0.5 en la media histórica. Si esa transición cambia el dominante, la tasa es 1/(2·hop/SR). Con T=1 comprobar cero válido en variación y tasa de cambios; con T=0 ambas son indefinidas. Correlación con varianza nula es indefinida; correlación medida igual a cero es válida. En suspensión se verifica la ausencia de mediciones no ejecutadas, sin simularlas con ceros. Cualquier cambio de fórmula o redefinición requiere decisión independiente.

No modificar fórmulas aprobadas sin justificación y documentación independiente.

Criterios de aceptación

- Cada métrica tiene unidad y denominador identificables.
- Las celdas excluidas o inválidas están documentadas.
- Los denominadores nulos tienen comportamiento definido.
- "den_eps" conserva su finalidad numérica documentada.
- No se presentan valores indefinidos como ceros válidos sin justificación.

Pruebas sintéticas propuestas

- Denominador positivo.
- Denominador nulo.
- Denominador inferior al piso numérico.
- Celdas inválidas.
- Entradas rechazadas.
- Verificación de unidades y rangos.
- Comparación de métricas antes y después de las correcciones, sin cambiar sus fórmulas.

## 5. Mejora opcional aplazable

### I3-11 — Robustez de publicación de artefactos

Clasificación: mejora opcional, no incumplimiento contractual demostrado.

El piloto ya prepara artefactos en una ubicación temporal y evita sobrescribir un destino existente, pero publica los archivos finales individualmente.

La mejora deberá diferenciar:

1. Atomicidad de visibilidad: evitar que otros consumidores vean un conjunto incompleto.
2. Ausencia de reemplazo: evitar sobrescribir resultados existentes sin autorización.
3. Durabilidad: proteger los resultados frente a interrupciones.

No se afirmará que un simple renombrado garantiza durabilidad absoluta en todos los sistemas de archivos.

Decisión de alcance

I3-11 no bloqueará la aprobación ni el cierre de las correcciones obligatorias.

Se documentará como mejora aplazable. Su implementación requerirá una decisión independiente y no deberá introducir cambios innecesarios en la lógica del consenso.

## 6. Orden de ejecución y dependencias

La ejecución futura se organizará en cuatro fases.

Fase A — Seguridad de configuración y validación

- I3-01: validación estructural.
- I3-02: seguridad numérica.
- I3-09: clasificación inicial de errores.

Dependencias: I3-01 comprueba la forma; I3-02 comprueba tipo, finitud y dominio; la parte declarativa de I3-04 comprueba convexidad antes de abrir el Mix. La política de I3-09 asigna alcance y acción a fallos de estas etapas.

Resultado esperado: ninguna configuración inválida debe alcanzar el procesamiento del Mix ni producir excepciones sin controlar.

Fase B — Procedencia, identidad y admisión

- I3-05: coherencia de identidad del Mix.
- I3-06: clasificación de rechazos.
- I3-07: unicidad y orden de admisión.

Dependencias:

- I3-05 debe preceder a la admisión definitiva.
- I3-06 define las categorías de rechazo.
- I3-07 utiliza los resultados de validación para reservar claves.
- I3-09 debe integrar las categorías de error de esta fase.

Resultado esperado: admisión determinista y trazable de candidatos válidos, sin confundir fallos de evidencia con desalineación.

Fase C — Consenso y trazabilidad de pesos

- I3-03: prior uniforme y suspensión.
- I3-04: convexidad y tolerancias.
- I3-08: pesos efectivos y diagnóstico.

Dependencias:

- I3-03 requiere conocer K después de la admisión y comprobar complementariedad si K=2.
- I3-04 aplica aquí la validación operativa tras transformación/interpolación y de nuevo tras un fallback, separada de la validación declarativa de fase A.
- I3-08 registra las etapas y pesos efectivos del cálculo.
- Los fallbacks deben utilizar el prior previamente validado.

Resultado esperado: cálculo conforme al contrato, fallback determinista y trazabilidad inequívoca de los pesos aplicados.

Fase D — Reproducibilidad y reporte

- I3-10: orden determinista y huellas.
- I3-12: unidades y denominadores.
- I3-11: mejora opcional, fuera del cierre obligatorio.

Dependencias:

- I3-10 debe definir el orden de las reducciones numéricas antes de considerar cerrada la reproducibilidad.
- La huella semántica requiere especificación previa.
- I3-12 documenta la interpretación de los resultados y no modifica las fórmulas aprobadas.

Resultado esperado: resultados y reportes deterministas, interpretables y trazables.

## 7. Protocolo de validación sintética futura

Una vez aprobadas las correcciones y autorizada expresamente la ejecución, se deberán realizar pruebas sintéticas por fase.

Cada caso debe registrar:

- Identificador.
- Hallazgo asociado.
- Condición de entrada.
- Resultado esperado.
- Resultado observado.
- Estado: `PASS` o `FAIL` solo con ejecución y evidencia; `NOT_EXECUTED` para actividades no ejecutadas y `BLOCKED` para una precondición indisponible que impida ejecutar.
- Evidencia reproducible.
- Versión del código y configuración.

No se permite declarar PASS por inspección documental cuando el criterio exige ejecución.

Las pruebas deben verificar tanto los casos válidos como los inválidos, los límites numéricos, las colisiones, los fallbacks, las suspensiones y la integridad del reporte.

Las pruebas de una fase no deben utilizarse para declarar validada otra fase que no haya sido ejecutada.

## 8. Criterios globales de cierre

El piloto podrá considerarse corregido documental y técnicamente cuando:

1. I3-01 a I3-10 y I3-12 tengan correcciones implementadas conforme a las decisiones aprobadas.
2. I3-11 esté documentado como opcional o cuente con autorización independiente.
3. Los criterios de aceptación de cada hallazgo hayan sido comprobados.
4. Las pruebas sintéticas requeridas se hayan ejecutado y sus resultados estén publicados.
5. No existan fallos críticos abiertos.
6. La Investigación 3 aprobada permanezca intacta.
7. Los informes distingan correctamente resultados calculados, fallbacks y pesos efectivos.
8. Se mantenga la separación entre validación sintética y evaluación auditiva.

El cierre documental, el cierre de implementación y la validación experimental son estados diferentes y deben informarse por separado.

## 9. Exclusiones expresas

Este plan no autoriza:

- Modificar la Investigación 3 aprobada.
- Modificar el módulo piloto.
- Modificar otros motores o módulos.
- Ejecutar pruebas sintéticas.
- Ejecutar motores.
- Procesar audio real.
- Realizar evaluaciones auditivas.
- Ejecutar C7.
- Publicar resultados experimentales.
- Declarar validación o PASS sin evidencia de ejecución.

C7 permanece "NOT_EXECUTED".

## 10. Estado de esta versión

| Elemento | Estado |
| --- | --- |
| Investigación 3 | Aprobada documentalmente; sin modificaciones |
| Auditoría estática del piloto | Realizada |
| Matriz V2 | Revisada |
| Decisiones operativas | Documentadas |
| Observaciones O-01 a O-05 | Incorporadas |
| Plan único V3.1 | Preparado para comprobación de dirección técnica; pendiente de aprobación |
| Plan único V2 (antecedente histórico) | Propuesto; pendiente de aprobación en esa versión |
| Modificación del código | No autorizada |
| Pruebas sintéticas | "NOT_EXECUTED" |
| Procesamiento de audio | "NOT_EXECUTED" |
| Evaluación auditiva | "NOT_EXECUTED" |
| C7 | "NOT_EXECUTED" |

La V3.1 queda preparada para la comprobación de dirección técnica, sin aprobación documental aún. Toda implementación y toda ejecución requieren autorizaciones expresas y separadas.

## 11. Trazabilidad de la consolidación

| Observación | Incorporación |
| --- | --- |
| R01 | I3-03/I3-07: salvaguarda del par efectivo, suspensión y artefactos. |
| R02 | I3-03: prior positivo por ID, renormalización y oráculo 5/7, 2/7. |
| R03 | I3-04/fases A y C: límite inclusivo, orden y normalización; valor de τ_config pendiente de decisión. |
| R04 | I3-06: códigos, etapas, motivo primario y proyección obligatoria. |
| R05 | I3-09: matriz de alcance y acción para configuración, admisión, integridad y E/S. |
| R06 | I3-10: orden explícito, oráculo S08 sensible al redondeo y permutación separada de listas. |
| R07 | I3-12: dos usos de den_eps, inventario de métricas y casos T=0, 1 y 2. |
| R08 | §7: NOT_EXECUTED para actividades no ejecutadas; BLOCKED para precondición indisponible. |
| R09 | I3-07: identidades distinguidas y diagnóstico de colisión con referencia al ganador cuando proceda. |

Fin del documento.
