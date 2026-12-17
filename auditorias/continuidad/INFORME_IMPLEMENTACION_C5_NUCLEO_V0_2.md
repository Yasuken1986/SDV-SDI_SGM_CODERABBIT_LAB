<!-- coderabbit-ai-generated:v1 -->

# Informe de implementación — C5-NÚCLEO v0.2

**IMPLEMENTADO — PENDIENTE DE AUDITORÍA TÉCNICA.** Rama aislada `coderabbit/c5-nucleo-v0-2/a1252bd4`, con base `83f2f181ca98899416bf2bed362ec6251bbf9668`. El cambio añade el [núcleo](../../experimentos/consenso_5/nucleo_log_ratios.py) y este informe.

## Fuentes y alcance

- [Especificación v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/415eaa32a7ca4b972fde9dfd101d0b5943a74922/auditorias/continuidad/ESPECIFICACION_OPERATIVA_C5_NUCLEO_V0_2.md), commit `415eaa32a7ca4b972fde9dfd101d0b5943a74922`.
- [Aclaración final](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/83f2f181ca98899416bf2bed362ec6251bbf9668/auditorias/continuidad/ACLARACION_FINAL_C5_NUCLEO_V0_2.md), commit `83f2f181ca98899416bf2bed362ec6251bbf9668`.
- [Revisión técnica R01–R05](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/b386f32d909de33aafd466069953f5120dea6680/auditorias/continuidad/REVISION_TECNICA_C5_NUCLEO_V0_1.md), commit `b386f32d909de33aafd466069953f5120dea6680`.

La función `aggregate_log_ratios(log_ratios, weights)` calcula únicamente el log-agregado. Usa Python y su biblioteca estándar, sin dependencias añadidas. El entorno binary64 con empates al par y subnormales graduales es una precondición del contrato. El núcleo no modifica el entorno ni intenta certificarlo.

## Trazabilidad

| Requisito | Implementación |
| --- | --- |
| v0.2 §1 y §3, etapas 1–4; R01/R04/R05 | [Validación de entradas](../../experimentos/consenso_5/nucleo_log_ratios.py#L18-L41): tipos nativos exactos, parejas posicionales y K mínimo. Primero se revisan todos los pesos y se determina el activo a partir del peso original; ambos ceros quedan fuera. Antes de leer valores activos se comprueba que haya masa. Los log-ratios con peso cero solo pasan una comprobación de tipo. |
| v0.2 §2.1; R02 | [Atajos de identidad](../../experimentos/consenso_5/nucleo_log_ratios.py#L43-L46): después de completar la validación, se usa el primer log-ratio activo original si es el único o todos coinciden. Se conserva su representación, incluido el signo del cero. |
| v0.2 §2.2 y §3, etapa 5; R03/R04 | [Normalización](../../experimentos/consenso_5/nucleo_log_ratios.py#L48-L72): máximo sobre activos, divisiones para producir `uₖ`, `math.fsum` para la masa y divisiones para producir `alphaₖ`. Ambos barridos conservan el orden original. Una pérdida de positividad por cero de redondeo produce `WEIGHT_PRECISION_LIMIT`; otras violaciones de normalización producen `WEIGHT_NORMALIZATION_FAILURE`. |
| v0.2 §§2.3–2.4 y §3, etapas 6–7; aclaración §1 | [Reducción y guarda](../../experimentos/consenso_5/nucleo_log_ratios.py#L74-L88): productos separados, luego `math.fsum` en el orden declarado. Un producto redondeado a cero no cambia el número de activos. Los no finitos o el desbordamiento de la reducción producen `NONFINITE_AGGREGATE`; un agregado finito fuera del intervalo inclusivo produce `NUMERIC_INVARIANT_FAIL`. La guarda no afirma exactitud y no se aplican tolerancias ni recortes. |
| v0.2 §§1, 3 y 5; R04/R05 | [Error](../../experimentos/consenso_5/nucleo_log_ratios.py#L5-L9) y [éxito](../../experimentos/consenso_5/nucleo_log_ratios.py#L89-L94): un error no contiene agregado ni resultado parcial; si corresponde, `index` es posicional y empieza en cero. En éxito se informan los dos contadores. Todas las variables de cálculo son locales; cada llamada SDV-L, SDV-R, SDI-L o SDI-R recibe sus propios argumentos y no comparte estado. |
| v0.2 §4; aclaración §§1–2 | El oráculo racional, las tolerancias particulares de fixtures y N16 quedan reservados a la futura campaña. La API de producción tiene solo dos argumentos y carece de inyección de fallos. |

Un fallo externo como falta de memoria no se transforma en un código de entrada inválida. El núcleo no convierte tipos, no reintenta con otra reducción y no incorpora FMA, paralelismo ni estado compartido.

## Verificaciones efectuadas

- Confirmación del SHA base y de que los commits de especificación y revisión forman parte de su ascendencia; lectura conjunta de las tres fuentes.
- Cotejo manual de precedencia, retornos, operaciones binary64, límites de masa, intervalo final y dependencias. Los documentos del contrato permanecen idénticos en el diff.
- Análisis sintáctico con `ast.parse` en Python 3.14.4 sobre el texto del archivo, sin importar el módulo ni invocar el operador. Revisión de alcance y formato del diff con Git.
- SHA-256 del archivo de producción: `737b62087d26191d4625a5f7b729bae200648caac937a71b723dc27672b6ae10`.

**NOT_EXECUTED:** matriz N01–N16, incluida la inyección interna de N16; demás pruebas; WAV y audio real; modelos, MVSEP y C7. No hubo integración, STFT, iSTFT o síntesis. Este informe no certifica exactitud universal, funcionamiento ni aptitud para integración. Queda pendiente la auditoría de Cris y una autorización separada para ejecutar pruebas.
