<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d6908ea9d24d4e5718aed677d461ed5cc46d11f381b890360642f8eb964ac923 -->

SDV-SDI_SGM — Diseño operativo del Consenso 3

Investigación 3: Consensos adaptativos y selección de estimaciones

Versión: 0.2 — Corrección documental de la propuesta técnica de Cris
Fecha de la propuesta v0.1: 13 de diciembre de 2026
Base de esta revisión: adjunto original v0.1, SHA-256 `bbc60b1e9fda0120a2300765d32dae1dc7470ef5dcd249739da05993f3349e9d`; [auditoría C3-01 a C3-11](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/077c9369d1ef16e335cf1ae4b85b06dfa1a23d61/auditorias/continuidad/REVISION_DISENO_OPERATIVO_C3_V0_1.md).
Estado: BORRADOR PARA REVISIÓN TÉCNICA INDEPENDIENTE
Alcance: Diseño documental. No autoriza implementación, pruebas nuevas, ejecución de modelos MVSEP, procesamiento de audio real ni evaluación auditiva.

---

1. Propósito y criterio de cierre

Esta ficha convierte la Investigación 3 aprobada documentalmente en una propuesta operativa para C3.

C3 estudiará cómo adaptar los pesos o seleccionar estimaciones según el contexto local del Mix Original, las características de cada entrada y las restricciones de continuidad temporal y espectral.

Su finalidad es investigar si una selección adaptativa puede aprovechar especializaciones locales sin reproducir el sesgo de los consensos por mayoría: una estimación minoritaria puede conservar una respiración, consonante, transitorio o cola de reverberación que las demás hayan perdido.

El diseño no presupone que C3 sea superior a C1 o C2. Tampoco convierte un puntaje de confianza en una medida de calidad perceptual.

El cierre de esta ficha requiere:

1. Revisión independiente de CodeRabbit.
2. Auditoría técnica de Cris sobre la revisión y el documento.
3. Resolución de observaciones bloqueantes.
4. Aprobación documental del propietario.

La implementación y las pruebas serán fases posteriores e independientes.

2. Fuentes de autoridad y jerarquía

1. Investigación 3 — Consensos adaptativos y selección, aprobada documentalmente el 9 de diciembre de 2026.
   Documento oficial:
   "Yasuken1986/G-mini_v2/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md"
   Referencia documental consultada: blob SHA "c760a36ec36f3146f2494a3aa225e01bc060fda9".
   URL:
   https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md

2. Investigación 1 — Promedios y ponderaciones, aprobada documentalmente. Es la referencia lineal y la fuente de los requisitos heredados de señal y representación.

3. Investigación 2 — Consensos robustos, aprobada documentalmente. Es la referencia robusta y la fuente de las comparaciones contra mediana y Huber IRLS.

4. Plan único de corrección del piloto de Investigación 3, V3.1, publicado en el laboratorio CodeRabbit. Su función es conservar las decisiones operativas y correcciones específicas del piloto; no sustituye ni modifica el contrato de Investigación 3.
   https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d772d234b84b3b11d27c29951c42341f1929af29/auditorias/continuidad/PLAN_UNICO_CORRECCION_PILOTO_INVESTIGACION_3_V3_1.md

5. Documento Maestro de Continuidad, fecha de corte 13 de diciembre de 2026.

6. Informe documental de modelos MVSEP citado en v0.1. Su revisión exacta no está acreditada; los candidatos enumerados en §7.2 se conservan como propuestas de v0.1 pendientes de cotejo con la fuente.
7. [Matriz CR-01.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md), D-08 y D-11. El [código del piloto](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/5daa53eb91c7ee3cc91534d7fc48a3336ffa03d9/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py) se consulta como evidencia estática; los informes versionados de sus corridas se identifican en §19.

Si una propuesta operativa entra en conflicto con un requisito explícito de Investigación 3, prevalece la investigación aprobada. Las decisiones específicas del piloto no se trasladan automáticamente al motor definitivo.

3. Categorías de decisión

- REQUISITO DOCUMENTAL: obligación explícita de Investigación 3 o de las reglas invariantes del proyecto.
- PROPUESTA DE CRIS: concreción operativa recomendada, todavía pendiente de aprobación.
- PENDIENTE DE VERIFICACIÓN: dato que necesita evidencia técnica.
- RESERVA ABIERTA: ambigüedad o cuestión que no debe resolverse silenciosamente.
- NO AUTORIZADO: actividad fuera del alcance de esta ficha.

4. Principios acústicos y de señal heredados

4.1 Derivación independiente

Las dos ramas parten siempre del Mix Original:

- "branch_sdv": recibe estimaciones instrumentales y produce SDV.
- "branch_sdi": recibe estimaciones vocales y produce SDI.

[
SDV_c = Mix_c-\widehat S_{inst,c}
]

[
SDI_c = Mix_c-\widehat S_{voc,c}
]

No se impone complementariedad perfecta entre máscaras ni reconstrucción exacta "SDV + SDI = Mix".

Los pesos, descriptores, fallbacks y decisiones de cada rama se calculan separadamente.

4.2 Preservación musical

La selección adaptativa no debe asumir que el modelo más próximo al consenso es necesariamente el correcto.

