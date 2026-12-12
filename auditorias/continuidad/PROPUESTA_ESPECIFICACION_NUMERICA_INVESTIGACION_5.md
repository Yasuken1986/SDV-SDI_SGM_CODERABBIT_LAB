<!-- coderabbit-ai-generated:v1 -->

# Investigación 5 — propuesta de especificación numérica

**Destinataria:** Cris, para auditoría independiente. **Estado:** propuesta documental pendiente de aprobación. Los ejemplos se deducen de las reglas; no se ejecutaron pruebas, motores ni audio.

**Referencias:** [revisión del parche](REVISION_PATCH_INVESTIGACION_5.md) y [documento aprobado de Investigación 5, revisión 9025a4e](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md). El parche aporta las tres correcciones de partida. Esta propuesta precisa su semántica, sin modificar el parche ni el documento aprobado.

## 1. H5-C03 — Voto ponderado

**Problema.** Una suma normalizada en coma flotante puede convertir un AND unánime en cero, perder un peso positivo pequeño o cambiar un empate. Una tolerancia cerca del umbral cambia qué votos cuentan como aprobados.

**Regla propuesta, por rama, canal y celda:**

1. Recibir un peso bruto por modelo y, si el modo es ponderado, un umbral. Canonizarlos una vez a IEEE 754 binary64, con redondeo al más cercano y empate al par. Para entradas decimales, validar el dominio antes de redondear y rechazar la conversión de un valor positivo a cero. Rechazar pesos negativos, NaN e infinitos, y umbrales fuera de `(0,1]`. Tratar ambos ceros con signo como cero; preservar subnormales positivos. El contrato toma como valores exactos los números binarios ya canonizados.
2. Definir el conjunto activo A con los pesos brutos estrictamente positivos. Rechazar A vacío y votos activos distintos de 0 o 1. Exigir correspondencia de dimensiones e identificadores incluso si el peso es nulo; el valor del voto inactivo no se usa ni se multiplica por cero.
3. Normalizar conceptualmente: `W = Σ uₖ` para k en A y `wₖ = uₖ/W`. Se admiten pesos brutos de suma distinta de 1. No materializar pesos normalizados redondeados para votar. Para AND explícito, exigir todos los votos activos a 1. Para OR explícito, exigir al menos uno. Los modos explícitos no admiten un umbral configurable.
4. En modo ponderado, comparar **`P ≥ τ·W`**, con `P = Σ uₖvₖ`, sin redondear los acumuladores ni el producto. El algoritmo de referencia usa la representación diádica exacta de los binary64: enteros a una escala común para las sumas y producto/comparación exactos. Se admite una ruta rápida solo si puede certificar el mismo predicado; cuando el resultado sea incierto debe acudir a la referencia exacta. No usar epsilon, redondeo decimal, recorte ni comparación aproximada.
5. En aritmética exacta, `τ=1` equivale a AND: omitir un voto activo resta una cantidad positiva. Para `0 < τ ≤ min(uₖ)/W`, la regla equivale a OR: cualquier 1 activo alcanza el umbral. Estas equivalencias permiten atajos con las mismas validaciones. La igualdad con cualquier umbral devuelve 1.

| Entrada límite | Resultado esperado |
|---|---|
| Pesos `[1,0]`, votos `[1,0]`, `τ=1` | 1; el segundo voto es inactivo. |
| Pesos `[1,0,1]`, votos `[0,1,0]`, OR | 0; el único 1 tiene peso nulo. |
| Pesos `[1,3]`, votos `[1,0]`, `τ=0.25` | 1; es el mínimo activo normalizado y la igualdad cuenta. |
| Pesos `[2,1,1]`, votos `[1,0,0]`, `τ=0.5` | 1; empate con tres activos. Con `τ=0.5+2⁻⁵³` da 0. |
| Pesos `[1,2⁻¹⁰⁷⁴]`, votos `[1,0]`, `τ=1` | 0; la suma exacta de pesos supera a la suma afirmativa, aunque un acumulador binary64 perdería el segundo peso. |
| Pesos `[0,−0]` o un peso negativo, NaN o infinito | Rechazo; no hay voto válido. |

**Riesgos y compatibilidad.** Aceptar pesos brutos amplía el contrato publicado de pesos normalizados. Interpretar el binary64 como exacto puede distinguir valores que el operador considera iguales en decimal; el umbral registrado debe permitir recuperar sus bits (por ejemplo, codificación hexadecimal de 64 bits). El acumulador exacto tiene coste y necesita límites de recursos acordados; excederlos debe producir rechazo explícito, nunca una comparación aproximada.

