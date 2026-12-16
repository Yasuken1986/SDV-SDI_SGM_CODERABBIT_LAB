<!-- coderabbit-ai-generated:v1 -->

# C4 v0.3 — ficha operativa del método 1B

**Estado:** cierre documental del perfil inicial de anti-redundancia ciega. Incorpora las decisiones aprobadas por la dirección técnica y el propietario en el encargo v0.3. No constituye una implementación ni una calibración.

Fuentes: [C4 v0.2, §§7, 10–16 y 19–20](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/51af39a747d7b8aa48ae64caf4eea6cb70ac9b68/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_4_V0_2.md), [Investigación 4, §§2–3 y 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md), [matriz R5, §§C–D](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/0b1ab1024e967f3866716c33ad9bca91fc21cdbd/auditorias/continuidad/MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md) y [CR-01.2, §6](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md#L86-L104). D-09, D-10 y D-12 se nombran según CR-01.2.

## 1. Alcance y admisión

- Único método del primer script: **1B**, identificado por la pareja `stat_mode: cov_gls_simplex` y `calibration_source: blind_per_window` de I4 §6.2. La mención de `cov_anti_redundancy` en §6.1 describe la ruta ciega; esta ficha no registra un alias.
- Dominio `mask_stft`. El perfil principal usa `projected_real` (máscara suave proyectada en I5); `magnitude_ratio` es un perfil alternativo separado. Cada votación usa una única representación, una rejilla STFT común y máscaras acotadas a [0,1]. La correspondencia con I5 no vuelve equivalentes las dos representaciones.
- Admitir por rama solo las entradas acreditadas según I4 §6.1 y v0.2 §12: frecuencia idéntica al Mix, longitud exacta, dos canales, finitud, integridad SHA-256, `target_scope` homogéneo, `source_mix_sha256` coincidente y acreditación de alineación y polaridad. No corregir el audio; NCC es únicamente diagnóstico. La alternativa de sesión sin hash de I3 no se adopta en este perfil.
- `K` es el número de modelos admitidos en la rama tras los rechazos. **K ≥ 3** para 1B; K ≥ 4 sigue siendo recomendación diagnóstica. Por debajo del mínimo, suspender 1B sin producir un WAV de consenso. Resolver pesos y salidas por separado para SDV/SDI y L/R.
- Fuera del primer script: 1A, familia 2 (2A, 2B y 2C), 3A, 3B, 3CH y Wiener. C7 permanece `NOT_EXECUTED`.

## 2. Trazabilidad de las decisiones

| Decisión | Resuelta para C4-1B v0.3 | Relación con las fuentes |
| --- | --- | --- |
| **D-09 · Piso** | `min_model_weight` (`w_min`) obligatorio por rama, finito y estrictamente entre 0 y 1/K. Sin valor numérico por defecto. | I4 §3.4 exige un piso positivo; §6.2 deja los extremos 0 y 1/K en el rango general. Este perfil usa el interior: 0 elimina la salvaguarda y 1/K fuerza pesos uniformes. R5 conserva la discrepancia de las fuentes. |
| **D-10 · Estados** | `SUCCESS`, `FALLBACK_PRIOR`, `SUSPENDED` o `FAILED` por rama. Informe cuando sea técnicamente posible y continuidad de ramas viables. | I4 §6.3 aporta la suspensión y el respaldo; §6.4 define las salidas normales. La política de fallo parcial y su vocabulario son decisiones operativas v0.3. |
| **D-12 · Prior** | Uniforme por defecto sobre los modelos admitidos; prior explícito opcional identificado por modelo y validado contra el piso. | I4 §6.2 declara π(b), pero la remisión de §6.1 a I1 carece de un campo general equivalente en I1. El prior v0.3 es propio de 1B; no se traduce automáticamente desde `weights` ni autoriza degradación con K < 3. |

Este cierre se limita al perfil inicial. I4 y R5 conservan su texto y alcance: la decisión local no zanja para otros perfiles la nomenclatura de modos, la discrepancia general del piso ni la equivalencia entre los esquemas de prior de I1 e I4.

## 3. Configuración del prior y del piso

1. Comprobar la cardinalidad y la factibilidad del piso con el **K admitido**. Un piso ausente, no finito o fuera del intervalo suspende la rama por precondición; no se sustituye.
2. Si se omite `prior_weights`, construir πₖ = 1/K para los modelos admitidos en cada banda. Si se declara, identificar cada peso por la clave de modelo acreditada en el manifiesto, con correspondencia uno a uno entre modelos admitidos y componentes de π(b). Rechazar identificaciones faltantes, ambiguas o sobrantes. Un vector fijo por modelo puede aplicarse a todas las bandas; si se declara por banda, validar cada vector.
3. Cada componente explícito debe ser numérico, finito, no negativo y cumplir πₖ ≥ `w_min`. La masa debe satisfacer `abs(sum(π) - 1) <= sum_tol`, con la tolerancia operativa indicada en la configuración. Rechazar un prior explícito inválido: no corregirlo mediante recorte, renormalización, redistribución ni sustitución uniforme. Registrar origen y correspondencia efectiva del prior. Los pesos optimizados siguen siendo independientes por canal y rama.

## 4. Cálculo, guardas y diagnóstico

- En cada ventana y banda activa, centrar los vectores de máscaras respecto al promedio **entre modelos** por celda. Si `d` es ese vector centrado, `Omega = sum(d dᵀ)/N`, con N igual al número de celdas incluidas. Es una matriz de discrepancias, singular en la dirección del vector de unos. El modo común queda inobservable; ni la discrepancia ni su diagonal permiten estimar `Sigma_e`, la covarianza de errores respecto a referencias limpias.
- Aplicar la regularización de I4 §3.2: `Omega_reg = (1−δ)·Omega + δ·max(trace(Omega)/K, σ_min²)·I + σ_min²·I`. Normalizar `Omega_reg` por sus desviaciones diagonales para obtener `R_reg`. Resolver el QP de I4 §3.3: minimizar `wᵀ R_reg w + gamma_prior · ||w − π||²`, con suma unitaria y `w_k ≥ w_min`. Verificar el resultado y los pesos finales por bin: finitud, rango [`w_min`, 1] y suma dentro de `sum_tol`. Recortar y renormalizar una solución sin restricciones no sustituye al QP.
- Calcular `ESS_diff` con `R_diff`, que normaliza la **Omega no regularizada**, solo cuando la menor diagonal supera estrictamente `σ_deg²`. En celdas válidas, ESS mide diversidad de discrepancias y pertenece a [1, K−1]. Con `Omega = 0`, conservar el caso especial `zero_discrepancy_consensus` con ESS = 0. Con `Omega ≠ 0` y diagonal degenerada, registrar ESS no disponible (`null`) y su motivo. Separar esos casos de la media y el mínimo de las celdas evaluables; informar los conteos y el universo utilizado. No construir un ESS sustituto a partir de `R_reg`. La indisponibilidad de ESS no impide ponderar si `R_reg` y el QP son válidos.
- El plan del primer script debe declarar ventana, bandas, mapeo a bins, guardas de energía para la proyección y para las ventanas estadísticas, regularización y tolerancias del solver. No hay valores calibrados en v0.3. Para acotar la implementación se recomienda `fixed_delta` explícito y omitir el suavizado opcional; esta recomendación no fija valores ni eleva a requisito la propuesta previa de baja energía.

## 5. Estados y salida

| Estado | Cuándo se aplica | Artefacto de la rama |
| --- | --- | --- |
| `SUCCESS` | Se completó el cálculo estadístico y la síntesis, sin usar respaldo del optimizador. | Su WAV válido. |
| `FALLBACK_PRIOR` | El cálculo del optimizador no está disponible en una región con entradas válidas (p. ej., condición excesiva o solución no finita/no factible) y se usó el prior validado en la región afectada. Si la rama se completa con uno o más respaldos, su estado es este, aunque otras regiones sí hayan usado el QP. | Su WAV válido, con motivo, alcance y conteo `stat_fallback_to_prior`. No se contabiliza como éxito estadístico. |
| `SUSPENDED` | Falla una precondición de rama, incluido K insuficiente o configuración inválida. | Informe con motivo; sin WAV ficticio. |
| `FAILED` | Error de ejecución que impide completar la rama o un fallo común que impide procesarla. Registrar la etapa y la causa; si falla la escritura del informe, comunicarlo por el canal de error disponible. | Sin WAV parcial presentado como válido. |

Generar `report.json` siempre que sea técnicamente posible, incluidos los fallos comunes. Una rama viable continúa por separado si el fallo de la otra no afecta sus propias precondiciones ni los recursos comunes. Para cada rama, registrar entradas aceptadas y rechazadas, configuración y hashes, estado y motivo, pesos, condición, encogimiento, desacuerdo, ESS y respaldos por canal, con la granularidad de ventana/banda pertinente.

La rama instrumental produce `SDV.wav` y la vocal `SDI.wav`. En cada canal, combinar las máscaras con los pesos efectivos, estimar el objetivo con la fase del Mix y sustraerlo del Mix Original. Conservar longitud y estéreo, sin postprocesado. Si ambas salidas existen, reportar `Mix − (SDV + SDI)` como diagnóstico, sin forzar la suma. Si falta una salida, el diagnóstico combinado queda no disponible.

**Límite del cierre:** quedan por documentar los parámetros provisionales del primer script, incluido el tratamiento concreto de baja energía, y su futura calibración. No se implementó el motor ni se ejecutaron pruebas de audio.