Se deben proteger especialmente:

- Voz principal y coros.
- Respiraciones y consonantes.
- Sibilancias y detalles de aire.
- Colas de reverberación vocal.
- Transitorios instrumentales.
- Diferencias tímbricas y espaciales legítimas.

4.3 Estéreo

Referencia contractual de independencia L/R: `independent_lr_gating` ([I3 §3.4](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L271-L277)).

Cada canal calcula sus propios descriptores, puntajes, pesos y decisiones. No se promedian señales L/R, no se hace downmix mono y no se comparten decisiones de selección entre canales en el modo de referencia.

`shared_read_only_regime` sigue siendo una variante experimental de decisión acoplada. Lee los descriptores de los canales activos con el control `silent_channel_ratio` (0 < umbral < 1) y obtiene un vector de pesos común, aplicado por separado a cada canal. No mezcla muestras, espectros ni salidas L/R. No será el modo inicial ni se presentará como equivalente a independencia L/R.

4.4 Integridad de señal

No se autoriza:

- Normalización o ganancia automática.
- EQ, limitación o compresión.
- Remuestreo oculto.
- Desplazamiento temporal automático.
- Inversión automática de polaridad.
- Corrección automática de fase.
- Downmix mono.
- Modificación del Mix Original.

5. Objetivo funcional de C3

C3 debe producir pesos o decisiones de selección variables en tiempo y, cuando corresponda, en subbandas:

[
w_{k,c}(t,b)
]

o una selección discreta:

[
\hat{k}_c(m,b)
]

La decisión puede depender de:

1. Descriptores acústicos calculados sobre el Mix Original.
2. Indicadores heurísticos de riesgo de cada estimación respecto al Mix.
3. Perfiles descriptivos declarados de los modelos.
4. Prior de pesos validado.
5. Restricciones de continuidad temporal y frecuencial.

No se utilizará la cercanía al promedio o mediana de los modelos como criterio general de confianza. Eso reproduciría el sesgo de consenso robusto que C3 pretende estudiar.

6. Arquitectura dual y cardinalidad

6.1 Ramas independientes

Cada rama tendrá su propia configuración:

| Campo | "branch_sdv" | "branch_sdi" |
| --- | --- | --- |
| Objetivo | Estimación instrumental | Estimación vocal |
| Entradas | Guías instrumentales | Guías vocales |
| Prior | Independiente | Independiente |
| Perfiles | Independientes | Independientes |
| Descriptores | Por canal | Por canal |
| Pesos | Por canal, tiempo y banda | Por canal, tiempo y banda |
| Fallback | Propio | Propio |
| Suspensión | Propia | Propia |

No se exigirá que ambas ramas tengan el mismo K.

6.2 Cardinalidad contractual

Investigación 3 admite "K >= 2" entradas acreditadas por rama.

- "K=0": suspensión de la rama, sin calcular pesos ni producir su WAV.
- "K=1": suspensión de la rama; no existe consenso entre estimaciones.
- "K=2": mínimo contractual de entradas acreditadas según I3 §6.1. I3 §2.1 presenta la complementariedad como motivación de viabilidad; la acreditación documental del par exacto es una salvaguarda operativa del piloto (§13.3).
- "K>=3": permite estudiar DES con selección de subconjuntos de tamaño inferior a K.

Importante: el mínimo depende de la variante. No se impondrá "K>=3" a todas las modalidades adaptativas ni se interpretará "K>=2" como autorización para ejecutar DES con un subconjunto inexistente.

6.3 Propuesta de cardinalidad para la comparación inicial

PROPUESTA DE CRIS:

- Configuración inicial candidata: "K=5" por rama.
- Comparación ampliada: "K=6", únicamente si la sexta entrada añade una especialización o sesgo realmente distinto.
- Las cantidades de ambas ramas pueden diferir si la compatibilidad de entradas lo justifica.
- No se fijará K definitivo hasta verificar los modelos, sus salidas, la procedencia y la admisión efectiva.

Esta propuesta no altera el mínimo contractual de Investigación 3.

7. Candidatos de modelos y entradas

7.1 Principio de selección

No se elegirán modelos solo por sus puntajes publicados. Se buscará diversidad útil de especialización, evitando duplicar variantes prácticamente equivalentes sin justificación.

El Core-4 usado como referencia documental en C1 puede servir de punto de partida para estudiar C3, pero la decisión arquitectónica Core-5 del propietario para C2 no se traslada automáticamente a C3 ni demuestra compatibilidad, admisión o aprobación de cada modelo.

7.2 Candidatos documentales

La v0.1 enumera candidatos para estudiar Core-4 más especialistas de contraste. La fuente documental exacta y la procedencia de esta lista siguen pendientes de verificación:

- SDV: candidatos de contención instrumental y contraste Fullness/Bleedless, entre ellos BS Roformer 171, BS Roformer HyperACE v2 instrumental 142 y opciones especializadas documentadas como Mel 7.
- SDI: candidatos de preservación vocal y contraste de comportamiento, entre ellos BS PolarFormer 163-L1, Sub Roformer 190 y opciones Mel 6 u 8.

Son candidatos de investigación, no entradas aprobadas ni compatibles por defecto.

