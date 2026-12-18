<!-- coderabbit-ai-generated:v1 -->

# C5 — Adenda consolidada del perfil de síntesis `log_ratio_geom`

**Propuesta para auditoría y ratificación de Cris.** Base: `661082eaea24bbcf1cbbb2f3f7ca1d288e12ab39`. Las reglas siguientes describen el perfil propuesto; no autorizan implementarlo ni ejecutarlo. C7: `NOT_EXECUTED`.

## 1. Entrada, unidades y prevalidación

| Campo | Contrato |
|---|---|
| `fusion_representation` | Solo `log_ratio_geom`. Rechazar variantes, incluidas `logit_mask` y el ratio complejo. |
| `stft_params` | Rejilla explícita por rama, con FFT, hop, ventanas y escala, padding, recorte y síntesis WOLA / mínimos cuadrados homologada con el análisis. Mix y guías de una rama comparten la rejilla; los dos canales usan el mismo plan pero se procesan por separado. |
| `num_eps`, `den_eps_amp` | Dos parámetros independientes, explícitos y binary64, finitos y estrictamente positivos. Unidades: amplitud espectral local en la escala de esa STFT. Una coincidencia de valores no los acopla. No inferir uno del otro, del estabilizador en potencia ni de epsilon de C2/C6. |
| `mix_energy_floor`, `Mmax` | Explícitos y binary64 finitos. Piso estrictamente positivo en unidades de potencia local; `Mmax ≥ 1`, adimensional (techo de ganancia; corresponde a `max_ratio_clip` de I5). Rechazar un alias simultáneo o no declarado por el esquema; no migrar claves automáticamente. |
| `low_energy_fallback_mode` | Fijo en `zero_output`: cualquier otro modo, incluso `direct_complex_blend`, se rechaza en prevalidación. |
| `roundtrip_check`, `stft_global_norm_floor` | El perfil requiere una regla reproducible de roundtrip con escala, métrica y tolerancia explícitas y ratificadas; no asigna tolerancias. Piso de diagnóstico positivo y finito en unidades de norma global de Frobenius. |
| Manifiesto, pesos, formato | Identidades y hashes, procedencia, rol, geometría, L/R y alineación/polaridad acreditadas según I5 §6.1. SDV retira instrumental; SDI retira voz. Pesos binary64 finitos, no negativos, sin normalización previa; orden declarado. Por celda al menos un peso estrictamente positivo, con dos o más guías declaradas por rama para este perfil. Peso cero (incluido −0) inactivo. Formato WAV y rango de representación elegidos explícitamente para el futuro piloto. |

No hay valores por defecto para parámetros acústicos ni se declaran calibrados. Planificar todas las celdas de las dos ramas y reservar el presupuesto §3 antes de iniciar su recorrido. Orden de prevalidación: esquema, geometría y procedencia; dominios y configuración; presupuesto y recursos. En cada grupo, desempate por ruta del campo en bytes UTF-8. Comprobar NOLA, cobertura y roundtrip del Mix intacto antes de procesar celdas. No imponer COLA a WOLA como condición general.

## 2. Referencia matemática y baja energía

Los componentes STFT, parámetros y pesos de entrada se toman como valores binary64 canónicos. Los cálculos de referencia sobre ellos no redondean intermedios a binary64. En cada celda, validar estructura, pesos y finitud antes de la compuerta; comprobar primero Mix y luego guías activas en orden declarado, parte real antes que imaginaria. Una guía de peso cero no entra en la aritmética ni en la comprobación de finitud local; sus obligaciones de admisión como guía declarada se mantienen.

