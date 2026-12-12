<!-- coderabbit-ai-generated:v1 -->

# Auditoría de continuidad: Investigaciones 3 y 5

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f726851f06a7bbf79914927bdaf445e40a1f71e5f3daf2963528c280b219a218 -->

**Destinataria:** dirección técnica del proyecto.

**Fecha de la auditoría:** 2026-12-12.

**Alcance:** revisión estática de repositorios y formulación de verificaciones sintéticas; sin ejecución de motores, C7 ni pruebas con canciones.

<!-- /coderabbit-ai-generated:v1 -->
**Convención:** HECHO COMPROBADO identifica evidencia observada; HALLAZGO, una discrepancia o riesgo deducido de ella; PENDIENTE DE VERIFICACIÓN, una hipótesis o comprobación aún no realizada; NO LOCALIZADO, ausencia en el alcance examinado; NO EJECUTADO, una actividad no realizada.

## A. Acceso, revisiones y método

Se accedió mediante la API de GitHub a `Yasuken1986/G-mini_v2` y `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`. Se consultaron los árboles de las siguientes ramas:

| Repositorio | Rama | SHA de cabecera consultado |
|---|---|---|
| G-mini_v2 | `main` | `9025a4e951763216c53e8af00cd30da59b5886ac` |
| G-mini_v2 | `New-ChatGpt` | `b8f5d62f8ba2de54a99f16566e4f0a4ea222fcb3` |
| LAB | `main` | `ec10758c6e31a559250b4280205c94877f0f9f0b` |
| LAB | `test/coderabbit-config-validation` | `ad1effdfb0a5d7509d8c95557ce0b4e5c8194d73` |
| LAB | `coderabbit/respond-to-spanish-greeting/4e10c10e` | `5ab4ddc51fba10b9826d3bd626ea3d1d9347f642` |
| LAB | `coderabbit/use-preferred-name/68ba415c` | `7ff7171b5443cb7a9f0c9561b2bc6da224333dc8` |

Se consultaron directamente los SHA `6c9f2c2215fa08e4fc30b84efdf901f6d8be948e`, `1024c6e369a5c6fb9c3d6bbc093b39778a0e2ce8` y `d297bd691c67a5cb55bbe7948baf61016391f3ae`. Se revisaron el historial del documento Inv5 en ambas ramas, los árboles y mensajes pertinentes de LAB, y el contenido de sus expedientes de auditoría. La búsqueda por nombres, mensajes y expedientes no constituye una búsqueda exhaustiva del texto de todos los archivos históricos.

Fuentes principales inspeccionadas:

- [Investigación 5 en G-mini_v2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md).
- [Módulo Inv3 en LAB](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py).
- [Plan del módulo Inv3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/auditorias/sdv-sdi-sgm/PLAN_IMPLEMENTACION_MODULO_INVESTIGACION_3.md).
- [Primitivas de Inv1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv1.py) y [STFT/OLA](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/motor_base.py).

**Limitación:** no se dispone del entorno local anterior en que habría existido el commit comunicado. La ausencia en GitHub no demuestra su inexistencia en otros equipos, repositorios o referencias inaccesibles.

## B. Investigación 5: rastreo del parche

### Estado del commit y diferencias con la base

**NO LOCALIZADO:** la consulta directa a ambos repositorios por `6c9f2c2215fa08e4fc30b84efdf901f6d8be948e` devolvió HTTP 422, sin commit encontrado. No se puede inspeccionar su diff ni determinar si permanece en un entorno local.

