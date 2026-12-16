<!-- coderabbit-ai-generated:v1 -->

# C4-1B — contrato de configuración y arquitectura v0.1

**Estado:** especificación propuesta para revisión. Base: [C4 v0.3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/76e1cef604d20cc00d31b068eda9c41306a03b11/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_4_V0_3.md), [Investigación 4 §§3 y 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md), [I1 §2.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L81-L100) y [matriz R5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/0b1ab1024e967f3866716c33ad9bca91fc21cdbd/auditorias/continuidad/MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md). Las reglas identificadas como propuestas concretan v0.3 sin alterar documentos aprobados. Las decisiones de §8 requieren ratificación antes de implementar la parte correspondiente.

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
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:7d36e7df3d624635661d7680d9f46cb7d4f5b1ce5996470b409edc39a4e51ccf -->

    max_cov_cond, sum_tol, den_eps: <positivos>
    stft_roundtrip_tol, tau_unc: <positivos>

<!-- /coderabbit-ai-generated:v1 -->
    qp: {max_active_sets: <entero>, stationarity_tol: <positivo>,
         complementarity_tol: <positivo>}

El bloque es ilustrativo, no un JSON ejecutable ni una API existente. Una representación por rama y votación: projected_real principal y magnitude_ratio alternativa; no mezclar representaciones dentro de la rama. No se usa suavizado de pesos. Claves desconocidas, tipos incompatibles (incluidos booleanos como números), nulos, no finitos y parámetros condicionales del perfil incorrecto se rechazan. No hay defaults numéricos, salvo el prior uniforme explícitamente aprobado.

## 2. Clasificación y validación

Presencia y calibración son ejes distintos: un parámetro puede ser obligatorio y pendiente de calibración.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:18aca7287275b8cc79fc406fb75b154041a4d8b20d063bf3cb57b274b1a7779b -->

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
| prior_weights | Opcional | Omitido: 1/K por ID admitido y banda. Explícito: mapa por identidad de modelo acreditada, única y sin IDs faltantes o sobrantes; valores escalares para todas las bandas o vectores de B valores por ID, sin mezclar formas. Cada valor finito y ≥ w_min; abs(suma−1) ≤ sum_tol por banda. Sin corrección, renormalización ni sustitución silenciosa. |
| shrinkage_delta | Obligatorio | Finito, 0 < δ ≤ 1 para fixed_delta. δ=1 es válido pero R_reg=I y se pierde información de redundancia. Pendiente de calibración. |
| min_variance_floor | Obligatorio | σ_min² finito > 0, en unidades de máscara al cuadrado (adimensional); igual en diagonales de cada ventana/banda/canal de una configuración de rama. Pendiente de calibración. |
| deg_variance_tol | Obligatorio | σ_deg² finito > 0, en unidades de la diagonal de Omega. ESS solo se evalúa cuando el mínimo diagonal es estrictamente mayor. No sustituye el piso de Omega_reg. Pendiente de calibración. |
| gamma_prior | Obligatorio | Finito ≥ 0; adimensional en el objetivo de correlación y pesos. Pendiente de calibración. |
| max_cov_cond | Obligatorio | Finito ≥ 1 y adimensional. Propuesta: condición 2 tanto de Omega_reg como de R_reg; si alguna supera estrictamente el límite o no es finita, usar prior acreditado y registrar causa. Igualdad admitida. Pendiente de calibración. |
| sum_tol | Obligatorio | Finito, 0 < sum_tol < 1; abs(suma−1) ≤ sum_tol para prior, QP y pesos aplicados. No autoriza normalización. Pendiente de calibración. |
| den_eps | Obligatorio | Finito, 0 < den_eps < 1, adimensional en este perfil de máscaras. Guarda propuesta de denominadores de correlación y ESS (§5), no se suma a ellos ni sustituye epsilon de proyección. I4 §6.2 lo lista; su uso exacto y valor aquí son propuestas pendientes de aprobación/calibración. |

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:b456b4d17dc7ee11ee2650968a273006aaa317a6a4cd4d2f5a4bb94528a65103 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:b502f56cc0b4f3890457d6506785801b9cad689a1024b575cdaa7cf39a87c196 -->

