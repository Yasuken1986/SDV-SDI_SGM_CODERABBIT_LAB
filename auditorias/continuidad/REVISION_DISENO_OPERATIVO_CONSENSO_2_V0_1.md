<!-- coderabbit-ai-generated:v1 -->

# Revisión técnica de la propuesta de diseño operativo C2 v0.1

**Objeto:** propuesta de Cris recibida en esta conversación, fechada el 13 de diciembre de 2026. Estado: propuesta pendiente de aprobación del propietario. La propuesta recibida es la fuente primaria para los apartados citados; permanece sin modificaciones.

**Contraste:** [Investigación 2 en la revisión fijada 9025a4e](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md), blob Git 7776f8fd3e37e90cdc2e89f83940d640e88f1ac9; [matriz CR-01.2 en 3b11d63](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md), D-01, D-03, D-04 y D-08. I2 declara «en investigación» y aprobación pendiente; D-01 registra la contradicción con el índice y otras investigaciones. No se decide qué estado prevalece. [I2 §8.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L340-L348)

## Resultado general

La propuesta refleja la resta independiente desde el Mix, la prohibición de downmix, las referencias de C1 y los riesgos del desacuerdo estadístico. Es una base de discusión para Cris y el propietario. Las siguientes precisiones evitan fijar por inferencia decisiones aún abiertas.

## Observaciones para decisión

### C2-R01 — Cardinalidad global y núcleo recortado

**Propuesta §§4.1 y 7.1.** La condición K − p_low − p_high ≥ 2, considerada aisladamente, admite K=2 con recorte cero; el texto también rechaza K=2.

**Precisión sugerida:** para ambos métodos explicitar conjuntamente K ≥ 3 y K − p_low − p_high ≥ 2; el caso simétrico p=1 exige K ≥ 4. Con recorte nulo el operador no rechaza extremos y no debe atribuírsele protección por recorte. I2 §8.2 también recomienda K ≥ 4 para recortes y winsorización no degenerados; conservar la distinción frente a la condición general de §6.1. [I2 §6.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L233-L239), [I2 §8.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L350-L354)

### C2-R02 — Weiszfeld y fallback específico

**Propuesta §§5.2 y 8.** La regla genérica de retornar la inicialización ante denominadores inválidos puede incluir Weiszfeld. I2 §6.3.A.2 prescribe ese respaldo para IRLS de Huber/Tukey; §6.3.A.4 prescribe para la mediana geométrica el promedio complejo ponderado Σ πₖZₖ si Σ πₖ/dₖ ≤ den_eps.

**Precisión sugerida:** separar ambas reglas y dejar definidos antes de implementar ε_w > 0, inicialización, detención y diagnóstico. La distancia regularizada sqrt(||Zₖ−θ||² + ε_w²), con ε_w positivo, se relaciona con un objetivo suavizado; no afirmar sin matices que produce la solución exacta del objetivo geométrico no suavizado. I2 presenta el objetivo sin pesos y utiliza πₖ en el fallback de Weiszfeld; su relación requiere aclaración sin cambiar el contrato por inferencia. [I2 §1.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L55-L56), [I2 §6.3.A](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L260-L274)

### C2-R03 — Fallback y objetivo en estéreo acoplado

**Propuesta §§8–9.** No distingue la selección independiente por canal de la selección conjunta. En joint_lr_distance, I2 calcula pesos con distancia conjunta normalizada; ante iterado inválido retorna el par inicial y ante no convergencia compara el objetivo acoplado del par candidato frente al par inicial. La selección aislada por canal podría no ser equivalente.

**Precisión sugerida:** transcribir la regla del par, la distancia RMS, los activadores de canal y el rango silent_channel_ratio ∈ (0,1); dejar pendiente cómo se identifica el piso absoluto de silencio mencionado por I2. Conservar escalas y salidas por canal. D-04 mantiene visible la diferencia entre independencia de señal y acoplamiento de decisión. [I2 §6.3.B](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L276-L286)

### C2-R04 — Piso complejo y denominadores

