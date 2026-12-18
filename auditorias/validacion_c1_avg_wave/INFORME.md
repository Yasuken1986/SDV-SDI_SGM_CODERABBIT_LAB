<!-- coderabbit-ai-generated:v1 -->

# C1 Core-4 avg_wave v0.1 — campaña sintética

**PASS de la campaña delimitada:** 14/14 subcasos y 24/24 pruebas existentes de regresión; cero FAIL, BLOCKED o NOT_EXECUTED entre las pruebas seleccionadas. Los bloqueos deliberados del motor son resultados de oráculo, no pruebas bloqueadas. `PASS_LIMITED` se reserva para los resultados operativos válidos del motor. Entrega pendiente de auditoría de Cris y aceptación del propietario.

## Trazabilidad y alcance

- Repositorio `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`; rama `coderabbit/c1-integracion-avg-wave-v0-1/a1252bd4`.
- Árbol inicial limpio. Se verificaron por separado la rama de tarea en `464b9644605ae47b39231869a77b9a993d158ce4`, la rama contractual en `792148820fc9bf0cfebb38e542911cc1bfdbf4c7` y la rama base de código `coderabbit/c1-core4-stems/a1252bd4` en `a470107d80a8fbc07f1a6e3bc57f041d55e61985`. Se tomó esta última como base por contener el motor y sus regresiones. El contrato se incorporó byte por byte desde su rama publicada; no se editaron sus términos.
- El SHA del commit final que contiene este informe y su padre directo se resuelven con `git log -1 --format='%H%n%P' -- auditorias/validacion_c1_avg_wave/INFORME.md`. El padre es el commit de implementación indicado abajo.
- Archivos: `experimentos/consenso_1/consenso.py`, prueba nueva `experimentos/consenso_1/tests/test_integracion_avg_wave.py`, copia intacta del contrato y este directorio de campaña (informe, tres logs y manifiesto). La prueba nueva reutiliza `auditorias/validacion_c1/sintetico.py` y `experimentos/consenso_1/tests/test_flujo_sintetico.py` para construir expedientes efímeros; no se cambiaron esos generadores ni las pruebas existentes.

La ruta se activa con `render(..., core4_avg_wave=True)` o `--core4-avg-wave` en el CLI existente. Añade guardas de perfil Core-4 y dominio waveform; reutiliza admisión, manifiestos, revisión externa, validación exacta de opciones aritméticas, acumulación en orden, cálculo float64, exportación y reporte. No se detectó contradicción material con el contrato ni se cambió el comportamiento predeterminado. Las pruebas históricas de regresión se ejecutaron tal como están, incluidas las que protegen la otra vía existente; esa vía no se usa ni se integra en el slice nuevo.

## Campaña reproducible

Desde la raíz, intérprete del entorno aislado con Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_1/tests -p test_integracion_avg_wave.py -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_1/tests -p 'test_*sintetic*.py' -v
sha256sum -c auditorias/validacion_c1_avg_wave/SHA256SUMS
```

[Campaña final](campana.log) y [regresión](regresion.log). Cada ID corresponde al prefijo del método en la prueba y a su línea en el log. Los expedientes usan señales artificiales de 512 frames a 8 kHz, con registros ficticios coherentes, salvo el defecto controlado de cada caso.

| ID | Objetivo y fixture | Esperado → observado | Estado |
| --- | --- | --- | --- |
| 01 | Core-4 válido; CLI; codificador aislado PCM_24/FLOAT | Dos WAV PCM_16, hashes, pesos y reporte coherentes; CLI 0 y mismo reporte; codificador conserva subtipo y valores exactos | PASS |
| 02 | Fórmula, oráculo de códigos PCM independientes | Igualdad exacta de SDV y SDI en L/R | PASS |
| 03 | +64 códigos en L de una guía instrumental | SDV-L cambia −16 códigos; SDV-R y SDI intactos | PASS |
| 04 | Medias vocal e instrumental distintas | Cada salida coincide con su oráculo y difiere del oráculo cruzado | PASS |
| 05 | ID repetido entre manifiestos | Ambas ramas `BLOCKED` por colisión | PASS |
| 06 | Una guía compartida por SHA-256 con IDs distintos | Ambas ramas `BLOCKED` por colisión | PASS |
| 07 | Guía a 16 kHz frente al Mix a 8 kHz | SDV `BLOCKED` por geometría; SDI válido | PASS |
| 08 | Una muestra NaN en guía FLOAT | SDV `BLOCKED` por muestra no finita | PASS |
| 09 | Guía completamente nula | SDV `BLOCKED` por silencio digital | PASS |
| 10 | Se retira una revisión externa | SDV `BLOCKED` por revisión ausente | PASS |
| 11 | Trabajo SDI distinto, con cada rama individualmente coherente | Ambas admiten sus cuatro guías, luego quedan `BLOCKED` por desacuerdo entre trabajos | PASS |
| 12 | Configuración del otro dominio en SDV y, por separado, perfil custom | Salida SDI intacta y global `BLOCKED` en parcial; custom bloquea ambas ramas del slice | PASS |
| 13 | Guías próximas al mínimo PCM_16 y, por separado, codificador PCM_24/FLOAT fuera de rango | SDV bloqueado sin WAV ni clipping; SDI intacto; codificador rechaza ambos excesos sin escribir | PASS |
| 14 | Medias que dejan residuo no nulo | Ambas salidas `PASS_LIMITED`; pico positivo y RMS/pico por canal iguales a los calculados desde los WAV | PASS |

**Incidencias:** el [pase preliminar](preliminar.log) ejecutó 30 pruebas sin fallos: las 14 nuevas y 16 importadas accidentalmente por `unittest` desde el arnés reutilizado. Se corrigió el import para separar la selección, sin relajar expectativas. Se añadió comprobación explícita de CLI y codificador, y se volvió a ejecutar el arnés tras reforzar el caso de salida parcial. La regresión se reutiliza del pase separado sobre el mismo motor y las mismas pruebas existentes. No hubo defectos de motor observados en estas pruebas.

No se usaron WAV reales, MVSEP, modelos externos ni escucha. Los casos de exportación PCM_24/FLOAT ejercitan el codificador directamente, no un expediente completo en esos subtipos. Las revisiones ficticias prueban validaciones de procedencia y no autentican material real ni demuestran alineación o polaridad acústica. No hay integración al motor principal ni aprobación perceptual. **C7: `NOT_EXECUTED`.**

**Commit de implementación (padre directo):** `1ff69b05435183af51cd844dec0549d91c668ac2`.
