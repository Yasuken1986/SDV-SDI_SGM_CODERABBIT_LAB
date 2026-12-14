<!-- coderabbit-ai-generated:v1 -->

DISEÑO OPERATIVO DEL CONSENSO 4 (C4) — v0.2

Proyecto: SDV-SDI_SGM
Investigación de origen: Investigación 4 — Consensos estadísticos y probabilísticos
Estado: Borrador corregido para revisión independiente de Cris
Alcance: Diseño documental. Sin implementación, pruebas ni procesamiento de audio.

---

1. Identidad y objetivo

C4 traduce la Investigación 4 a una estructura operativa capaz de estudiar la redundancia estadística entre estimaciones, regularizar sus pesos y distinguir entre información observable sin referencia limpia e información que solo puede obtenerse mediante calibración externa.

Su objetivo no es seleccionar automáticamente el modelo que parece más fiable, sino construir una combinación estadística controlada que:

- reduzca la influencia repetida de estimaciones altamente redundantes;
- evite pesos negativos y extrapolaciones no admitidas;
- conserve una contribución mínima de las entradas acreditadas cuando la configuración lo exija;
- identifique las regiones de mayor desacuerdo para dirigir la evaluación posterior;
- mantenga explícitos los límites de identificabilidad y de interpretación perceptual.

C4 no presupone que la reducción de redundancia produzca una separación musical mejor que C1, C2 o C3.

2. Autoridad y jerarquía contractual

Se aplicará la siguiente jerarquía:

1. Investigación 4 oficial, aprobada documentalmente.
2. Reglas invariantes del proyecto y contratos heredados de Investigaciones 1, 2 y 3.
3. Decisiones documentales ya aprobadas para C1, C2 y C3, únicamente cuando sean aplicables.
4. Esta ficha C4, una vez revisada y aprobada.
5. Propuestas de implementación posteriores.

Una propuesta de esta ficha no podrá modificar los documentos de investigación aprobados.

**Trazabilidad de v0.2.** Parte del adjunto íntegro C4 v0.1 (SHA-256 `62e1fc6a51b68042a9c36dcd5da03404cad9f774b2bdf80822e3fbd0f38949db`) y aplica la [revisión independiente](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/00c78df79f36b8900fc237da4a416f5a218362c6/auditorias/continuidad/REVISION_DISENO_OPERATIVO_C4_V0_1.md). El adjunto de continuidad tiene SHA-256 `3cfc859b26215a44499d9e578913c5cd58aaeedebaa91261ae41cfa817458fdf`. I1–I4 se consultan en `9025a4e951763216c53e8af00cd30da59b5886ac`; CR-01.2, C1, C2 v0.4 y C3 v0.2 en `3b11d63b35cde3fa33298c28a8673815e3eaa919`, `bd183d395b3188996bfe26d973bbd09b277bd558`, `3d5b8847e55817c302f82bae2dbb89c3f7846b6c` y `60b967e28b6e42237c09b274943320843c0d13e4`, solo como antecedentes de dependencias. Véase la [matriz de correcciones](MATRIZ_CORRECCIONES_C4_V0_2.md).

3. Principios invariables

1. "branch_sdv" y "branch_sdi" son independientes.
2. Cada rama deriva su estimación desde el Mix Original.
3. No se exige "SDV + SDI = Mix".
4. Los canales L y R se procesan independientemente.
5. No se permite downmix mono ni intercambio de muestras entre canales.
6. No se interpreta desacuerdo como error real demostrado.
7. No se interpreta "ESS_diff" como independencia de errores respecto a una referencia limpia.
8. Una minoría estadística puede conservar información musical legítima.
9. Ninguna métrica estadística sustituye la evaluación auditiva.
10. No se aplicará normalización, ganancia, EQ, limitación, dither ni otro postprocesado no autorizado.

4. Arquitectura dual

C4 tendrá dos instancias separadas:

4.1 Rama instrumental — "branch_sdv"

Entradas: estimaciones instrumentales acreditadas.

Salida de consenso:

"S_inst_hat"

Derivación:

"SDV = Mix Original - S_inst_hat"

4.2 Rama vocal — "branch_sdi"

Entradas: estimaciones vocales acreditadas.

Salida de consenso:

"S_voc_hat"

Derivación:

"SDI = Mix Original - S_voc_hat"

