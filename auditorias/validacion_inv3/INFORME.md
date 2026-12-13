<!-- coderabbit-ai-generated:v1 -->

# Validación sintética controlada de Investigación 3

Fuente: [tarea a1252bd4](https://app.coderabbit.ai/code/tasks/a1252bd4-b70c-407d-9698-299cb64f6bd8), repositorio Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB. Base exacta: [5daa53eb91c7ee3cc91534d7fc48a3336ffa03d9](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/5daa53eb91c7ee3cc91534d7fc48a3336ffa03d9). Referencia: [Plan V3.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d772d234b84b3b11d27c29951c42341f1929af29/auditorias/continuidad/PLAN_UNICO_CORRECCION_PILOTO_INVESTIGACION_3_V3_1.md).

## Resultado

**48 PASS, 1 FAIL, 1 NOT_EXECUTED, 0 BLOCKED** en la corrida registrada. [Resultados completos por caso](resultados.json). Los PASS acreditan solo los escenarios probados. Esta ejecución no aprueba el módulo ni la Investigación 3. No se modificó el piloto ni se usó audio real. C7 y evaluación auditiva: NOT_EXECUTED.

| Requisito V3.1 | Evidencia ejecutada | Alcance y límites |
| --- | --- | --- |
| I3-01 | PASS A01–A03 | Rechazo de perfiles/esquema inválidos antes del Mix; sin matriz exhaustiva de tipos. |
| I3-02 | PASS A04–A06 | Overflow de entero convertido a flotante, NaN y booleano; sin recorrer todos los parámetros. |
| I3-03 | PASS A07–A12, A15, D01 | Omisión, nulo, cobertura, positividad, finitud, normalización por ID/banda y suspensión por par incorrecto; no se ensayaron todos los casos K=0/1 para este requisito. |
| I3-04 | PASS A12–A14, A16, C02 | Límite representable de convexidad, prioridad de la tolerancia explícita y guarda operativa; denominador en igualdad con el piso. |
| I3-05 | PASS B09–B12, B20 | Sesión común, hash inválido o discrepante y sesión contradictoria con hash correcto. |
| I3-06 | PASS B01–B20, B24, D01 | Formato, linaje, identidad, lectura, motivo primario entre etapas y filtros de la vista; las cinco categorías se ejercitan y se cotejan por ID y código. |
| I3-07 | PASS B01–B19, B21, B23–B24 | Pares efectivos, duplicados, orden SDV→SDI y orden dentro de una rama; no se agotaron las combinaciones de colisiones. |
| I3-08 | PASS C01–C02, D02 | Softmax, interpolación, motivo y vector efectivo de fallback; la traza de respaldo detallada se probó con auxiliares y la síntesis normal de extremo a extremo. |
| I3-09 | PASS B16–B17, B21–B22, B25, D05 | Recuperación local, Mix ausente, integridad fatal y fallo de escritura inyectado; sin simular corte de energía. |
| I3-10 | PASS B23, C01–C03, D02; FAIL D06 (criterio adicional) | S08 verifica exactamente el redondeo a 1/2, la decisión y huellas separadas. Los WAV son reproducibles en muestras en estos casos; la identidad binaria del contenedor falla. Huella semántica aplazada según V3.1. |
| I3-11 | NOT_EXECUTED D04 | Publicación atómica de conjunto: mejora opcional aplazada. |
| I3-12 | PASS D01–D03 | Informe serializado, contadores de admisión y rechazo, métricas temporales T=0/1/2, residuo medido desde muestras, estado y huella de salidas; no se verificó cada métrica para cada configuración. |

## Hallazgo: D06

La revisión capturó inicialmente una diferencia de SHA del contenedor SDI pese a muestras idénticas. La corrida final conserva el fallo como D06, que contrasta por separado la identidad binaria adicional con el oráculo de muestras y métricas de D02. Con las ejecuciones separadas por al menos 1,1 s, ambos WAV cambiaron en el campo de fecha del bloque RIFF `PEAK`; las muestras y sus SHA permanecieron iguales. El JSON registra los offsets, las fechas y ambos tipos de SHA. V3.1 exige registrar por separado las huellas y verificar el cálculo reproducible; S08 no exige identidad byte a byte del contenedor. El módulo no fue corregido ni se normalizó el archivo para obtener un PASS.

## Reproducción

Desde la raíz del repositorio en esta revisión; los archivos de audio, manifiestos y registros se construyen en directorios temporales con [fixtures.py](fixtures.py). [run.py](run.py) no acepta rutas de entrada a grabaciones; emite el registro JSON en stdout.

```bash
python3.14 -m venv /tmp/inv3-venv
/tmp/inv3-venv/bin/python -m pip install -r experimentos/v2_evaluaciones/elis/motor/requirements.txt
PYTHONDONTWRITEBYTECODE=1 /tmp/inv3-venv/bin/python auditorias/validacion_inv3/run.py > /tmp/inv3-resultados.json
```

La salida 1 indica que se registró al menos un FAIL; inspeccionar el JSON en vez de sustituir el resultado versionado. Entorno observado: Ubuntu 26.04.1 x86_64, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. La fecha RIFF y el SHA binario asociado pueden cambiar en una repetición; comparar códigos, decisiones y SHA de muestras. El alcance es sintético y no acredita calibración, calidad auditiva ni comportamiento con pistas reales.