## 2. H5-C01 — Unidades y alcance de los estabilizadores

**Problema.** El texto aprobado usa una clave de amplitud en un denominador de potencia. Además, el piso de energía y los estabilizadores tienen funciones distintas.

**Regla propuesta.** Usar `den_eps_amp` para `|X| + den_eps_amp` y el piso de denominador de magnitud del log-ratio; usar `den_eps_power` para `|X|² + den_eps_power`. Con S y X en la misma escala STFT, S·conj(X) y el denominador complejo tienen unidades de amplitud al cuadrado; R es adimensional. Exigir valores finitos y estrictamente positivos para los parámetros requeridos por el modo, incluida la escala declarada de STFT. Evaluar primero la compuerta de energía. Bajo un cambio de escala positivo g, la equivalencia dimensional exige multiplicar los pisos de amplitud por g y los de potencia, incluido `mix_energy_floor`, por g²; esto no fija sus valores ni autoriza convertir el antiguo parámetro.

**Ejemplo límite.** Con X=S=2 y compuerta abierta, `den_eps_power=1` da `R=4/5`; `den_eps_amp=1` da un ratio de magnitud `2/3`. El mismo numeral tiene unidades y efectos distintos. Si el piso de energía es 4, no se evalúa ninguno de los dos cocientes en esa celda.

**Compatibilidad.** Reemplazar la clave `den_eps` requiere versionar el esquema. Propuesta: rechazar configuraciones ambiguas del esquema nuevo y exigir migración explícita por representación; no inferir `den_eps_power` del valor antiguo ni modificar las fórmulas heredadas de Inv1 sin una decisión separada.

## 3. H5-C02 — Energía finita, entradas inválidas y desbordamiento

**Problema.** Una comparación con NaN puede resultar falsa y dirigir una celda inválida al fallback de baja energía; un cuadrado intermedio también puede desbordarse con componentes finitas.

**Regla propuesta, en orden:**

1. Validar configuración y datos requeridos antes de decidir el camino de la celda: partes real e imaginaria finitas del Mix y de los modelos activos requeridos, pesos válidos y parámetros finitos en su dominio. Si falla la configuración, rechazar antes de recorrer celdas; si hay datos inválidos en una celda, rechazar la operación. No sustituir NaN/∞ por cero ni excluir un modelo activo para continuar. Las estimaciones inactivas no entran en los cálculos por celda.
2. Comparar `E=Re(X)²+Im(X)²` con `E_floor` en unidades de potencia; referencia matemática: comparación exacta de las entradas binary64. Usar cálculo escalado o un método equivalente que preserve la decisión de frontera, con referencia exacta en casos inciertos. Para este perfil se propone rechazar si el E exacto supera el máximo finito binary64, aunque la comparación booleana pudiera calcularse sin desbordar. Un intermedio que desborde en una evaluación ingenua puede reordenarse o escalarse si el resultado requerido es representable y se conserva la regla. Si no puede obtenerse el resultado requerido dentro del perfil, rechazar con diagnóstico; no saturar.
3. Con datos válidos y `E ≤ E_floor`, `magnitude_with_mix_phase` usa solo el modo configurado: `zero_output` produce coeficiente de retirada cero, o `direct_complex_blend` usa la suma compleja de modelos activos, sin extraer fase ni reescalarla a la magnitud fusionada. Para modos de cociente se usa el fallback de baja energía, que omite el cociente. Para `magnitude_with_cpx_phase`, se conserva su cascada: puede usar la fase de la suma compleja válida por encima de su propio piso aun con Mix de baja energía; si no, comprueba el Mix y recurre al fallback de fase si ambas referencias son insuficientes.
4. Con `E > E_floor`, `magnitude_with_mix_phase` puede usar el ángulo del Mix, incluido cero. En el camino normal y en el fallback, verificar que el resultado requerido sea finito y representable. Si falla el cálculo, rechazar en lugar de cambiar de modo. Ante rechazo de una celda, no entregar resultados parciales de la operación; conservar solo diagnóstico. Este alcance transaccional es una propuesta que requiere aprobación.

