<!-- coderabbit-ai-generated:v1 -->

# C2_MEDIAN_MASK_KERNEL — SYNTHETIC PILOT

## Alcance y trazabilidad

- Rama aislada: `coderabbit/c2-median-mask/a1252bd4`.
- Base documental y padre directo: `3d5b8847e55817c302f82bae2dbb89c3f7846b6c`. El SHA final queda fijado en el enlace de entrega y se puede consultar con `git log -1 --format=%H -- auditorias/validacion_c2_piloto/INFORME.md`.
- Fuentes: [C2 v0.4 §§3, 4, 5.1, 6.1, 8, 9 y 11](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3d5b8847e55817c302f82bae2dbb89c3f7846b6c/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_4.md), [Investigación 2 §§1.1 y 2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md) y el código C1 de la base, consultado como referencia de controles.
- El núcleo toma un ndarray real, finito y en [0,1] con forma `(K, 2, T, F)`, K≥3 y ejes T y F no vacíos. Ordena por K; devuelve el valor central o la media de los dos centrales. La salida `(2, T, F)` tiene almacenamiento propio y se obtiene con una llamada por rama. No usa ponderaciones, fallbacks, clipping ni normalización. Las rutas posteriores que construyen máscaras y sintetizan audio quedan fuera de este componente.
- K≥3 es la cardinalidad matemática del estimador; Core-5 es el conjunto de referencia del flujo experimental, cuya compatibilidad de modelos no se prueba aquí. No se decide MelBand 11/4 ni el método robusto final.

## Reproducción y resultado

Ubuntu 26.04.1 LTS, Python 3.14.4 y NumPy 2.5.5 (única dependencia externa). Comando ejecutado desde la raíz del worktree:

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_2
set -o pipefail
/tmp/c3-operativo-venv/bin/python -m unittest discover -s experimentos/consenso_2/tests -v 2>&1 \
  | tee auditorias/validacion_c2_piloto/ejecucion.log
```

En otro entorno se puede sustituir la ruta del intérprete por la de Python 3.14.4 con `numpy==2.5.5`. Las matrices aleatorias tienen semillas explícitas en el código. **13 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED** dentro de la suite seleccionada. El [log](ejecucion.log) y los [resultados estructurados](resultados.json) registran el resultado individual.

| Caso | Observado |
| --- | --- |
| Mediana K=3 | PASS: valor central por celda, incluyendo una celda distinta en R. |
| Mediana K=4 | PASS: para [1, .2, 0, .6] da .4; con enteros [1, 0, 1, 0] da .5. |
| Mediana K=5 | PASS: devuelve .5 como central del vector sintético. |
| K insuficiente | PASS: rechaza K de 0 a 2. |
| Forma incompatible | PASS: rechaza ejes faltantes, adicionales, vacíos o número de canales incorrecto. |
| No finitos | PASS: rechaza NaN, +Inf y −Inf. |
| Fuera de rango | PASS: rechaza hasta el primer flotante representable fuera de cada límite. |
| Independencia L/R | PASS: alterar L deja R idéntico. |
| Independencia SDV/SDI | PASS: alterar una rama deja el resultado de la otra idéntico, en ambas direcciones. |
| Permutación | PASS: invertir el orden de las estimaciones no cambia la salida para K par e impar. |
| Inmutabilidad | PASS: acepta entrada de solo lectura y no comparte almacenamiento de salida. |
| Determinismo | PASS: llamadas repetidas producen los mismos bytes en el entorno probado. |
| Tipos | PASS: rechaza cadenas, booleanos, complejos, objetos y arrays con máscara de datos. |

## Archivos y límites

- `experimentos/consenso_2/mediana_mascaras.py`
- `experimentos/consenso_2/tests/test_mediana_mascaras.py`
- `auditorias/validacion_c2_piloto/INFORME.md`
- `auditorias/validacion_c2_piloto/ejecucion.log`
- `auditorias/validacion_c2_piloto/resultados.json`
- `auditorias/validacion_c2_piloto/SHA256SUMS`

Verificación desde la raíz: `sha256sum -c auditorias/validacion_c2_piloto/SHA256SUMS`. El manifiesto cubre los otros cinco archivos y el commit identifica el árbol completo.

No se procesó WAV ni audio real; MVSEP, descarga/ejecución de modelos, evaluación perceptual y **C7: NOT_EXECUTED**. No se integró el núcleo ni se midió calidad de separación. Pendiente de auditoría independiente de Cris.
