<!-- coderabbit-ai-generated:v1 -->

# Contrato de integración sintética C1 / mask_stft / projected_real v0.1

**Estado:** propuesta documental para auditoría de Cris y aprobación del propietario. Complementa la Vía A congelada. Cubre únicamente la segunda referencia aritmética C1, Core-4 (cuatro guías por rama), con canales L/R independientes y pesos uniformes compartidos. No establece equivalencia ni una vía ganadora. Base de publicación: HEAD verificado de `coderabbit/c1-integracion-avg-wave-v0-1/a1252bd4`, `cc66535a4c57a746e85f520b4f222d5ef534c008`. Árbol inicial limpio.

## 1. Fuentes y alcance

- [Investigación 1 oficial, §§2.2, 3.2, 6 y 8.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md) y [restricciones de C1-CR02](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/bd183d395b3188996bfe26d973bbd09b277bd558/auditorias/continuidad/CR_02_1_FICHA_TECNICA_INVESTIGACION_1.md): raíces contractuales.
- Diseño operativo adjunto `CR01_DISENO_OPERATIVO_CONSENSO_1_v0.1.md`, §§6.2–6.3 y D9/D13; SHA-256 `234d1027ea97b0998e0dd524e2e665d0a44fbee52f69f2a8f84c6b7de8140d3e`. Los candidatos del diseño conservan su condición de propuesta.
- [Matriz Maestra v0.1.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/6bc7b15ae6ccc5dd7e2f4e070e229088e394fccd/auditorias/continuidad/MATRIZ_MAESTRA_INTEGRACION_C1_C6_V0_1.md), [contrato avg_wave v0.1](CONTRATO_INTEGRACION_SINTETICA_C1_AVG_WAVE_V0_1.md), [expediente Core-4](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/814cc5ab3957c981843ec3d0de9b194721e25a89/experimentos/consenso_1/README.md) y [motor vigente](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/cc66535a4c57a746e85f520b4f222d5ef534c008/experimentos/consenso_1/consenso.py): alcance de integración y comportamiento existente.

## 2. Fórmula y dirección de ramas

Para cada canal c ∈ {L,R}, trama t, bin f y guía k de la rama, X es la STFT del Mix Original y Sₖ es la STFT de la guía, sobre la misma rejilla. Se recorta **cada máscara** antes de promediar, en el orden del manifiesto:

```text
M_proj[k,c,t,f]    = clip(Re(S_k[c,t,f] × conj(X[c,t,f])) / (|X[c,t,f]|² + ε), 0, 1)
M_consensus[c,t,f] = (1/4) × Σ_{k=1..4} M_proj[k,c,t,f]

branch_sdv: SDV[c] = iSTFT((1 − M_inst_consensus[c]) × X[c])
branch_sdi: SDI[c] = iSTFT((1 − M_voc_consensus[c])  × X[c])
```

SDV retira el consenso de las cuatro guías **instrumentales**; SDI retira el de las cuatro **vocales**. Comparten el Mix y los pesos 1/4; no comparten máscaras ni estados de cálculo. Cada canal conserva sus muestras, fase de referencia y máscara propias, sin downmix. No se impone que los dos consensos ni las dos salidas sean complementarios.

A diferencia de `avg_wave`, que resta la media de las ondas de las guías, esta vía aplica una máscara real al espectro del Mix y sintetiza el residual. La fase propia de cada estimación no se preserva en ese residual.

## 3. STFT, iSTFT y configuración