Cada rama mantiene sus propios:

- modelos y stems;
- cardinalidad K;
- matriz de discrepancias o covarianza calibrada;
- prior y pesos;
- modo estadístico;
- parámetros;
- ventanas y subbandas;
- fallbacks;
- métricas y trazabilidad.

No se obliga a que ambas ramas utilicen el mismo método estadístico.

5. Modos estadísticos

C4 distingue dos modos que no deben mezclarse conceptualmente.

5.1 Modo calibrado — "offline_calibrated_sigma"

Requiere un conjunto de calibración independiente con referencias limpias.

Puede disponer de:

- matriz de covarianza de errores "Sigma_e";
- pesos calibrados por rama y subbanda;
- parámetros externos de fiabilidad;
- datos disjuntos para Bayesian Predictive Stacking.

Cardinalidad mínima contractual: "K >= 2".

La calibración debe identificar el conjunto de modelos, sus versiones, stems, configuración, dominio y correspondencia con las entradas de inferencia. No se permite aplicar una matriz calibrada a un conjunto diferente sin justificar y registrar esa correspondencia.

La partición de calibración debe evitar fuga entre canciones completas. Un conjunto no representativo puede degradar el resultado ante cambios de género, mezcla, reverberación o distribución acústica.

Propuesta de Cris: no activar este modo como ruta operativa inicial mientras no exista un conjunto de calibración acreditado, disjunto y representativo. La falta de ese conjunto no se resolverá inventando una matriz de covarianza.

5.2 Modo ciego — "blind_per_window"

No dispone de stems limpios de referencia.

Analiza las diferencias entre las estimaciones y construye una matriz observable de discrepancias centradas:

"Omega_c(m,b)"

Esta matriz permite estudiar redundancia y desacuerdo relativo, pero no identifica el error común de todos los modelos.

Cardinalidad mínima contractual: "K >= 3".

Se recomienda "K >= 4" para disponer de mayor capacidad de diagnóstico, pero no se transforma esa recomendación en un mínimo obligatorio.

Si una rama no dispone de tres entradas acreditadas, se suspende el consenso ciego. I4 §6.1 contempla una degradación determinista al prior al que remite; esa alternativa queda condicionada a que se resuelva el referente y exista un prior válido y acreditado para las entradas admitidas. La degradación no ejecuta ni valida el método estadístico ciego (véanse §§13–14).

6. Matriz de métodos candidatos

| Método | Función en C4 | Tratamiento propuesto |
| --- | --- | --- |
| 1A — Shrinkage GLS + Simplex calibrado | Combinar usando covarianza de errores medida con referencia limpia | Condicional al modo calibrado |
| 1B — Anti-redundancia ciega | Descontar votos repetidos mediante correlación de discrepancias | Candidato principal de C4 |
| 2A — Prior Bayesiano externo | Actualización conjugada con prior independiente de la observación | Condicional; no disponible por defecto |
| 2B — Regularización hacia prior | Encoger determinísticamente hacia "prior_weights" | Candidato complementario; no denominarlo actualización Bayesiana |
| 2C — Bayesian Predictive Stacking | Optimizar pesos predictivos con calibración disjunta | Condicional al modo calibrado |
| 3A — EM compuesto acotado | Estimar latente y varianzas bajo verosimilitud compuesta | Candidato experimental de mayor complejidad |
| 3B — Reponderación iterativa regularizada | Variante heurística con piso híbrido | No es EM; mantener separada de 3A |
| 4 — Three-Cornered Hat | Diagnóstico secundario de varianzas | No utilizar como estimador principal |
| 5 — Wiener posterior | Atenuación adicional según incertidumbre/dispersión | Exploratorio; fuera de la ruta base |

La matriz no declara ganadores. Cada método conserva las condiciones, riesgos y limitaciones de la Investigación 4.

7. Ruta candidata principal: Método 1B

7.1 Fundamento

En modo ciego no existe una matriz de errores reales "Sigma_e" porque no se dispone de la fuente limpia.

Por tanto, C4 no utilizará la diagonal de "Omega" como si representara la varianza real de error de cada modelo.

La ruta 1B utiliza la estructura de correlación de las diferencias centradas para estimar redundancia relativa. La finalidad es evitar que varias estimaciones casi duplicadas acumulen votos como si aportaran información independiente.

