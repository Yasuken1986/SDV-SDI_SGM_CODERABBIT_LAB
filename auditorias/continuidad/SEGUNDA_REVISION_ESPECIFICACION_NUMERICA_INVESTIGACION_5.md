<!-- coderabbit-ai-generated:v1 -->

# Investigación 5 — segunda revisión de la especificación numérica

**Destinataria:** Cris, para auditoría independiente. **Estado:** propuesta documental pendiente de aprobación. Los casos límite son deducciones; no se ejecutaron pruebas, motores ni audio.

Esta adenda sustituye únicamente las reglas indicadas de la [propuesta original](PROPUESTA_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md), que se conserva como antecedente. Referencias: [revisión del parche recuperado](REVISION_PATCH_INVESTIGACION_5.md) y [especificación aprobada, revisión 9025a4e](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md). No se propone cambiar otras investigaciones.

## 1. H5-C01 — Ratio de magnitud común y ratio complejo

En §1.2, el ratio de magnitud de la familia 6a usa un denominador aditivo; la familia 6b aplica pisos por máximo, pero su identidad geométrica remite a un ratio sin distinguir esas dos definiciones. Se propone **un único ratio de magnitud estabilizado** para ambas familias de Inv5:

- Para cada modelo activo, `Nₖ = max(|Sₖ|, num_eps)`, `D = max(|X|, den_eps_amp)` y `qₖ = Nₖ / D`. Los dos pisos son finitos y estrictamente positivos, en unidades de amplitud de la misma STFT.
- La combinación aritmética usa `Σ wₖqₖ`; la logarítmica usa `ℓₖ = ln(qₖ) = ln(Nₖ) − ln(D)`. Con pesos activos positivos normalizados, `exp(Σ wₖℓₖ) = ∏ qₖ^wₖ`. La desigualdad AM–GM compara ambas medias sobre esos mismos q, antes de cualquier recorte. La igualdad exige q iguales entre los activos. No se exige que el cociente intermedio se materialice en el camino logarítmico.
- Para el ratio complejo se mantiene `Rₖ = Sₖ·conj(X)/(|X|² + den_eps_power)`: su numerador y su denominador tienen unidades de potencia espectral. El estabilizador de potencia es independiente de los dos pisos de amplitud. Esta fórmula aditiva pertenece al ratio complejo; no participa en la identidad geométrica del ratio de magnitud.
- En ambos casos la compuerta opera primero: para datos válidos con `|X|² ≤ mix_energy_floor` se omite el cociente y se aplica el modo previsto de baja energía. Los límites siguientes describen la fórmula, no una ruta ejecutada por debajo de la compuerta.

**Límites.** Si `|Sₖ| → s₀` finito al tender `|X| → 0`, entonces `qₖ → max(s₀,num_eps)/den_eps_amp`. Para X fijo y `|Sₖ| → 0`, el ratio tiende a `num_eps / max(|X|,den_eps_amp)`; si ambas magnitudes tienden a cero, a `num_eps/den_eps_amp`. Con S acotada y estabilizador de potencia fijo, R tiende a cero. Ejemplo algebraico: `|X|=2, |S|=0.25, num_eps=den_eps_amp=1` da `q=1/2`; el ratio aditivo anterior sin piso de numerador daba `1/12`. El nuevo piso puede elevar deliberadamente un valor nulo de magnitud por encima de cero en el camino de cociente. Esto es un cambio del operador y de sus salidas, no un ajuste de notación. Su adopción y el efecto del piso requieren aprobación.

## 2. H5-C02 — Frontera de la fase compleja

Para `magnitude_with_cpx_phase`, `phase_cancel_eps` es obligatorio, finito y positivo, en **unidades de amplitud** de la STFT de `Z = Σ wₖ Sₖ` para los modelos activos con pesos normalizados. No es un ángulo, una potencia ni un parámetro de la ruta `magnitude_with_mix_phase`.

Tras validar los operandos requeridos, la frontera se define sobre los componentes binary64 canónicos y finitos de Z y el umbral canónico. Para evitar discrepancias por el orden de reducción, se propone como referencia formar la suma ponderada exacta de los operandos binary64 y redondear cada componente una sola vez al más cercano, con empate al par; si se parte de pesos brutos, normalizar conceptualmente antes de redondear, usando el cociente entre suma ponderada bruta y masa total. Si el componente exacto excede en magnitud el máximo finito, rechazar antes de redondear. Esta referencia de fase es separada del acumulador de voto; no traslada su presupuesto de recursos a la mezcla.

| Condición con datos válidos | Decisión |
|---|---|
| `abs(Z) > phase_cancel_eps` | Usar la fase de Z, aun con energía baja del Mix. |
| `abs(Z) ≤ phase_cancel_eps` y `E > mix_energy_floor` | No extraer fase de Z. Usar la fase del Mix; registrar el fallback completado a esa referencia. |
| `abs(Z) ≤ phase_cancel_eps` y `E ≤ mix_energy_floor` | No extraer ninguno de los dos ángulos. Usar el modo configurado: retirada cero o el propio Z, sin reescalar. |