- **Requisito:** por rama, misma rejilla de análisis para Mix y cuatro guías y tratamiento simétrico de L/R. Declarar ventana de análisis y síntesis, FFT, hop, padding y recorte. La integración no elige valores implícitos.
- **Implementado:** `fusion_domain: mask_stft`, `mask_extraction_mode: projected_real`, `weighting_scheme: arithmetic`, `epsilon` finito y positivo, y `stft_params` con `n_fft`, `hop_length`, `analysis_window`, `synthesis_window`, `center_padding: zero`. FFT y hop son enteros positivos y el hop divide la FFT. Ventanas admitidas: `hann`, `sqrt_hann` y ambas variantes `_periodic`. El motor rellena **n_fft ceros por lado**, toma todas las tramas completas desde el índice cero, usa `rfft/irfft` y recorta a los N frames originales.
- **Guardas implementadas:** sobre el producto de ventanas, solapamiento periódico positivo (NOLA), suma constante dentro de la guarda de redondeo del motor (`eps_float64 × n_fft × max(solapamiento)` para COLA) y cobertura positiva en todo el recorte. La suma solapada de síntesis se divide por la masa local. Se exige longitud exacta y finitud.
- **Reconstrucción del Mix sin máscara:** por canal, el motor registra RMS relativo (norma del error sobre norma del Mix) y pico del error normalizado por el pico del Mix. Guardas **existentes en el motor**, no tolerancias nuevas: `1e-6` y `1e-5`, respectivamente; para canal nulo exige reconstrucción nula. Esta comprobación no acredita consistencia del residual enmascarado.
- **Consistencia espectral:** una máscara variable puede producir un espectro fuera de la imagen de la STFT. La iSTFT con reconstrucción solapada entrega una onda; al volver a analizarla se obtiene su espectro realizable, que puede diferir del espectro enmascarado. No se presupone proyección ortogonal para cualquier par de ventanas. El motor no mide ese desajuste ni se propone un umbral de bloqueo en este documento.
- **Pendiente:** `4096/1024` es candidato, no valor universal. Falta comprobar la pareja de ventanas, cobertura, bordes y reconstrucción para el perfil que se elija, incluso en longitudes cortas y no múltiplos del hop. Las guardas actuales se documentan como comportamiento del motor; cualquier reparametrización o tolerancia nueva requiere justificación y aprobación.

## 4. Riesgos y controles

| Tema | Comportamiento y límite |
| --- | --- |
| Denominador, escala y baja energía | ε es un piso **aditivo en unidades de potencia** de los coeficientes de esa STFT, no un umbral en amplitud ni una detección de energía. Cambiar ventana, escala de muestras o convención FFT afecta su interpretación. Si ε domina, sesga la estimación hacia cero para numerador fijo; si es muy pequeño, relaciones extremas pueden saturar. Para X=0 y coeficientes finitos, máscara y residual del bin son cero. No hay compuerta adicional ni un valor calibrado de ε; un archivo totalmente nulo se rechaza antes, pero un canal o bin nulo es admisible. |
| Cuadratura y clipping | Para X≠0 se descarta la componente ortogonal a la fase de X. La parte real negativa se recorta a 0 y una relación >1 a 1. Esto limita el peso de retiro por bin y pierde información de amplitud/fase; no garantiza que la estimación sea el stem real. El clipping de máscaras no autoriza clipping de muestras WAV. |
| Bordes y truncamiento | Padding, grilla, ventanas y recorte incorrectos alteran cobertura y transitorios. Verificar soportes cortos, extremos y resto del hop con oráculos; no recortar guías para hacer coincidir N. |
| Acumulación, finitud y precisión | Entrada `(N,2)` float64, FFT compleja y acumulación en doble precisión con el motor actual. Mantener orden de guías y suma solapada; float32 cambia redondeo, rango y posibles saturaciones y no es una sustitución validada. El motor valida configuración, muestras y salida; no registra ni comprueba explícitamente cada cociente previo al clipping. Si un intermedio no finito pudiera quedar oculto por el clipping, la política de diagnóstico/rechazo debe acordarse antes de cerrar esa cobertura. No se prescribe cambiar el algoritmo. |
| Cuantización | Se conserva el subtipo y la geometría del Mix. FLOAT verifica rango de float32 antes de convertir; PCM_16/24 redondea al código entero y lo valida. Comparar con oráculos que distingan el resultado float64 y la codificación. Si se excede rango se bloquea, sin dither, clipping correctivo, ganancia ni normalización. |

## 5. Admisión, trazabilidad y preparación

**Heredado de avg_wave:** reutilizar cargador y expediente Core-4 sin suprimir controles. WAV estéreo y subtipo PCM_16, PCM_24 o FLOAT admitido; frecuencia, frames y duración compatibles con el Mix; finitud, silencio digital total inesperado, identidad y SHA-256 verificados; duplicados por ID/hash controlados; rama, rol, modelo y stem correspondientes. SDV usa `other`, `other`, `instrumental`, `instrum` en el orden de modelos del expediente; SDI usa `vocals` de los cuatro. Mantener evidencia de solicitud, respuesta, descarga y revisión externa de procedencia y continuidad temporal. Cuando ambas ramas pasan admisión individual, cotejar por modelo los cuatro trabajos y sus configuraciones. No inferir alineación acústica, polaridad o autenticación del proveedor solo por hashes o historiales. Sin remuestreo, cambios automáticos de fase/polaridad ni procesamiento tonal.

**Específico STFT:** se reutilizan `Transform`, `render_branch`, validación de parámetros, reconstrucción y `encode`; no hace falta reescribir DSP. Reutilizar `render` en modo general: la opción congelada `--core4-avg-wave` excluye esta vía. Una futura frontera sintética debe fijar Core-4 y esta variante sin alterar las guardas comunes ni la otra referencia.

