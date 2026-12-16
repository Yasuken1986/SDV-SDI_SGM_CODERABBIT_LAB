<!-- coderabbit-ai-generated:v1 -->


# C4-1B — contrato de configuración y arquitectura v0.2.1

**Estado:** especificación propuesta para revisión. Base: [C4 v0.3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/76e1cef604d20cc00d31b068eda9c41306a03b11/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_4_V0_3.md), [Investigación 4 §§3 y 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md), [I1 §2.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L81-L100) y [matriz R5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/0b1ab1024e967f3866716c33ad9bca91fc21cdbd/auditorias/continuidad/MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md). Las reglas identificadas como propuestas concretan v0.3 sin alterar documentos aprobados. Revisión de [v0.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/945702e2073caa605df4bf4650a57a736d9120d6/auditorias/continuidad/CONTRATO_CONFIGURACION_Y_ARQUITECTURA_C4_1B_V0_1.md) para auditoría independiente.

## 1. Esquema propuesto

JSON raíz: dos objetos independientes, branch_sdv y branch_sdi. Cada objeto contiene:

    stat_mode: "cov_gls_simplex"
    calibration_source: "blind_per_window"
    fusion_domain: "mask_stft"
    mask_extraction_mode: "projected_real" o "magnitude_ratio"
    stft: {n_fft, hop_length, window: "hann_periodic", center_padding: "zero"}
    projected_epsilon_power: <positivo>          // solo projected_real
    magnitude_epsilon_amplitude: <positivo>       // solo magnitude_ratio
    projection_min_mix_power: <positivo>
    analysis_window_frames: <entero>
    band_edges_bins: [<enteros>]
    stat_min_valid_cells: <entero>
    stat_min_mean_mix_power: <positivo>
    min_model_weight: <positivo>
    prior_weights: <omitido, mapa por ID o mapa por ID y banda>
    shrinkage_mode: "fixed_delta"
    shrinkage_delta, min_variance_floor, deg_variance_tol: <positivos>
    gamma_prior: <no negativo>


    max_cov_cond, sum_tol, den_eps: <positivos>
    stft_roundtrip_tol, tau_unc: <positivos>


    qp: {max_active_sets: <entero>, stationarity_tol: <positivo>,
         complementarity_tol: <positivo>}

El bloque es ilustrativo, no un JSON ejecutable ni una API existente. Una representación por rama y votación: projected_real principal y magnitude_ratio alternativa; no mezclar representaciones dentro de la rama. No se usa suavizado de pesos. Claves desconocidas, tipos incompatibles (incluidos booleanos como números), nulos, no finitos y parámetros condicionales del perfil incorrecto se rechazan. No hay defaults numéricos, salvo el prior uniforme explícitamente aprobado.

## 2. Clasificación y validación

Presencia y calibración son ejes distintos: un parámetro puede ser obligatorio y pendiente de calibración.



