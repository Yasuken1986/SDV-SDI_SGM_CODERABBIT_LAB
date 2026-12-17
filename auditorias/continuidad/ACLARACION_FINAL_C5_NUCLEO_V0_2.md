<!-- coderabbit-ai-generated:v1 -->

# C5-NÚCLEO v0.2 — Aclaración final

**Trazabilidad:** complemento de la [Especificación operativa C5-NÚCLEO v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/415eaa32a7ca4b972fde9dfd101d0b5943a74922/auditorias/continuidad/ESPECIFICACION_OPERATIVA_C5_NUCLEO_V0_2.md), commit `415eaa32a7ca4b972fde9dfd101d0b5943a74922`. Precisa la lectura de sus §§2–5. No cambia el operador, las reglas de entrada y salida, los códigos de error ni el alcance del núcleo.

## 1. Alcance de las garantías de precisión

Para las entradas binary64 admitidas, la v0.2 **no garantiza redondeo correcto de la media ponderada exacta ni establece una cota de error máxima universal**. `math.fsum` acumula los sumandos que recibe; no recupera información perdida al normalizar pesos o redondear los productos, ni certifica por sí sola la exactitud matemática del resultado.

La guarda de convexidad garantiza únicamente que un agregado aceptado pertenece al intervalo cerrado entre el menor y el mayor log-ratio activo. Pasar esta guarda no demuestra cercanía a la media exacta. No se aplica tolerancia a los límites del intervalo.

Las tolerancias absolutas de N11c (un subnormal mínimo, `2⁻¹⁰⁷⁴`) y N11d (`2⁻¹⁰⁴`) se aplican solo a sus respectivas fixtures sintéticas. No son tolerancias de producción ni cotas trasladables a otras entradas. Se conserva como oráculo de pruebas la media racional exacta sobre los valores binary64 originales activos, con un único redondeo final a binary64. El núcleo de producción no calcula ni consulta ese oráculo. Cualquier futura certificación de precisión general requerirá una campaña específica y evidencia adicional para el dominio y el entorno que pretenda cubrir.

## 2. N16 — Protección interna mediante inyección controlada de fallos

N16 pertenece a la suite interna de guardas y se registra por separado de las pruebas ordinarias de entrada y salida. Las comprobaciones parten de un contexto de prueba con entradas públicas válidas, pasan por la guarda real y sustituyen únicamente el estado interno bajo inspección.

| Subcaso | Inyección en el entorno de pruebas | Resultado exigido |
| --- | --- | --- |
| N16a · Convexidad | Presentar a la guarda final un agregado **finito** un paso representable por debajo del mínimo activo o por encima del máximo activo. Usar límites para los que ese valor exterior siga siendo finito y comprobar ambos lados. | `NUMERIC_INVARIANT_FAIL`, sin `log_aggregate`. |
| N16b · Normalización | Presentar a la validación de masa normalizada un `U` interno inválido, por ejemplo `+Inf` o `0.0`, con los pesos originales válidos y los cocientes `uₖ` activos positivos. | `WEIGHT_NORMALIZATION_FAILURE`, sin `log_aggregate` y sin pasar a la reducción. |

No se inventan entradas públicas supuestamente capaces de producir esos estados en el flujo válido. La inyección vive exclusivamente en el arnés de pruebas y no sustituye la guarda que se quiere verificar. La API de producción no incorpora parámetros de depuración, mecanismos de inyección ni rutas alternativas para estos casos. N16a y N16b: **NOT_EXECUTED**.

## Dictamen de CodeRabbit

**Preparación documental suficiente para una futura implementación**, sujeta a autorización expresa del responsable. Las aclaraciones delimitan lo que puede afirmarse sobre precisión y qué verifica N16. No se implementó código, no se ejecutaron pruebas ni se procesó audio. **C7: NOT_EXECUTED.**
