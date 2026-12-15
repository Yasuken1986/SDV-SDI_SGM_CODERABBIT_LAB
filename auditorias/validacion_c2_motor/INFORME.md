<!-- coderabbit-ai-generated:v1 -->

# C2 — Motor inicial de mediana proyectada

Base de código: `79f34b493458bf3ec9ab15f7e421a5b66add867c`, rama aislada `coderabbit/respond-spanish-greeting/a1252bd4`.

## Verificación documental

- Se verificó la [ficha C2 v0.4](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3d5b8847e55817c302f82bae2dbb89c3f7846b6c/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_4.md) en `3d5b8847e55817c302f82bae2dbb89c3f7846b6c` (blob `692121c07343b5e78b5e4c8639380e1a0549d2dd`), junto con su [matriz Core-5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3d5b8847e55817c302f82bae2dbb89c3f7846b6c/auditorias/continuidad/MATRIZ_DECISION_ARQUITECTURA_C2_V0_4.md). El pie de v0.4 conserva «PENDIENTE»; el Documento Maestro v2.0 del 15 de diciembre, §17, registra la aprobación del propietario para ese SHA. Esta entrega usa la revisión exacta, sin sustituirla por una anterior ni modificar los documentos.
- Al consultar G-mini_v2, `main` apuntaba a `9025a4e951763216c53e8af00cd30da59b5886ac`. Allí, [Investigación 2 §8.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L342-L348) conserva «en investigación», mientras el [índice oficial](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/README.md#L15) registra aprobación documental. El estado del texto interno no es una revisión posterior de C2 v0.4 ni revoca el registro explícito del Maestro. Se conserva la discrepancia en las fuentes y se usa I2 para la formulación matemática.

## Uso y alcance

El motor reutiliza de C1 la lectura WAV, hashes, validaciones de geometría y origen documental, revisión independiente, STFT/iSTFT, guardas COLA/NOLA con recorte y exportación sin saturación. C1 se importa sin modificaciones. Cada rama calcula por canal las cinco máscaras proyectadas, las limita individualmente a [0,1], toma el tercer valor ordenado por bin y reconstruye el complemento de esa máscara sobre el Mix. No hay pesos robustos, downmix, resample ni acoplamiento entre ramas.

El esquema local usa el mismo formato de expedientes que [C1](../validacion_c1_motor/INFORME.md), con `profile: "core5"`. Cada lista contiene exactamente cinco archivos, con los cuatro IDs de Core-4, una sola variante MelBand 11 o 4 por rama y `model_id: "M05_HYPERACE"` para el quinto. Core-4 conserva las validaciones de opciones de C1; el especialista usa las claves declaradas `mvsep_sep_type: 40` y `add_opt1` 142 (SDV) o 143 (SDI). El motor no completa opciones implícitas ni supone etiquetas desconocidas del catálogo. Cada entrada declara `target_scope`: `instrumental_full` en SDV, `full_vocal_with_reverb` en SDI. El alcance semántico es declarado, no inferido del audio. La procedencia coteja los artefactos y el registro independiente suministrado externamente.

La configuración de cada rama exige `fusion_domain: "mask_stft"`, `mask_extraction_mode: "projected_real"`, `robust_method: "median"`, `epsilon` positivo y los `stft_params` explícitos del patrón C1. Las dos ramas pueden usar configuraciones distintas. Se requiere un directorio de salida nuevo. Ejemplo para archivos locales autorizados, desde la raíz:

```sh
python -m experimentos.consenso_2.consenso CASO/config.json SALIDA_NUEVA --trusted-review-path REVISION/registry.json
```

Los archivos `SDV.wav` y `SDI.wav` se exportan por rama concluida; `report.json` contiene hashes, modo, configuración, identidad, verificaciones y métricas. El residuo conjunto es diagnóstico y solo se informa cuando existen ambas salidas. Código de salida 0 si concluyen ambas, 2 si hay bloqueo de admisión o cálculo.

## Pruebas y estados

Comando desde la raíz, con el entorno de [dependencias fijadas de C1](../validacion_c1/requirements-ejecucion.txt):

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_2/tests -v
```

Se usó Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. [Log completo](ejecucion.log): **7 métodos PASS, 0 FAIL**, con subcasos. Se verificaron el orden de la mediana, uno y dos atípicos, máscaras de cero, uno y valores intermedios, pérdida de detalle aportado por una minoría, independencia por canal y por rama, dimensiones, frecuencia, valores no finitos, geometría incompatible, cardinalidad K=6 rechazada, identidad del especialista, reconstrucción/exportación, hashes y determinismo de muestras. Los casos de salto, COLA, NOLA y round-trip inválidos produjeron el `BLOCKED` esperado en SDV y conservaron SDI. Los fixtures son generados por las pruebas y se eliminan al terminar.

`PASS` confirma una aserción de prueba o una guarda concreta; `PASS_LIMITED` indica que el flujo local concluyó, sin validar autenticidad acústica o percepción. `FAIL` corresponde a una aserción incumplida. `BLOCKED` indica precondición o comprobación fallida en el motor y puede ser el resultado esperado de un caso sintético. Audio real, MVSEP, descarga o ejecución de modelos, evaluación perceptual y C7: **NOT_EXECUTED**.

La mediana puede suprimir un detalle legítimo presente en solo una o dos estimaciones. Con tres ceros, los otros dos valores positivos no cambian la mediana. Es una limitación del estimador, no una decisión acústica ni una corrección automática. Pendiente de auditoría independiente; la validación sintética no selecciona un método ganador.