| Parámetro | Categoría | Validación y unidad |
| --- | --- | --- |
| Método, fuente, dominio y representación | Obligatorio | Literales de §1, sin alias implícitos. |
| STFT n_fft, hop_length, window, center_padding | Obligatorio | FFT par ≥ 2, 1 ≤ hop ≤ FFT, Hann periódica y relleno cero centrado como propuesta de perfil. Comprobar NOLA, cobertura en soporte real y roundtrip del Mix con recorte a N; rechazar configuración que no cubra. Frecuencia, longitud y canales derivan del Mix validado. |
| projected_epsilon_power o magnitude_epsilon_amplitude | Condicional | Solo el correspondiente a la representación, finito y > 0. Unidades de potencia magnitud espectral al cuadrado o amplitud magnitud espectral, respectivamente, en la escala STFT. Usar fórmulas aditivas de I1 §2.2, sin sustituir suma por máximo. Pendiente de calibración. |
| projection_min_mix_power | Obligatorio | Finito > 0, potencia local magnitud espectral al cuadrado por bin y canal. Regla §4.1. No es el epsilon. Pendiente de calibración. |
| analysis_window_frames | Obligatorio | Entero ≥ 1; ventanas consecutivas sin solape; duración nominal = tramas × hop / frecuencia. La última ventana puede ser parcial. Registrar sus límites. Duración pendiente de calibración. |
| band_edges_bins | Obligatorio | Bordes enteros crecientes, primero 0 y último floor(n_fft/2)+1; intervalos semiabiertos, sin huecos ni bandas vacías. Incluyen DC y Nyquist una vez. Registrar bordes en bins y Hz. Diseño pendiente de calibración. |
| stat_min_valid_cells | Obligatorio | Entero ≥ 1; no mayor que la capacidad de una ventana completa en cada banda. La última ventana parcial puede no alcanzar el mínimo. Es una guarda operativa, no una prueba de independencia o suficiencia universal. Pendiente de calibración. |
| stat_min_mean_mix_power | Obligatorio | Finito > 0, media de magnitud espectral al cuadrado de todas las celdas de ventana/banda antes del filtro de fiabilidad; regla estricta de §4.2. No reutilizar automáticamente mix_energy_floor de Wiener. Pendiente de calibración. |
| min_model_weight | Obligatorio | Finito, 0 < w_min < 1/K admitido por rama. Sin default; pendiente de calibración. |
| prior_weights | Opcional | Omitido: 1/K por ID admitido y banda. Explícito: mapa por identidad de modelo acreditada, única y sin IDs faltantes o sobrantes; valores escalares para todas las bandas o vectores de B valores por ID, sin mezclar formas. Cada componente por modelo y banda debe ser finito, no negativo y cumplir w_min ≤ πₖ ≤ 1; abs(suma−1) ≤ sum_tol por banda. Sin recorte, corrección, renormalización ni sustitución silenciosa. |
| shrinkage_delta | Obligatorio | Finito, 0 < δ ≤ 1 para fixed_delta. δ=1 es válido pero R_reg=I y se pierde información de redundancia. Pendiente de calibración. |
| min_variance_floor | Obligatorio | σ_min² finito > 0, en unidades de máscara al cuadrado (adimensional); igual en diagonales de cada ventana/banda/canal de una configuración de rama. Pendiente de calibración. |
| deg_variance_tol | Obligatorio | σ_deg² finito > 0, en unidades de la diagonal de Omega. ESS solo se evalúa cuando el mínimo diagonal es estrictamente mayor. No sustituye el piso de Omega_reg. Pendiente de calibración. |
| gamma_prior | Obligatorio | Finito ≥ 0; adimensional en el objetivo de correlación y pesos. Pendiente de calibración. |
| max_cov_cond | Obligatorio | Finito ≥ 1 y adimensional. Propuesta: condición 2 de R_reg controla la admisión al QP; Omega_reg se informa. Límite inclusivo, según §5. Pendiente de calibración. |
| sum_tol | Obligatorio | Finito, 0 < sum_tol < 1; abs(suma−1) ≤ sum_tol para prior, QP y pesos aplicados. No autoriza normalización. Pendiente de calibración. |
| den_eps | Obligatorio | Finito, 0 < den_eps < 1, adimensional en este perfil de máscaras. Guarda propuesta de denominadores de correlación en escala relativa (§5), no se suma a ellos ni sustituye epsilon de proyección. I4 §6.2 lo lista; su uso exacto y valor aquí son propuestas pendientes de aprobación/calibración. |
| stft_roundtrip_tol | Obligatorio | Finito > 0 en amplitud temporal. Comparar por canal el máximo absoluto de iSTFT(STFT(Mix))−Mix sobre N muestras, antes de cuantizar; si supera el umbral o es no finito, rechazar la configuración de STFT. Valor pendiente de decisión y calibración; la prueba no establece consistencia de STFT modificada. |
| tau_unc | Obligatorio | Finito > 0, unidades de máscara², para el mapa de desacuerdo de I4 §3.2; no es den_eps. Valor pendiente de calibración. |
| qp | Obligatorio | max_active_sets entero ≥ 1; stationarity_tol y complementarity_tol finitos > 0, adimensionales. sum_tol verifica la igualdad; límites w_min y 1 se comprueban sin recorte. Valores pendientes de calibración. |



Derivados después de admitir: K, IDs en orden explícito del manifiesto, B, bins rFFT, número de tramas y ventanas, número de celdas y prior uniforme si se omite. No inferir identidad por posición. Registrar parámetros y valores derivados efectivos por rama.

