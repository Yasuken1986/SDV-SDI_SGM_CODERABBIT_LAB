<!-- coderabbit-ai-generated:v1 -->

# C5-NÚCLEO v0.2 — Especificación operativa

**Estado:** propuesta documental consolidada para auditoría final. Implementación y validación no autorizadas.
**Trazabilidad:** C5-NÚCLEO v0.1, adjunto SHA-256 `45a273d889fcacf9a81a1236c24768712b39be123de71a0ff92cf6d533d075f1`; [revisión C5-R01 a C5-R05](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/b386f32d909de33aafd466069953f5120dea6680/auditorias/continuidad/REVISION_TECNICA_C5_NUCLEO_V0_1.md). El contrato principal de [Investigación 5, familia 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L135-L151) permanece intacto. La [adenda numérica](TERCERA_REVISION_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md) conserva su estado pendiente de ratificación.

## 1. Operador, entradas y salida

Una invocación recibe dos secuencias unidimensionales `log_ratios` y `weights`, de igual longitud declarada `K≥2`. Los pares se corresponden por posición. El perfil de referencia en Python admite `list` o `tuple` nativos y escalares `float` nativos cuando corresponden a binary64. No se materializan iteradores ni se convierten enteros, booleanos, cadenas u otros tipos. Todos los pesos deben ser finitos y no negativos.

Sea `A={k : wₖ>0}` a partir del **peso original**. Se requiere al menos un activo. `+0.0` y `-0.0` son inactivos. Todo log-ratio debe ser del tipo declarado; solo en los activos se exige finitud. En posiciones inactivas se comprueba exclusivamente el tipo, sin inspeccionar la finitud ni operar con el valor: NaN y ±Inf binary64 se conservan en su posición original y no se multiplican. No se mutan, reparan, reordenan ni eliminan entradas.

La referencia matemática exacta es:

```text
L* = (Σ_{k∈A} wₖ ℓₖ) / (Σ_{k∈A} wₖ).
```

El agregado es adimensional y pertenece al intervalo cerrado `[minₐ ℓₖ, maxₐ ℓₖ]`. En éxito devolver exclusivamente `status=SUCCESS`, `log_aggregate` (binary64 finito), `active_count=|A|` y `declared_count=K`. En error devolver `status=ERROR` y `code`, sin agregado ni resultado parcial; se puede indicar el índice del primer elemento inválido para diagnóstico.

## 2. Evaluación numérica

**Entorno de referencia:** binary64 con redondeo al más cercano, empate al par y subnormales graduales. Cada división y cada producto se redondea por separado. Las sumas usan `math.fsum` del entorno fijado, alimentado en el orden original de los activos. No fusionar multiplicación y suma, usar una suma ordinaria como alternativa, ni cambiar el orden según el hilo. Dentro del mismo entorno e implementación, entradas con el mismo orden y representación deben producir el mismo resultado y diagnóstico. No se garantiza igualdad de bits al permutar pares o cambiar de plataforma.