| Entrada límite | Resultado esperado |
|---|---|
| X=0, o X=2+0i con `E_floor=4`, estimaciones y pesos válidos | Fallback configurado, una vez por celda. |
| X=2+0i, `E_floor=3` | Camino normal; el ángulo cero es válido. |
| `Re(X)=NaN`, o estimación activa con ∞ aunque X=0 | Rechazo de entrada; ningún fallback completado. |
| X=2⁶⁰⁰+0i; ambos componentes finitos | Rechazo por potencia fuera de rango del perfil, no baja energía. |
| X finito de baja energía y el cálculo de retirada termina fuera de rango | Rechazo en etapa de fallback; no se incrementa un contador de fallback completado. |

**Riesgos.** La política estricta puede rechazar operaciones que otro perfil podría representar al cambiar la escala. La energía mide disponibilidad de una referencia, no concordancia de fase con el stem. Los cambios abruptos de modo cerca del piso pueden introducir discontinuidades; una transición o histéresis sería otro contrato y necesita aprobación.

## 4. Diagnóstico — Esquema propuesto

**Problema.** Un contador plano no explica qué representación degradó la celda ni distingue una retirada válida de una operación rechazada.

**Regla.** Usar un esquema versionado en `report.json`, con filas dispersas agrupadas por `(branch, channel, representation, outcome, stage, reason, fallback_mode)` y `count` entero no negativo. `branch` identifica SDV/SDI y `channel` identifica L/R; usar null solo cuando la validación falle antes de conocer ese ámbito. Incluir configuración efectiva (pisos con unidades, escala STFT y umbral canónico cuando corresponda), versiones del perfil numérico y del esquema, geometría de la rejilla, identidad de entradas/configuración y un estado terminal de operación. Ese estado técnico no modifica estados de aprobación, validación o C7.

| Campo o contador | Condición de incremento |
|---|---|
| `visited_cells` | Una vez al entrar en cada celda del ámbito rama/canal. Si se aborta, las no visitadas no se cuentan. |
| `normal_cells` | Una vez cuando termina con éxito el camino ordinario. |
| `fallback_cells` | Una vez cuando un camino alternativo se completa con salida válida. Registrar etapa y modo: `zero_output`, `direct_complex_blend` o `mix_phase_reference` para la referencia secundaria de la cascada compleja. |
| `rejected_cells` | Una vez para el primer fallo de la celda; distinguir etapa (`input`, `energy`, `vote`, `ratio`, `phase` o `fallback`) y causa, por ejemplo `nonfinite_input`, `invalid_weight`, `empty_active_set`, `energy_out_of_range` o `result_out_of_range`. El modo intentado se registra si aplica. |
| `preflight_rejections` | Una vez por rechazo previo al recorrido; no incrementa contadores de celdas. |

**Verificación propuesta.** Para cada ámbito, `visited_cells = normal_cells + fallback_cells + rejected_cells`. Si se aborta, los recuentos describen solo el tramo visitado. Registrar motivo primario y primera coordenada por grupo en orden canónico; para ejecución que se detiene al primer rechazo, fijar ese orden antes de comparar informes. Los nombres históricos de fallback pueden derivarse como vistas de las filas, no como segundos eventos: por ejemplo, `mix_phase_unreliable_fallback_bins` agrega solo fallbacks completados de `magnitude_with_mix_phase` con motivo `mix_energy_at_or_below_floor`.

**Ejemplo límite.** En una rama y canal, una celda normal, una retirada por cero y un fallback fallido dan `visited=3, normal=1, fallback=1, rejected=1`. El fallo registra etapa `fallback` y modo intentado; no figura entre las retiradas válidas. Un rechazo de configuración deja todos los contadores de celdas en cero.

**Riesgo.** El resumen permite auditar incrementos e invariantes, pero no reconstruye todas las coordenadas. La reproducibilidad completa exige poder volver a calcular con las mismas entradas, configuración y orden. Con un esquema nuevo, acordar si se mantienen las vistas históricas de compatibilidad.

## 5. Correcciones localizadas y nuevas ambigüedades