7.2 Matriz de discrepancias

Para cada rama, canal, ventana y subbanda:

- calcular el centroide de las K estimaciones;
- centrar cada estimación respecto al centroide;
- acumular la matriz empírica de diferencias;
- registrar su singularidad estructural;
- regularizarla antes de construir la matriz de correlación.

La Investigación 4 define:

"Omega_reg = (1 - delta_lw) * Omega + delta_lw * max(v_bar, sigma_min²) * I + sigma_min² * I"

Los parámetros "delta_lw" y "sigma_min²" permanecen sujetos a calibración.

`Omega` es la matriz de discrepancias centradas sin regularizar, estructuralmente singular porque anula el vector de unos. `Omega_reg` se normaliza por sus desviaciones diagonales para obtener `R_reg`, con diagonal unitaria, para ponderar en 1B. Ninguna de estas matrices es `Sigma_e`, la covarianza de errores obtenida con referencias limpias.

Para `ESS_diff` se emplea `R_diff`, la correlación derivada de **Omega sin regularizar**, cuando la menor diagonal de Omega supera estrictamente `sigma_deg²`. La razón de participación espectral definida en [I4 §3.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L169-L197) queda en [1, K−1] en ese caso y mide diversidad de discrepancias, sin acreditar independencia de los errores reales. Si Omega=0, registrar `zero_discrepancy_consensus` y ESS=0. Si Omega no es nula pero su diagonal incumple la precondición, no calcular un ESS válido con esa fórmula; su tratamiento diagnóstico definitivo sigue abierto (§16).

7.3 Optimización de pesos

La formulación candidata es:

"w* = argmin [wᵀ R_reg w + gamma_prior * ||w - pi||²]"

Sujeto a:

- suma de pesos igual a uno;
- pesos no negativos;
- cota de piso `w_k ≥ w_min`; la discrepancia sobre si el piso puede ser cero queda abierta (§20), sin autorizar su desactivación en 1B;
- factibilidad del simplex;
- matriz regularizada válida;
- solución finita y estable.

`pi` denota el prior de pesos mencionado por I4 como `prior_weights`. I1 §6.2 define `weighting_scheme` y `weights`, pero no define esa clave ni una equivalencia contractual general. El referente, la forma y la correspondencia con los identificadores de entrada siguen abiertos en D-12. No se importan automáticamente los priors de I2 o I3. El fallback requiere un prior válido y acreditado (§14).

"gamma_prior" y "w_min" no reciben valores empíricos arbitrarios en esta fase.

7.4 Interpretación permitida

La salida permite afirmar que el método ponderó estimaciones según su redundancia relativa observada y el prior declarado.

No permite afirmar:

- que se identificó el modelo más exacto;
- que se midió la varianza real de error;
- que el modelo minoritario es correcto;
- que se detectó un sesgo compartido;
- que la combinación es perceptualmente superior.

8. Método 1A — Ruta calibrada

La variante 1A utilizará "Sigma_e" obtenida sobre referencias limpias y un conjunto de calibración independiente.

La optimización aplica shrinkage y restricción al simplex:

"w* = argmin [wᵀ Sigma_e_shrunk w + gamma_prior * ||w - pi||²]"

Sujeto a:

- "sum(w) = 1";
- "w_k >= w_min";
- matriz simétrica definida positiva;
- correspondencia de modelos acreditada;
- parámetros calibrados y versionados.

No se sustituirá "Sigma_e" por una covarianza entre estimaciones sin referencia.

Si el conjunto calibrado no corresponde a las entradas reales, el modo queda rechazado o suspendido según la causa. No se reutilizará silenciosamente una matriz incompatible.

9. Métodos probabilísticos y tratamientos complementarios

9.1 Método 2A — Prior externo

Solo se permite cuando el prior es independiente de la observación puntual utilizada en la verosimilitud.

No se permite utilizar "piᵀy" como prior externo sobre esa misma observación y presentar el resultado como actualización Bayesiana conjugada. La media y la varianza posterior se rigen por [I4 §3.3, variante 2A](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L222-L229), con prior externo independiente y la verosimilitud allí descrita.