7.3 Verificaciones necesarias antes de congelar las entradas

Para cada modelo y configuración se deberá verificar:

1. ID exacto de catálogo y parámetros.
2. Nombre real y rol de cada salida.
3. Que la salida instrumental corresponda a la rama SDV o la vocal a SDI.
4. Que el modelo no introduzca remuestreo no autorizado.
5. Que las entradas correspondan al mismo Mix Original.
6. Que la salida tenga sample rate, canales y longitud compatibles.
7. Que la evidencia confirme offset, trim y latencia residual nulos y polaridad nominal no invertida (§8).
8. Que no se introduzcan variantes incompatibles con el objetivo acústico de la rama.
9. Que el especialista aporte una diferencia de comportamiento justificable frente a las entradas existentes.

No se realizarán descargas ni separaciones MVSEP durante esta fase documental.

8. Contrato de entrada y acreditación

Cada estimación debe cumplir el contrato heredado:

- Sample rate idéntico al Mix.
- Estéreo de dos canales L/R.
- Longitud exacta de N muestras por canal.
- Valores finitos, sin NaN ni Inf.
- SHA-256 y procedencia identificables.
- Correspondencia temporal y de polaridad acreditada.

La acreditación primaria de [I3 §6.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L356-L369) exige `target_scope` compatible con el objetivo de la rama, vínculo trazable al **mismo Mix Original** por `source_mix_sha256` o sesión de origen común verificable, offset y trim declarados de cero muestras, latencia residual conocida de cero tras la compensación propia del modelo y polaridad nominal no invertida. La igualdad de longitud no sustituye esta evidencia. No se desplaza ni se invierte automáticamente ninguna entrada.

**Política operativa del Plan V3.1 (I3-05, I3-06 e I3-09):** un hash declarado debe ser válido y coincidir; uno inválido o discrepante no se sustituye por una sesión. Una contradicción entre sesiones declaradas invalida la acreditación aunque el hash coincida. Solo si el hash está ausente se admite una sesión común corroborada. Se registra motivo primario y etapa; entran en `rejected_unaligned_inputs` los incumplimientos comprobados de procedencia o alineación (incluida N incompatible o evidencia temporal ausente en un expediente legible). Los fallos de referencia, lectura o formato sin constatación de desalineación se registran aparte.

La NCC frente al Mix es un diagnóstico auxiliar opcional en ventanas activas. Un valor bajo o negativo no acredita desalineación ni inversión y no dispara corrección o rechazo. No sustituye la comprobación de fase local **entre stems** en un cruce de waveform.

Se conservará la distinción entre:

- Rechazo demostrado por procedencia o alineación.
- Error de referencia, lectura o formato.
- Duplicado estructural.
- Fallo global de integridad o infraestructura.

Un error de lectura no debe etiquetarse automáticamente como desalineación.

La clasificación y los códigos de rechazo deben conservar la política del piloto V3.1 cuando se trate de los mismos mecanismos.

9. Dominio de operación

9.1 Vía B — "mask_stft"

Referencia operativa inicial propuesta.

- STFT común del Mix Original.
- `projected_real`: proyección real normalizada según I1, recortada a [0,1]; depende de la alineación y la fase relativa y descarta cuadratura. `magnitude_ratio`: razón de magnitudes según I1, recortada a [0,1]; no conserva el signo ni la fase relativa. Mantener las guardas documentadas frente a baja energía y las limitaciones por recorte. Ambas máscaras modulan la fase del Mix; no reconstruyen necesariamente el stem original ([I3 §2.2 y §6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L129-L141)).
- Pesos adaptativos aplicados sobre las máscaras.
- Reconstrucción con la fase del Mix y una iSTFT válida.

Para la comparación inicial C1, la Investigación 3 señala expresamente la máscara proyectada como representación de referencia.

Esta vía evita promediar directamente coeficientes complejos de modelos con posibles diferencias de fase, pero no garantiza ausencia de coloración ni consistencia perceptual.

9.2 Vía A — "complex_stft"

Se mantiene como variante comparativa.

- Requiere acreditación estricta de alineación.
- Conserva información compleja y componente en cuadratura.
- Puede sufrir cancelación parcial si persisten diferencias de fase entre modelos.
- No se declarará superior por conservar más información matemática.

9.3 Vía A — "waveform"

`waveform` se restringe a la Variante 3, selección macro por segmentos en banda completa `B=1`.

No se permite selección dura muestra a muestra. Cada cambio requiere alineación acreditada y un crossfade coseno alzado con comprobación de fase local entre stems en la ventana de cruce. Si la correlación normalizada alerta de riesgo de contrafase, registrar `xfade_phase_warning` y evitar el cambio o usar los pesos base en esa frontera según configuración ([I3 §6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L398-L404)). El umbral no se fija aquí.

9.4 Parámetros STFT

Se heredan las condiciones de Investigación 1: parametrización común, COLA/NOLA, reconstrucción medida del Mix, tratamiento de bordes y longitud exacta.