1. **Identidades después de completar la validación de entrada.** Si hay un solo activo, devolver su log-ratio sin operar sobre el peso. Si todos los activos son numéricamente iguales, devolver el log-ratio del primer activo en el orden declarado. Esto conserva su representación, incluso si los activos incluyen ceros de ambos signos; no se intenta normalizar en esos dos casos.
2. **Normalización en el resto de casos.** Calcular `wmax=maxₐ(wₖ)`, `uₖ=RN(wₖ/wmax)`, `U=fsum(uₖ)` y `alphaₖ=RN(uₖ/U)`. El máximo escala a 1 y los demás a `[0,1]`; así se evita sumar pesos brutos potencialmente desbordables. Si algún `uₖ` o `alphaₖ` activo redondea a cero, devolver `WEIGHT_PRECISION_LIMIT`, sin descartarlo, reescalarlo de nuevo ni reaplicar los atajos. Verificar masa finita entre 1 y `|A|` y coeficientes finitos en `(0,1]`; no renormalizar `alpha` por segunda vez ni exigir que su suma representada sea exactamente 1.
3. **Reducción general.** Formar `pₖ=RN(alphaₖ·ℓₖ)` únicamente para activos y obtener `L=fsum(pₖ)`. Un producto pequeño puede redondear a subnormal o a cero: se conserva ese resultado de la multiplicación, se mantiene el activo en el contador y **no** se interpreta como pérdida de un peso. No se introduce un piso ni una tolerancia en tiempo de ejecución. Un desbordamiento de la reducción, incluso si el sumador lo señala mediante excepción, se reporta como `NONFINITE_AGGREGATE`. La media exacta puede ser finita aunque la versión evaluada desborde.
4. **Guarda final.** Para cualquier salida exitosa, exigir un valor finito y comprobar `minₐ ℓₖ ≤ L ≤ maxₐ ℓₖ` de forma inclusiva, sin margen. Un valor finito fuera del intervalo produce `NUMERIC_INVARIANT_FAIL`; no se recorta ni se sustituye. Las identidades cumplen esta guarda por construcción.

La comprobación del intervalo no prueba exactitud; `fsum` suma los productos ya redondeados y no garantiza el redondeo correcto de `L*`. La pérdida de un peso activo se rechaza; la pérdida por redondeo del producto se admite bajo las reglas indicadas. En particular, los casos extremos con éxito o rechazo se fijan en la matriz, sin prometer éxito para todos los valores finitos. El signo del cero que produce la ruta general corresponde al sumador del entorno fijado; las identidades conservan los bits del representante.

## 3. Precedencia y catálogo de errores

Validar por etapas y detenerse en el primer error. Dentro de cada barrido, manda el índice original más bajo; comprobar los argumentos de izquierda a derecha cuando sea necesario. Los atajos solo pueden ejecutarse al terminar la etapa 4.

| Orden | Código | Condición |
| --- | --- | --- |
| 1 | `INVALID_INPUT_LENGTH` | Algún argumento no es una secuencia de los tipos admitidos, las longitudes difieren o `K<2`. No se inspeccionan elementos. |
| 2 | `INVALID_WEIGHT` | Algún peso tiene tipo no admitido, no es finito o es negativo. Los dos ceros con signo son válidos. |
| 3 | `ZERO_WEIGHT_MASS` | Ningún peso original es positivo, una vez validados todos los pesos. |
| 4 | `INVALID_ACTIVE_LOG_RATIO` / `INVALID_LOG_RATIO_TYPE` | Un activo tiene tipo inválido o valor no finito: primer código. Un inactivo tiene tipo no admitido: segundo código. En un mismo barrido posicional, el primer índice inválido decide; no se comprueba la finitud de un inactivo. |
| 5 | `WEIGHT_PRECISION_LIMIT` / `WEIGHT_NORMALIZATION_FAILURE` | Evaluar primero todos los `uₖ`, luego `U` y por último los `alphaₖ`. En los dos barridos de coeficientes, cero para un activo produce el primer código. Masa o coeficiente fuera de las demás condiciones, o fallo aritmético de esta etapa, produce el segundo. |
| 6 | `NONFINITE_AGGREGATE` | Desbordamiento aritmético en productos o suma final, o producto/suma no finitos. |
| 7 | `NUMERIC_INVARIANT_FAIL` | Agregado finito fuera del intervalo de los activos. |

Un fallo externo, como falta de memoria, no se convierte en una entrada inválida ni en éxito. No se devuelve un resultado alternativo.

## 4. Referencia y aceptación sintética futura

Para derivar los oráculos, interpretar cada binary64 original activo como su racional exacto, calcular `L*` sobre esos pares y redondear **una sola vez** a binary64 para obtener `R=RN(L*)`. Es un oráculo para la campaña futura, no una segunda evaluación en producción ni una garantía de redondeo correcto para toda entrada.