**Compatibilidad pendiente.** La independencia del prior no garantiza una máscara en [0,1] ni que el posterior sea una combinación convexa de los modelos observados. Por ejemplo, si la estimación de la observación es 0,2 y la media externa es 2, a iguales precisiones agregadas el posterior es 1,1. El dominio aplicable y el tratamiento de esta tensión entre §2.2 y §3.3 de I4 requieren decisión documental. No se prescribe recorte, pseudo-peso ni fórmula alternativa.

9.2 Método 2B — Encogimiento determinista

El encogimiento hacia "pi" puede ser útil como regularización, pero debe describirse como optimización/regularización determinista.

No se le atribuirá una varianza posterior conjugada ni una interpretación Bayesiana que la formulación no sustenta.

[I4 §3.3, variante 2B](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L230-L253) define el objetivo escalar `f(theta)` y el cuadrático en pesos `J(w)`. Para `Sigma_mod` definida positiva, `q = 1ᵀ Sigma_mod⁻¹ 1` y `beta = lambda_reg / (lambda_reg + q)`, el minimizador inducido es `(1−beta) w_GLS_unc + beta pi`. Los dos objetivos inducen el mismo minimizador sin las cotas de desigualdad, sin implicar igualdad de los valores objetivo. En `J(w)`, el término de regularización usa la métrica `Sigma_mod` con factor `lambda_reg/q`, diferente de la penalización euclídea `gamma_prior` de 1A/1B.

Comprobar la factibilidad del minimizador **regularizado**, con suma unitaria y `w_k ≥ w_min`. La igualdad con el piso es factible y el candidato sigue siendo óptimo si cumple todas las cotas. Si alguna se incumple, resolver el QP restringido de `J(w)` mediante sus condiciones KKT. Una proyección seguida de interpolación puede ser factible sin ser el óptimo de ese QP.

9.3 Método 2C — Predictive Stacking

Se mantiene como opción calibrada y offline.

Requiere datos de calibración disjuntos, validación por canciones y una regla de puntuación declarada.

No se activa en modo ciego por falta de datos.

9.4 Método 3A — EM compuesto acotado

