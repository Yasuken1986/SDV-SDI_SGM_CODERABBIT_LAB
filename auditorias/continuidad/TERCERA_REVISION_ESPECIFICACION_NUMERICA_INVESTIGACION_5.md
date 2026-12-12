<!-- coderabbit-ai-generated:v1 -->

# Investigación 5 — tercera revisión acotada de la especificación numérica

**Para Cris, auditoría independiente. Dictamen: listo para someter a aprobación documental.** Las políticas propuestas aún requieren aprobación humana; los casos límite son razonados y no constituyen pruebas ejecutadas.

**Base:** [segunda revisión](SEGUNDA_REVISION_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md), commit `4aa4985549155ce0f45bfcd89d0cd21dc0ce5d50`. Esta adenda precisa exclusivamente H5-N01–N05. Conserva el documento aprobado, la segunda revisión y el presupuesto independiente del voto. No cambia fórmulas de otras investigaciones ni migra parámetros.

## H5-N01 — Presupuesto de la suma compleja exacta

Sea `d=2⁻¹⁰⁷⁴`, el menor subnormal positivo binary64. Para los pesos brutos canónicos no negativos `uₖ=dUₖ` y coeficientes canónicos `Sₖ=d(Bₖ+iCₖ)`, usar solo los activos `Uₖ>0`. La referencia es:

- `W = Σ Uₖ > 0`, `Aᵣ = Σ UₖBₖ`, `Aᵢ = Σ UₖCₖ`, con enteros exactos.
- `Z = d(Aᵣ+iAᵢ)/W`. Redondear cada componente una vez a binary64, al más cercano con empate al par; seguir usando esos componentes canónicos para la comparación exacta con `phase_cancel_eps` de la segunda revisión. Los ceros exactos se codifican como +0. No redondear productos, parciales ni pesos normalizados antes de formar Z.

| Presupuesto exclusivo de la mezcla compleja | Límite propuesto |
|---|---|
| Modelos activos por celda que pueda requerir Z | 256, inclusive. |
| Productos y acumulaciones por celda | Dos productos exactos por activo, hasta 512; hasta 512 adiciones correspondientes a ambos numeradores y 256 para W. Una normalización por componente. |
| Ancho lógico | Magnitudes de entradas escaladas: 2 098 bits; producto: 4 196 bits; W: 2 106 bits sin signo; cada numerador: 4 204 bits de magnitud más signo. Los mismos límites cubren parciales de subconjuntos disjuntos. |
| Operación completa | Hasta 2¹⁹ pares activo/celda de mezcla planificados, sumando ramas, canales y rejillas; equivale a una cota de 2²⁰ productos y 3·2¹⁹ adiciones de referencia. Una combinación Z reutilizada en la misma celda se presupuesta una vez. |

Las cotas se derivan de `Fmax/d < 2²⁰⁹⁸`: multiplicar dos enteros de ese tamaño da menos de `2⁴¹⁹⁶` y sumar hasta `2⁸` magnitudes agrega a lo sumo ocho bits. Se reserva presupuesto antes de comenzar: para pesos dependientes de datos, usar cotas superiores certificadas por ámbito, o contar todos los modelos declarados si no se puede certificar una menor. Presupuestar toda celda donde la configuración pueda requerir Z, aunque la ruta finalmente elegida lo omita. Evaluar las cotas con enteros exactos. Un exceso en prevalidación produce `cpx_mix_resource_limit` como evento de operación, sin visitar celdas; incumplir en una celda una cota declarada produce el mismo motivo como evento de celda. No truncar modelos, cambiar de ruta ni usar el presupuesto de voto.

**Equivalencia.** Cada parcial representa un subconjunto disjunto; solo se combinan enteros exactos y se redondea tras completar la reducción. Los límites se cargan por la evaluación lógica, no por hilos, fusiones de parciales, tiempo de pared o reintentos. La implementación debe poder usar el recorrido secuencial con el presupuesto reservado; si no puede reservarlo, rechaza la operación antes de empezar con `cpx_mix_exact_resource_exhausted`. En paralelo se conserva el mismo orden lógico de fallos y diagnósticos (§H5-N04). Un fallo de infraestructura que impida concluir ese orden aborta la operación como tal: no se atribuye a la primera celda que respondió ni se presenta como resultado numérico equivalente.