1. Calcular o certificar las comparaciones de `E=Re(X)²+Im(X)²` en valor exacto. Si `E>Fmax`, rechazar por rango antes del fallback; `E=Fmax` se admite. Si `E≤mix_energy_floor`, emitir retirada espectral `0+0i` en esa celda y registrar fallback completado. No calcular logaritmos, ganancia ni fase en esa ruta. Una E positiva subnormal matemática no se convierte en cero para decidir.
2. Con compuerta abierta: para cada activo, `Nₖ=max(|Sₖ|,num_eps)`, `D=max(|X|,den_eps_amp)`, `ℓₖ=ln(Nₖ)−ln(D)`. Formar `L=Σ(wₖℓₖ)/Σwₖ`, usando solo activos y masa matemática positiva. `ℓₖ`, L y G son adimensionales. No formar cocientes individuales en binary64; un cociente teórico fuera de rango no invalida por sí solo el agregado. Tampoco invalida la celda una masa bruta que no cabe en binary64.
3. Sean `d=2⁻¹⁰⁷⁴` y `Fmax=(2−2⁻⁵²)·2¹⁰²³`. Antes de exponenciar, certificar `ln(d)≤L≤ln(Fmax)`. Solo entonces certificar `G=exp(L)`, incluido su redondeo de referencia. Aplicar el techo sobre la ganancia matemática validada, `G′=min(G,Mmax)`. Redondear el valor operativo `g=RN(G′)` una vez a binary64 al más cercano, empates al par, conservando subnormales. No usar el G redondeado como entrada del techo. La coincidencia con el techo nunca excusa una ganancia sin certificar.
4. Conservar la referencia de fase del Mix con `Ŝ=g·X`, sin extraer ni regenerar ángulos. La base de amplitud de retirada es `|X|`, no D. Se propone comprobar por componente que el producto exacto de g por X esté dentro de ±Fmax antes de redondearlo una vez; el redondeo gradual puede producir cero. Preservar la simetría de una STFT de señal real y verificar su representación (incluidos DC y Nyquist cuando corresponda). G′ puede exceder 1; no saturar como máscara ni usar Griffin–Lim, PGHI o fase sintética.

## 3. Certificación independiente y presupuesto

**Referencia independiente.** `nucleo_log_ratios.py` permanece intacto y no participa en esta ruta. `math.fsum` sobre pesos y productos ya redondeados no certifica el valor exacto, ni la frontera de L ni el redondeo de G. Las tolerancias de las fixtures N11c/N11d de v0.2 no se trasladan a síntesis.

**Evaluación de referencia:**

- Derivar los cuadrados de las magnitudes de forma exacta desde componentes diádicos; aplicar los pisos comparando cuadrados. Usar exponentes escalados y acumuladores exactos o cotas exteriores que no desborden por masa, amplitud o peso intermedio. El perfil no exige representar la magnitud intermedia como binary64.
- Probar primero una certificación algebraica acotada para cocientes idénticos, incluido un solo activo. Basta comparar los cuadrados racionales `Nₖ²/D²`; para el cociente común, comprobar `d²≤N²/D²≤Fmax²`, lo cual certifica el rango de L sin evaluar la exponencial. Certificar el redondeo del G exacto por comparaciones de ese cuadrado con cuadrados de fronteras y puntos medios entre floats vecinos (en empate, significando par). Con techo, comparar también con `Mmax²`. No se requiere resolver simbólicamente empates de cocientes distintos.
- En los demás casos, usar significandos de **128, 256, 512, 1024, 2048 y 4096 bits**, en ese orden; encerrar hacia fuera cada raíz, log, resta, producto, suma y división, manteniendo el orden de manifiesto. Encerrar `ln(d)` y `ln(Fmax)` con la misma precisión. Probar inclusión o exclusión comparando los extremos en el sentido conservador, sin tolerancia; una intersección inconclusa obliga a subir precisión. Si se prueba inclusión, evaluar `exp` con redondeo dirigido sobre ambos extremos del intervalo de L. Certificar el redondeo de G sin recorte y de `min(G,Mmax)` cuando todos los reales de su intervalo tengan el mismo redondeo RN; si el intervalo cruza un punto medio, solo un certificado exacto del empate permite cerrar esa decisión sin refinar. Tomar la primera precisión concluyente. Si la última no decide, `magnitude_precision_limit`. No convertir una frontera incierta en un rechazo por rango.
- Una ruta optimizada necesita demostrar equivalencia con esta referencia acotada, incluidas sus decisiones de rechazo; ni aproximaciones de biblioteca sin cotas dirigidas ni un rango validado después de recortar son certificados.

**Presupuesto propuesto para este perfil; requiere ratificación.** Los límites son del trabajo lógico de referencia, no de tiempo de pared ni de rendimiento musical. No se reutilizan H5-N01 (mezcla compleja) ni el presupuesto de voto:

| Recurso | Cota inclusiva y método de verificación |
|---|---|
| Dimensión local | 64 guías declaradas por rama como máximo, por tanto 64 activas; 2 como mínimo en este perfil. No desactivar modelos para entrar en presupuesto. |
| Reserva global | `C=Σceldas_planificadas≤2²⁷` y `P=Σ(celdas_planificadas_del_ámbito·K_declarado_del_ámbito)≤2²⁹`, sumando ramas, canales y rejillas. Incluir eje L/R una vez, todas las celdas y todas las guías, aunque algún peso sea cero o se cierre la compuerta. Calcular ambas sumas con enteros exactos. |
| Trabajo de intervalos | Hasta seis rondas por celda, como máximo `6(P+C)` unidades «modelo o celda». Por ronda, un término por activo (máx. una raíz, un log, una resta, un producto y dos sumas para término y masa); el trabajo fijo por celda incluye la raíz/log de D, dos logs de frontera, una división, a lo sumo dos evaluaciones de exp en los extremos y comparación/recorte/redondeo de los dos intervalos de salida. Contar cada encerramiento de unario/binario como operación lógica aunque requiera dos extremos dirigidos. |
| Ruta exacta | Precomputación diádica y, una sola vez por celda, comprobación de cocientes iguales con hasta K comparaciones y hasta 70 comparaciones de frontera y redondeo (búsqueda binaria sobre códigos positivos binary64, más comprobaciones de extremos, techo y punto medio). Reserva de hasta `P+70C` comparaciones de cocientes. Cota de 16 384 bits por entero de trabajo en estos certificados; no se expanden potencias debidas a pesos ni se intenta una búsqueda simbólica de cocientes distintos. |

