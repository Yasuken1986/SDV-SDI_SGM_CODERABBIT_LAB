DECISIONES_OPERATIVAS_PILOTO_INVESTIGACION_3

Proyecto: G-mini_v2
Módulo: "experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py"
Base técnica: Investigación 3 aprobada y matriz de resolución V2.
Estado: Propuesta de decisiones operativas para el piloto.

1. Propósito y alcance

Este documento fija las decisiones operativas necesarias para preparar una corrección controlada del módulo piloto de Investigación 3.

No modifica ni sustituye la investigación aprobada. Las reglas que amplían o concretan aspectos no resueltos expresamente en el contrato se identifican como decisiones del piloto.

La aprobación de este documento no autoriza por sí sola modificaciones de código, ejecución de pruebas ni procesamiento de audio.

2. I3-03 — Prior uniforme por defecto

Se adopta para el piloto el siguiente comportamiento:

- Si "prior_weights" está ausente, utilizar un prior uniforme entre los modelos admitidos: "1/K".
- Si existe una configuración explícita por ID, validar su estructura, dimensiones, finitud y convexidad.
- Si no hay modelos admitidos ("K = 0"), no calcular el prior ni dividir por cero. La rama debe finalizar con un diagnóstico explícito y trazable.
- El fallback adaptativo al prior conserva el prior previamente validado.

Esta decisión recupera el comportamiento predeterminado establecido en la especificación aprobada.

3. I3-04 — Tolerancias de convexidad

Separar conceptualmente:

- "τ_config": tolerancia de validación de convexidad para perfiles de afinidad y pesos de penalización.
- "sum_tol": tolerancia operativa para las normalizaciones del gating y sus resultados.

No reutilizar automáticamente "sum_tol" para validar todos los objetos convexos.

El valor "1e-12" queda como referencia candidata, no como constante aprobada. Antes de implementarlo debe justificarse su adecuación a la representación numérica y a las operaciones correspondientes.

No renormalizar silenciosamente una configuración inválida para convertirla en válida. La validación debe ocurrir antes de cualquier normalización permitida por el contrato.

4. I3-05 — Coherencia de identidad del Mix

Regla operativa conservadora del piloto:

1. Si se declara un hash, debe ser válido y coincidir exactamente con el hash del Mix de referencia.
2. Si se declara una sesión, debe ser coherente con la sesión del Mix de referencia cuando ambas estén disponibles.
3. Si se declaran hash y sesión y existe contradicción entre las sesiones, rechazar el vínculo aunque el hash coincida.
4. Si no se declara hash, puede utilizarse una sesión común verificable como alternativa, siempre que el expediente permita corroborarla.
5. Un hash declarado inválido o distinto no puede ser sustituido por una coincidencia de sesión.

La regla se registra como decisión operativa del piloto. No debe atribuirse retroactivamente al texto literal de la Investigación 3 aprobada.

Los rechazos deben identificar el motivo: hash ausente, hash inválido, hash distinto, sesión contradictoria o evidencia insuficiente.

5. I3-07 — Unicidad y orden de admisión

Para este piloto se establece:

- Unicidad global de los identificadores de modelo.
- Unicidad global de las huellas de origen cuando se utilicen como identidad de entrada.
- Unicidad de las raíces de procedencia cuando representen el mismo origen lógico.
- Orden determinista de admisión: primero SDV y después SDI.
- Dentro de cada rama, conservar un orden canónico estable e independiente del orden accidental de iteración de diccionarios.

Ante una colisión, conservar el primer candidato que haya superado todas las validaciones y rechazar los candidatos posteriores que entren en conflicto.

Un candidato inválido no debe bloquear a otro candidato posterior que sea válido y no colisione con una entrada admitida.

Registrar el identificador, la rama, el orden de evaluación y el motivo de cada rechazo por duplicidad.

Esta política pertenece al piloto y no amplía por sí misma las obligaciones generales de la investigación.

6. I3-08 — Trazabilidad de pesos

Distinguir expresamente tres niveles:

1. Pesos definidos por banda.
2. Pesos interpolados o transformados durante el procesamiento.
3. Pesos efectivamente aplicados a los bins finales.

