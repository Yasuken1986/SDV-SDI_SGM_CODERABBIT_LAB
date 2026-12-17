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

[SHA-256 de fuentes y artefactos](SHA256SUMS). Se modificó `adaptador_mascaras.py`; se añadieron `consenso_robusto.py`, `tests/test_consenso_robusto.py`, este informe, ambos logs y el inventario de hashes. No se modificaron C1, otros consensos ni los documentos contractuales. No se evaluaron rendimiento masivo, audio real, WAV, percepción, modelos, MVSEP, integración ni C7. **C7: NOT_EXECUTED.**