**Casos límite:** 256 activos entran en el presupuesto local si se cumple el global; 257 se rechazan. Dos parciales de signo opuesto y la misma magnitud se cancelan exactamente incluso si los productos individuales excederían binary64.

## H5-N02 — Rango del ratio de magnitud

Con compuerta abierta y operandos válidos, mantener `Nₖ=max(|Sₖ|,num_eps)`, `D=max(|X|,den_eps_amp)`, `qₖ=Nₖ/D`. Ambos pisos son finitos, positivos y en amplitud; el estabilizador aditivo de potencia del ratio complejo queda fuera de esta regla. Sea `Fmax=(2−2⁻⁵²)·2¹⁰²³`. Se propone que los valores positivos **que la ruta exige representar como ratio o ganancia** pertenezcan al intervalo cerrado `[d,Fmax]` antes del redondeo; un cero explícito del fallback no es un ratio positivo. Evaluar los límites con referencia matemática o cotas que certifiquen la misma decisión, sin saturar ni sustituir por cero.

| Ruta | Intermedios y salida | Garantía y rechazo |
|---|---|---|
| Aritmética | Cada q activo está sujeto al rango representable del perfil: comprobar `d·D ≤ Nₖ ≤ Fmax·D` sin desbordar los productos. Un q superior o inferior se rechaza con `magnitude_ratio_above_range` o `magnitude_ratio_below_range`, por orden de modelo, incluso si su peso pequeño ocultaría el exceso en el agregado. En la media, conservar los q como cocientes matemáticos: `A = (Σ uₖNₖ)/((Σ uₖ)D)`. Usar escala común, aritmética exacta o cotas certificadas; no acumular cocientes ya redondeados. | Con pesos válidos y q admitidos, `min q ≤ A ≤ max q`: el agregado normalizado no puede desbordar ni caer bajo d. Si desborda un producto o una masa **no normalizada** en una evaluación ingenua, resolver con escala o aritmética exacta. Si no se puede certificar dentro del presupuesto, rechazar con `magnitude_precision_limit`. Un agregado demostrado fuera del intervalo con entradas admitidas contradice la referencia: registrar fallo del perfil. |
| Logarítmica | No representa q individuales: usa `ℓₖ=ln(Nₖ)−ln(D)`, `L=(Σ uₖℓₖ)/(Σ uₖ)`. Un q teórico por debajo de d o por encima de Fmax no es por sí solo motivo de rechazo. Comprobar `ln(d) ≤ L ≤ ln(Fmax)` antes de exponenciar, y obtener `G=exp(L)` con evaluación certificada. | Rechazar el agregado fuera de rango con `log_gain_below_range` o `log_gain_above_range`; no devolver cero o infinito. Aceptar igualdad cuando se certifica. El camino logarítmico preserva la identidad geométrica en la referencia sin formar cocientes o exponenciales desbordados. |

El techo de ganancia de la segunda revisión se aplica **después** de validar el agregado sin recorte, en el dominio en que se pueda certificar. Redondear la ganancia final una sola vez, al más cercano con empate al par. Propuesta de límite común para certificación por intervalos: precisión de significando de 128, 256, 512, 1 024, 2 048 y 4 096 bits, con exponentes escalados y cotas exteriores. Exigir que el intervalo certifique lado y redondeo; un caso exactamente en frontera o empate puede certificarse algebraicamente (p. ej., todos los q iguales al valor de frontera), o mediante una referencia exacta acotada a 16 384 bits por entero de trabajo, computando solo operaciones que quepan. Si la secuencia no prueba la decisión y no se dispone de certificado exacto dentro del límite, rechazar con `magnitude_precision_limit` aunque la entrada matemática pudiera ser válida. <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3f1334f5c7a580b2c8700c818c690874892d6c701db3dbd4d6112e278e6ab53b -->

