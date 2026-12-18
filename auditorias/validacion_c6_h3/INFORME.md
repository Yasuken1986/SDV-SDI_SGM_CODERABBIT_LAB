<!-- coderabbit-ai-generated:v1 -->

# C6-H3 v0.1 — Selección DES y agregación acotada

**Dictamen: PASS_LIMITED**, para máscaras sintéticas ya calculadas y una sola rama por llamada. El segundo pase obtuvo **13 PASS, 0 FAIL, 0 BLOCKED**, sin casos seleccionados sin ejecutar. El primer pase registró 12 PASS y 1 error del arnés, conservado en el [log íntegro](ejecucion.log). El error surgió al pasar un escalar NumPy en la fixture del límite del margen; el segundo pase emplea el `float` nativo equivalente mediante `math.nextafter`. El inventario SHA-256 identifica el código y las pruebas del pase final.

## Base y contrato

- Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`. Base y padre directo: [`464b9644605ae47b39231869a77b9a993d158ce4`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/464b9644605ae47b39231869a77b9a993d158ce4). Rama: `coderabbit/c6-h3-v0-1/a1252bd4`. El commit que contiene este informe identifica la entrega; [SHA256SUMS](SHA256SUMS) identifica la fuente exacta ejecutada sobre la base.
- [Investigación 6 §§2.1, 2.2, 3.2, 5.3 y 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md) rige la topología, las rutas y las guardas. [Investigación 3 §3.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L215) aporta los puntajes de competencia y la transición. Se contrastó el núcleo [C3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7a3e1dcca87bb4e421f71d754569c8506953889c/experimentos/consenso_3/soft_gating.py) y la [decisión de cardinalidad D-11](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/27c0e1a5bee6c16f42e7c325c5814e374958c29c/auditorias/validacion_c3_operativo/M_K_Y_TAU_CONFIG.md): H3 usa margen inclusivo, no Top-M. El piloto C3 suaviza los pesos de todas las guías y no expone sus pasos como API reutilizable con ceros de elegibilidad y proyección. Se reutilizan sus convenciones de centrado y suavizado, sin importarlo.
- Se contrastó el [estimador C2 con sus correcciones](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ee065885894db65807f74a01ed898961e0f65a8f/experimentos/consenso_2/consenso_robusto.py). C2 usa pesos base uniformes, inicialización en mediana y otras reglas para el objetivo y el denominador; invocarlo no ejecutaría H3. Se reutiliza la definición de pérdida Huber y de MAD con piso, sin incorporar la ruta Tukey ni importar módulos de otros consensos. No se repitieron las campañas C2 o C3: sus oráculos no cubren la selección y proyección H3 ni la comparación de su objetivo ponderado.

## Interfaz y reglas

`h3_des_bounded_aggregation` recibe una rama explícita, IDs únicos en orden declarado, un dominio y el dominio declarado de cada guía. Las máscaras tienen forma `(K, 2, T, F)`, son reales en `[0,1]`, y la rama requiere `K >= 3` aunque el soporte de un bin pueda tener uno o dos elementos. Se admiten `soft_mask_proj` y `soft_mask_mag` por separado. Los puntajes finitos tienen forma `(K, 2, T, B)` y corresponden a los **logits totales DES** ya calculados en el mismo orden L/R, de tramas y de guías: `log(prior) + beta_des * score` de I3. El prototipo no deriva puntajes ni autentica la procedencia de la rejilla o de las guías.

- Parámetros explícitos: `margin_comp >= 0`, `0 <= lambda_t < 1`, bordes crecientes en coordenadas de bin que cubren todas las posiciones y dejan al menos un bin por banda, y núcleo frecuencial impar no negativo con centro positivo. Los escalares de configuración son `int` o `float` nativos, finitos. El suavizado es EMA causal; no comparte estado entre llamadas ni canales.
- Selección por `S >= max(S) − margin_comp` y softmax centrado solo de las guías elegibles. Se rechaza una selección cuyo peso instantáneo positivo no sea representable. La transición aplica filtro truncado y renormalizado, EMA e interpolación lineal entre centros con extensión en los extremos. La banda propietaria es cerrada a izquierda y abierta a derecha, salvo el extremo final incluido.
- En cada bin se anulan los pesos externos al conjunto **actual** de la banda propietaria. Si la masa restante es positiva, se renormaliza; con masa cero se usan los pesos instantáneos de esa banda y se registra el respaldo. La proyección nunca realimenta la EMA. El soporte efectivo se determina por peso proyectado positivo.
- La ruta lineal y la inicialización `des_weighted_mean` comparten una reducción en orden explícito. En binary64 se divide la suma ponderada por la masa representada del soporte para evaluar la misma media convexa sin recortar. `linear_within_des` siempre usa esa media; `huber_within_des` también la usa si el soporte tiene como máximo dos modelos.
- Huber requiere `huber_delta`, `min_scale_floor`, `max_iters`, `conv_tol` y `den_eps`, todos positivos (el número de iteraciones es entero). No hay valores de calibración por defecto. Se congela el soporte, el vector base y la escala `max(1.4826 * MAD, min_scale_floor)` por bin. Cada iteración usa `p * min(1, delta / max(residuo_normalizado, den_eps))` y exige denominador finito y estrictamente mayor que `den_eps`. Si una contribución IRLS positiva se pierde por subdesbordamiento, se retiene la inicialización, sin descartar silenciosamente una guía. La candidata se acepta solo si permanece en `[0,1]` y su objetivo finito es estrictamente menor que el de la inicialización. El empate y el empeoramiento retienen esa inicialización. Una mejora al agotar iteraciones puede aceptarse, manteniendo `irls_non_converged`. La terminación por tolerancia es un estado del iterado y no prueba que se aceptara la candidata.
- Salida: matriz `(2,T,F)` y diagnóstico serializable por rama, canal, trama, banda y bin. Distingue conjunto instantáneo, soporte efectivo y pesos base, respaldo en proyección, ruta, escala, iteraciones, terminación, objetivos y causa de respaldo. Una entrada incompatible se rechaza mediante `ValueError` sin devolver resultado.

## Evidencia sintética

Entorno: Ubuntu 26.04.1, Linux 6.18.67 x86_64, glibc 2.43, Python 3.14.4, NumPy 2.5.5. Sin servicios, audio ni modelos. Comando desde la raíz del repositorio con el intérprete de ese entorno:

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-s08-venv/bin/python -m unittest -v experimentos.consenso_6.tests.test_h3
```