`report.json` conserva configuración y hash, Mix, manifiestos, IDs, procedencia, pesos, variante, estados/motivos y hashes de WAV; añade geometría STFT y métricas de reconstrucción por canal donde corresponda. Un bloqueo local puede conservar el WAV de la rama válida (`PASS_LIMITED`), pero el global queda `BLOCKED`; con ambas salidas válidas, global `PASS_LIMITED`. `NOT_EXECUTED` distingue validaciones no hechas. Un fallo inesperado del escritor no garantiza reporte parcial. El residuo `Mix − (SDV + SDI)` se informa sobre muestras exportadas por RMS y pico L/R si existen ambas salidas y es nulo en el reporte si falta alguna; su valor no es criterio de aceptación.

**Pendientes antes de habilitar la integración:** perfil sintético explícito (pareja de ventanas, FFT/hop/padding y ε con escala documentada), campaña de fronteras y trazabilidad de intermedios según riesgo, y revisión del contrato de entrada de la futura capa. No hay tolerancias propuestas adicionales. D-12 / `prior_weights` sigue abierto; los pesos de este piloto son aritméticos. Esto no reabre la evidencia previa ni autoriza implementación o ejecución nueva.

## 6. Casos previstos — todos NOT_EXECUTED

Diseño sintético futuro: material determinista, procedencia simulada coherente y un único defecto deliberado por subcaso negativo. Los oráculos espectrales por bin se contrastan con DFT directa o cálculo analítico y síntesis de referencia con el mismo soporte; los oráculos de WAV consideran el subtipo. Valores de fixture no son parámetros operativos.

| Caso | Subcasos / entrada prevista | Oráculo |
| --- | --- | --- |
| B01 Reconstrucción | Mix sin modificación, L/R distintos; canal nulo con el otro activo | N frames; métricas por canal dentro de las guardas existentes y nulo exacto donde corresponda. |
| B02 COLA/NOLA | Par válido; solapamiento nulo; solapamiento positivo no constante; cobertura de borde | Aceptación solo si pasan las guardas; motivo de bloqueo identificable. Calcular la suma del producto de ventanas por clase de hop y en el recorte. |
| B03 Estéreo y dirección | Guías instrumentales y vocales distintas y asimétricas L/R; perturbar solo L de una guía instrumental | SDV aplica solo las guías instrumentales; SDI solo vocales; SDV-R y SDI permanecen intactos. |
| B04 Máscara analítica y cuadratura | Con X=1 y ε=1, guías por bin S=1, i, −1, 4 | Máscaras 1/2, 0, 0 y 1; media 3/8 y espectro residual 5X/8 en ese bin. Verificar recorte individual antes de la media. |
| B05 Energía, silencio y ε | X=0; X≠0 muy pequeño con S=aX; archivo nulo; ε ausente, cero, negativo, no finito y positivo extremo | Bin nulo produce 0; máscara colineal sigue `clip(a·|X|²/(|X|²+ε))`; archivo nulo y ε inválido bloquean; documentar toda condición no finita previa al clipping en extremos. |
| B06 Bordes y consistencia | Impulsos al inicio/final, N<n_fft y N no múltiplo de hop; máscara variable | Convención de padding y recorte sin desplazamiento, N frames y coincidencia con síntesis independiente. Medir diferencia al reanalizar el espectro modificado, sin imponer umbral nuevo. |
| B07 Finitud y exportación | NaN/Inf de entrada y, por separado, salida no finita o fuera del rango codificable; casos válidos PCM_16/24/FLOAT | Guardas bloquean sin WAV reparado; para casos válidos verificar cabecera, cuantización y hash de la salida. |
| B08 Residuo | Dos salidas válidas no complementarias | Pico y RMS calculados desde WAV por canal; residuo no nulo sin bloqueo. |
| B09 Parcial y común | Configuración STFT inválida en una rama; Mix inválido o colisión común | En fallo local se conserva la rama válida, global `BLOCKED` y residuo nulo. Fallo común bloquea ambas sin inventar salidas. |
| B10 Regresión | Suites C1 existentes, incluido avg_wave congelado y los oráculos preexistentes de Vía B | Sin cambios de cálculo, admisión, estados o reporte fuera del contrato autorizado. |

No se modificaron motores, código, pruebas, contrato avg_wave ni investigaciones. No se ejecutaron casos, campañas, audio real, MVSEP ni modelos externos. **C7: NOT_EXECUTED.**