**Propuesta §§7.4 y 9.** No incluye cómo construir el piso relativo complejo ni el piso de amplitud en silencio. I2 documenta por canal sigma_min,c = alpha_min · max(medianₖ ||Zₖ,c||, epsilon_amp), seguido de sigma_hat,c = max(sigma_0,c, sigma_min,c).

**Precisión sugerida:** conservar fórmula y unidades de amplitud; dejar pendiente el valor de epsilon_amp. Para Huber/Tukey, I2 usa el umbral inclusivo Σ πₖwₖ ≤ den_eps, no solo igualdad con cero, y registra irls_fallback_zero_weight. [I2 §6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L266-L280)

### C2-R05 — Tukey complejo: discrepancia D-03

**Propuesta §§5–6.** «Variantes complejas compatibles» no determina si incorpora Tukey complejo. I2 §§2.2 y 3.3 lo contempla conceptualmente, pero §6.2 enumera geometric_median y huber_complex para complex_stft. CR-01.2 D-03 mantiene abierta esa diferencia.

**Precisión sugerida:** nombrar la discrepancia y dejar pendiente si Tukey complejo será opción operativa. La posibilidad conceptual no resuelve la discrepancia del esquema. [I2 §2.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L85-L94), [I2 §6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L241-L249)

### C2-R06 — Valores no finitos y no convergencia

**Propuesta §8.** Enumera valores no finitos y no convergencia sin distinguir entradas inválidas de un último iterado inválido. I2 hereda el rechazo de entradas NaN/Inf; para un último iterado IRLS no finito prescribe registrar no convergencia y volver a la inicialización, sin evaluar ese candidato. Si el iterado es finito y no mejora el objetivo, Huber conserva el inicial.

**Precisión sugerida:** conservar ambos tratamientos, la comparación del objetivo con escala fija y la acotación de la máscara candidata a [0,1]. Documentar por separado la igualdad de objetivos para Tukey, que no se especifica con la misma precisión que Huber; no fijar una política sin decisión. La positividad de los factores Huber es una propiedad matemática para datos y escala válidos; la representación numérica sigue requiriendo diagnóstico. [I2 §6.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L233-L239), [I2 §6.3.A.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L269-L272)

### C2-R07 — Selección y criterio eliminatorio

**Propuesta §§3.3 y 13.** La exclusión de variantes muy correlacionadas y el criterio eliminatorio de preservar detalles minoritarios son decisiones operativas de la propuesta. I2 advierte sobre redundancia mayoritaria y exige evaluación auditiva eliminatoria de esos pasajes frente a C1, pero no fija en los apartados citados un umbral para decidir similitud, pérdida o aceptación.

**Precisión sugerida:** identificar la exclusión como propuesta y documentar posteriormente evidencia, criterio y autoridad que decide, sin equiparar correlación e identidad de errores. Para la evaluación eliminatoria, especificar antes de su ejecución comparador, pasajes y protocolo, dejando abierta la decisión humana sobre tolerancias. [I2 §2.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L96-L102), [I2 §4.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L169-L175)

## Condiciones adicionales de lectura

- K=5 e independent_lr son propuestas de Cris; no constituyen modelos definitivos ni demuestran diversidad o calidad acústica. Mantener K y métodos independientes por rama.
- Las condiciones COLA/NOLA y de bordes se heredan de I1; las tolerancias numéricas de C1 proceden de una decisión para aquella implementación. Identificar explícitamente su aplicación propuesta a C2 y preservar D-08 sobre esquemas de síntesis.
- Una comparación futura con ambas referencias C1 debe fijar por experimento entradas comunes, representación, rama y geometría; no deducir que C1 y C2 producen representaciones equivalentes.
- Calidad, stereo jitter, utilidad de los parámetros y preservación de detalles siguen sin evaluación experimental.

## Estado

**Recomendación:** mantener C2 v0.1 como propuesta y someter estas observaciones a Cris y al propietario antes de su aprobación. Este informe no modifica la propuesta ni el contrato oficial. Implementación C2, pruebas sintéticas C2, separaciones MVSEP, audio real, evaluación auditiva y C7: **NOT_EXECUTED** en esta revisión.