La zona que descarta la fase de Z es **inclusiva**. La comparación de referencia puede hacerse con `Re(Z)² + Im(Z)² ≤ phase_cancel_eps²` en aritmética exacta sobre los valores canonizados, sin formar cuadrados binary64 ni introducir tolerancia. Una ruta rápida debe certificar la misma decisión. Ejemplo: `Z=3+4i` y umbral 5 descartan la fase de Z. Con `E=E_floor` se activa la retirada configurada; con `E>E_floor` se usa la fase del Mix. Si la entrada es no finita o no se obtiene un Z válido, corresponde rechazo, no fallback. La frontera del Mix y su política de rango se aplican antes de seleccionar referencia; un E fuera de rango se rechaza aun si la fase de Z sería utilizable.

## 3. Diagnóstico — Orden, precedencia y contabilidad

**Prevalidación.** Evaluar estructura, esquema, geometría y correspondencia de entradas; luego dominios y presencia de parámetros; luego presupuesto del perfil. Reportar solo el primer motivo aplicable, con prioridad en ese orden; dentro de un mismo grupo, usar el primer campo por ruta de esquema en orden lexicográfico de bytes UTF-8. Un rechazo de prevalidación deja todos los contadores de celda en cero y la coordenada en null. Las etapas dependientes solo se evalúan si sus prerrequisitos son válidos.

**Recorrido.** Orden lógico de los ámbitos: SDV antes de SDI, L antes de R dentro de cada rama. Dentro de cada ámbito, recorrer tramas ascendentes y, dentro de cada trama, bins ascendentes. Si hay más de una rejilla en un ámbito admitido, ordenar primero por identificador de rejilla en bytes UTF-8; la coordenada completa es `(grid_id, frame_index, bin_index)`, con índices desde cero. En cada celda los modelos se identifican por el orden declarado del manifiesto. La operación se detiene en el primer rechazo de ese recorrido lógico; si se paraleliza, el diagnóstico y los resultados observables deben equivaler a ese prefijo.

**Precedencia en una celda, de mayor a menor:**

1. Estructura local incompatible: dimensiones, entradas requeridas o correspondencia de IDs.
2. Peso inválido: NaN/∞, dominio o conversión inválida; después, conjunto activo vacío. Entre varios pesos inválidos, elegir el primer modelo declarado.
3. Entrada requerida no finita: primero Mix, luego modelos activos en orden declarado; parte real antes que imaginaria cuando ambas fallen. Si corresponde, a continuación voto activo inválido, por orden de modelo.
4. Energía fuera de rango del perfil.
5. Límite interno de recursos de una operación exacta; después, fallo numérico del camino seleccionado que primero lo detecte según su orden de dependencias: formar referencia, calcular el coeficiente (ratio, fase o fallback), verificar salida. Un fallback cuyo resultado falla conserva el modo intentado en el diagnóstico y se clasifica como rechazo.

La primera coordenada de cada grupo es el mínimo según el recorrido anterior entre sus eventos observados, no el primer resultado devuelto por un hilo. Usar una fila por clave `(rama, canal, representación, resultado, etapa, motivo, modo)`; un rechazo no suma a ninguna fila de fallback válido.

**Invariantes.** Al ingresar se incrementa una vez `visited_cells`; al salir se incrementa exactamente uno de `normal_cells`, `fallback_cells` o `rejected_cells`. Para cada ámbito y para el total, `visited_cells = normal_cells + fallback_cells + rejected_cells`. La suma de las filas de cada resultado coincide con su contador. En ejecución completa, `visited_cells = planned_cells`; en aborto, `planned_cells − visited_cells` cuenta las no visitadas. El primer rechazo en el recorrido produce un solo `rejected_cells` global y ninguna salida parcial. Fallos de prevalidación (o de finalización sin celda, si el flujo los contempla) se contabilizan como eventos de operación, no de celda, con coordenada null; un fallo de finalización no borra la contabilidad de celdas ya terminadas. Los nombres históricos de fallback siguen siendo vistas derivadas.

**Casos de auditoría.** Un peso inválido y un Mix no finito en la misma celda dan prioridad al peso. Una celda normal, una retirada por cero completada y una retirada fallida dan `3 = 1 + 1 + 1`; la última no suma a fallbacks completados. Si fallan `(t=0,f=3)` y `(t=1,f=0)` en la misma rejilla, solo se visita hasta la primera, inclusive.

## 4. Perfil numérico — Presupuesto exacto y rango de energía

### Voto

Se conserva el modelo diádico de la propuesta original. Para los valores binary64 ya canonizados, escribir cada entrada no negativa como entero multiplicado por `2⁻¹⁰⁷⁴`. Sean Pᵢ y Wᵢ los enteros acumulados de masa afirmativa y total y Tᵢ el entero del umbral. Comparar exactamente `Pᵢ·2¹⁰⁷⁴ ≥ Tᵢ·Wᵢ`. El empate devuelve 1. Los operadores AND/OR sobre activos y cualquier atajo certificado deben respetar validación y límites.