## 3. Admisión

Validar estructura antes de procesar. Comprobar Mix legible, SHA-256, frecuencia, N, estéreo y finitud. Por entrada comprobar identidad de modelo única, SHA-256, formato, frecuencia, N, dos canales, finitud, target_scope homogéneo y source_mix_sha256 coincidente; acreditar offset/trim/latencia residual cero y polaridad nominal coherente. No desplazar, invertir ni remuestrear. NCC es solo diagnóstico, sin rechazo automático por correlación baja. Rechazar entrada con motivo, recalcular K y suspender la rama si K < 3. Validar prior y piso respecto a los modelos admitidos; no reasignar ni renormalizar tras rechazos.

## 4. Baja energía y salida

### 4.1. Fiabilidad de la proyección y contribución a la síntesis

Calcular P = |X_c(t,f)|² antes de dividir. Una celda es fiable solo si la potencia es finita y supera estrictamente projection_min_mix_power. Igualdad y valores inferiores se excluyen del cálculo de máscaras, Omega, ESS y QP para **todos** los modelos de la celda. Desbordamiento o valores espectrales no finitos son fallos numéricos, no silencio. Registrar cantidad, causa y ubicación por rama, canal, ventana y banda.

Suspender por cualquier celda no fiable confunde el umbral de observación con el soporte de síntesis. Un pasaje silencioso, un nulo de la STFT o un valle entre armónicos puede activar la guarda en bins que no justifican suspender por sí solos toda la rama. Propuesta para auditoría:

| Celda | Decisión |
| --- | --- |
| Fiable | Calcular las máscaras aprobadas del perfil y aplicar el peso validado de la región. |
| No fiable con coeficiente complejo X exactamente nulo (ambas componentes nulas) | Conservar ese coeficiente del Mix directamente en el espectro de salida. No evaluar cociente, máscara, peso ni coeficiente de retirada: para cualquier máscara admisible, la contribución de esa celda es idéntica. Registrar exact_mix_null y excluirla de V. |
| No fiable con X no nulo | Señalar coeficiente de salida indeterminado y suspender esa rama si no puede completarse. Potencia redondeada a cero no demuestra X=0. Un valle no nulo puede importar por acumulación y solapamiento; no introducir un umbral de insignificancia ni omitirlo sin política aprobada. |

La regla del nulo conserva un dato existente; no importa zero_output ni direct_complex_blend, ni rellena silencios con máscaras o pesos ficticios. Un silencio exacto no bloquea una rama con información en otras regiones. Si toda la rama carece de celdas fiables, registrar no_observations y SUSPENDED: una señal nula por identidad no acredita un consenso. En particular, los valles no nulos bajo el umbral siguen siendo un límite del perfil; admitirlos por aproximación requeriría un presupuesto de error en síntesis y una decisión separada.


### 4.1.1. Conservación explícita de coeficientes no nulos: alternativa pendiente

**Demostrado en el espectro previo a iSTFT.** Para un coeficiente finito X, conservarlo significa copiar Y = X al espectro residual del mismo canal y bin. La diferencia local X − Y es exactamente cero por identidad: en esa celda no se aplica retirada. No se calcula ni se registra una máscara, un peso, un resultado de Omega o una estimación válida del componente retirado. Esto tampoco descarta que ese componente esté presente. Si existiera una máscara de retirada válida m ∈ [0,1], la diferencia frente a la salida hipotética (1−m)X sería mX, de magnitud a lo sumo |X|. Esa cota por celda no limita por sí sola el error temporal o perceptual de muchas celdas después de la síntesis solapada.

**Plausible, pendiente de ratificación y validación.** Una política explícita de conservación podría completar el espectro sin omitir esos coeficientes, sin usar una máscara no fiable y sin cambiar el método en los bins fiables. Antes de habilitarla, habría que verificar la copia sin cambios en el espectro entregado a la iSTFT, documentar por rama, canal, ventana y banda el número, la ubicación y la energía de los bins conservados, y verificar la síntesis con la rejilla, cobertura y recorte previstos. Una futura aceptación debería considerar el efecto acumulado de las celdas conservadas con un criterio explícito para la síntesis; esta revisión no fija ese criterio ni presupone fidelidad al reanalizar la señal sintetizada. Las incidencias deben quedar visibles en el informe, sin contarlas como respaldo de prior ni como estimaciones válidas.