El informe debe permitir reconstruir el comportamiento relevante sin almacenar indiscriminadamente todas las matrices por bin.

Como mínimo registrar:

- Configuración y huella de los pesos de origen.
- Método de interpolación o transformación.
- Conteo de bins por etapa y rama.
- Fallbacks, bandas y ubicaciones afectadas.
- Resumen estadístico de los pesos finalmente aplicados.
- Información suficiente para reconstruir las celdas afectadas por una incidencia.

Si se produce un fallback, el diagnóstico debe reflejar los pesos realmente aplicados después del fallback, no solamente los pesos calculados antes de él.

No afirmar que existe corrupción de pesos cuando la evidencia solo demuestra pérdida de granularidad diagnóstica.

7. I3-09 — Errores recuperables y fatales

La implementación debe diferenciar:

- Errores de configuración o esquema: fatales antes del procesamiento.
- Entradas rechazables por identidad o alineación: rechazo individual con motivo.
- Datos no finitos o estructuras incompatibles: rechazo conforme a la política de validación aplicable.
- Fallos inesperados de lectura, escritura o infraestructura: no convertirlos automáticamente en rechazos ordinarios de entrada.

La clasificación final de excepciones debe contrastarse mediante pruebas sintéticas. No se declara resuelto I3-09 hasta comprobar los casos correspondientes.

No ocultar excepciones inesperadas ni continuar con resultados parciales no autorizados.

8. I3-10 — Reproducibilidad y huellas

Distinguir las huellas de:

- Configuración efectiva.
- Manifiesto de entradas.
- Identidad del Mix.
- Artefactos de salida.

La serialización utilizada para calcular huellas debe ser canónica y determinista.

Las claves de objetos deben ordenarse de manera estable; las listas que expresen orden semántico deben conservarlo. No ordenar indiscriminadamente listas cuya posición tenga significado.

La misma configuración efectiva y el mismo conjunto ordenado de entradas deben producir la misma identidad de configuración y manifiesto.

Las diferencias de entorno, versiones o parámetros que puedan afectar el resultado deben quedar registradas cuando correspondan.

9. I3-11 — Publicación robusta

La publicación atómica se clasifica como mejora de robustez, no como incumplimiento contractual demostrado.

La propuesta técnica debe diferenciar:

- Atomicidad de visibilidad: evitar que otros consumidores vean un conjunto incompleto.
- Ausencia de reemplazo: evitar sobrescribir resultados existentes sin autorización.
- Durabilidad: proteger los resultados frente a interrupciones del sistema.

Se recomienda preparar los artefactos en una ubicación temporal y hacer visible el conjunto final solo después de verificar su integridad.

La estrategia concreta de publicación queda pendiente de decisión de implementación. No se debe afirmar que una operación de renombrado garantiza por sí sola durabilidad absoluta en cualquier sistema de archivos.

10. I3-12 — Métricas

Cada métrica publicada debe identificar:

- Unidad.
- Dominio y rango esperado.
- Denominador.
- Tratamiento de celdas o entradas rechazadas.
- Política para valores no definidos o denominadores nulos.

No cambiar fórmulas de métricas aprobadas sin justificarlo y documentar la modificación.

La aclaración de unidades y denominadores no constituye por sí sola una recalibración de parámetros.

11. Condiciones de aceptación antes de implementar

Antes de modificar el módulo debe verificarse que el plan de corrección:

1. Cubre I3-01 a I3-12.
2. Respeta las reglas de este documento.
3. No modifica la Investigación 3 aprobada.
4. Separa las decisiones del piloto de los requisitos contractuales.
5. Incluye criterios verificables para cada corrección.
6. Identifica las pruebas sintéticas necesarias.
7. No incorpora procesamiento de audio ni ejecución experimental sin autorización.

12. Estado y restricciones

- Investigación 3 documental: aprobada, sin modificaciones.
- Matriz de resolución V2: revisada.
- Decisiones operativas: propuestas en este documento.
- Implementación del módulo: no autorizada todavía.
- Pruebas sintéticas: "NOT_EXECUTED".
- Procesamiento de audio: "NOT_EXECUTED".
- C7: "NOT_EXECUTED".

Este documento no constituye autorización para modificar código, ejecutar pruebas o publicar resultados experimentales.