No se congelan "n_fft", "hop_length", ventana ni padding en esta ficha. La verificación del roundtrip del Mix sin procesar (incluidos bordes y longitud) no garantiza la consistencia del espectrograma modificado por pesos o máscaras. Documentar el esquema de síntesis y su verificación: D-08 sigue abierto y las tolerancias de C1 no se trasladan automáticamente a C3.

10. Variantes adaptativas

Las cuatro variantes aprobadas conceptualmente se conservarán como estrategias diferenciadas. No se combinarán todas en la primera configuración.

10.1 Variante 1 — Mix-Driven Soft Gating

PROPUESTA DE CRIS: estrategia de referencia inicial.

Produce pesos suaves y convexos dependientes del contexto local:

[
w_{k,c}(t,b)\in[0,1],
\qquad
\sum_k w_{k,c}(t,b)=1
]

El puntaje adaptativo combina:

- Afinidad de régimen declarada por modelo, si existe.
- Penalizaciones heurísticas intrínsecas respecto al Mix.
- Prior de pesos validado.

El perfil declarado combina convexamente los descriptores de régimen y produce afinidad Φ. La penalización Ψ agrega por separado los riesgos habilitados mediante pesos convexos; es cero si no hay indicadores habilitados. El puntaje neto es S = α_reg·Φ − α_pen·Ψ. Solo la ausencia del perfil declarado para el modelo en la banda aplicable da afinidad cero; un perfil presente inválido se rechaza antes de adaptar (§12).

El puntaje logarítmico es log(π) + β·S: el prior π entra multiplicativamente en el softmax; la temperatura β afecta S, no log(π). Según las [ecuaciones de I3 §3.3, variante 1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L200-L234), si β=0 o todos los puntajes son iguales, los pesos **instantáneos** recuperan exactamente π en la identidad matemática. Cuando los priors difieren entre bandas, el suavizado frecuencial posterior puede transformar ese vector. Se aplica primero suavizado frecuencial (truncado y renormalizado en bordes), luego EMA temporal y por último interpolación lineal entre centros de banda, renormalización y comprobación de los pesos operativos (§13.2).

La ausencia de perfil no autoriza inventar una especialización.

El suavizado temporal puede ser causal o offline bidireccional. Ambos modos deben identificarse en el reporte y no se presentarán como equivalentes: el modo causal introduce retardo y el bidireccional tiene condiciones de borde propias.

10.2 Variante 2 — DES / Top-M

Selecciona un subconjunto de estimaciones según su puntaje adaptativo local.

- El subconjunto se determina por margen de competencia o por Top-M.
- Se usa log(π) + β_DES·S para seleccionar mediante el margen respecto al máximo o el ranking Top-M ([I3 §3.3, variante 2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L236-L240)). El softmax se calcula solo sobre el subconjunto activo; fuera de él el peso **instantáneo** es cero.
- Se aplica después el suavizado espacio-temporal y la proyección a bins de §10.1. El peso efectivo puede seguir siendo positivo aunque el modelo esté excluido en el conjunto instantáneo.

Reserva documental que requiere revisión: Investigación 3 §2.1 describe DES con "M<K", mientras §6.2 admite formalmente "1<=M_top<=K". La ficha no ocultará esta diferencia.

Propuesta de interpretación para revisión: cuando "M_top=K", la operación puede ser un no-op **del filtro Top-M** aplicado al conjunto completo de K admitidos. No hay descarte por ranking, pero los pesos pueden seguir siendo adaptativos. Para reducir por Top-M debe cumplirse `M_top<K`. No se reduce M automáticamente si supera K admitido: el tratamiento de esa configuración queda por decidir, al igual que la admisibilidad de la igualdad (D-11).

10.3 Variante 3 — Viterbi / Histéresis por segmentos

Selecciona un modelo por macrosegmento, con penalización de cambios.

- Viterbi: offline, trayectoria de costo mínimo por subbanda (o banda completa en waveform); usa el promedio del puntaje total por segmento y penaliza el cambio de modelo. Comienza en el segmento 1 sin transición previa ficticia. Desempata por mayor prior y luego menor índice.
- Histéresis: causal; inicializa en el máximo del primer segmento y solo conmuta si el mismo candidato supera estrictamente el puntaje activo más el margen durante el número previsto de bloques consecutivos.
- Las ecuaciones de costo, recurrencia, disparo y transición son las de [I3 §3.3, variante 3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L242-L251).
- Transiciones mediante crossfade coseno alzado cuando corresponda.
- En "waveform", banda completa "B=1" y verificación de correlación local de fase.

Se distinguirá "M_top" —tamaño del subconjunto DES— de la cantidad de segmentos y de cualquier otro índice de bloque. No se reutilizará la misma variable para magnitudes distintas en la futura implementación.

10.4 Variante 4 — Vocal-Presence Adaptive Gate

Se usa de manera autónoma sobre pesos base o se combina con las variantes 1–2. La [variante 4 de I3 §3.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L253-L270) parte de la actividad vocal inicial y forma una envolvente causal con ataque y relajación asimétricos. El contador crece durante cada trama consecutiva estrictamente bajo el umbral y se reinicia en caso contrario; la duración se mide con hop/SR. Tras el hold mínimo, la rampa gradual activa el indicador `d_low`; al reaparecer voz se usa la recuperación anti-clic de κ cuando hay atenuación. Opera de manera asimétrica:

- En SDI, puede penalizar heurísticamente estimaciones vocales con riesgo de fuga durante actividad vocal baja sostenida.
- En SDV, puede proteger colas de reverberación vocal durante ventanas de decaimiento.

El detector de actividad vocal es incierto. Puede confundir instrumentos melódicos con voz y puede perder respiraciones, consonantes no sonoras o reverberación suave.

Comparación estricta de consenso puro: "kappa_min=1".

Cualquier prueba con "kappa_min<1" se registrará como variante separada porque atenúa intencionadamente la estimación vocal antes de restarla del Mix. Solo cambia la estimación vocal que se resta en SDI; la resta instrumental de SDV no se escala con κ. Con `kappa_min=1` se mantiene κ=1, pero las penalizaciones heurísticas pueden seguir activas. No se mezclará este resultado experimental con el de consenso puro.

11. Descriptores y heurísticas

Se conservarán las definiciones de Investigación 3, sin reemplazarlas por métricas improvisadas.

11.1 Descriptores del Mix

- Energía por subbanda y protección de baja energía.
- Partición perceptual en subbandas.
- Índice de transitoriedad/percusividad HPSS más flujo espectral.
- Actividad vocal heurística.
- Envolvente de actividad y ventanas de decaimiento, cuando la variante lo requiera.

Estos descriptores son mapas de análisis de solo lectura. No modifican el Mix.

11.2 Indicadores por estimación

- "e_proj": riesgo asociado a excursiones de proyección colineal.
- "e_quad": fracción de energía en cuadratura.
- "e_sil": riesgo heurístico de fuga vocal en baja probabilidad de voz, para SDI.
- "e_decay": riesgo heurístico de caída abrupta de envolvente durante decaimientos, para SDV.

Ninguno demuestra por sí solo que una estimación sea incorrecta. Tampoco se interpretará una penalización como prueba de bleed.

11.3 Exclusiones

No se adoptarán como selectores de referencia:

- NISQA o SRMR sin validación musical específica.
- Predictores entrenados sobre dominios de habla como sustituto de calidad musical.
- Confianza por acuerdo con la media o mediana.
- "argmax" independiente por bin sin regularización.

12. Parámetros y estado de calibración

Los parámetros matemáticos de Investigación 3 se conservan, pero sus valores empíricos permanecen abiertos cuando el documento los deja pendientes de calibración.

| Grupo | Parámetros | Estado |
| --- | --- | --- |
| Energía y escalas | "mix_energy_floor", "proj_excess_scale", "sil_ratio_scale", "decay_slope_scale", "rel_span_scale" | Pendientes de calibración |
| HPSS y flujo | "hpss_time_kernel", "hpss_freq_kernel", "hpss_gamma", "flux_scale", "flux_mix_weight" | Pendientes de calibración |
| Perfiles | "model_profiles", "theta", "penalty_convex_weights" | Estructura contractual; perfiles y pesos por verificar |
| Priors | "prior_weights" | Uniforme "1/K" por defecto; explícitos deben validarse |
| Soft Gating | "softmax_temperature", "alpha_reg", "alpha_pen" | Rangos documentados; calibración pendiente |
| DES | "des_margin", "des_top_m", "des_scale" | Rangos documentados; resolver reserva cardinal |
| Suavizado | "temporal_ema", "smoothing_causality", "band_smooth_radius" | Rangos documentados; comparar causal/offline |
| Viterbi | "viterbi_switch_penalty", "segment_duration_sec", "xfade_duration_sec" | Pendientes de calibración |
| Histéresis | "hysteresis_margin", "hysteresis_hold_blocks" | Pendientes de calibración |
| Vocal Gate | "kappa_min", "tau_sil_voc", "gate_slope", ataque, relajación, hold y rampa | Pendientes de calibración |
| Seguridad | "den_eps", "sum_tol", "tie_eps" | Mantener ámbitos definidos; no intercambiar tolerancias |

El valor de "den_eps" no sustituye un piso de energía acústica. "sum_tol" no sustituye la tolerancia de validación de configuraciones convexas del piloto ("tau_config").

La decisión operativa del piloto sobre "tau_config" permanece separada de la tolerancia de pesos realmente aplicados. Se distinguen tres comprobaciones:

| Ámbito | Regla |
| --- | --- |
| Perfiles y penalizaciones declarados | Validación previa de forma, finitud, no negatividad y suma convexa. El Plan V3.1 (I3-04) propone aceptar el borde `abs(S−1) ≤ τ_config` y solo normalizar tras la admisión. El valor efectivo queda pendiente en ese plan y esta ficha no lo fija. `1e-12` consta como valor del código del piloto, no como aprobación normativa de C3. |
| Prior explícito | Valores finitos y estrictamente positivos; el Plan V3.1 (I3-03) conserva la guarda del piloto `abs(S−1) ≤ min(sum_tol, 1e-12)` por banda. No es `τ_config`. |
| Pesos operativos | [I3 §6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L398-L404): tras suavizar, interpolar y renormalizar, cada peso debe quedar en [0,1] y la desviación de la suma respecto a uno no superar `sum_tol`. |