| Sección | Sustitución propuesta | Ejemplo y alcance |
|---|---|---|
| §1.2, ratios y AM–GM | Definir `qₖ=max(|Sₖ|,num_eps)/max(|X|,den_eps_amp)`. Usar el mismo `qₖ` tanto en `ℓₖ=ln(qₖ)` como en el producto geométrico. Comparar media geométrica con media aritmética de esos mismos q antes del recorte, sobre pesos activos; igualdad cuando todos los q activos son iguales. Con pisos positivos, un stem que tiende a cero alcanza un piso positivo si los demás parámetros y X se mantienen fijos. | Con `X=2, |S|=1, num_eps=den_eps_amp=1`, el ratio con pisos es `1/2` y el aditivo `1/3`; no son intercambiables. La comparación también evita el caso formal `0⁰` para pesos nulos. |
| §2.1, cardinalidad y linealidad | Separar cardinalidad de linealidad: con al menos dos activos se puede combinar si se cumplen condiciones del modo. Las sumas de señales o coeficientes son lineales en sus entradas con pesos fijados independientemente de ellas, aunque varíen por celda. Extracción de magnitud, formación general de ratios, logaritmo y recorte no son, en general, lineales como operadores sobre sus entradas originales. Con un activo no hay agregación; distinguir identidad en votos o coeficientes de un passthrough en onda sujeto a la representación y sus guardas. | Un solo activo con voto 1 da 1; un solo stem sometido a recorte o fallback no implica recuperar su onda. La frase vigente «equivale a passthrough» requiere aclarar si se pretendía un bypass explícito; no introducirlo por inferencia. |
| §4.1, tabla de sensibilidad | Sustituir «crítico en fase → 0» por «referencia mal condicionada cuando el módulo del fasor fuente de fase se aproxima a cero; aplicar los pisos y la cascada de §6.3». Precisar que la ausencia de división por el Mix evita ese cociente, pero no elimina la necesidad de comprobar la fase. | X real positivo tiene ángulo 0 y puede estar bien condicionado. X=0 carece de referencia utilizable. |
| §7.1, comportamiento cerca de cero | Sustituir la divergencia genérica por: «Con estabilizador complejo fijo ε>0 y fuente acotada, el ratio complejo tiende a cero cuando el módulo del Mix tiende a cero; pueden aparecer valores grandes cerca de baja energía para ε pequeño. Mantener la compuerta y describir los demás ratios según su denominador». Corregir también «linealidad exacta solo si w es constante»: la variación por celda no invalida linealidad si los pesos se fijan externamente; sí puede perderse si se estiman de las entradas. | Si `x=|X|`, entonces `|R|=|S|·x/(x²+ε) ≤ |S|/(2√ε)`, con máximo en `x=√ε` para magnitud de S fija y sin compuerta. El ratio de magnitud aditivo tiende a `|S|/den_eps_amp` si S es fija. |

**Ambigüedades adicionales.** En §1.2, el recorte logit exige un intervalo no degenerado dentro de `(0,1)`: proponer `0 < mask_floor_eps < 1/2` y exigir que sus extremos redondeados sigan siendo distintos y estén estrictamente dentro de ese intervalo abierto `(0,1)`. Por ejemplo, si `1−eps` redondea a 1, rechazar la configuración; el logit diverge en 1. Para el ratio α-Wiener, distinguir su estabilizador, de unidades `amplitud^α`, de los pisos amp/power; si se especifica el modo, exigir α finito y positivo y un estabilizador compatible. Finalmente, un techo para R complejo debe definir si limita módulo o componentes: el recorte por módulo, preservando fase cuando R≠0, es una opción pendiente, no una interpretación automática de `max_ratio_clip`.

## 6. Decisiones que requieren aprobación humana

1. **Voto:** aceptar pesos brutos, adoptar binary64 canonizado con predicado exacto, elegir límites de recursos y representación del umbral. Confirmar que el tie devuelve 1.
2. **Inválidos:** aprobar el alcance del rechazo sin entrega parcial, el rango de potencia y la precedencia de motivos. Decidir si un perfil posterior admitirá una escala ampliada.
3. **Parámetros:** aprobar el versionado, la migración explícita, la política de pisos logit y, si corresponde, el estabilizador α-Wiener y el significado del techo complejo. Mantener la calibración fuera de esta decisión documental.
4. **Diagnóstico:** aprobar estructura, agregación, orden de recorrido y compatibilidad de los nombres históricos.
5. **Texto aprobado:** confirmar las sustituciones puntuales y resolver el caso de un único activo sin inferir un bypass. Revisar el conjunto con Cris antes de autorizar cualquier implementación.

**Límite:** esta propuesta aporta especificaciones y resultados esperados por razonamiento. No acredita implementación, resultados de pruebas ni cierre experimental.
