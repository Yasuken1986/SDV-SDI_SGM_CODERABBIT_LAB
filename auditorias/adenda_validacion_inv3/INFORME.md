<!-- coderabbit-ai-generated:v1 -->

# Adenda de validación sintética de Investigación 3

Repositorio: Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB. Tarea: [a1252bd4](https://app.coderabbit.ai/code/tasks/a1252bd4-b70c-407d-9698-299cb64f6bd8). Base exacta: [d765452978bd56c08667f7c1bda1b5e7d25b6cd6](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/d765452978bd56c08667f7c1bda1b5e7d25b6cd6). Referencia: [Plan V3.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d772d234b84b3b11d27c29951c42341f1929af29/auditorias/continuidad/PLAN_UNICO_CORRECCION_PILOTO_INVESTIGACION_3_V3_1.md), I3-03, I3-06–I3-10 e I3-12.

**8 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED entre los ocho casos nuevos.** Los dos pases del runner coincidieron en los ocho estados y en la evidencia de C y D, incluyendo hashes de muestras. Véase el [registro completo por caso](resultados.json). Esto acredita los escenarios delimitados, sin aprobación global.

| Bloque | Casos | Oráculo y observación |
| --- | --- | --- |
| A | AD-A0, AD-A1 | K=0 y K=1: 3 y 2 rechazos por offset, respectivamente, con ID, rama, posición, etapa y vista verificadas. El Plan I3-03 exige suspensión con motivo; el piloto expresa el código de operación como SUSPENDED y el motivo como «Menos de dos estimaciones acreditadas.», sin un código adicional de cardinalidad. La rama SDI conserva sus dos admitidos, pero el único artefacto es report.json, con outputs vacío y sin prior ni diagnóstico de síntesis en SDV. JSON finito y guardas NumPy con división/valores inválidos configuradas para fallar. |
| B | AD-B1–AD-B4 | ID y SHA de estimación: gana SDV0 y pierde la primera posición SDI; cada prueba verifica una sola clave y el ganador completo. El SHA del Mix devuelve mix_hash_reserved, tipo mix_sha256, sin ganador. Un SDV0 rechazado por offset no impide admitir la estimación SDI que reutiliza las tres claves con expediente válido. |
| C | AD-C1 | Multiplicar por −2 el canal L de una estimación SDV cambia las 4.096 muestras de L en esa salida (delta RMS 0,01373528); R conserva 0 muestras distintas, delta máximo y RMS 0 y SHA idéntico tanto en SDV como SDI. También coinciden las métricas publicadas por canal R. Se comparan bits float32 little endian sin tolerancia ni downmix. |
| D | AD-D1 | El destino previo ocupado se rechaza primero. En un destino nuevo distinto, se verifica una copia SDV completa de 32.856 bytes y una copia SDI parcial de 32 bytes antes de inyectar EIO. La excepción conserva la causa y la traza de la etapa de copia; el destino nuevo y el staging desaparecen, mientras que los nombres y SHA del destino previo permanecen iguales. |

## Límites y resultados anteriores

- D verifica un error recuperable para el mecanismo de limpieza dentro de una operación fallida. La etapa queda demostrada por la traza, no por un nuevo campo estructurado del módulo. No cubre apagados, concurrencia ni atomicidad de visibilidad (I3-11 sigue fuera de esta adenda).
- La corrida original y [su JSON](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d765452978bd56c08667f7c1bda1b5e7d25b6cd6/auditorias/validacion_inv3/resultados.json) permanecen intactos. **D06 conserva FAIL**: la igualdad byte a byte del contenedor WAV era adicional y la diferencia quedó localizada en metadatos RIFF/PEAK con muestras y SHA de muestras iguales. Esa observación por sí sola no incumple I3-10.
- No se repitieron los 50 casos previos. Solo se reutilizó su generador de señales y registros para mantener el mismo esquema de fixtures. No hubo fallos, bloqueos ni casos nuevos omitidos. No se usó audio real, no se hizo evaluación auditiva y C7 permanece NOT_EXECUTED. El módulo, el Plan V3.1 y la investigación aprobada no se modificaron.

## Reproducción

Desde la raíz de la rama de la adenda:

```bash
python3.14 -m venv /tmp/inv3-adenda-env
/tmp/inv3-adenda-env/bin/python -m pip install -r experimentos/v2_evaluaciones/elis/motor/requirements.txt
PYTHONDONTWRITEBYTECODE=1 /tmp/inv3-adenda-env/bin/python auditorias/adenda_validacion_inv3/run.py > /tmp/inv3-adenda.json
```

El [runner](run.py) solo ejecuta los casos AD y usa directorios temporales. Las modificaciones controladas están en [escenarios.py](escenarios.py). Entorno: Ubuntu 26.04.1 x86_64, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Las huellas de archivos WAV de entrada pueden variar por la fecha RIFF; comparar estados, diagnósticos y hashes de muestras.