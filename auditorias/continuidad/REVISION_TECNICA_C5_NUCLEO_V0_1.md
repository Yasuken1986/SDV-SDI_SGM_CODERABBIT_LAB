<!-- coderabbit-ai-generated:v1 -->

# Revisión técnica — C5-NÚCLEO v0.1

**Dictamen: APTO CON CORRECCIONES.** La media ponderada sobre índices activos es coherente con la reducción en el dominio logarítmico de Investigación 5. Antes de autorizar una implementación hay que unificar el dominio de los inactivos y resolver la discrepancia entre las garantías de N01/N11 y lo que calcula la reducción binary64 propuesta. No se recomienda ampliar el operador.

**Documento revisado:** adjunto `coderabbit.md`, «SDV-SDI_SGM — C5-NÚCLEO v0.1», SHA-256 `45a273d889fcacf9a81a1236c24768712b39be123de71a0ff92cf6d533d075f1`. El propietario autorizó la revisión, no la implementación. Referencias: [Investigación 5, §1.2, familia 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L135-L151), [auditoría previa](AUDITORIA_DOCUMENTAL_PREVIA_PILOTO_C5.md) y [tercera revisión numérica](TERCERA_REVISION_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md). Esta última sigue pendiente de ratificación; su política de certificación de ganancias no es un prerrequisito para devolver un log-agregado.

## Observaciones y correcciones mínimas

Todos los ejemplos son deducciones analíticas bajo binary64 con redondeo al más cercano y empates al par. Sea `d=2⁻¹⁰⁷⁴` el menor subnormal positivo y `Fmax` el mayor finito.

### C5-R01 · BLOQUEANTE — Dominio de las entradas inactivas (§§3–4, N05)

La tabla de §3 exige que todo log-ratio sea finito, mientras que el punto 5 solo lo exige a los activos y N05 permite un no finito con peso cero. La misma entrada podría aceptarse o rechazarse según la lectura. Además, formar `0·NaN` o `0·Inf` no equivale a omitir el sumando.

**Corrección:** exigir secuencias estructuralmente válidas y del tipo binary64 declarado, sin convertir datos. Exigir finitud del valor **solo si su peso original es positivo**. Un NaN o infinito binary64 con peso cero no se evalúa ni se multiplica; conserva su posición y cuenta para `declared_count`. Precisar que ambos ceros con signo son inactivos. N05 debe comparar la salida completa al cambiar únicamente el valor inactivo por NaN o infinito; N06 debe rechazar esos mismos valores con peso positivo.

### C5-R02 · BLOQUEANTE — Identidades y extremos frente a redondeo (§§5–6, N01, N04, N11)

La convexidad es exacta sobre los pesos originales. `fsum` suma los **productos ya redondeados**; tampoco hace que los `alpha` redondeados sumen exactamente uno.