Para hacer comparable la certificación, en cada precisión se redondean los extremos hacia fuera tras cada operación; las magnitudes se acotan a partir de la raíz de la suma exacta de cuadrados y los logaritmos y la exponencial se encierran con extremos dirigidos. En la ruta logarítmica, evaluar los logaritmos de numerador y denominador por separado, acumular los términos ponderados en el orden del manifiesto, dividir por la masa y comparar con las cotas de los límites logarítmicos. Probar primero la certificación exacta de los casos de q idénticos cuando se pueda calcular su valor común dentro del límite. Una ruta rápida puede sustituir el cálculo solo si certifica el mismo resultado de la referencia acotada, incluida su política de rechazo; una biblioteca que solo devuelva un decimal aproximado no sirve como certificado. Los casos de frontera que no puedan demostrarse dentro de los límites quedan fuera de este perfil.

<!-- /coderabbit-ai-generated:v1 -->

**Casos razonados.** Con compuerta abierta, `D=0.5` y `N₁=Fmax`, la ruta aritmética rechaza `q₁=2·Fmax`; con otro q igual a 0.5 y pesos iguales, la logarítmica tiene ganancia teórica `√Fmax` dentro del rango. Con `D=2` y `N₁=d` se obtiene `q₁=d/2`; si otro q=2 y ambos pesos son iguales, la logarítmica da `√d`, también dentro del rango. Si todos los q son `d/2`, la ganancia geométrica queda fuera de rango. Para un único q exactamente d, la salida sin recorte es d, nunca cero. Con `N₁=N₂=Fmax`, `D=1` y pesos brutos iguales y positivos, A=Fmax pese a que la suma sin normalizar de los dos ratios excede Fmax.

## H5-N03 — Masa intermedia, promedio normalizado y agotamiento

| Situación | Regla y diagnóstico |
|---|---|
| Masa de pesos o numeradores brutos fuera de binary64 | Admitidos si están dentro del presupuesto entero. No convertirlos a binary64 antes de normalizar. El desbordamiento de una vía aproximada no crea un evento de rechazo; usar la referencia. |
| Componente exacto normalizado por encima de Fmax en valor absoluto | Comprobar `abs(Aᵣ) ≤ W·(Fmax/d)` y análogamente para la parte imaginaria. Si una comparación falla, rechazar con `cpx_mix_normalized_out_of_range` en la etapa de mezcla. Con pesos activos no negativos y componentes binary64 finitos, la convexidad garantiza ambas desigualdades; un fallo en ese dominio revela incumplimiento del perfil, no una consecuencia normal de una masa grande. |
| No se puede completar la aritmética exacta dentro de recursos | `cpx_mix_exact_resource_exhausted`; distinguirlo de `cpx_mix_resource_limit` por exceder el presupuesto declarado. No redondear anticipadamente ni tratar el error como fase poco fiable. Una cota de bits demostrada que se excede con entradas admitidas indica un fallo de la implementación, no agotamiento legítimo del presupuesto matemático. |

Dos pesos iguales a Fmax y dos fasores iguales a `Fmax+0i` producen `Z=Fmax+0i`: W en unidades reales y ambos productos brutos desbordan binary64; el promedio no. La referencia de fase compara el módulo por cuadrados exactos de componentes canónicos: un módulo matemático superior a Fmax con ambos componentes válidos no constituye desbordamiento del **promedio por componente**, y no se debe materializar ese módulo como binary64 para decidir el umbral.

## H5-N04 — Eventos, prefijo de recorrido y atomicidad

