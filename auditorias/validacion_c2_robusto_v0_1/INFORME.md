<!-- coderabbit-ai-generated:v1 -->

# C2 v0.1 — Consenso robusto sintético

**Implementado y sometido a validación sintética; pendiente de auditoría independiente de Cris.** Rama `coderabbit/c2-robusto-v0-1/a1252bd4`, base y padre directo `c67b5515fcceac3ab9b9a3a9b0998c7b03fa4694`. Se comprobó antes de editar que el checkout estaba limpio y que la rama de origen apuntaba a ese SHA. El commit de entrega se identifica con `git log -1 --format=%H -- auditorias/validacion_c2_robusto_v0_1/INFORME.md`.

Fuentes: [I2 §§3.2, 6.1–6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md), [C2 v0.4](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3d5b8847e55817c302f82bae2dbb89c3f7846b6c/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_4.md) y [Antigravity V2, ficha C2](https://github.com/Yasuken1986/Antigravity-G-mini/blob/d2cf9bb720850d5f75c0c72647aa78d0da0dbc38/informes/02_FICHAS_INDIVIDUALES_C1_C2_C3_V2.md#L75). El mínimo Tukey de cuatro es propio de esta versión; I2 admite tres y recomienda cuatro.

## API y operación

`consensuar_rama(contexto, guias, *, fusion_domain, robust_method, params)` devuelve `(máscara, informe)`. Solo acepta `mask_stft / projected_real`. La admisión sintética del adaptador verifica lote, forma, rango, rejilla, identidad declarada y hash de máscara; no autentica procedencia real. Se extrajo esa admisión para reutilizarla sin calcular una mediana innecesaria. El adaptador público anterior sigue llamando a la misma mediana; el núcleo de mediana y el coordinador quedaron intactos. `coordinar_ramas` coteja la identidad declarada del Mix con el coordinador existente, sin combinar máscaras de ramas distintas.

La salida tiene forma `(2,T,F)`; todos los estadísticos se reducen solo sobre el eje de modelos. El perfil de referencia es K=5; se rechaza K=2. Para K=3 se admiten mediana, Huber y recortes compatibles con un núcleo de dos o más (no bilateral unitario). Nunca se acepta una máscara de entrada no finita o fuera de [0,1].

| Método | Regla | Parámetros explícitos |
| --- | --- | --- |
| `median` | Valor central si K impar, promedio de los dos centrales si K par. | Diccionario vacío. |
| `trimmed_mean` | Ordenar y promediar el núcleo central. Colas iguales: simétrico; distintas: asimétrico. | `p_low,p_high` enteros no negativos; núcleo ≥2. |
| `winsorized_mean` | Sustituir cada extremo por la frontera correspondiente del núcleo, dividir entre K. | Mismos conteos y núcleo que recortada. |
| `huber_irls` | Mediana inicial; escala fija `max(1.4826·MAD,sigma_min)`; peso 1 dentro de `delta`, `delta/abs(u)` fuera, con residuo normalizado `u`. | `delta,sigma_min,tol,den_eps` positivos y finitos; `max_iters` entero ≥1. |
| `tukey_biweight_irls` | Misma inicialización y escala; peso `(1−(u/c_T)²)²` si `abs(u)<c_T`, cero en otro caso. | `c_T` en lugar de `delta`; demás guardas iguales; K≥4. |

Los dos IRLS usan prior uniforme `1/K` de I2 y parada estricta `abs(Δ)<tol`. No se ofrece una configuración de prior no uniforme para esta versión. Una masa finita `≤den_eps` retorna la mediana válida y suma `irls_fallback_zero_weight`; el evento indica que no hubo convergencia. Al agotar iteraciones se compara el objetivo del candidato finito, acotado según I2, con el inicial bajo la misma escala y pesos base. Huber conserva el inicial si el candidato no mejora; Tukey bloquea el empate sin publicar máscara. Un último iterado no finito retorna la mediana y cuenta como no convergencia. Un intermedio u objetivo inválido bloquea la rama, sin confundirse con masa insuficiente. Los eventos incluyen motivo, coordenada e iteración; el reporte conserva contadores de fallback y no convergencia. Una salida fuera de rango o no finita se bloquea; no se corrigen entradas.

**Comparación sobre máscaras, sin llamar a C1.** La referencia aritmética de `(0,⅛,⅜,⅝,1)` dio 0.425; recorte simétrico y winsorización bilateral dieron 0.375, recorte inferior cero/superior uno dio 0.28125 y winsorización con esos conteos dio 0.35. Con cuatro valores 0.25 y un 1, la referencia aritmética es 0.4 y mediana y Tukey dieron 0.25. Con `(0,0,1)`, Huber dio aproximadamente 0.25 con `delta=.5` frente a la referencia aritmética 1/3; con `delta=1` recuperó 1/3. El ensayo con mayoría degradada muestra que la mediana puede seguir la mayoría degradada. Estas observaciones no atribuyen calidad acústica.

## Campaña

- **Corrida definitiva:** 52 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED dentro de la selección. Son 15 pruebas nuevas y 37 regresiones de los tres componentes C2 reutilizados. Los bloqueos esperados del operador (incluidos empate Tukey e intermedio inválido) son aserciones de pruebas PASS. El [log íntegro](ejecucion.log) lista cada resultado.
- **Corrida inicial:** 50 PASS y 1 FAIL en 51 pruebas. El fixture Tukey incluía una celda R modificada por el generador: en ocho iteraciones, esa celda agotó el presupuesto y 11 convergieron. Se conserva [el log inicial](intento_inicial.log); la prueba de convergencia usa explícitamente 40 iteraciones y se añadió un caso separado de agotamiento. No se relajó la parada ni se transformó un respaldo en convergencia.
- Cada fixture nueva de ejecución se llama dos veces y compara máscara, reporte y entradas. Los oráculos son exactos salvo comparaciones Huber con errores absolutos de `1e-9` o `1e-15`, explicitados en las pruebas. Parámetros de fixture, no valores predeterminados: recortes `(1,1)` y `(0,1)`; escala mínima 1 normalmente; Huber delta 0.5 o 1; Tukey c_T 1, 0.5 o 0.01; iteraciones 1, 8, 30 o 40; `tol=1e-10`, `den_eps=1e-12` salvo el caso de frontera igual a 1. La escala subnormal para intermedio inválido es deliberada.
- El empate Tukey, el último iterado no finito y las salidas inválidas se comprobaron con inyección **exclusiva del arnés**. El intermedio inválido y todos los pesos cero se reprodujeron naturalmente mediante matrices y parámetros. No se añadió una ruta de inyección a producción.

Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, un hilo OpenBLAS. Desde la raíz, con NumPy 2.5.5 disponible en el entorno de prueba:

```bash
set -o pipefail
PYTHONPATH=experimentos/consenso_2 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /tmp/c3-s08-venv/bin/python -m unittest discover -s experimentos/consenso_2/tests -v 2>&1 | tee /tmp/c2-robusto-reproduccion.log
sha256sum -c auditorias/validacion_c2_robusto_v0_1/SHA256SUMS
```

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:fe03893dff16d50ea1ff01b5817916e71f1c3011392e2031168d955d2fa484b6 -->

[SHA-256 de fuentes y artefactos](SHA256SUMS). Se modificó `adaptador_mascaras.py`; se añadieron `consenso_robusto.py`, `tests/test_consenso_robusto.py`, este informe, ambos logs y el inventario de hashes. No se modificaron C1, otros consensos ni los documentos contractuales. No se evaluaron rendimiento masivo, audio real, WAV, percepción, modelos, MVSEP, integración ni C7. **C7: NOT_EXECUTED.**

## Resolución correctiva — estados de admisión, ejecución y convergencia

**Base y padre directo:** `9318d69a08aa6966e49bde5ee9a4b3b5fbb332d0` (padre histórico de esa implementación: `c67b5515fcceac3ab9b9a3a9b0998c7b03fa4694`). Rama de entrega: `coderabbit/c2-reporte-irls/a1252bd4`. El commit que introduce esta sección puede identificarse mediante `git log -1 --format=%H -- auditorias/validacion_c2_robusto_v0_1/INFORME.md` desde el commit publicado; su diff es contra el padre directo indicado.

| Campo | Significado |
| --- | --- |
| `admission_status` | Copia el estado del adaptador antes de calcular: `PASS_LIMITED` para el lote admitido o `BLOCKED` para el lote rechazado. |
| `consensus_execution_status` | `COMPLETED` solo tras verificar una máscara publicable; en los retornos bloqueados es `BLOCKED` y la máscara es `None`. |
| `irls_convergence_status` | `NOT_APPLICABLE` para métodos sin IRLS. En IRLS completado, `FULL_CONVERGENCE` exige que todas las celdas hayan convergido; `PARTIAL_FALLBACK` indica al menos una celda válida resuelta sin converger. En IRLS bloqueado es `null`: no hay resultado de rama al que asignar convergencia. Los diagnósticos previos se conservan. |
| `status` | Campo legado: `PASS_LIMITED` indica que se devuelve una máscara dentro del alcance del piloto, incluso si hubo fallback; `BLOCKED` indica ausencia de máscara. El coordinador sigue consumiéndolo. No certifica convergencia ni validación acústica. |

Se conservaron `irls_counts`, `irls_fallback_zero_weight`, `irls_non_converged` e `irls_events`. El diff de producción solo inicializa y finaliza los campos de reporte; no cambia fórmulas, parámetros, tolerancias, guardas ni parada.

### Validación focalizada

Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5; solo matrices en memoria. **Corrida final: 7 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED** en la selección. Se hizo una corrida preliminar de los mismos siete métodos (todos pasaron) antes de añadir una comprobación de tipo de método a la cobertura de compatibilidad. Los bloqueos esperados de la función son aserciones que pasaron, no pruebas bloqueadas. Las 52 pruebas históricas no se repitieron.

| Caso focalizado | Resultado |
| --- | --- |
| Sin IRLS | PASS: `NOT_APPLICABLE`. |
| Todas las celdas convergen | PASS: `FULL_CONVERGENCE` y contador igual a la cantidad de celdas. |
| Fallback válido o candidato no convergido | PASS: máscara disponible y `PARTIAL_FALLBACK`. |
| Empate Tukey inyectado en el arnés | PASS: `BLOCKED`, diagnóstico de empate, sin máscara ni convergencia. |
| Intermedio inválido con escala subnormal | PASS: `BLOCKED`, sin máscara y sin diagnóstico de denominador bajo. |
| Último iterado no finito inyectado en el arnés | PASS: mediana inicial, eventos no convergentes y `PARTIAL_FALLBACK`. |
| Compatibilidad | PASS: estados anteriores, motivos, admisión fallida frente a configuración inválida y consumo por el coordinador. |

```bash
p=experimentos/consenso_2
PYTHONPATH="$p:$p/tests" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 \
  /tmp/c3-s08-venv/bin/python -m unittest -v test_consenso_robusto.ReporteCorrectivoTest
sha256sum -c auditorias/validacion_c2_robusto_v0_1/SHA256SUMS
```

Archivos modificados: `experimentos/consenso_2/consenso_robusto.py`, `experimentos/consenso_2/tests/test_consenso_robusto.py`, este informe y [`SHA256SUMS`](SHA256SUMS). Solo se recalcularon las tres entradas correspondientes a los archivos editados; se comprobaron también los hashes anteriores. No se ejecutaron audio, WAV, modelos, MVSEP, evaluación auditiva, integración ni C7. **C7: NOT_EXECUTED.**

### Investigación 2 — corrección pendiente en el repositorio fuente

Verifiqué en `G-mini_v2/main` fijado a `9025a4e951763216c53e8af00cd30da59b5886ac` que el [encabezado de Investigación 2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L1-L8) dice «en investigación», mientras que el [índice](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/README.md#L11-L15) ya registra aprobación documental tras H9–H14. Esta tarea solo publica en LAB; el archivo fuente de `G-mini_v2` queda sin cambiar. La sustitución preparada afecta únicamente a la línea de estado:

```markdown
**Estado:** **`aprobado documentalmente`** — cierre documental tras auditoría técnica y resolución de H9–H14; **no ejecutado sobre audio real**, **no evaluado auditivamente**, **no implementado como motor de producción** y **sin autorización de validación acústica**.
```

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:cfe537c5f34db32e7d70859aac6319a17c206ab78157f93c19073e8c61bd2a8e -->

No se propone editar el índice ni repetir la auditoría H9–H14.

## Corrección final — métodos inválidos y configuraciones rechazadas

**Base y padre directo:** `365605c35a8cbb2b526339f4fec9ba573174feac`. Rama: `coderabbit/c2-clasificacion-final/a1252bd4`. Esta sección amplía la corrección anterior; la descripción de sus resultados es histórica.

`irls_convergence_status` empieza en `null` y se clasifica solo cuando existe una máscara válida y la ejecución queda en `COMPLETED`. Por tanto, un método inválido o una configuración rechazada devuelve `BLOCKED`, sin máscara y con convergencia `null`. Para un método no IRLS completado se conserva `NOT_APPLICABLE`; las dos categorías IRLS completadas y los campos legados se conservan. No se cambiaron las operaciones del cálculo, sus tolerancias ni el fallback.

### Resultados focalizados

| Prueba | Resultado |
| --- | --- |
| `test_no_irls` | PASS: método válido completado, `NOT_APPLICABLE`. |
| `test_convergencia_completa` | PASS: convergencia completa y contador coherente. |
| `test_fallback_valido` | PASS: máscara disponible y `PARTIAL_FALLBACK`, incluido candidato no convergido. |
| `test_metodo_o_configuracion_rechazados_no_clasifican` | PASS: identificador desconocido, parámetros extra en mediana, núcleo de recorte insuficiente e IRLS sin parámetros; todos bloqueados sin máscara, con `null`. |
| `test_compatibilidad_admision_configuracion_y_coordinador` | PASS: se conservan estados, motivo, IDs admitidos, cardinalidad y uso por el coordinador; los tipos inválidos no reciben `NOT_APPLICABLE`. |

Se cargó además en un módulo aislado el texto del núcleo obtenido mediante `git show 365605c35a8cbb2b526339f4fec9ba573174feac:experimentos/consenso_2/consenso_robusto.py`. Con los mismos datos de `fixture`, la comparación contra el archivo corregido verificó `dtype`, forma, `tobytes()` y reporte completo en siete ejecuciones válidas: mediana `[0,.25,1]`; recortada simétrica `(1,1)`, asimétrica `(0,1)` y winsorizada `(1,1)`, todas sobre `[0,.125,.375,.625,1]`; Huber convergente con cinco valores `.25`, Huber con `max_iters=1` sobre `[0,0,0,1,1]`, y Tukey con `c_T=.01` sobre `[0,.125,.875,1]`. Los parámetros restantes fueron los `H` y `T` de las pruebas. Los siete cotejos dieron igualdad exacta en esas fixtures; no se extrapola a otras entradas.

Comando de las cinco pruebas desde la raíz, Python 3.14.4 y NumPy 2.5.5:

```bash
p=experimentos/consenso_2
export PYTHONPATH="$p:$p/tests" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
c=test_consenso_robusto.ReporteCorrectivoTest
/tmp/c3-s08-venv/bin/python -m unittest -v \
  "$c.test_no_irls" "$c.test_convergencia_completa" "$c.test_fallback_valido" \
  "$c.test_metodo_o_configuracion_rechazados_no_clasifican" \
  "$c.test_compatibilidad_admision_configuracion_y_coordinador"
sha256sum -c auditorias/validacion_c2_robusto_v0_1/SHA256SUMS
```

Se modificaron solo el núcleo, su archivo de pruebas, este informe y [el inventario SHA‑256](SHA256SUMS). Se recalcularon las entradas de los tres archivos editados y se verificó el inventario completo sin reemplazar los hashes de archivos intactos. No se volvieron a ejecutar las campañas históricas. No hubo integración, WAV, audio real, modelos, MVSEP ni evaluación auditiva. **C7: NOT_EXECUTED.**

### G-mini_v2 — propuesta completa, aún pendiente de publicación

Se verificó que `main` continúa en `9025a4e951763216c53e8af00cd30da59b5886ac`. La edición del archivo fuente requiere una tarea con escritura configurada en `G-mini_v2`: esta tarea publica solo en LAB. Siguen pendientes los siguientes cambios localizados sobre [Investigación 2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md):

| Pasaje | Sustitución propuesta |
| --- | --- |
| Línea 7, encabezado | **Estado: aprobado documentalmente** tras auditoría técnica y resolución de H9–H14; no implementado como motor de producción, no ejecutado sobre audio real ni probado auditivamente. |
| Línea 340, sección 8 | **8. Etapa 8 — Cierre documental aprobado tras correcciones H9–H14**. |
| Líneas 345–348, sección 8.1 | **Investigación 2:** aprobado documentalmente tras auditoría técnica y correcciones H9–H14. **Investigación 3:** el cierre de Investigación 2 ya no bloquea su posición en la secuencia documental. **Evaluación real y auditiva de Investigación 2:** no ejecutada / no evaluada. **Motor de producción:** no implementado. |
| Línea 364, nota final | *Investigación 2 aprobada documentalmente tras la auditoría técnica y las correcciones H9–H14. No implementada como motor de producción ni ejecutada sobre audio real o probada auditivamente. No hay método ganador declarado. La calibración empírica queda pendiente de la fase experimental autorizada.* |

Se conserva tal cual la sección 8.3 de calibración y el resto del contenido técnico. No se modifica el índice ni se reabre la auditoría.

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->