| Parámetro | Categoría | Validación y unidad |
| --- | --- | --- |
| stft_roundtrip_tol | Obligatorio | Finito > 0 en amplitud temporal. Comparar por canal el máximo absoluto de iSTFT(STFT(Mix))−Mix sobre N muestras, antes de cuantizar; si supera el umbral o es no finito, rechazar la configuración de STFT. Valor pendiente de decisión y calibración; la prueba no establece consistencia de STFT modificada. |
| tau_unc | Obligatorio | Finito > 0, unidades de máscara², para el mapa de desacuerdo de I4 §3.2; no es den_eps. Valor pendiente de calibración. |
| qp | Obligatorio | max_active_sets entero ≥ 1; stationarity_tol y complementarity_tol finitos > 0, adimensionales. sum_tol verifica la igualdad; límites w_min y 1 se comprueban sin recorte. Valores pendientes de calibración. |

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

Derivados después de admitir: K, IDs en orden explícito del manifiesto, B, bins rFFT, número de tramas y ventanas, número de celdas y prior uniforme si se omite. No inferir identidad por posición. Registrar parámetros y valores derivados efectivos por rama.

## 3. Admisión

Validar estructura antes de procesar. Comprobar Mix legible, SHA-256, frecuencia, N, estéreo y finitud. Por entrada comprobar identidad de modelo única, SHA-256, formato, frecuencia, N, dos canales, finitud, target_scope homogéneo y source_mix_sha256 coincidente; acreditar offset/trim/latencia residual cero y polaridad nominal coherente. No desplazar, invertir ni remuestrear. NCC es solo diagnóstico, sin rechazo automático por correlación baja. Rechazar entrada con motivo, recalcular K y suspender la rama si K < 3. Validar prior y piso respecto a los modelos admitidos; no reasignar ni renormalizar tras rechazos.

## 4. Baja energía: dos decisiones distintas

### 4.1. Celda sin proyección fiable

Antes de cualquier cociente evaluar P=|X_c(t,f)|². Una celda es fiable si P es finita y P > projection_min_mix_power; igualdad y valores inferiores son no fiables. El mismo conjunto fiable aplica a todos los modelos de ese canal/celda. Epsilon positivo no vuelve fiable la celda. No finitud o desbordamiento es error numérico FAILED, no silencio.

Calcular solo para celdas fiables la máscara I1 del perfil elegido y verificar finitud y rango [0,1]. Excluir no fiables de Omega, ESS y QP; registrar rama, canal, ventana, banda, umbral, cantidad y motivo. No crear máscaras, ceros o pesos artificiales.

**Propuesta pendiente de aprobación:** si alguna celda del soporte de salida no es fiable, SUSPENDED para esa rama, sin WAV ficticio; la otra rama puede continuar si cumple sus precondiciones. Puede suspender señales con ceros o valles legítimos y no declara invalidez acústica. Un prior no puede combinar máscaras inexistentes. I5 §6.3 contempla zero_output o direct_complex_blend para cocientes de su perfil; no imponerlos aquí sin decisión, pues el encargo prohíbe inventar ceros y la segunda opción cambia de representación.

### 4.2. Ventana/banda con soporte insuficiente

Sea V el conjunto de celdas fiables y T todas las celdas de la ventana/banda/canal. Es evaluable solo si |V| ≥ stat_min_valid_cells y suma(P_i para i en T)/|T| > stat_min_mean_mix_power. Igualdad es insuficiente. La media usa también valles de T; una suma no finita es FAILED.

Si |V|=0, no hay Omega, ESS ni combinación: registrar no_valid_cells y suspender bajo §4.1. Si 0 < |V| pero falla el mínimo o la media, no calcular Omega ni ESS; registrar insufficient_statistical_support con T y V. **Propuesta pendiente de aprobación:** usar prior validado únicamente en celdas fiables, registrar FALLBACK_PRIOR y no afirmar éxito estadístico. Si hay alguna celda no fiable, bajo §4.1 la rama termina SUSPENDED sin WAV, aunque conserve en informe el evento de prior. Si todas son fiables, ese respaldo permite completar la rama como FALLBACK_PRIOR. Es una extensión preventiva al respaldo por QP de v0.3, no una regla ya aprobada.