- **Evento de celda:** contiene ámbito `(rama, canal, representación)`, coordenada `(grid_id, trama, bin)`, ordinal lógico, resultado exactamente uno de normal/fallback completado/rechazo, etapa, motivo y modo intentado si corresponde. Para filas agregadas conservar el recuento y la coordenada de ordinal mínimo por clave. `visited_cells` **incluye la celda rechazada**. En un rechazo de celda se retiene el prefijo hasta ella inclusive; la ejecución especulativa posterior no suma eventos ni contadores.
- **Evento de operación:** contiene etapa (prevalidación, infraestructura o finalización), motivo, alcance si se conoce y coordenada null; no incrementa contadores de celda. Un fallo de infraestructura retiene solo el prefijo lógico confirmado; el diagnóstico indica que es incompleto. Si falla la finalización después del recorrido, se retiene la contabilidad completa aunque no exista salida confirmada. Un estado terminal resume la operación; no duplica el rechazo de celda como un segundo error operativo.
- **Precedencia:** se mantiene el orden SDV/SDI, L/R, rejilla por ID, trama y bin de la segunda revisión. Dentro de una celda: estructura, pesos/conjunto activo, finitud/voto requerido, rango de energía y después errores de la vía seleccionada en orden de dependencias. Las nuevas causas de recursos y rango se atribuyen a la etapa que se estaba evaluando; el primer fallo aplicable detiene las etapas dependientes. Si hay varios modelos en una comprobación, manda el orden declarado; para normalización compleja, real antes que imaginaria.
- **Invariantes y salida:** `visited_cells = normal_cells + fallback_cells + rejected_cells`; los contadores de grupos suman su categoría. Un rechazo de celda añade exactamente un rechazado y ningún fallback exitoso. Los resultados internos ya contabilizados conservan sus cifras aunque se aborte. Mantener las salidas en preparación privada: publicar el conjunto de salidas de la operación solo tras finalizarla y verificarlo íntegramente, con visibilidad de todo o nada. En cualquier aborto se descarta la preparación; se puede entregar el diagnóstico, marcado como fallido o incompleto, sin audio ni resultados parciales de la operación.

**Caso límite:** si dos hilos detectan fallos en ordinales 9 y 4, la operación conserva los ordinales 0–4 siempre que el prefijo esté confirmado. Con cuatro celdas normales previas, el resumen es `visited=5, normal=4, fallback=0, rejected=1`. Si esas cinco celdas fueran válidas y luego fallara la finalización, habría `visited=5, rejected=0`, un evento de operación y ninguna salida visible.

## H5-N05 — Rango de energía como restricción de perfil

Para componentes canónicos y finitos del Mix, `E=Re(X)²+Im(X)²` se compara **en valor exacto** con Fmax y con `mix_energy_floor`. Admitir `E=Fmax` y rechazar `E>Fmax` con `energy_out_of_range` antes de la selección de fase o del fallback. Si `0≤E≤mix_energy_floor` y E está en el dominio, es baja energía válida y se sigue el modo correspondiente. No redondear una E positiva pequeña a cero para tomar la decisión. Un componente NaN o infinito es `nonfinite_input` y se rechaza antes de evaluar E. Un intermedio desbordado con E en rango exige una evaluación escalada o exacta; por sí solo no demuestra que E supere el límite.

`energy_out_of_range` identifica una **restricción deliberada del perfil binary64**, no una invalidez acústica, corrupción de datos ni ausencia de fase. Mantiene el dominio de potencia uniforme en compuerta, ratio y diagnóstico, incluso donde un booleano podría obtenerse sin formar E. No autoriza saturar ni reescalar silenciosamente; un perfil posterior con otra escala tendría que declarar la transformación de amplitudes y potencias y de sus umbrales. Ejemplos: `X=2⁶⁰⁰+0i` es una entrada finita que produce `E=2¹²⁰⁰` y se rechaza por rango; `X=2+0i, mix_energy_floor=4` activa la regla inclusiva de baja energía; `X=NaN+0i` se rechaza por entrada no finita.

## Compatibilidad y decisiones para aprobación humana

Se conservan la fórmula común de magnitud con pisos por máximo, la compuerta, la cascada y frontera de fase, el voto exacto con sus límites propios y el aborto sin salida parcial de la segunda revisión. Esta adenda restringe explícitamente el dominio por presupuesto de mezcla y rango de ratios, y detalla la certificación, el orden de rechazo y la trazabilidad. No se otorga equivalencia operacional al documento aprobado ni se modifican estados de aprobación o validación.

1. Ratificar los límites de 256 activos y 2¹⁹ pares para la mezcla exacta, la reserva previa y la separación del presupuesto de voto.
2. Ratificar el rechazo de q fuera de rango solo en la ruta aritmética, el orden de validación y recorte, y el límite de certificación; decidir si un perfil posterior debe admitir más casos de frontera.
3. Aprobar la semántica de publicación atómica, el esquema de eventos y la política de prefijo confirmado ante fallos de infraestructura.
4. Ratificar el techo de potencia y sus implicaciones; cualquier perfil alternativo o cambio de escala requiere autorización separada.

**Dictamen final:** listo para revisión y aprobación documental de Cris; la aprobación efectiva y la implementación siguen pendientes. Sin validación experimental.
