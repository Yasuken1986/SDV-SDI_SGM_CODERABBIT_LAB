<!-- coderabbit-ai-generated:v1 -->

# C2 — Coordinador sintético de identidad del Mix Original

**Piloto sintético para auditoría independiente.** Rama `coderabbit/c2-mix-coordinator/a1252bd4`, padre directo `e3af30fadbf77a158c00aac4e45f9cd6e37d4980`. La [especificación del adaptador base](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/e3af30fadbf77a158c00aac4e45f9cd6e37d4980/auditorias/validacion_c2_adaptador/INFORME.md) deja al llamador comprobar la identidad común entre dos resultados independientes. Este coordinador cubre esa frontera, sin cambiar el adaptador ni el núcleo.

## Entrada y salida

`coordinar_mix(resultado_sdv, resultado_sdi)` recibe dos resultados `(mask | None, report)` del adaptador, cada uno en su posición esperada. `None` en una posición indica rama ausente. Comprueba la concordancia de posición y `report.context.branch`, la presencia de máscara según el estado declarado, y el SHA-256 declarado del Mix y el orden `["L","R"]` del contexto. Los arrays no se leen para calcular ni comparar su contenido. El llamador conserva sus resultados originales; el coordinador solo devuelve un informe JSON serializable.

**Extensión opcional del piloto:** el llamador puede añadir `sample_rate` (Hz) y `sample_count` (muestras originales por canal) al contexto de una copia del reporte **después** de llamar al adaptador. No son campos de entrada del adaptador ni un requisito nuevo de I2. Si están presentes deben ser enteros positivos y, cuando se declaran en ambas ramas, deben coincidir. Si se declaran en una sola, quedan visibles pero no verificados entre ramas; `compared_fields` da cuenta de lo cotejado. `frames` y `bins` describen la rejilla de las máscaras y no sustituyen al número de muestras del Mix.

El informe presenta, por posición esperada, rama declarada, estado y razón originales, presencia de máscara, metadatos del Mix e incidencias. La identidad común adopta `VALIDATED` cuando concuerdan las declaraciones comparables, `REJECTED` ante discrepancia o resultado incoherente, o `NOT_VALIDATED` si falta una rama. La validación conjunta solo es `PASS_LIMITED` si el Mix declarado concuerda **y** ambos estados son `PASS_LIMITED`; en cualquier otro caso es `BLOCKED`. Una rama bloqueada con contexto válido permite cotejar sus declaraciones, pero no genera máscara ni altera el estado de su contraparte.

```mermaid
flowchart LR
    A["Adaptador SDV: máscara o bloqueo + contexto SDV"] --> C["Cotejo de ramas y declaraciones del Mix"]
    B["Adaptador SDI: máscara o bloqueo + contexto SDI"] --> C
    C --> D["Informe conjunto · identidad y estados individuales"]
```

No se exige igualdad de modelos, K, métodos, dominios, rejillas, configuraciones, modos de extracción ni `target_scope`. Tampoco se combinan máscaras o se exige complementariedad. El cotejo no autentica archivos, hashes, guías, modelos, etiquetas estéreo ni custodia; no detecta un array incorrectamente etiquetado dentro de una tupla que, por lo demás, es coherente.

## Validación

**13 PASS / 0 FAIL / 0 BLOCKED / 0 NOT_EXECUTED** entre las pruebas nuevas seleccionadas. Se ejercitan resultados del adaptador real sobre matrices en memoria. Una ejecución inicial detectó que dos fixtures daban la misma mediana; se ajustaron los datos sintéticos para distinguir sus salidas y se obtuvo el resultado definitivo. La suite del núcleo y las once pruebas del adaptador no se repitieron. Los estados `BLOCKED` de negocio son resultados esperados de pruebas que pasan.

Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5. Comando ejecutado desde la raíz del worktree, con salida en [ejecucion.log](ejecucion.log):

```bash
set -o pipefail
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_2 OPENBLAS_NUM_THREADS=1 \
  /tmp/c3-operativo-venv/bin/python -m unittest discover -s experimentos/consenso_2/tests \
  -p test_coordinador_mix.py -v 2>&1 | tee auditorias/validacion_c2_coordinador_mix/ejecucion.log
```

El [JSON de ejemplo](resultado_ejemplo.json) compara dos resultados generados por la función `resultado` de las pruebas (48 000 Hz, 12 345 muestras), primero con hash común y luego con un hash SDI declarado distinto. Las sumas de los cinco artefactos se comprueban con `sha256sum -c auditorias/validacion_c2_coordinador_mix/SHA256SUMS`.

No se procesaron WAV, canciones ni audio real, ni se descargaron o ejecutaron modelos o MVSEP. No hubo integración. **C7: NOT_EXECUTED.** Autenticación de archivos, verificación de proveedor y cadena de custodia quedan pendientes.