13. Acreditación, prior y fallback

13.1 Prior

Campo `prior_weights` ausente: uniforme `1/K` sobre los admitidos de una rama habilitada, sin calcularlo con K=0 ni generar pesos si K<2. Si el campo existe (incluido `null`), se aplica la política operativa de I3-03 del Plan V3.1: validar el mapa completo antes de abrir el Mix, con cobertura exacta de IDs declarados y todas las bandas, finitud, positividad estricta y suma convexa según §12. No sustituir un prior explícito inválido por un uniforme.

Una vez terminada la admisión, seleccionar los pesos **por ID** en el orden admitido y renormalizar por banda dividiendo entre la masa del subconjunto. Comprobar que el resultado sea representable y válido. Ejemplo: A/B/C = 0.2/0.3/0.5; admitidos en orden C/A → (0.5/0.7, 0.2/0.7) = (5/7, 2/7).

13.2 Fallback adaptativo

Ante rasgo, puntaje o exponencial no finitos, denominador inválido (incluido ≤ `den_eps`) o peso operativo fuera de dominio o tolerancia, aplicar el respaldo determinista al prior validado de los admitidos, conforme a [I3 §6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L398-L404). El respaldo opera sobre el fallo adaptativo, no sobre configuraciones explícitas inválidas.

Distinguir pesos calculados en banda (instantáneos y suavizados), pesos interpolados al bin y pesos **realmente aplicados** tras los fallbacks. Registrar rama, canal, trama, banda/bin o intervalo, etapa, causa y referencia a la configuración de origen. Identificar tipo y vector aplicado, directamente o mediante referencia inequívoca a un vector deduplicado; si no se obtuvo vector candidato válido, indicar su indisponibilidad. No fabricar pesos para etapas no ejecutadas ni almacenar indiscriminadamente matrices completas.

13.3 Suspensión

Si una rama queda con menos de dos entradas admitidas, se suspende con motivo explícito.

Si la admisión deja exactamente dos entradas, se conserva la salvaguarda operativa del piloto: la complementariedad debe acreditarse para los dos IDs efectivos, sin importar el orden. Evidencia de otro par no sirve.

Esta salvaguarda del piloto también se aplica en el escenario 3→2 y no es una obligación literal añadida a I3 §6.1. Cuando la operación termina válidamente con alguna rama suspendida, la política validada del piloto publica **solo `report.json`**, sin `SDV.wav` ni `SDI.wav`. La independencia del cálculo no implica publicación parcial. Distinguir suspensión de fallo global de integridad o infraestructura.

14. Trazabilidad y reporte

El resultado operativo deberá registrar, como mínimo:

- Identidad del Mix y SHA-256.
- Configuración y su huella.
- Manifiesto original y su SHA-256 de bytes.
- Modelos, configuraciones, IDs de entrada y roles.
- Procedencia y acreditación de cada estimación.
- Rechazos, duplicados y motivo primario.
- K declarado y K efectivamente admitido por rama.
- Prior inicial y prior renormalizado después de admisión.
- Variante adaptativa y dominio.
- Descriptores y parámetros activos.
- Pesos previos al suavizado.
- Pesos después del suavizado.
- Pesos efectivos realmente aplicados.
- Fallbacks y celdas sustituidas.
- Estado de cada rama. Con alguna rama suspendida, publicar únicamente el informe según §13.3.
- "SDV.wav" y "SDI.wav", cuando ambas ramas estén habilitadas y la operación finalice correctamente.
- Métricas y valores indefinidos con su motivo.

El "report.json" debe diferenciar cero medido, valor no disponible, métrica indefinida, fallback y etapa no ejecutada.

Registrar la etapa y la causa de indisponibilidad de cada campo. En concordancia con [I3 §6.4](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L406-L409) y Plan V3.1 I3-08/I3-10/I3-12:

| Campo o grupo | Etapa, unidad y denominador |
| --- | --- |
| `rejected_unaligned_inputs`, `consensus_suspended_reason` | Admisión y decisión de suspensión: lista con código/etapa y motivo, respectivamente; sin denominador. Separar otros rechazos según §8. |
| `alignment_ncc_diagnostic` | Diagnóstico opcional de admisión, adimensional, por canal/ventana elegible y retardo; normalizado por producto de normas más la guarda de I3 §6.1. Identificar desactivación o energía insuficiente. |
| `adaptive_fallback_to_prior`, `xfade_phase_warning` | Conteos enteros de eventos de respaldo y de advertencias en cruces; sin denominador. Si se informa cobertura de bins, contar coordenadas únicas por separado. Cero observado no equivale a etapa no ejecutada. |
| Uso relativo por modelo y banda | Media adimensional de pesos efectivamente aplicados sobre las observaciones elegibles de la banda; declarar rejilla, etapa y cantidad incluida en el denominador. No mezclar pesos instantáneos con efectivos. |
| Actividad vocal y κ | Por canal, proporción de tramas evaluadas con `d_low>0` y media de κ sobre sus tramas evaluadas; indicar conteo elegible. Para κ, identificar ruta vocal y si estuvo habilitada la atenuación. |
| Residuo | Tras derivar ambas salidas, distribución de `Mix − (SDV + SDI)` en unidades de señal, por canal y sobre las muestras evaluadas; únicamente diagnóstico. Indisponible si falta alguna salida. |