**Límites propuestos para votación:** hasta 1 024 modelos declarados por celda y, por operación, hasta `2²⁴` pares modelo/celda planificados para voto, sumando los ámbitos. Contar todos los modelos declarados, incluidos los de peso nulo; para geometría o conteo variables, prevalidar una cota superior declarada y exigir que cubra todo el recorrido. Comparar el presupuesto en enteros sin desbordamiento, antes de visitar celdas. Los límites son de coste y tamaño, no valores acústicos calibrados.

El mayor binary64 finito ocupa como máximo 2 098 bits como entero escalado; 1 024 términos dan acumuladores de hasta 2 108 bits. Como `Tᵢ ≤ 2¹⁰⁷⁴`, ambos lados de la comparación caben en 3 182 bits sin signo. Las cotas son inclusivas. Un exceso declarado se rechaza en prevalidación con `vote_resource_limit`. Si un presupuesto interno impide completar el cálculo de referencia en una celda, rechazar con `exact_resource_exhausted` en la etapa de voto, sin emitir un resultado aproximado. Exceder una cota de bits demostrada con entradas admitidas es un fallo del perfil, no evidencia de que el voto fuese 0. Ejemplo: 1 024 modelos con pesos máximos finitos y voto unánime dan 1 para `τ=1`, aunque la masa no quepa en binary64. Con 1 025 modelos se rechaza antes del recorrido. El máximo de pares aplica también cuando podría usarse un atajo, para que el dominio no dependa de la implementación.

### Energía

Para Mix finito, calcular el predicado sobre `E=Re(X)²+Im(X)²` exacto de los componentes binary64 canónicos. El dominio superior común es `Fmax=(2−2⁻⁵²)·2¹⁰²³`. Si `E>Fmax`, rechazar con `energy_out_of_range` antes de decidir compuerta o fase. La igualdad con Fmax se admite. Valores positivos por debajo del subnormal mínimo no se convierten en cero para comparar el umbral. La regla usa un **límite de rango**, no exige que cada energía admitida sea exactamente representable como float. Un intermedio desbordado no justifica un rechazo si el predicado correcto y la salida requerida pueden obtenerse por evaluación escalada o exacta dentro del perfil.

**Justificación.** La compuerta, la etapa de ratio/proyección y cualquier diagnóstico de potencia que se emita comparten el mismo dominio de potencia finita. Admitir energías superiores solo para una comparación booleana dejaría el dominio dependiente de la representación o del camino interno. El rechazo sacrifica esas entradas a cambio de una frontera auditable uniforme; una política de reescalado acoplado a todos los pisos sería otro perfil. Por ejemplo, con `X=2⁶⁰⁰+0i`, X es finito pero `E=2¹²⁰⁰>Fmax`; corresponde rechazo, no baja energía ni saturación. Los cuadrados usados como representación exacta del predicado de fase de Z no son potencias del Mix y no están sujetos a este techo.

## 5. Compatibilidad y decisiones pendientes

| Origen | Qué se conserva o se propone | Efecto sobre el contrato |
|---|---|---|
| Especificación aprobada y parche | Se conserva la fase de Z solo por encima de su umbral y la cascada hacia el Mix. Se recuperan del parche los pisos separados de amplitud y potencia, el fallback para fase del Mix no fiable y los votos sobre activos con empate inclusivo. | La inclusión de la igualdad en el lado de rechazo de la referencia Z explicita la regla estricta de selección ya publicada. La clave de potencia y el modo para el Mix son cambios documentales propuestos por el parche. |
| Nueva decisión en esta adenda | Unificar la magnitud con pisos por máximo, incluido el numerador, y mantener aditivo el estabilizador complejo. | Cambia el ratio 6a aprobado y el que conservaba el parche. No se aplica a las máscaras ni a fórmulas de otras investigaciones. |
| Propuesta original y precisión nueva | Pesos brutos, canonización binary64 y voto exacto; ahora con presupuesto y rechazo definidos. | Amplía el formato normalizado publicado y restringe el dominio por recursos, sin cambiar la comparación inclusiva. |
| Nueva precisión del perfil | Canonización de la suma compleja, rango de potencia, rechazo sin salida parcial, precedencia y diagnóstico reproducible. | Añade requisitos que el aprobado no fijaba. Puede rechazar entradas que otra aritmética admitiría. |

**Pendiente de aprobación:** adoptar la nueva fórmula de magnitud y sus cambios en salidas; ratificar la referencia de fase, el rango de energía y los presupuestos; aprobar precedencia, alcance del aborto y versionado de diagnóstico. Cualquier cambio de clave requiere configuración explícita por representación: no se convierte automáticamente el parámetro anterior ni se trasladan pisos entre investigaciones. No se declara implementación ni validación experimental.