- **Exacto:** igualdad sin tolerancia en los casos señalados. Comparar bits cuando se exige conservar el signo de cero o la representación de una identidad.
- **Subnormal N11c:** permitir `|L−R|≤d` en unidades de log-ratio, con `d=2⁻¹⁰⁷⁴`. Esta diferencia de un subnormal admite el cero de los productos individualmente redondeados para esa fixture, cuyo `R=d`. No se aplica como tolerancia general.
- **Cancelación N11d:** comparar mediante `|L−R|≤2⁻¹⁰⁴`, una ULP de la referencia `2⁻⁵²`, en unidades de log-ratio. En esa fixture los dos productos grandes son exactamente opuestos; la diferencia posible procede del coeficiente y del redondeo del producto pequeño. No dividir por la salida ni usar error relativo alrededor de cero. N11a exige cero exacto.
- Las tolerancias comparan contra el oráculo únicamente en sus respectivos casos. No autorizan salir del intervalo ni modificar la salida para satisfacer una prueba. Para casos de rechazo, el oráculo es el código exacto y la ausencia de agregado.

Sea `Fmax=(2−2⁻⁵²)·2¹⁰²³`. La notación de la matriz representa entradas **binary64**, incluso cuando se escriben como enteros o potencias. Los valores esperados son analíticos. **Toda la matriz está NOT_EXECUTED.**

| ID | Entradas o comprobación | Resultado exigido |
| --- | --- | --- |
| N01 | Pesos iguales y log-ratios todos `d`; repetir con `(−0,+0)` y en orden inverso. | Identidad exacta; el cero conserva el signo del primer activo. |
| N02 | `ℓ=(2,6)`, `w=(2,2)`; repetir con `w=(Fmax,Fmax)`. | `SUCCESS`, 4 exacto en ambos, sin sumar masa bruta. |
| N03 | `ℓ=(0,4)`, `w=(1,3)`. | `SUCCESS`, 3 exacto. |
| N04 | `ℓ=(1,−0)`, `w=(0,d)`. | `SUCCESS`, `−0` bit a bit; un activo, dos declarados. |
| N05 | `ℓ=(2,6,x)`, `w=(1,1,z)`. Cambiar solo `x` de finito a NaN, +Inf y −Inf, para cada `z=±0`. | Salida completa idéntica al control: 4 exacto, dos activos, tres declarados. |
| N06 | Repetir los tres valores no finitos de N05 con peso positivo; incluir un escalar de tipo incorrecto en posición activa y luego inactiva. | `INVALID_ACTIVE_LOG_RATIO` para las variantes activas; `INVALID_LOG_RATIO_TYPE` para la inactiva. |
| N07 | Pesos `(+0,−0)`. | `ZERO_WEIGHT_MASS`, incluso con log-ratios no finitos. |
| N08 | Peso negativo, NaN, ±Inf o de tipo incorrecto, cada uno con otro peso válido. | `INVALID_WEIGHT`, incluso cuando también haya un log-ratio activo inválido. |
| N09 | Longitudes distintas; K=0 y K=1 con longitudes iguales; objeto no admitido como secuencia. | `INVALID_INPUT_LENGTH` en cada caso, antes de revisar pesos. |
| N10 | Log-ratios activos distintos; `w=(2,d)` y `w=(1,1,d)`. | `WEIGHT_PRECISION_LIMIT` por `uₖ=0` y por `alphaₖ=0`, respectivamente. |
| N11a | `ℓ=(−Fmax,Fmax)`, pesos iguales. | `SUCCESS`, cero exacto. |
| N11b | `ℓ=(Fmax,Fmax−2⁹⁷¹)`, `w=(1,2⁻⁵³)`. | `NONFINITE_AGGREGATE`: `U` redondea a 1; la suma de productos excede el umbral de desbordamiento. |
| N11c | `ℓ=(d,d,0)`, pesos iguales. | `SUCCESS`, tres activos, intervalo válido y error frente a `R=d` de a lo sumo `d`. El cálculo descrito produce cero. |
| N11d | `ℓ=(1,−1,3·2⁻⁵²)`, pesos iguales. | `SUCCESS`, intervalo válido y diferencia absoluta frente a `R=2⁻⁵²` de a lo sumo `2⁻¹⁰⁴`. |
| N12 | Repetir éxitos y errores idénticos en el mismo entorno; comparar también las entradas antes y después. | Igualdad del resultado, de sus bits si es numérico, y del diagnóstico; sin mutación. |
| N13 | Permutar conjuntamente los pares de N03 y de N11d. | N03 sigue dando 3 exacto; cada permutación de N11d cumple su criterio absoluto con la misma referencia. No se exige igualdad de bits entre permutaciones. |
| N14 | Invocar las cuatro combinaciones rama/canal con entradas dispares; cambiar solo SDV-L y repetir en otro orden de llamadas. | La perturbación debe cambiar el resultado de SDV-L sin modificar SDV-R ni ninguno de los resultados SDI. |
| N15 | Cambiar solo las dos entradas SDV, incluyendo una entrada inválida en esa rama, y volver a invocar SDI. | SDI-L y SDI-R reproducen sus salidas; el error de SDV no altera el estado de otra invocación. |
| N16 | Comprobar la guarda final con un agregado controlado un ULP por encima o por debajo del intervalo; controlar también una masa inválida en la etapa de normalización. | `NUMERIC_INVARIANT_FAIL` y `WEIGHT_NORMALIZATION_FAILURE`, respectivamente; sin agregado. Estos son oráculos de guardas, no entradas representativas del flujo normal. |