Si se excede una cota declarada de dimensión o trabajo planificado, rechazar en prevalidación con `log_synthesis_resource_limit`. Si el ejecutor no puede reservar o mantener los recursos dentro del perfil, `log_synthesis_resource_exhausted` como fallo de infraestructura, no como conclusión numérica. Un límite de precisión agotado al decidir la celda pertenece a `magnitude_precision_limit`. Las cotas no fijan el espaciado STFT ni garantizan encajar una canción: la reserva depende de rejilla, duración y K. La memoria puede acotarse por bloques; no se autoriza un resultado parcial cuando falten recursos.

## 4. Reconstrucción, diagnóstico y publicación

Por rama y canal reconstruir primero `estimación_reconstruida=iSTFT(Ŝ)` en la longitud y geometría originales. Calcular después, **en tiempo**, `Mix_original−estimación_reconstruida`; no sustituirlo por `iSTFT(X−Ŝ)`. Verificar valores finitos, longitud, cobertura, rango de producto, reconstrucción, sustracción y formato de exportación. No corregir ganancia, signo, cuantización fuera de rango o longitud silenciosamente. Verificar el roundtrip del Mix sin modificar; la tolerancia por aprobar solo controla la implementación de ese roundtrip. El diagnóstico de consistencia de la retirada es `||STFT(iSTFT(Ŝ))−Ŝ||F/||Ŝ||F` cuando `||Ŝ||F>stft_global_norm_floor`; si no, `null` con `below_norm_floor`. No usar esa consistencia como requisito de identidad de una STFT modificada. El residuo entre ramas es diagnóstico, no una exigencia de complementariedad.

| Etapa | Códigos y condiciones |
|---|---|
| Prevalidación | `invalid_synthesis_configuration` para esquema/parámetro/variante; `invalid_synthesis_input` para geometría, procedencia o estructura de entrada; `stft_roundtrip_failed` para NOLA, cobertura o roundtrip sin modificar, con submotivo. Presupuesto y recursos según §3. |
| Celda | `invalid_cell_structure`, `invalid_weights`, `nonfinite_input`, `energy_out_of_range` en ese orden. Después: `log_gain_below_range` o `log_gain_above_range` si se certifica la exclusión, `magnitude_precision_limit` si no se decide, `spectral_product_out_of_range` si falla el producto; `low_energy_zero_output` identifica un fallback válido, no un error. |
| Finalización | `reconstruction_failed`, `subtraction_out_of_range`, `output_verification_failed`, `atomic_publish_failed` en orden de dependencias. Fallos de infraestructura son eventos de operación, con etapa explícita. |

Orden lógico: SDV, SDI; dentro de cada rama L, R; luego identificador de rejilla por bytes UTF-8, trama y bin ascendentes, índices desde cero. Registrar por evento ámbito, coordenada, ordinal, etapa, motivo, modo y resultado; agregar por clave de ámbito/resultado/etapa/motivo/modo, anotando la primera coordenada lógica y el recuento. Conservar precisión y tipo de certificado o agotamiento, parámetros efectivos y unidades, geometría, plan y presupuesto, identidad de entrada, roundtrip y diagnósticos de consistencia. Un rechazo de celda cuenta exactamente una vez, incluye la celda en el prefijo y detiene la operación. `visited=normal+fallback+rejected`; si termina el recorrido, `visited=planned`. Los eventos de operación tienen coordenada nula; una interrupción de infraestructura conserva solo el prefijo confirmado e indica si está incompleto. Un fallo posterior al recorrido no altera sus contadores.

Preparar ambos WAV y su reporte exitoso en un destino privado del mismo sistema de archivos; releer, verificar y publicar el conjunto con una única transición atómica de directorio a destino nuevo sin reemplazar otra salida. Si el entorno no ofrece esta garantía o ocurre un aborto, entregar diagnóstico por separado y **ningún WAV parcial**. Esta política abarca ambas ramas incluso si una terminó correctamente; no cambia su independencia numérica.

