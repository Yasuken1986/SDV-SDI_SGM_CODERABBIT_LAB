<!-- coderabbit-ai-generated:v1 -->

# Validación sintética de C1 — Investigación 1

**Resultado de la ejecución válida: 34 PASS, 0 FAIL, 0 BLOCKED y 0 NOT_EXECUTED entre los casos A–F.** Un caso puede pasar al verificar un bloqueo esperado del motor. La aprobación de C1 queda pendiente de Cris y del propietario.

Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`. Rama: `coderabbit/respond-spanish-greeting/a1252bd4`. Motor probado: `824543bf023cea2aa84c238b10e08e3d51439922`, padre del commit de evidencias. El padre de esa implementación es `286d7fd0e66ea23f30ca489c02d4015cafad8b65`. El publicador no cambió el módulo, las fórmulas ni las dependencias de producción.

| Bloque | Casos | Resultado observado |
| --- | --- | --- |
| A · Expediente íntegro | A01 | Ambas ramas `PASS_LIMITED`. Se comprobó la identidad del revisor sintético, el SHA del registro y los SHA de los cinco respaldos. |
| B · Integridad y vinculación | B01–B11 | Bloqueo controlado con hash de artefacto erróneo, respuesta intercambiada, discrepancias independientes de Mix, trabajo, modelo, opciones, salida, rol y descarga, trío sin revisión o respaldo alterado. SDI continuó en todos. |
| C · Ausencia e invalidez | C01–C08 | Diagnósticos para ruta omitida o inexistente, JSON malformado, lista de revisiones ausente, identidad del revisor ausente, registro dentro del caso, manifiesto sin lista válida y trío duplicado. Se comprobaron los estados de ambas ramas. |
| D · Temporalidad | D01–D05 | Se admitió la revisión sintética coherente. La ausencia de límites, los frames contradictorios, la continuidad contradictoria y el historial insuficiente bloquearon SDV aunque la duración declarada siguiera coincidiendo. |
| E · Ramas | E01–E04 | Sin revisión solo de SDV: SDV bloqueada y SDI operativa; caso inverso: SDI bloqueada y SDV operativa. Hash del Mix o perfil común inválidos: ambas bloqueadas, sin WAV. |
| F · Diseño | F01–F05 | Core-4 admitió cuatro trabajos compatibles, detectó una discrepancia de trabajo y bloqueó la rama con solo tres entradas. El perfil custom usó K=2 y K=3. La perturbación de L cambió 510 de 512 frames de L en cada vía y dejó R bit a bit idéntico. El cotejo AST confirmó la conservación de las definiciones de DSP, ventanas, lectura estéreo y comparación Core-4. |

En A01, `avg_wave` coincidió exactamente con el oráculo PCM. Para el fixture de stems aproximadamente proporcionales al Mix, la diferencia máxima en `projected_real` frente a la resta de la media fue 0,667 pasos PCM (límite de prueba: dos pasos para ese fixture). Los errores del round-trip constan por canal en [resultados.json](resultados.json); ambos quedaron por debajo de los umbrales del motor. Los dos hashes de R de cada vía también constan allí.

## Reproducción

Desde la raíz del repositorio, con el motor de la base indicada intacto y este directorio de evidencia disponible:

```bash
python -m venv /tmp/c1-test-venv
/tmp/c1-test-venv/bin/python -m pip install -r auditorias/validacion_c1/requirements-ejecucion.txt
set -o pipefail
PYTHONDONTWRITEBYTECODE=1 /tmp/c1-test-venv/bin/python auditorias/validacion_c1/sintetico.py /tmp/c1-run-final 2>&1 | tee /tmp/c1-run-final.log
```

El directorio de salida del comando debe ser nuevo. El runner confirma byte por byte que el motor coincide con la base, genera todos los WAV PCM_16 estéreo (512 frames, 8 kHz), fabrica registros explícitamente sintéticos y conserva manifests, configuración, respaldos, reportes, WAV y resultados bajo ese directorio. En la ejecución original se instaló con `/tmp/c1-test-venv/bin/python -m pip install -r experimentos/consenso_1/requirements.txt`; se congelaron las versiones resueltas para la reproducción. Entorno: Ubuntu 26.04.1 x86_64, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2.

- [Runner y fixtures generados](sintetico.py).
- [Resultados por caso y razones de bloqueo](resultados.json) y [log de la ejecución válida](ejecucion.log).
- [Log del primer intento](intento_fixture_duplicado.log): cuatro comprobaciones pasaron y treinta fallaron sus expectativas porque los factores de generación se solapaban entre ramas y producían archivos idénticos. El motor detectó correctamente los duplicados; muchos escenarios previstos no llegaron a ejecutarse. Se cambió exclusivamente el generador de señales para el segundo intento. El paquete de evidencia entregado junto con el informe contiene los expedientes y reportes de ambas corridas.

## Límites y estados

Se verificó el tratamiento del expediente sintético y el bloqueo cuando la revisión declara evidencia insuficiente o contradictoria. El motor coteja hashes, identidad, cabeceras y el dictamen registrado; la prueba no acredita el origen de un trabajo real ni comprueba que el revisor o el proveedor hayan medido retrasos o continuidad acústica. No se ensayaron otros formatos, parámetros STFT, catálogos ni condiciones acústicas. El campo `validation.synthetic_tests` de los reportes del motor conserva el valor que emite la implementación base; el resultado de esta prueba externa está en `resultados.json`.

Audio real, MVSEP, evaluación perceptual y C7: **NOT_EXECUTED**. No surgió un fallo del motor que requiriera corregir su código.