## 5. Independencia, alcance y límites

SDV-L, SDV-R, SDI-L y SDI-R son invocaciones independientes, sin estado compartido. El llamador identifica rama y canal; el núcleo no recibe esos campos, no mezcla datos ni impone complementariedad o reconstrucción del Mix.

El núcleo acepta log-ratios ya calculados; no certifica su procedencia ni su extracción. Quedan fuera los cocientes y pisos de origen, `logit_mask`, `mask_floor_eps`, exponenciación y techo de ganancia, baja energía, fase, STFT/iSTFT, síntesis, audio, modelos e integración. No se acredita calidad perceptual ni reproducibilidad multiplataforma. Un futuro `PASS_LIMITED` requerirá autorización, implementación dentro de este alcance y ejecución documentada de la matriz; esta especificación no concede ese estado.

## 6. Cambios respecto a v0.1 y resolución de observaciones

| Observación | Incorporación en v0.2 |
| --- | --- |
| C5-R01 | Activos por peso original, ceros con signo inactivos y finitud solo en los activos. N05/N06 separan finitud y tipo. |
| C5-R02 | Atajos obligatorios para un activo o valores iguales; signo del primer activo, intervalo inclusivo estricto y extremos con resultados explícitos. |
| C5-R03 | Pérdida de peso rechazada y redondeo del producto admitido; oráculo racional fuera de producción, casos exactos, subnormal y cancelación con tolerancias absolutas concretas. |
| C5-R04 | Contrato de tipos, catálogo ordenado por etapa e índice, desbordamiento de reducción mapeado y errores sin resultado parcial. |
| C5-R05 | K=0/1 comprobados de forma explícita; se conserva K≥2 con un activo. N14/N15 comprueban la independencia de invocaciones. |

**Dictamen: LISTA PARA AUDITORÍA FINAL PREVIA A IMPLEMENTACIÓN.** La especificación define el operador y sus criterios sin acreditar implementación ni validación. No se ejecutaron pruebas, WAV, audio, modelos, MVSEP ni C7. **C7: NOT_EXECUTED.** Cualquier implementación requiere autorización posterior expresa.