| Caso focalizado | Resultado final | Evidencia |
| --- | --- | --- |
| Margen, empate de puntajes y determinismo | PASS | Inclusión en el límite exacto y exclusión con su predecesor binary64. |
| Transición, propiedad de bins y soporte | PASS | Filtro de borde, interpolación, EMA sin realimentación, pesos externos cero y prueba interna de masa cero en proyección. |
| Soporte de uno o dos | PASS | Media exacta esperada, sin invocar Huber. |
| Huber con tres pesos no uniformes | PASS | Coincide con el óptimo analítico de la fixture y mejora estrictamente el objetivo. |
| MAD cero | PASS | Escala igual al piso solicitado. |
| Denominador insuficiente o no finito | PASS | Masa insuficiente por datos ordinarios; estado no finito por inyección en prueba. Motivos distintos. |
| Candidata no finita | PASS | Inyección interna; salida igual a la media lineal y registro de agotamiento al fallar en la última iteración. |
| Empate y objetivo peor | PASS | Empate natural; objetivo peor por inyección en prueba para aislar la guarda. Ambos retienen la inicialización. |
| Agotamiento | PASS | Acepta una mejora estricta sin declarar convergencia. |
| Configuración y datos incompatibles | PASS | Rechaza dominios, pasos, esquemas y valores prohibidos; admite ambas familias de máscaras por separado. |
| Independencia L/R | PASS | Perturbar cada canal por separado deja intactos el otro canal y su diagnóstico; las entradas no mutan. |
| Independencia SDV/SDI y reproducibilidad | PASS | Cambiar de rama no altera la primera; matriz y JSON reproducidos exactamente. |
| Protección contra doble supresión | PASS | Dos etapas; una contribución minoritaria sigue influyendo. Tukey, mediana dura y Wiener no son opciones de ejecución. |

## Límites y pendientes

| Estado | Alcance |
| --- | --- |
| PASS_LIMITED | Prototipo sintético para las dos representaciones de máscaras reales probadas. |
| NOT_EXECUTED | Ruta `complex_stft`, mediana geométrica/piso relativo de escala, variante comparativa `subset_median_inv2` y EMA bidireccional: fuera de esta entrega. |
| NOT_EXECUTED | Derivación de puntajes desde Mix, acreditación de entradas, síntesis, métricas acústicas y ablación E3. El diagnóstico sintético no sustituye el reporte integral de I6 §6.3. |
| NOT_EXECUTED | WAV, modelos externos, MVSEP, evaluación auditiva y C7. |

La auditoría independiente debe confirmar el alcance del piloto y revisar las rutas aún no cubiertas antes de cualquier ampliación. Estos resultados no acreditan superioridad, calibración, aprobación ni integración.