Si la ventana es evaluable, calcular Omega sobre V dividiendo por |V|. Es una adaptación explícita del divisor de I4 al filtro de fiabilidad y requiere aprobación. Para Omega exactamente cero registrar zero_discrepancy_consensus y ESS=0. Si Omega no es cero y alguna diagonal es ≤ deg_variance_tol, ESS=null con motivo degenerate_diagonal. No sustituir casi cero por cero ni bloquear el QP solo por ESS no disponible si R_reg es válida.

## 5. Matrices y denominadores

Por cada celda fiable i, d_i = y_i − mean_k(y_i)·1; Omega = Σ_i d_i d_iᵀ / |V|. Omega es singular en dirección 1 y mide discrepancias; no es Sigma_e ni revela error común frente a fuente limpia. Regularizar exactamente:

    Omega_reg = (1−δ) Omega + δ max(trace(Omega)/K, min_variance_floor) I
                + min_variance_floor I

Comprobar matrices finitas y diagonal positiva. R_reg[k,j] = Omega_reg[k,j] / (sqrt(Omega_reg[k,k]) sqrt(Omega_reg[j,j])). Si el denominador no es finito o ≤ den_eps, registrar invalid_regularized_denominator y usar prior validado en la región; no añadir epsilon al denominador. R_reg alimenta el QP.

ESS se calcula de R_diff construida desde Omega sin regularizar, únicamente con diagonales estrictamente mayores a deg_variance_tol. Ante denominador de correlación no finito o ≤ den_eps, ESS=null con motivo. Su razón es (sum μ)²/sum μ²: con denominador no finito o ≤ den_eps, ESS=null. Separar conteos de ESS válido, cero y no disponible; registrar el universo de la tasa. ESS_diff mide diversidad de discrepancia, no independencia real de errores.

## 6. Solver y pesos

Minimizar wᵀ R_reg w + gamma_prior ||w−π||² con suma 1 y w_k ≥ w_min. <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:6757c424c04cf4a42dd1e8b74c830f73fad40ae672bc2d84931638bf5fb5e159 -->

Propuesta determinista para K pequeño: enumerar conjuntos de cotas activas en orden lexicográfico de IDs admitidos; fijar w_min en índices activos y resolver el sistema KKT para índices libres, con al menos uno libre. Limitar la búsqueda a max_active_sets; si el presupuesto no permite completar la enumeración, aplicar FALLBACK_PRIOR, nunca aceptar una solución parcial.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:11cd101ad181ee8db02cce0b3c9a0b2d7c911341db23eaecdbafa8e6868bacec -->

Para candidato finito comprobar abs(sum(w)−1) ≤ sum_tol, w_k ∈ [w_min,1] sin ajuste, multiplicadores de cotas ≥ −stationarity_tol, máximo residuo de estacionariedad ≤ stationarity_tol y máximo |μ_k(w_k−w_min)| ≤ complementarity_tol. La convención es L = wᵀR_reg w + γ||w−π||² + λ(sum(w)−1) − Σμ_k(w_k−w_min); el residuo es 2R_reg w + 2γ(w−π) + λ1 − μ. Buscar todos los conjuntos dentro del presupuesto y elegir entre los certificados el de menor objetivo, con desempate por orden de enumeración. Si el presupuesto no alcanza para completar la enumeración, usar prior aunque exista un candidato parcial. Matriz inválida, condición excesiva, fallo, presupuesto agotado o ausencia de candidato certificado usan prior acreditado con causa; sin prior válido se suspende. Registrar tolerancias, convergencia, causa y alcance.

<!-- /coderabbit-ai-generated:v1 -->

Un prior explícito puede sumar distinto de 1 pero quedar dentro de sum_tol sin renormalización, tal como admite v0.3. Entonces la mezcla de máscaras válidas podría superar 1. Propuesta: verificar máscara combinada finita y en [0,1] sin recorte; si falla, FAILED de rama con causa y valor. Hace falta decisión si se exige una salida válida para todos los priors admitidos dentro de tolerancia; no debilitar el contrato ni ajustar valores silenciosamente.

## 7. Arquitectura y estados