- **Identidad:** tres pesos iguales y tres log-ratios `d` producen productos que redondean a cero. Se obtendría 0, fuera del intervalo singleton `[d,d]`, aunque N01 exige devolver `d`.
- **Extremo con entradas distintas:** con pesos `(1,2⁻⁵³)` se tiene `U=1` por empate, y los alfas quedan `(1,2⁻⁵³)`. Si los log-ratios son `(Fmax,Fmax−2⁹⁷¹)` (dos finitos consecutivos), el segundo producto redondeado supera `2⁹⁷⁰`. Sumado a `Fmax`, supera el umbral de desbordamiento del redondeo al más cercano, aunque la media exacta de los pesos originales sea finita. Un sumador puede señalar desbordamiento por excepción. [CPython 3.14.2, tratamiento de desbordamiento de `fsum`](https://github.com/python/cpython/blob/v3.14.2/Modules/mathmodule.c#L1405-L1417).

**Corrección:** después de validar entradas, devolver directamente el único activo (N04) o el valor común si todos los activos coinciden (N01); si se incluyen ceros de signos distintos, fijar un representante determinista, por ejemplo el primer activo. Conservar la guarda inclusiva de convexidad, sin tolerancia para aceptar salidas fuera de rango ni recorte. Para N11, incluir un extremo que deba tener éxito (por ejemplo pesos iguales y log-ratios `(−Fmax,Fmax)`, resultado 0), y documentar si el segundo extremo anterior debe rechazarse explícitamente o resolverse con una evaluación más robusta. La opción de menor alcance es admitir el rechazo explícito de ese caso y de cualquier salida fuera del intervalo con el código correspondiente; si se mantiene la promesa de éxito para todos los extremos finitos, la reducción actual no basta.

### C5-R03 · IMPORTANTE — Pérdida de contribuciones y criterio de precisión (§§5–6 y 10–12, N03/N10/N13)

El escalado evita desbordar la suma bruta: cada `uₖ≤1`, al menos uno es exactamente 1 y la masa esperada está en `[1,|A|]`. Es correcto rechazar con `WEIGHT_PRECISION_LIMIT` si, partiendo de un peso activo, `uₖ=0` (pesos `(2,d)`) o `uₖ>0` pero `alphaₖ=0` (pesos `(1,1,d)`). El conjunto activo se define antes de escalar y nunca se cambia para recuperar una salida.

Hay una pérdida **distinta** en los productos: con log-ratios `(d,d,0)` y pesos iguales, todos los alfas son positivos y los productos redondean a cero. El resultado 0 pasa la guarda de intervalo, aunque el valor exacto `2d/3` redondea a `d`. El chequeo de convexidad no certifica exactitud y la suma compensada no recupera información perdida antes de acumular.

**Corrección:** fijar para los casos de aceptación sensibles una referencia sobre los pares binary64 originales (media racional exacta y un redondeo final como oráculo de prueba) y un criterio explícito por caso. Indicar si el caso subnormal admite el error de un subnormal, requiere rechazo explícito de precisión en la reducción con código documentado, o exige producir `d`. Para N03/N13 no dejar la tolerancia implícita: fijar casos exactamente representables y, para los demás, el límite derivado y su unidad, incluyendo cancelación cerca de cero, donde el error relativo por sí solo no sirve. El orden fijo y `fsum` son adecuados para reproducibilidad dentro de una implementación fijada; documentar redondeo, soporte de subnormales y sumador, sin prometer identidad de bits en permutaciones o plataformas. [Documentación de `math.fsum` sobre precisión y doble redondeo](https://docs.python.org/3/library/math.html#math.fsum).

### C5-R04 · IMPORTANTE — Errores, excepciones y precedencia (§§3, 5–8, N06–N11)

Los códigos bastan para fallos del dominio numérico si se precisan sus condiciones. Actualmente faltan los tipos incorrectos, los errores simultáneos y el desbordamiento que llega como excepción en lugar de como valor no finito.

**Corrección:** fijar una secuencia única y detenerse en el primer fallo: (1) forma y longitud (`INVALID_INPUT_LENGTH` para longitudes distintas o K<2; precisar cómo se reportan objetos que no son secuencias), (2) primer peso inválido por orden declarado, incluidos tipos no admitidos (`INVALID_WEIGHT`), (3) masa nula (`ZERO_WEIGHT_MASS`), (4) primer log-ratio activo con tipo incorrecto o no finito (`INVALID_ACTIVE_LOG_RATIO`), (5) normalización (`WEIGHT_PRECISION_LIMIT` ante pérdida de positividad de un peso activo, `WEIGHT_NORMALIZATION_FAILURE` ante error aritmético o masa/coeficiente no válidos por otra causa), (6) reducción (`NONFINITE_AGGREGATE` ante resultado no finito **o desbordamiento de esa etapa**), (7) intervalo (`NUMERIC_INVARIANT_FAIL` para resultado finito fuera de él). Mantener sin salida numérica los errores; basta identificar el código, y el índice cuando corresponda. No clasificar fallos de infraestructura como si fueran datos inválidos.

### C5-R05 · MENOR — Casos de cardinalidad y separación (§§3, 9–12)

N09 cubre el desajuste de longitudes; incluir también K=0 y K=1 con longitudes iguales, dejando intacto el caso de K≥2 declarado con un solo activo. N14/N15 deben verificar invocaciones independientes con entradas dispares y sin estado compartido. No requieren campos de rama o canal en la API matemática.

## Conservar y siguiente paso

Conservar la correspondencia posicional, el activo definido por el peso original, el escalado por máximo, la suma compensada en orden declarado, los contadores, la ausencia de reparaciones y la independencia SDV/SDI y L/R sin complementariedad. El límite del operador es el log-agregado. No se necesitan reglas de ganancia, `logit_mask`, baja energía, STFT, fase, archivos ni modelos para aprobar esta especificación.

**Dictamen final: APTO CON CORRECCIONES.** Cerrar C5-R01 y C5-R02 y fijar los oráculos y diagnósticos antes de autorizar el código. No se ejecutaron pruebas, procesamiento de WAV o audio, modelos ni MVSEP; no se modificaron fuentes existentes. C7: **NOT_EXECUTED**. No se otorga aprobación de implementación ni validación.