Para tasas y promedios, sin observaciones elegibles el valor se registra como indefinido con motivo, no como cero. Las definiciones de entropía, conmutación y variación conservan [I3 §5.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L313-L329); si se reutilizan métricas específicas del piloto, declarar sus denominadores del Plan V3.1 I3-12 sin sustituirlos entre sí.

Conservar SHA-256 de los bytes originales del manifiesto y distinguirlo de la huella de configuración declarando sus entradas. Las reducciones numéricas relevantes tienen orden determinista documentado, incluido el de las penalizaciones; el orden del manifiesto sigue siendo significativo para la admisión. No exigir huella semántica sin especificación ni identidad binaria del contenedor WAV como criterio de reproducibilidad de muestras. La mejora opcional I3-11 de atomicidad avanzada no se convierte en requisito de C3.

15. Evaluación objetiva y perceptual

15.1 Referencias comparativas obligatorias

**Experimento de aislamiento (I3 lo denomina «Experimento C1»):** mismo conjunto fijo de K≥3 modelos complementarios admitidos **dentro de cada rama**, misma Vía B `mask_stft` y extracción `projected_real` para todas las referencias ([I3 §5.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L341-L350)). Los siguientes identificadores designan consensos:

1. C1: media aritmética de Investigación 1.
2. C2: mediana y Huber IRLS de Investigación 2.
3. C3: Soft Gating.
4. C3: DES.
5. C3: Viterbi o Histéresis.

La comparación debe conservar el mismo K y las mismas entradas cuando se mida el efecto del algoritmo. No se atribuirá al consenso una mejora causada por cambiar simultáneamente los modelos. K=2 se estudia aparte para admisión y variantes aplicables; no es una configuración equivalente de la comparación robusta.

**Experimento de ablación (I3 «Experimento C2»):** separar el efecto del suavizado y regularización del contraste entre modo estéreo independiente y modo acoplado. **Experimento de representación (I3 «Experimento C3»):** comparar Vía A compleja o temporal con Vía B, respetando los límites por variante de §9. No confundir estos tres experimentos con los nombres de los consensos.

15.2 Métricas objetivas

Se conservarán las definiciones de Investigación 3:

- Tasa de conmutación.
- Entropía normalizada de pesos.
- Variación total temporal de pesos.
- Flujo espectral diferencial.
- Divergencia respecto a Inv. 1 e Inv. 2.
- Atribución: registrar el conjunto **completo** de vecinos de la mediana según I3 §5.1; si se necesita un representante, usar el menor índice del conjunto. La cercanía no produce pesos de mediana. Para Huber IRLS, registrar el vector efectivo normalizado cuando haya convergencia; ante no convergencia registrar el respaldo de I2 sin fabricar pesos IRLS.
- Divergencia hacia estimaciones minoritarias.
- Variación de ILD y correlación L/R.
- Cota oráculo solo en fixtures con referencia conocida.

Estas métricas diagnostican el comportamiento; no certifican calidad auditiva.

15.3 Evaluación auditiva futura

Criterios prioritarios:

1. Ausencia de clics, pumping, zipper noise y musical noise.
2. Preservación de consonantes, respiraciones, sibilancias, transitorios y colas.
3. Ausencia de cortes o huecos en inicios y finales de frases.
4. Ausencia de hollowing en SDI.
5. Preservación de reverberación artística y profundidad espacial en SDV.
6. Estabilidad de imagen estéreo en fuentes centradas y panoramizadas.
7. Comparación A/B contra C1 y C2.

No se fijarán umbrales perceptuales inventados para declarar un ganador.

16. Plan de validación futuro

Este plan describe pruebas futuras; no autoriza su ejecución.

Bloque A — Contrato y admisión

- Mix inválido.
- Hash o sesión contradictorios.
- Offset, trim, latencia o polaridad incompatibles.
- Longitud y formato incorrectos.
- Duplicados y colisiones.
- Registros ilegibles y referencias inválidas.

Bloque B — Cardinalidad y suspensión

- K=0.
- K=1.
- K=2 con evidencia exacta del par.
- K=2 sin evidencia.
- Admisión 3→2: evidencia del par exacto frente a evidencia ausente o de otro par; si hay suspensión, solo `report.json`.
- K>=3.
- Rechazo de una entrada y recálculo del prior por ID.

Bloque C — Descriptores y puntajes

- Baja energía y silencio.
- NaN/Inf.
- Denominadores nulos.
- Perfil ausente.
- Perfil inválido.
- Indicadores "e_proj", "e_quad", "e_sil" y "e_decay".
- Falsos positivos y falsos negativos de actividad vocal.

Bloque D — Variantes adaptativas

- Soft Gating.
- DES por margen.
- DES por Top-M: distinguir conjunto instantáneo y pesos posteriores al suavizado y, sujeto a D-11, comprobar que no descartar no implica pesos estáticos.
- Viterbi.
- Histéresis.
- Vocal Gate.
- Combinaciones autorizadas y ablaciones.

Bloque E — Continuidad y estéreo