1. read_config valida esquema y valores; errores de configuración de rama -> SUSPENDED. inspect_mix comprueba Mix y rejilla; lectura o cálculo común fallido -> FAILED para ramas dependientes.
2. admit_inputs acredita y rechaza entradas con causa; resolve_prior obtiene K, verifica piso y prior por identidad y banda. K < 3 o configuración inválida -> SUSPENDED sin WAV.
3. analyze_stft calcula cada canal por separado; partition asigna cada trama a una ventana y cada bin a una banda. extract_masks aplica §4.1; no se extraen cocientes inválidos.
4. assess_support aplica §4.2; estimate_omega, regularize y compute_ess aplican §5; solve_qp o prior_fallback aplican §6. Ningún estado o decisión se comparte entre canales o ramas.
5. combine_and_synthesize combina pesos efectivos y máscaras fiables, verifica límites y sintetiza desde el Mix. SDV = Mix − estimación instrumental; SDI = Mix − estimación vocal. No downmix ni obligación SDV + SDI = Mix.
6. write_report registra configuración y valores derivados, hashes, IDs, aceptaciones/rechazos, estado y causa, proyección no fiable, soporte total/fiable, ESS y motivo, condiciones, pesos, KKT y fallback por rama/canal/ventana/banda. Unidad y denominador por métrica; null y motivo si no disponible. El residuo Mix − (SDV + SDI) se informa solo si ambas salidas existen.
7. SUCCESS requiere cálculo y salida completos sin respaldo; FALLBACK_PRIOR requiere salida completa con al menos un respaldo válido y no es éxito estadístico; SUSPENDED es precondición incumplida sin WAV ficticio; FAILED es fallo de ejecución sin WAV incompleto presentado como válido. Generar report.json siempre que sea técnicamente posible y permitir continuación de la rama viable. **Propuesta de precedencia:** FAILED > SUSPENDED > FALLBACK_PRIOR > SUCCESS, conservando cada incidencia.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:45899cce704163dab6227804570934a37a8a5eb7f04faa70f6f0fa2278813ee8 -->

### 7.1. Mapa de desacuerdo y resúmenes

En cada trama/banda/canal, para cada celda fiable calcular la media entre modelos y D = media de (y_k − media)² sobre modelos y bins fiables de esa trama/banda. Informar u_dis = D / (D + tau_unc) según I4 §3.2. Si no hay bins fiables o el cálculo no es finito, registrar null, motivo y conteo; no crear cero. El resumen de ESS válido usa solo valores calculados con R_diff; ceros exactos y celdas degeneradas se registran por separado, como exige v0.3. Registrar condiciones medias de Omega_reg, delta efectivo, pesos medios por modelo/banda y stat_fallback_to_prior, con denominadores y elegibilidad. Otros contadores de métodos no implementados deben figurar como no aplicables, no como ejecutados.

## 8. Decisiones y riesgos

<!-- /coderabbit-ai-generated:v1 -->

**Concreciones técnicas del borrador:** rangos y categorías, segmentación, bandas, ESS no disponible sin bloqueo automático del QP, guardas separadas, solución KKT y reporte. No asumir NOLA por elegir Hann: verificar cobertura efectiva. Sus nuevos nombres y algoritmos son propuestas de implementación para revisión.

**Aprobación pendiente:** suspensión por cualquier celda no fiable; respaldo por soporte estadístico insuficiente; cálculo de Omega sobre V; precedencia de estados; política ante máscara final fuera de rango con prior aceptado por tolerancia; guardas den_eps y condición en ambas matrices. Ninguna autoriza rellenar silenciosamente datos ausentes.

**Calibración pendiente:** pisos espectrales y de varianza, w_min, ventana y bandas, mínimos estadísticos, δ, γ, condición máxima, tolerancias y presupuesto QP. Todos se declaran explícitamente. El prior uniforme y el rango de w_min sí proceden de v0.3.

El filtrado altera la población estadística; un mínimo de celdas no garantiza representatividad; el error común es inobservable; δ=1 elimina descuento de correlación; el solver exponencial puede agotar el presupuesto; una máscara variable puede generar STFT inconsistente sin demostrar defecto WOLA. La comprobación sintética futura no acreditará calidad perceptual. No se implementó ni ejecutó el motor, no se realizaron pruebas ni se procesó audio. **C7: NOT_EXECUTED**.
