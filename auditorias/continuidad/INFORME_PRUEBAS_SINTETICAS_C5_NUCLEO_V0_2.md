<!-- coderabbit-ai-generated:v1 -->

# Campaña sintética C5-NÚCLEO v0.2 — N01–N16

**CAMPAÑA SINTÉTICA COMPLETADA — PENDIENTE DE AUDITORÍA INDEPENDIENTE**

**20 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED y 0 PASS_LIMITED** en la matriz seleccionada. Los 20 resultados corresponden a N01–N10, N11a–N11d, N12–N15 y N16a–N16b. Se registraron 71 invocaciones al operador y siete comparaciones adicionales entre llamadas (78 observaciones). Hubo una única ejecución de campaña, sin reintentos; las repeticiones de N12 y las llamadas de control de N14/N15 son parte de su diseño.

## Identidad y entorno

- Commit probado y padre de la entrega: [`f03c64c64c918b5e7ecb18229ea463249a0589e5`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/f03c64c64c918b5e7ecb18229ea463249a0589e5), confirmado como HEAD de la rama de implementación `coderabbit/c5-nucleo-v0-2/a1252bd4` antes de crear la rama de campaña `coderabbit/c5-n01-n16/a1252bd4`.
- Módulo: `experimentos/consenso_5/nucleo_log_ratios.py`. El arnés comparó sus bytes con el blob del commit antes de cargar esos mismos bytes. SHA-256: `737b62087d26191d4625a5f7b729bae200648caac937a71b723dc27672b6ae10`.
- Contrato: [especificación v0.2](ESPECIFICACION_OPERATIVA_C5_NUCLEO_V0_2.md) y [aclaración final](ACLARACION_FINAL_C5_NUCLEO_V0_2.md), en especial el alcance de los oráculos y las dos inyecciones de N16.
- Ubuntu 26.04.1 LTS, Linux 6.18.67 x86-64, glibc 2.43, CPython 3.14.4 (GCC 15.2.0). Worktree separado, entorno virtual sin pip ni dependencias adicionales; intérprete con `-I -B`. Las sondas confirmaron radix 2, significando de 53 bits, exponentes de binary64, representación de 8 bytes, empate al par y conservación gradual de subnormales.

## Matriz observada

| Caso | Estado | Evidencia principal |
| --- | --- | --- |
| N01 | PASS | Identidad en el menor subnormal y conservación de los bits de ±0 según el primer activo. |
| N02 | PASS | Media exacta 4 tanto con pesos 2 como con dos pesos `Fmax`. |
| N03 | PASS | Media ponderada exacta 3. |
| N04 | PASS | `8000000000000000` (−0), un activo y dos declarados. |
| N05 | PASS | Salida idéntica al control al sustituir el log-ratio inactivo por NaN o ±Inf para ambos signos del peso cero. |
| N06 | PASS | Códigos correctos para activo no finito y tipos incorrectos; en fallos simultáneos, se informó el primer índice inválido. |
| N07 | PASS | `ZERO_WEIGHT_MASS` antes de evaluar los log-ratios. |
| N08 | PASS | `INVALID_WEIGHT` precedió al error simultáneo de log-ratio activo. |
| N09 | PASS | `INVALID_INPUT_LENGTH` con K=0, K=1, desigualdad y objetos de tipo no admitido. |
| N10 | PASS | `WEIGHT_PRECISION_LIMIT` para las fixtures de pérdida en el escalado y en la normalización. |
| N11a | PASS | `−Fmax` y `Fmax` dieron cero exacto. |
| N11b | PASS | `NONFINITE_AGGREGATE`, sin salida parcial. El rechazo era el resultado esperado. |
| N11c | PASS | `+0` frente a la referencia `d=2⁻¹⁰⁷⁴`; error absoluto exactamente `d`, tres activos y agregado dentro del intervalo. |
| N11d | PASS | `0x1.0000000000000p-52` (bits `3cb0000000000000`); error absoluto cero frente a la referencia. |
| N12 | PASS | Repeticiones de éxito y error con el mismo resultado y diagnóstico; representación del −0 e inputs intactos. |
| N13 | PASS | N03 permutado conservó 3; las seis permutaciones de N11d cumplieron su criterio absoluto particular. |
| N14 | PASS | SDV-L pasó de 1 a 11; SDV-R, SDI-L y SDI-R conservaron 3, 5 y 7 con otro orden de llamadas. |
| N15 | PASS | Error esperado en SDV-R y cambio en SDV-L; ambas llamadas SDI conservaron 5 y 7 después del rechazo. |
| N16a | PASS | Un paso representable por debajo de 2 y por encima de 6: `NUMERIC_INVARIANT_FAIL` en ambos lados y sin agregado. |
| N16b | PASS | Masa interna inyectada `+Inf` o `0.0`: `WEIGHT_NORMALIZATION_FAILURE` sin agregado. El registro confirma una única llamada a `fsum`, por lo que no empezó la reducción. |

El [JSON de evidencia](../campana_c5_nucleo_v0_2/resultados.json) contiene entradas, valores esperados y observados, diagnósticos y comprobaciones por invocación. Los floats incluyen representación hexadecimal y bits de 64 bits. En cada llamada se compararon las entradas antes y después y se verificó la ausencia de resultados parciales cuando se esperaba error. N11c/N11d usan el oráculo racional redondeado una vez y únicamente los límites particulares `d` y `2⁻¹⁰⁴`; el último también se aplica a las permutaciones de su misma fixture.

**N16, separado de las entradas ordinarias:** el [arnés](../campana_c5_nucleo_v0_2/run.py) sustituyó temporalmente el retorno de `math.fsum` en el proceso de prueba. N16a conservó la suma real de la masa y sustituyó solo el segundo retorno; N16b sustituyó el primero y comprobó que no se alcanzó el segundo. Los argumentos y el número de llamadas se registraron para confirmar la etapa. En ambos subcasos se invocó la función pública real y se comprobaron sus dos únicos parámetros, `log_ratios` y `weights`. No se añadieron mecanismos de inyección a producción.

## Ejecución y reproducción

Comando ejecutado desde la raíz del worktree con HEAD en el commit probado, después de `python -m venv --without-pip /tmp/c5-n01-n16-venv`:

```bash
set -o pipefail
/tmp/c5-n01-n16-venv/bin/python -I -B auditorias/campana_c5_nucleo_v0_2/run.py auditorias/campana_c5_nucleo_v0_2/resultados.json \
  2>&1 | tee auditorias/campana_c5_nucleo_v0_2/ejecucion.log
```

[Log íntegro](../campana_c5_nucleo_v0_2/ejecucion.log). Para reproducir después de la publicación, extraer `run.py` del commit de campaña a una ruta temporal, hacer un worktree separado en el SHA probado y ejecutar desde su raíz el arnés extraído con la ruta de un JSON nuevo como argumento. El arnés exige el HEAD original y no necesita dependencias externas de Python. No sobrescribir la evidencia publicada.

## Incidencias y límites

Sin casos FAIL, BLOCKED o NOT_EXECUTED dentro de la matriz. La evidencia se limita a las fixtures y al entorno descrito. No establece una cota universal de precisión ni funcionamiento multiplataforma, integración o calidad perceptual.

Los únicos archivos nuevos son este informe, el arnés, el JSON y el log. El módulo de producción, la rama de implementación y el contrato permanecen intactos. No se ejecutaron WAV, audio real, modelos, MVSEP, STFT, iSTFT, síntesis ni integración. **C7: NOT_EXECUTED.** Entrega pendiente de auditoría independiente de Cris.