- Cambios rápidos de régimen.
- Suavizado causal frente a bidireccional.
- Bordes del archivo.
- Fuentes centradas y asimétricas.
- L/R independiente: perturbar L, comprobar que cambia su resultado y que los descriptores, pesos y resultado de R no se alteran.
- Modo acoplado solo como variante experimental.

Bloque F — Reporte y reproducibilidad

- Pesos realmente aplicados.
- Fallbacks.
- Métricas indefinidas.
- Reducciones deterministas: permutar claves equivalentes sin alterar la reducción ni la decisión; distinguir cambio de hash de bytes de huella de configuración. Contrastar por separado el orden de listas que puede cambiar la admisión.
- SHA-256.
- Conservación de artefactos anteriores ante fallos de publicación.

Cada caso futuro registrará estado "PASS", "FAIL", "BLOCKED" o "NOT_EXECUTED" únicamente según evidencia real.

17. Riesgos y protecciones

| Riesgo | Protección de diseño |
| --- | --- |
| El selector penaliza un detalle minoritario válido | No usar acuerdo con la media/mediana como confianza universal |
| HPSS confunde sibilancias o vibrato con percusión | Descriptores suaves, calibración y ablación |
| Detector vocal pierde respiraciones o colas | Histéresis, hold, relajación lenta y "kappa_min" conservador |
| Cambios abruptos generan musical/zipper noise | Suavizado temporal y frecuencial |
| Crossfade de waveform cancela por fase | Solo macrosegmentos, alineación y correlación local |
| Pesos L/R acoplados alteran asimetrías | "independent_lr_gating" como referencia |
| Perfiles sobreajustados a modelos concretos | Perfiles declarados y trazables, no inferidos |
| Fallback oculta una configuración inválida | Validación previa y reporte de pesos realmente aplicados |
| Métricas se interpretan como calidad perceptual | Separación estricta entre diagnóstico y escucha |

18. Decisiones abiertas que requieren revisión

1. Cardinalidad DES: discrepancia "M<K" en §2.1 frente a "1<=M_top<=K" en §6.2.
2. Modelos y stems: compatibilidad efectiva, etiquetas reales, perfiles de especialidad y correspondencia de cada entrada con su rama.
3. K inicial: K=5 como propuesta y K=6 como expansión condicional; no aprobado.
4. Subbandas: número B, centros, límites y partición perceptual.
5. Dominio: `mask_stft` con `projected_real` es la referencia del experimento de aislamiento de I3. La configuración operativa definitiva permanece abierta; `complex_stft` y `waveform` se contrastan en comparaciones separadas según §9.
6. Perfiles: metadatos mínimos que permiten asignar afinidades sin inventar especializaciones.
7. Parámetros: pisos, escalas, pesos, suavizado, duración de segmentos, márgenes y umbrales de actividad vocal.
8. Modo estéreo acoplado: solo experimental; no es equivalente al modo independiente.
9. Vocal Gate: separar consenso puro ("kappa_min=1") de cualquier atenuación de la resta ("kappa_min<1").
10. Calibración perceptual: no disponible en fase documental.

19. Estado del piloto anterior

Los siguientes resultados están acotados a la [validación inicial](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d765452978bd56c08667f7c1bda1b5e7d25b6cd6/auditorias/validacion_inv3/INFORME.md) y la [adenda complementaria](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/e1aab67e68b0b54d3c3ada84632ef315d4be87bf/auditorias/adenda_validacion_inv3/INFORME.md):

- 48 PASS iniciales + 8 PASS complementarios = 56 casos PASS acumulados; no se duplican por repetir la adenda.
- 1 FAIL histórico (D06): identidad binaria adicional del contenedor WAV, con diferencia en metadatos RIFF/PEAK y muestras y SHA de muestras coincidentes. Se conserva su estado; por sí solo no demuestra incumplimiento contractual.
- 1 NOT_EXECUTED opcional.
- Sin audio real.
- Sin evaluación auditiva.
- Sin integración en el motor principal.
- C7 permanece "NOT_EXECUTED".

Ese resultado pertenece al piloto. No demuestra que la arquitectura operativa propuesta aquí esté implementada, integrada ni validada.

No se reabrirá el piloto por motivos cosméticos ni se repetirán sus pruebas sin una justificación técnica concreta.

20. Estado y autorizaciones

| Elemento | Estado |
| --- | --- |
| Investigación 3 | Aprobada documentalmente |
| Piloto anterior | Resultados históricos limitados a los casos auditados |
| Diseño operativo C3 v0.2 | Borrador; pendiente de revisión independiente |
| Arquitectura de modelos C3 | Pendiente de verificación y aprobación |
| Implementación C3 definitiva | NOT_EXECUTED |
| Nuevas pruebas sintéticas | NOT_EXECUTED |
| Pruebas de estrés | NOT_EXECUTED |
| MVSEP | NOT_EXECUTED |
| Audio real y escucha | NOT_EXECUTED |
| C7 | NOT_EXECUTED |

Esta ficha no autoriza cambios de código, ejecución, separaciones, pruebas ni audio real.

---

Fin del Diseño Operativo C3 v0.2

<!-- /coderabbit-ai-generated:v1 -->