Se mantiene como candidato diferenciado con mínimo específico **K≥3**, incluso si el mínimo general de otro modo es menor. Se aplican las ecuaciones completas del [modelo y E-step](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L265-L274) y [M-step y alcance](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md#L275-L281) de I4 §3.3, con la convención indicada allí para la normal circular compleja.

- Por ventana y subbanda, fijar antes de iterar los pesos compuestos `a_k = (1 + suma sobre j≠k de max(0, rho_diff_kj))⁻¹`, derivados de `Omega_reg` según I4; `0 < a_k ≤ 1`. No recalcularlos durante las iteraciones.
- El prior del latente es normal y externo a la observación, o se usa el límite plano de precisión nula en inferencia ciega. Los priors de varianza son gamma inversa con `alpha0 > 0` y `beta0 > 0`; las varianzas quedan acotadas por `0 < sigma_min² < sigma_max² < ∞`.
- El E-step conserva la media y la varianza posterior `v_i`. En el M-step se incluye `v_i` junto al residuo cuadrático en la actualización de cada varianza, con el peso muestral acumulado `a_k N`; aplicar las cotas de varianza según I4.
- Conservar el límite de iteraciones y la tolerancia de parada. Registrar no convergencia si se agota el límite sin satisfacer la condición de parada; aplicar las condiciones de §14. Los valores pendientes no se fijan aquí.

En el límite ciego de 3A, los pesos compuestos positivos y la cota superior finita de varianza preservan un aporte positivo. En 3B, el piso híbrido con mezcla positiva hacia un prior válido con componentes positivas preserva el aporte bajo esas condiciones. Estas salvaguardas propias no se trasladan a otros métodos. La verosimilitud compuesta no identifica el sesgo común ni garantiza el óptimo global, independencia de errores o calidad auditiva.

9.5 Método 3B — Reponderación iterativa

Se documenta como heurística distinta de EM.

No hereda garantías de ascenso monótono de verosimilitud ni se presentará como EM formal.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ebd4136639302458cfe2a2254d29b6a318d87e7d2efffcf049e3abc0f5400cbf -->

Debe tener un máximo fijo de iteraciones. Ante no estabilización, el fallback determinista al prior queda sujeto a su validez y acreditación, según §14.

<!-- /coderabbit-ai-generated:v1 -->

9.6 Método 4 — Three-Cornered Hat

Uso exclusivamente diagnóstico.

En K=3 solo identifica varianzas individuales bajo las hipótesis de ausencia de correlación neta, estacionariedad y muestreo suficiente.

Con correlaciones cruzadas desconocidas, el problema queda subdeterminado.

NNLS para K>=4 no recupera por sí solo las varianzas reales cuando existen términos cruzados. La positividad numérica no demuestra identificabilidad.

9.7 Método 5 — Wiener posterior

Se mantiene exploratorio y separado de las combinaciones convexas.

"G_wiener < 1" modifica la energía de salida respecto a la envolvente convexa de las estimaciones.

Existe riesgo de atenuar reverberación, aire, sibilancias y transitorios. No se incorpora a la ruta principal ni se activa por defecto.

10. Representación y dominio

La Investigación 4 admite:

- "mask_stft": "projected_real" o "magnitude_ratio";
- "complex_stft": pesos reales convexos;
- "waveform": banda completa "B=1", restringida a variantes sin atenuación Wiener ni conmutación abrupta.

La selección definitiva del dominio y de la representación debe respetar la matriz de compatibilidad que se consolide transversalmente con Investigación 5.

Propuesta de Cris: mantener el dominio como decisión abierta en C4 v0.1. No fijar una representación antes de verificar que todas las entradas de cada rama sean compatibles.

En ningún dominio se permite mezclar los canales L/R.

11. Ventanas, subbandas y estabilidad temporal

C4 podrá estimar pesos por ventana y subbanda, pero los cambios abruptos pueden producir bombeo, fluctuaciones tímbricas o artefactos.

Se registrarán:

- esquema de subbandas;
- duración de ventana;
- método de suavizado;
- dirección causal o bidireccional;
- orden de aplicación;
- parámetros y procedencia de la configuración.

No se fijan valores de "T_win_sec", número de bandas ni tolerancias de variación en esta fase.

El suavizado causal o bidireccional entre ventanas adyacentes es **opcional**. Si se utiliza, se aplica después de estimar los pesos por ventana y antes de proyectarlos a bins (I4 §4, riesgo 5, y §6.2). Sus parámetros y condiciones de continuidad siguen pendientes. No se permitirá una modificación silenciosa de las señales originales.

12. Contrato de entradas y acreditación

C4 hereda los controles aplicables de Investigaciones 1, 2 y 3:

- "sample_rate";
- dos canales L/R exactos;
- longitud N;
- muestras finitas, sin NaN ni Inf, y control de silencio digital completo inesperado;
- SHA-256;
- "target_scope";
- identidad del Mix de origen;
- "source_mix_sha256";
- "declared_offset_samples == 0";
- "declared_trim_samples == 0";
- "known_residual_lag_samples == 0";
- acreditación de polaridad nominal coherente (I3 §6.1, `declared_polarity_inverted == false`);
- ausencia de alineación, desplazamiento o inversión automáticos.

La prohibición de invertir automáticamente una señal no acredita su polaridad. NCC solo se usa como diagnóstico auxiliar: una correlación baja o negativa nunca provoca un rechazo automático. Rechazar con motivo la entrada con acreditación insuficiente o contradictoria, muestras inválidas o silencio digital completo inesperado; bloquear la rama afectada si no conserva las precondiciones (§§13–14).

Cada entrada debe conservar ID único, modelo, versión, stem, configuración, rama, canal, dominio y procedencia.

Las entradas no acreditadas no se incorporan a K.

13. Cardinalidad y suspensión

- Modo calibrado: "K >= 2".
- Modo ciego: "K >= 3".
- "K >= 4": recomendación de mayor capacidad diagnóstica, no requisito universal.
- "K = 2" en modo ciego: no ejecutar métodos que exigen K>=3.
- "K = 1": no existe consenso estadístico entre modelos.
- "K = 0": rama sin entradas; no fabricar pesos ni resultados.

La suspensión de una rama no debe provocar que se fabrique una salida de consenso. Se registrará el motivo y el estado correspondiente conforme al contrato de publicación y a las reglas heredadas.

La política de estados y artefactos para ramas suspendidas, degradadas y fallos comunes queda abierta (CR-01.2 D-10). No se traslada la política de publicación del piloto C3 ni se atribuye a I4 una regla no especificada.

14. Fallbacks y estados

| Situación | Tratamiento |
| --- | --- |
| Entrada inválida, incompatible o no finita, o sin acreditación | Rechazar la entrada con causa y volver a comprobar la cardinalidad admitida. Una configuración inválida bloquea el alcance afectado. Estos son fallos de admisión o configuración. |
| Optimización o iteración fallida sobre entradas válidas | Documentar la causa, por ejemplo no convergencia, matriz inválida, condición excesiva, resultado no finito o solución no factible. Aplicar el respaldo determinista de I4 §6.3 solo si el prior es válido y está acreditado para las entradas admitidas. Registrar `stat_fallback_to_prior` cuando se aplique e `iter_non_converged` cuando corresponda. |
| Falta de prior válido y acreditado cuando se necesita respaldo | No ejecutar ni afirmar el respaldo. Suspender la operación afectada con motivo documentado, sin presentar una salida de consenso válida. |
| K por debajo del mínimo ciego | Suspender el consenso ciego. Una eventual degradación documentada requiere resolver D-12 y acreditar el prior; se distingue del cálculo estadístico. No se crean pesos con K=0 ni se califica K=1 como consenso. |

Se conservan las salvaguardas específicas de I4: `3ch_negative_estimate_fallback` (sujeto a la disponibilidad del prior cuando se aplique el respaldo), `3ch_floor_clamped` y `zero_discrepancy_consensus`. Distinguir las causas en los diagnósticos. Un respaldo aplicado no convierte un resultado no convergente en una estimación estadística válida.

15. Parámetros y estado de calibración

Se registrarán, según el método seleccionado:

- "stat_mode";
- "calibration_source";
- "band_scheme";
- "analysis_window";
- "shrinkage_mode";
- "shrinkage_delta";
- "min_variance_floor";
- "max_variance_ceiling";
- "deg_variance_tol";
- "min_model_weight";
- "prior_shrinkage_gamma";
- "reg_lambda";
- "prior_weights";
- "external_prior_mean";
- "external_prior_var";
- "max_iters";
- "conv_tol";
- "inv_gamma_alpha0";
- "inv_gamma_beta0";
- "iter_weight_floor_mix";
- "wiener_gain_floor";
- "wiener_over_sub";
- "mix_energy_floor";
- "max_cov_cond";
- "den_eps";
- "sum_tol".

Los campos condicionales solo se exigen cuando el método correspondiente está activo.

Los parámetros pendientes de D1–D3 se marcan "PENDING_CALIBRATION". No se asignarán valores definitivos por intuición.

16. Salidas y trazabilidad

Salidas previstas:

- "SDV.wav";
- "SDI.wav";
- "report.json";
- manifiesto de entradas;
- configuración efectiva;
- procedencia y hashes;
- diagnóstico de residuos.

El reporte debe distinguir rama, canal, ventana, subbanda y método.

Métricas y contadores:

- `ESS_diff` promedio y mínimo sobre celdas no degeneradas elegibles de §7.2, conforme al rango [1, K−1] de I4 §6.4. Los ceros por Omega=0 se registran por separado y se excluyen de esos dos resúmenes, que quedan indisponibles si no hay celdas elegibles.
- Tasa de `zero_discrepancy_consensus`, separada de promedio y mínimo. Registrar el conteo de Omega=0 y el universo utilizado; el denominador definitivo de la tasa y el tratamiento de diagonales degeneradas con Omega no nula quedan pendientes donde I4 no los determine.
- "ESS_err", solo cuando exista calibración de errores válida;
- número de condición;
- intensidad de shrinkage;
- mapa de desacuerdo "u_dis";
- pesos promedio por modelo y subbanda;
- entropía de pesos;
- distancia a pesos uniformes;
- variación temporal de pesos;
- fallbacks;
- iteraciones y convergencia;
- residuo diagnóstico.

Cada métrica debe indicar unidad, ámbito, denominador, método de cálculo y motivo de indisponibilidad.

El residuo no se utiliza como objetivo para imponer "SDV + SDI = Mix".

17. Evaluación futura

Las líneas base obligatorias son:

- C1 / Investigación 1: media aritmética;
- C2 / Investigación 2: mediana y Huber IRLS;
- C3 / Investigación 3: Soft Gating adaptativo.

Experimentos previstos por la Investigación 4:

D1 — Redundancia: K=4, tres modelos altamente correlacionados y uno diverso; comparar media, mediana/Huber, Método 1B y Métodos 3A/3B. Examinar "ESS_diff" y preservar detalles minoritarios.

D2 — Calibrado frente a ciego: particiones por canciones sin fuga; comparar media, GLS sin regularizar, GLS con shrinkage y simplex, BMA y Predictive Stacking.

D3 — Wiener: comparar combinaciones convexas frente a atenuación Wiener, con especial atención a reverberación vocal y pasajes densos.

Criterios auditivos prioritarios:

1. no destruir detalles minoritarios;
2. no apagar colas de reverberación, aire, sibilancias ni ataques;
3. evitar bombeo y artefactos espectrales;
4. conservar la coherencia estéreo.

Estos experimentos son un plan futuro, no una autorización de ejecución.

18. Riesgos y limitaciones

1. Sesgo común inobservable en modo ciego.
2. Correlación de errores no identificable solo mediante discrepancias centradas.
3. Destrucción de detalles minoritarios por consenso mayoritario.
4. Inestabilidad por inversión de matrices mal condicionadas.
5. Sobreajuste y cambio de dominio en calibración.
6. Diferencia entre optimalidad cuadrática y calidad perceptual.
7. Pérdida de fase o extrapolación si se permiten pesos negativos.
8. Bombeo por cambios temporales de pesos.
9. Sobrecoste de EM y métodos iterativos.
10. Atenuación de detalles suaves por Wiener.

19. Decisiones abiertas y propuestas de Cris

| ID | Asunto | Estado en v0.2 |
| --- | --- | --- |
| C4-D01 | Método 1B como ruta principal candidata | Propuesta de Cris |
| C4-D02 | Disponibilidad real de calibración independiente | Pendiente |
| C4-D03 | Método 3A como alternativa experimental | Pendiente |
| C4-D04 | Método 3B separado de EM | Exigencia conceptual de I4 |
| C4-D05 | Método 4 solo diagnóstico | Propuesta coherente con I4 |
| C4-D06 | Método 5 fuera de la ruta base | Propuesta de Cris |
| C4-D07 | Dominio y representación | Pendiente de compatibilidad con I5 |
| C4-D08 | Subbandas y ventanas | Pendiente de diseño |
| C4-D09 | Valores de regularización y pisos | Pendiente de D1–D3 |
| C4-D10 | Referente de `prior_weights` de I4 a I1 (D-12) | Pendiente de resolución documental |
| C4-D11 | Política de "w_min" | Pendiente de resolver inconsistencia documental |
| C4-D12 | Esquema de manifiesto y reporte | Pendiente de consolidación global |

20. Observaciones que requieren resolución documental

1. I4 §3.4 exige `w_min > 0` como salvaguarda anti-descarte; §4, riesgo 1, escribe `w_k ≥ w_min ≥ 0`; §6.2 admite `w_min ∈ [0,1/K]`. D-09 sigue abierta. No se elige valor ni se da por autorizada la desactivación en 1B.
2. D-12 sigue abierta: I1 no define `prior_weights`. La degradación al prior referida por I4 exige resolver la correspondencia contractual y disponer de un prior válido y acreditado.
3. Debe distinguirse "Omega" (discrepancia centrada), "Omega_reg" (regularización) y "Sigma_e" (covarianza de errores medida con referencia limpia).
4. El modo ciego no puede utilizar "Sigma_e" como si se hubiera medido.
5. Las condiciones de los métodos 2A, 2C y 3A deben conservar su dependencia de datos externos, priors y supuestos específicos.
6. La ficha no establece modelos, stems ni cantidades definitivas para las ramas. Eso se resolverá en la matriz maestra después de las seis fichas y de la verificación transversal de I5.

21. Estado y límites de aprobación

La versión v0.2 se entrega a Cris para revisión independiente. La aprobación corresponde al propietario.

Una revisión favorable no implica aprobación del usuario. Una aprobación documental posterior no autoriza:

- implementación;
- modificación de motores;
- pruebas sintéticas;
- pruebas de estrés o regresión;
- uso de MVSEP o ejecución de separaciones;
- procesamiento de audio real;
- evaluación auditiva;
- ejecución o aprobación de C7.

Todo lo anterior permanece "NOT_EXECUTED" hasta autorización expresa y específica.

Fin del Diseño Operativo C4 v0.1.