**No garantizado; decisión de v0.2.1.** Copiar X garantiza su conservación antes de la iSTFT, pero no garantiza separación, ausencia de fuga, conservación exacta de cada bin al reanalizar ni irrelevancia audible. Baja potencia no significa contribución prescindible. Hasta ratificar y validar una política de conservación, mantener **SUSPENDED**, sin WAV de esa rama, cuando un coeficiente no nulo no fiable quede sin resolver. Se conserva la regla de los nulos exactos de §4.1; la rama independiente puede continuar.
### 4.2. Soporte estadístico insuficiente

T contiene todas las celdas de ventana/banda/canal y V solo las fiables con el vector completo de máscaras válidas. Mantener la guarda de v0.1: bloque evaluable si |V| ≥ stat_min_valid_cells y la media de P sobre T supera estrictamente stat_min_mean_mix_power. Registrar ambas comprobaciones. Si |V|=0, Omega y ESS quedan no disponibles; los nulos exactos se tratan según §4.1 y nunca generan un evento de prior.

Si |V|>0 pero falla el mínimo o la media, **proponer** prior validado por ID y banda únicamente para V, sin estimar Omega, R_reg, R_diff ni ESS. Deben cumplirse K≥3, piso y masa de pesos, máscaras individuales finitas en [0,1] y validación de la mezcla según §6.2. Registrar uso real y causa insufficient_statistical_support; el respaldo extiende la regla de fallo del QP de v0.3 y se somete a auditoría. La rama solo termina FALLBACK_PRIOR cuando al menos una celda fiable usó el prior, todos los coeficientes están resueltos y la síntesis y salida completas se verificaron. Con celdas sin resolver, marcar SUSPENDED; con fallo de cálculo o síntesis, FAILED. Conservar eventos de respaldo regionales aunque no se publique WAV.

## 5. Omega condicionada, regularización y diagnósticos

Para un bloque evaluable, centrar entre modelos en cada celda: d_i = y_i − media_modelos(y_i)·1. Estimar Omega = Σ_{i∈V} d_i d_iᵀ / |V|. Es el segundo momento empírico de discrepancias **condicionado a proyección fiable**, no una covarianza centrada adicionalmente sobre el tiempo, ni una estimación de todas las celdas de T, ni Sigma_e. El divisor |V| conserva la media sobre la población realmente observada; dividir por |T| contabilizaría implícitamente el resto como discrepancia cero. La guarda común evita que cada par se estime sobre celdas distintas.

La selección por potencia favorece regiones con más energía, puede excluir detalles débiles o cancelaciones y dejar observaciones correlacionadas. La cobertura puede diferir por banda y canal y no implica representatividad ni independencia de errores. Por bloque en report.json registrar |T|, |V|, excluidas por causa (nulo exacto y no nulo), fracción |V|/|T|, media de potencia sobre T, umbrales y estado de soporte; cuando proceda indicar universo condicionado, divisor |V| y alcance por canal. No comparar ESS entre poblaciones como si fueran equivalentes.

    Omega_reg = (1−δ) Omega + δ max(trace(Omega)/K, min_variance_floor) I
                + min_variance_floor I

- **Omega:** discrepancia sin regularizar, singular en dirección 1. Si es exactamente cero en un bloque evaluable, registrar zero_discrepancy_consensus y ESS=0; un bloque sin observaciones no equivale a Omega cero.
- **Omega_reg:** matriz regularizada para construir la correlación. Comprobar simetría, finitud y diagonal positiva; informar su condición 2 como diagnóstico de la escala y el efecto de regularizar. Un número de condición alto aquí no rechaza por sí solo una correlación que pueda construirse de forma segura.
- **R_reg:** normalización de Omega_reg por desviaciones diagonales. Comprobar finitud, simetría y definitud positiva del objetivo regularizado. Aplicar max_cov_cond **solo a la condición 2 de R_reg** como guarda de admisión al QP: si es no finita o supera el límite, usar prior validado. R_reg es la matriz de correlación que entra en el objetivo; su condición no certifica el sistema KKT. El Hessiano 2(R_reg+gamma_prior·I) y los sistemas KKT deben pasar sus propias comprobaciones del solver y del candidato. Respecto de v0.1, Omega_reg deja de ser una segunda puerta; conservar ambos valores diagnósticos e identificar a cuál se aplicó el límite.
- **R_diff:** correlación desde Omega sin regularizar, solo para ESS. Si Omega no nula tiene alguna diagonal ≤ deg_variance_tol, ESS=null con motivo, sin bloquear el QP si R_reg es válida. Conservar por separado ESS válido, ceros y no disponibles; declarar sus universos y denominadores.

