<!-- coderabbit-ai-generated:v1 -->

# C1 — Caracterización sintética de coherencia de fase V0.1

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2dc383c5dd3dae6e92f23761d6c1825350d9365640add121218a1d0f7d53d874 -->

**Base y padre directo del commit experimental:** `6921a048a183dfd45635e234d910c5595c609c37`.

**Rama:**

<!-- /coderabbit-ai-generated:v1 --> `coderabbit/c1-complex-phase-characterization-v0-1/a1252bd4`.

## Resultado

**9 PASS, 0 FAIL, 0 NOT_EXECUTED entre los casos seleccionados.** Los subcasos también se ejecutaron. El experimento muestra que ambas métricas aportan información complementaria: R mide cuánta magnitud conserva la suma compleja ponderada; γ informa del acuerdo de fase entre dos guías aun cuando su peso o amplitud apenas afecten esa suma. Se recomienda considerar ambas como diagnósticos, sin usarlas como compuerta de admisión.

## Método y soporte

Se usaron matrices deterministas `complex128` de forma `(K, 2, T, F)`, con componentes binary64, L y R separados y sin semilla aleatoria. R es el módulo de la suma compleja ponderada dividido por la suma ponderada de módulos. γ es el producto escalar de dos fasores normalizado por sus módulos, es decir, el coseno de su diferencia angular. El escalado binario por potencias de dos evita formar productos de módulos extremos; para R se incorpora el exponente del peso antes de escalar al exponente común de la celda. Las reducciones usan `math.fsum` en orden fijo.

En aritmético se usa `1/K`; en estático se valida el vector explícito, con la misma tolerancia de suma `1e-12` que C1 estático y sin renormalizar. Una guía de peso cero no contribuye a R. Por defecto γ excluye sus pares; con la opción de inclusión los pares miden desacuerdo angular disponible, aunque una guía no tenga influencia en el consenso. No se promedian canales ni pares.

R se calcula siempre que exista alguna contribución no nula. Con una sola, el valor 1 no acredita acuerdo entre guías; el conteo de contribuyentes permite distinguirlo. Si no existe contribución, R queda indefinida. γ queda indefinida cuando cualquiera de las dos amplitudes no supera el piso experimental inclusivo de exclusión. El piso está expresado en amplitud, vale cero en el experimento base y afecta exclusivamente a γ y al conteo de soporte, no al cálculo de R. Se usa `NaN` como marcador explícito de indefinición; no se divide por cero. La comparación con un piso positivo usa el módulo redondeado en la escala de cada guía. Los valores de piso de los fixtures no son parámetros de admisión.

La tolerancia absoluta de los oráculos es `16 × ulp(1)` (aprox. 3,55e-15), pues los resultados son adimensionales, acotados en módulo por 1 y se componen de pocas operaciones binary64 por celda. Solo se ajustan al extremo del rango desviaciones de redondeo dentro de `8 × ulp(1)`; las mayores se rechazan. Estas tolerancias de la caracterización no son cotas universales de error, criterios acústicos ni umbrales de bloqueo. Cerca de una cancelación o con exponentes muy dispares pueden perderse contribuciones menores que la resolución de la escala común; el método no certifica redondeo correcto.

## Casos ejecutados

| Caso | Estado | Resultado |
|---|---|---|
| `equal_phase_and_cardinality` | PASS | K=2, 3, 4; amplitudes distintas, pesos aritméticos y estáticos uniformes; R y γ iguales a 1. |
| `analytic_angles_and_total_cancellation` | PASS | π/3: R≈0,866025 y γ=0,5; π/2: R≈0,707107 y γ=0; π: R=0 y γ=−1. También cancelación exacta con cuatro guías y parcial con tres. |
| `same_angle_different_retention` | PASS | Disidente débil o dominante: R≈0,984496 pese a γ=−1. Con amplitudes iguales y pesos 7/8 y 1/8: R=0,75 y γ=−1. |
| `zero_weight_pairs_and_subnormal_weight` | PASS | Incluir pares de peso cero muestra dos relaciones adicionales sin cambiar R. Una contribución de peso y amplitud subnormales sigue visible cuando es la única. |
| `silence_support_and_experimental_floor` | PASS | Silencio total: ambos indefinidos. Una guía nula: R=1, γ indefinida. Piso experimental 1e-250: excluye el par en la igualdad y reduce el soporte de 2 a 1 sin cambiar R. |
| `time_frequency_and_stereo_locality` | PASS | Desfases y amplitudes distintos por trama y banda. L coincide mientras R se cancela en un bin, y al revés en otro. Perturbar L deja R intacto. |
| `common_rotation_and_pair_symmetry` | PASS | Rotar todos los fasores preserva R y γ; invertir el orden del par preserva γ. |
| `extremes_bounds_and_determinism` | PASS | Subnormales, 1e-300, 1e300 y componentes máximos finitos: R≈0,707107 y γ=0. Repeticiones idénticas byte a byte; entradas intactas. |
| `rejects_invalid_weights_and_geometry` | PASS | Rechaza NaN, infinito, negativos, suma inválida, formas incorrectas y pisos inválidos, sin reparación de entradas. |

## Reproducción y archivos

Ubuntu 26.04.1 LTS x86_64, CPython 3.14.4 y NumPy 2.5.5. Desde la raíz del repositorio, en un entorno Python con NumPy:

```sh
python -B -m unittest discover -v -s experimentos/consenso_1/phase_characterization
sha256sum -c auditorias/validacion_c1_complex_phase_characterization/SHA256SUMS
```

[Pruebas completas](pruebas.log) y [mediciones representativas](mediciones.log). El manifiesto incluye los SHA-256 del código, las pruebas, los registros y este documento. El propio manifiesto se identifica por separado para evitar autorreferencia. No hubo fallos en la ejecución de la suite. Los únicos archivos añadidos pertenecen a las dos rutas autorizadas.

**NOT_EXECUTED:** motor de producción, regresiones históricas, Termux, música real, MVSEP, evaluación perceptual y C7. Las métricas no identifican la guía acústicamente correcta ni distinguen un error de fase de contenido legítimamente distinto. No acreditan alineación real ni justifican un piso o umbral universal. La comparación musical de máscaras puede avanzar por separado cuando Will la autorice. La decisión sobre el futuro uso de los diagnósticos corresponde a Cris y Will.