**HECHO COMPROBADO:** la base `1024c6e369a5c6fb9c3d6bbc093b39778a0e2ce8` existe en G-mini_v2. Ambas ramas consultadas tienen el mismo blob del documento Inv5, `e8b980876da75219483dbdcd64af3915a42046a5`. Su historial por ruta contiene, después de la base, el commit [`1f3c0e83fb99b0763ee0f65dd1e3056280f38bfe`](https://github.com/Yasuken1986/G-mini_v2/commit/1f3c0e83fb99b0763ee0f65dd1e3056280f38bfe). El diff de ese documento cambia las declaraciones de estado a aprobación documental; no contiene las correcciones técnicas H5-C01 a H5-C03.

En los expedientes de LAB se encontraron referencias generales a Inv5, sin localizar el parche ni los identificadores H5-C01 a H5-C03. **PENDIENTE DE VERIFICACIÓN:** una publicación equivalente en un archivo histórico no examinado, otro repositorio o un entorno local.

### Estado individual de los hallazgos

| ID | Evidencia publicada | Evaluación |
|---|---|---|
| H5-C01 | El [ratio complejo](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L137-L139) usa `S·X*/(|X|² + ε_den)`, y [`den_eps`](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L287) se define en unidades de amplitud espectral. | **HALLAZGO:** sumar una amplitud a `|X|²` es dimensionalmente incoherente. La corrección del commit ausente no puede evaluarse. |
| H5-C02 | La [fusión de magnitud con fase del Mix](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L106-L114) utiliza `angle(X)`. El [fallback de fase no fiable](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L291-L293) se formula para `magnitude_with_cpx_phase`. | **HALLAZGO:** no se localizó un tratamiento determinista específico de `magnitude_with_mix_phase` para una fase del Mix no fiable. |
| H5-C03 | La [votación](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md#L116-L124) usa umbral `τ ∈ (0,1]` con comparación `≥` y presenta AND/OR sobre todos los modelos. | **HALLAZGO:** con pesos `[1,0]` y votos `[1,0]`, `τ=1` produce 1, mientras que el AND de todos los votos produce 0. Las equivalencias requieren explicitar el conjunto activo `w_k>0`; la comparación `≥` acepta el empate, pero no se desarrolla una política general de desempate. |

La aprobación documental declarada para H5-01–H5-08 no prueba que H5-C01–H5-C03 estén resueltos.

## C. Investigación 3: auditoría estática

### Ubicación y versión

**HECHO COMPROBADO:** `experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py` existe en la rama LAB `coderabbit/use-preferred-name/68ba415c`, con `VERSION = "0.1.0-pilot"`. El blob `6df1f4a3815a9a9c87d946986e3d2662b51444dc` coincide con el de [`d297bd691c67a5cb55bbe7948baf61016391f3ae`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/d297bd691c67a5cb55bbe7948baf61016391f3ae). El historial por ruta identifica como implementación inicial `4ea2aa6017a690860ace9bf950bf99d404c33707`. El módulo no está en el árbol `main` de LAB consultado.

### Contrato e invariantes observados

- La interfaz prevista es `render_consensus(manifest_path, out_dir)`; el incremento restringe el dominio a `mask_stft`, el operador a `subband_soft_gating`, las bandas a bordes Hz explícitos y el procesamiento a L/R independiente.
- [Configuración](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L71-L160): valida campos, números finitos, bordes ascendentes que cubren DC a Nyquist, bandas con bins, kernels HPSS impares y rangos de suavizado y guardas.
- [Priors y perfiles](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L281-L319): `prior_weights` es obligatorio, como literal `"uniform"` o mapa por ID de vectores por banda. Los pesos declarados son estrictamente positivos y convexos; tras la admisión se seleccionan por ID y se renormalizan. Los perfiles admitidos tienen forma `(bandas, 3)` por modelo.
- [Pisos](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L517-L523): `projected_real` exige `projected_epsilon_power` para el denominador de potencia; `magnitude_ratio` exige `magnitude_epsilon_amplitude` para el de amplitud. Ambos deben ser explícitos y positivos; el informe registra modo, valor, unidades y escala STFT.
- [Entradas y admisión](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L163-L261): comprueba cabeceras, longitud, hashes, muestras finitas, origen, linaje y acreditación documental de alineación. El Mix admite FLOAT/PCM16/PCM24; las estimaciones del piloto requieren FLOAT. Una rama con menos de dos entradas queda suspendida; para dos se requiere complementariedad documentada.
- [Operaciones adaptativas](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L376-L514): rasgos por banda y riesgos por modelo alimentan softmax, suavizado e interpolación; valores inválidos activan fallback al prior. La síntesis mantiene estados separados por canal. El halo HPSS centrado utiliza contexto temporal futuro; la causalidad indicada se limita al EMA de pesos.
- La proyección reutilizada de Inv1 opera en complejo de 128 bits y comprueba forma y finitud; la lectura convierte muestras a `float64`. Las salidas previstas son WAV FLOAT, con comprobaciones de cobertura y roundtrip. No se ha ejecutado esa ruta en esta auditoría.

### Hallazgos y límites

1. **HALLAZGO — estructura de perfiles:** [`_weights_config`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L308-L318) itera `source[key]` antes de validar completamente su tipo. Un perfil `null` puede generar `TypeError` en vez de un error de configuración controlado. Deducción estática; no ejecutada.
2. **HALLAZGO — contradicción de identidad:** [`_linked`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L187-L192) retorna al comparar un hash coincidente sin contrastar un posible `session_id` contradictorio, pese a que su comentario dice «sin contradicción». **PENDIENTE DE VERIFICACIÓN:** política de rechazo deseada para metadatos simultáneos contradictorios.
3. **RIESGO — calibración y evidencia:** rangos válidos no calibran pisos ni heurísticas. `VERIFIED` acredita coherencia documental y no demuestra alineación acústica ni calidad perceptual.
4. **DIFERENCIA DOCUMENTAL:** el cierre documental de Inv3 en G-mini_v2 aún dice «no implementado»; el incremento de LAB es posterior. Las afirmaciones deben interpretarse por repositorio y revisión.
5. **NO LOCALIZADO:** prueba o informe sintético específicamente identificado como Inv3 entre los nombres y archivos examinados. Existen informes de Inv1, Inv2 e Inv4; no se les atribuye cobertura de Inv3. No se descartan pruebas en archivos no identificados.

### Estados de ejecución

El informe inicializa `C7 = NOT_EXECUTED`, `experimental_validation = NOT_EXECUTED` y `processing_status = NOT_EXECUTED`. Si se invoca la ruta de síntesis con ambas ramas admitidas y se completa la exportación, el código cambia `processing_status` a `EXECUTED`, mientras mantiene los otros dos campos como inicializados. [Evidencia](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/7ff7171b5443cb7a9f0c9561b2bc6da224333dc8/experimentos/v2_evaluaciones/elis/motor/consenso_inv3.py#L644-L683).

**NO EJECUTADO:** el módulo y la síntesis durante esta auditoría. La presencia de un valor inicial en código no prueba el estado de ejecuciones ajenas.

## D. Propuesta de verificación sintética de Inv3

**Estado: PROPUESTA, NO EJECUTADA.** Los casos se plantean con tensores en memoria y dependencias simuladas donde se necesiten registros de entrada. No requieren audio real, canciones ni C7. No invocar `render_consensus` ni síntesis para estos casos sin autorización específica posterior. Usar tolerancias numéricas explícitas y registrar las versiones del entorno si se autoriza su ejecución.

| Caso y objetivo | Entradas | Resultado esperado y criterio PASS/FAIL | Defecto que detectaría |
|---|---|---|---|
| D1. Identidad de priors | Dos IDs `A,B`, una banda, prior `A:0.25, B:0.75`; cambiar el orden de admisión. | PASS si cada ID conserva su peso y la suma por banda es 1 dentro de tolerancia; FAIL ante reasignación o suma incorrecta. | Asociación por posición. |
| D2. Validación de priors | Omitir `prior_weights`; suministrar lista posicional, ID desconocido, peso cero o suma distinta de 1. | PASS si cada entrada inválida es rechazada; FAIL si se acepta. | Priors ausentes, no convexos o sin identidad. |
| D3. Dimensión de pisos | `X=S=3+4j`; usar piso 1 en cada modo por separado. | PASS si proyección da `25/26` y razón de magnitud `5/6`, y se rechaza el piso faltante o del otro modo; FAIL en caso contrario. | Intercambio de amplitud y potencia. |
| D4. Estructura de perfiles | Perfil `null`, matriz con forma distinta de `(B,3)` y fila cuya suma difiere de 1. | PASS si se rechazan con diagnóstico de configuración claro; FAIL si se aceptan o aparece excepción de tipo inesperada. | Tratamiento inconsistente de tipos y dimensiones. |
| D5. Fallback numérico | Prior `[0.25,0.75]`, una banda, indicador `NaN`; sin estado anterior. | PASS si la celda usa el prior y aumenta el contador correspondiente; FAIL si emite valores no finitos, otro peso o carece de diagnóstico. | Propagación u ocultación de valores inválidos. |
| D6. Cardinalidad | Simular admisión con una entrada válida; repetir con dos y sin respaldo de complementariedad. | PASS si ambas ramas se suspenden con motivo y sin salida presentada; FAIL si se habilita síntesis. | Elusión de requisitos de admisión. |
| D7. Independencia L/R | Dos conjuntos sintéticos independientes; alterar únicamente L, manteniendo configuración y estado inicial. | PASS si los resultados de R son iguales dentro de tolerancia; FAIL si R cambia. | Estado compartido accidental entre canales. |
| D8. Estados suspendidos | Construir el diagnóstico con dependencias simuladas y al menos una rama suspendida. | PASS si los tres estados permanecen `NOT_EXECUTED` y no se presentan salidas; FAIL ante contradicción. | Informe de procesamiento incorrecto. |
| D9. Vínculo contradictorio | Registro con hash del Mix correcto y `session_id` distinto al del Mix. | Registrar el comportamiento observado y compararlo con la política que establezca dirección técnica; hasta entonces no asignar PASS/FAIL normativo. | Ambigüedad entre hash y sesión. |

**Límites:** estos casos podrían evaluar invariantes y errores controlados. No demostrarían alineación acústica, calidad auditiva, calibración, eficacia en canciones, rendimiento ni validación experimental.

## E. Conclusión y próximos elementos de decisión

- **HECHO COMPROBADO:** Inv3 está en una rama publicada de LAB; el documento Inv5 es idéntico en las dos ramas de G-mini_v2 consultadas.
- **HALLAZGO:** las tres discrepancias H5 siguen visibles en ese documento; Inv3 presenta los riesgos estáticos descritos.
- **PENDIENTE DE VERIFICACIÓN:** localizar e inspeccionar el diff de `6c9f2c2` o una publicación equivalente, decidir la política de metadatos contradictorios y, únicamente bajo autorización posterior, ejecutar los casos sintéticos acordados.
- **NO LOCALIZADO:** el commit comunicado en los dos repositorios consultados y pruebas específicamente identificadas para Inv3 en el alcance examinado.
- **NO EJECUTADO:** C7, motores de audio, canciones y la propuesta sintética. No se declara aprobación global ni validación experimental.