**Denominadores.** deg_variance_tol tiene unidades de máscara² y prueba si las varianzas sin regularizar permiten estimar R_diff. No se aplica a Omega_reg ni corrige diagonales. den_eps es una guarda adimensional propuesta de la normalización de correlación: para cada matriz elegible A, usar s=max(diag(A)) finito y positivo; comprobar sqrt(A_kk/s)·sqrt(A_jj/s) > den_eps y dividir A_kj/s por ese denominador. Es la misma correlación en aritmética exacta; no sumar pisos ni cambiar Omega. Si falla para R_reg, prior validado; para R_diff, ESS no disponible. Para la razón ESS, escalar autovalores por el máximo positivo antes de evaluar (Σμ)²/Σμ²: el denominador escalado es ≥1 en aritmética exacta. Solo exigir finitud y denominador positivo ahí, sin otro umbral ni reutilizar den_eps como tolerancia de varianza. Registrar causas de guardas numéricas separadas de la degeneración estadística.

## 6. QP y validación de máscara

### 6.1. Solver y pesos

Minimizar wᵀR_reg w + gamma_prior ||w−π||² con suma 1 y w_k ≥ w_min. Conservar la enumeración determinista de cotas activas de v0.1: ordenar por ID, fijar las activas a w_min, dejar al menos un índice libre y resolver KKT. Si no se completa la búsqueda dentro de max_active_sets o no hay certificado, usar prior acreditado. Entre certificados elegir menor objetivo y desempatar por orden de enumeración.

Para candidato finito, verificar [w_min,1] sin ajustes, abs(sum(w)−1) ≤ sum_tol, μ≥−stationarity_tol, residuo máximo de 2R_reg w+2γ(w−π)+λ1−μ ≤ stationarity_tol y complementariedad máxima |μ_k(w_k−w_min)| ≤ complementarity_tol. Registrar fallos de factibilidad, condición, solver y uso del prior; sin prior válido, suspender. Mantener pesos, representación y decisiones independientes por rama y canal.

### 6.2. Rango físico y redondeo

La condición de masa de §2 admite vectores con suma distinta de 1, incluso si cada componente cumple w_min ≤ πₖ ≤ 1. Estos vectores no pertenecen al simplex exacto. La aceptación del prior no certifica cada mezcla: si la masa representada supera 1 y todas las máscaras fiables valen 1, la suma ponderada supera 1 aunque el prior esté admitido. Conservar los pesos exactos que se aceptaron y validar cada máscara combinada para QP y prior. Una salida genuinamente fuera de [0,1] produce FAILED de la rama, con causa mask_out_of_range, celda, origen de pesos, masa y valor, sin publicación de WAV parcial. No reducir pesos, renormalizar, recortar ni sustituir el prior admitido.

**Tolerancia numérica de comprobación, no de aceptación.** Para separar redondeo de exceso genuino, proponer suma de productos exacta de los números binarios finitos de entrada (o verificación equivalente con cotas que certifiquen el rango) y un único redondeo al formato de máscara. Con verificación por cotas, si el intervalo toca o cruza un límite sin certificarlo, resolver la suma exacta; no aceptar un exceso basado en la anchura del intervalo. Exacto dentro de [0,1] puede redondearse normalmente conservando el rango; exacto fuera se rechaza aunque el redondeo lo oculte. No hace falta una constante adicional de tolerancia de máscara; sum_tol sigue midiendo solo la masa de los pesos. La decisión reportada distingue fallo de rango real de error de cálculo.