## 5. Casos sintéticos futuros — todos NOT_EXECUTED

| Caso | Fixture o perturbación | Oráculo futuro |
|---|---|---|
| Rango y techo | Cocientes comunes d, Fmax y fuera de cada frontera; techo menor que el G teórico inválido | Admitir igualdades certificadas; rechazar fuera de rango antes del techo. |
| Subnormales | G común d y G común d/2; peso activo subnormal y peso máximo finito | Preservar d; rechazar d/2 por rango; no eliminar el peso positivo ni rechazar solo porque el escalado en binary64 lo perdería. |
| Empates | Inyectar como oráculo algebraico del certificador el punto medio exacto `(f_even+f_odd)/2` entre dos floats positivos consecutivos, sin convertirlo a float al construirlo. Repetir con la paridad correspondiente al vecino superior. | Verificar empate al par en la guarda certificadora con racional exacto y probar que un intervalo que lo cruza no basta. Si un caso integrado no puede certificarse, `magnitude_precision_limit`, sin fingir un empate mediante tolerancia. |
| Cociente intermedio | N₁=Fmax, N₂=0.25, D=0.5, pesos iguales y compuerta abierta; escoger pisos que no alteren N ni D | G teórico √Fmax dentro de rango, aunque q₁>Fmax. |
| Baja energía y desborde | E por debajo, igual y por encima del piso; X nulo, X no finito y X=2⁶⁰⁰ | Retirada nula solo en energía baja válida; no finitud y E>Fmax se rechazan antes del fallback. Cubrir también ganancia finita cuyo producto por X excede Fmax. |
| Fase, geometría y canales | Fase conocida, perturbación exclusiva en SDV-L, bordes con padding y ventana sin cobertura | Escalado del fasor de Mix, sin cambios en los otros tres ámbitos, salida de N muestras con cobertura válida; NOLA fallida aborta. Diagnóstico nulo para retirada global bajo piso. |
| Presupuesto y agotamiento | Límites y primer exceso para 64 guías, C y P; certificado no concluyente en la última precisión | Reserva determinista, error de prevalidación sin visitas, o error de celda por precisión; diferenciar agotamiento de infraestructura. |
| Aborto y orden | Fallos en dos ordinales, fallo al finalizar y fallo simulado de publicación | Solo prefijo lógico confirmado, invariantes de contadores y cero WAV visibles en todos los abortos. |

## 6. Trazabilidad y ratificación

| Fuente documental | Compatibilidad y cambios de alcance |
|---|---|
| [Investigación 5 aprobada, §6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L276-L309) | Conserva compuerta, fase de referencia, NOLA y resta desde Mix. Se escoge únicamente la retirada nula en baja energía y se restringen representación y dominio numérico. |
| [C5-NÚCLEO v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/415eaa32a7ca4b972fde9dfd101d0b5943a74922/auditorias/continuidad/ESPECIFICACION_OPERATIVA_C5_NUCLEO_V0_2.md) | Conserva su API y alcance; coincide en la media matemática de log-ratios y conjunto activo, no en la aritmética ni necesariamente en el dominio aceptado. |
| [Aclaración final v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/83f2f181ca98899416bf2bed362ec6251bbf9668/auditorias/continuidad/ACLARACION_FINAL_C5_NUCLEO_V0_2.md) | Respeta que `fsum` y tolerancias de fixtures no son certificados; no repite N01–N16. |
| [Segunda revisión](../continuidad/SEGUNDA_REVISION_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md) | Conserva pisos de amplitud independientes, orden y aborto; no adopta ruta ni umbral de fase compleja. |
| [Tercera revisión](../continuidad/TERCERA_REVISION_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md) | Aplica H5-N02/N04/N05 como propuesta consolidada; sin trasladar presupuestos de H5-N01/N03 ni de voto. |
| [Propuesta a consolidar, 661082e](../preparacion_operativa_c1_c6/PROPUESTA_SINTESIS_C5.md) | Resuelve las alternativas de diseño con referencia certificada separada, retirada nula, techo posterior a validación, resta temporal y aborto conjunto. |

**Para el responsable:** ratificar como conjunto el perfil, sus límites de certificación y reserva, el esquema de configuración y diagnóstico, la política de finalización y la prueba de publicación atómica. En una autorización posterior, aprobar conjunto piloto, parámetros acústicos, escala STFT y regla de roundtrip, formato WAV, verificadores de rango y campaña sintética independiente. No se presume calibración ni se autorizan cambios al núcleo.