## 7. Arquitectura, estados y reporte

1. read_config e inspect_mix comprueban esquema, integridad del Mix, geometría y reconstrucción en su soporte. Un fallo común de ejecución afecta a las ramas dependientes.
2. admit_inputs y resolve_prior acreditan entradas por rama, recalculan K y validan configuración, piso y prior por ID/banda. Precondiciones incumplidas producen SUSPENDED.
3. analyze_stft, partition y extract_masks separan canales y asignan ventanas y bandas; clasifican fiabilidad y nulos exactos antes de calcular máscaras.
4. assess_support decide el universo. estimate_omega, regularize, compute_ess y solve_qp procesan solo bloques evaluables; prior_fallback opera solo sobre máscaras existentes y válidas. ESS no disponible no altera por sí solo los pesos.
5. combine_and_synthesize aplica §6, conserva coeficientes nulos del Mix y verifica que no queden celdas sin resolver. Sintetiza SDV = Mix − estimación instrumental y SDI = Mix − estimación vocal, sin downmix ni posprocesado. Comprobar finitud, dos canales, frecuencia y longitud exacta.
6. write_report intenta escribir report.json aunque falle una rama; la rama viable continúa. Registrar configuración, hashes, admisión, estados, universo condicionado, diagnósticos ESS, condición de ambas matrices, valor de delta, pesos medios y contadores de respaldo con elegibilidad y unidades. Para el mapa de desacuerdo por trama/banda/canal, usar D como media de discrepancias cuadráticas sobre modelos y bins fiables y u_dis = D/(D+tau_unc); registrar denominador, cantidad fiable y null/motivo si no se puede evaluar. Informar residuo Mix − (SDV + SDI) solo si ambas salidas son válidas; no forzar su suma.

| Estado final por rama | Condición |
| --- | --- |
| SUCCESS | Salida íntegra y válida, con observaciones fiables y sin usar prior como respaldo. |
| FALLBACK_PRIOR | Salida íntegra y válida con respaldo efectivo en celdas fiables. No acredita cálculo estadístico en esas regiones. |
| SUSPENDED | Precondición incumplida o coeficientes de salida sin resolver; sin WAV ficticio. |
| FAILED | Fallo de ejecución, rango, síntesis o escritura; sin WAV incompleto presentado como válido. |

Conservar la precedencia propuesta FAILED > SUSPENDED > FALLBACK_PRIOR > SUCCESS cuando concurran incidencias y documentar cada evento.

## 8. Cambios y revisión pendiente
Revisión puntual v0.2.1 sobre [v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3718670952665e1e53e90f9fb2a97ace3f1f425b/auditorias/continuidad/CONTRATO_CONFIGURACION_Y_ARQUITECTURA_C4_1B_V0_2.md): §4.1.1 analiza la copia del coeficiente no nulo y mantiene la suspensión segura; §§2 y 6.2 explicitan el límite superior por componente del prior y su relación con la validación de máscara.

| Observación | Cambio respecto de v0.1 |
| --- | --- |
| 1. Celdas no fiables | Conservar nulos exactos del Mix; suspender solo si queda un coeficiente sin resolver o falta toda observación, además de las precondiciones existentes. |
| 2. Respaldo | Precisar cuándo existe una máscara que se puede ponderar sin Omega y exigir salida íntegra antes de declarar FALLBACK_PRIOR. |
| 3. Omega | Definir población condicionada, sesgo y evidencia del filtro. |
| 4. Condición y denominadores | R_reg gobierna la guarda previa al QP; Omega_reg queda como diagnóstico de condición. Separar tolerancia de varianza y guarda adimensional de división. |
| 5. Máscaras y pesos | Certificar rango sin cambiar pesos, sin recorte y sin aceptar un exceso real cubierto por sum_tol. |

Las concreciones anteriores se someten a auditoría independiente. Siguen pendientes los valores experimentales de pisos, ventanas, bandas, soporte, delta, gamma, condición máxima y tolerancias/presupuesto. No se modifica C4 v0.3, Investigación 4 ni R5. No se implementó ni ejecutó el motor, no se realizaron pruebas ni se procesó audio. **C7: NOT_EXECUTED**.
