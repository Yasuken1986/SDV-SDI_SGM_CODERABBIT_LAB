<!-- coderabbit-ai-generated:v1 -->

# C1 Core-4 / projected_real — auditoría de brechas y campaña sintética

**PASS en el alcance sintético:** diez métodos nuevos cubren B01–B09, incluidos sus subcasos; B10 ejecutó 38 regresiones existentes (24 generales C1 y 14 de avg_wave). En las dos suites, 0 FAIL, 0 pruebas BLOCKED y 0 pruebas seleccionadas NOT_EXECUTED. `BLOCKED` en un caso negativo es el resultado esperado del motor. `PASS_LIMITED` es el estado operativo del motor cuando ambas salidas se exportan, sin inferencia acústica. C7: **NOT_EXECUTED**. Pendiente de auditoría de Cris.

Base remota del contrato, verificada antes de editar y padre directo: `9880e75eadf154e0724a02572eaa5a080f12e104`. Rama `coderabbit/c1-integracion-projected-real/a1252bd4`, LAB. Árbol inicial limpio; el contrato se conserva. Cambios: `experimentos/consenso_1/consenso.py` (solo Transform.projected), `experimentos/consenso_1/tests/test_integracion_projected_real.py` (oráculo y fixtures reproducibles), este informe, dos logs y manifiesto. El commit final se identifica con `git log -1 --format=%H -- auditorias/validacion_c1_projected_real/INFORME.md`.

## Brechas auditadas antes de editar

| Tema | Resultado y decisión |
| --- | --- |
| Admisión y conexión | `render` general ya admite `profile=core4` y configuraciones por rama. Verifica cuatro guías, hashes, stems, geometría y procedencia. `render_branch` selecciona la vía por `fusion_domain: mask_stft`, `mask_extraction_mode: projected_real`, `weighting_scheme: arithmetic`, `epsilon` y `stft_params`. No se necesita adaptar la CLI; se usa sin el selector exclusivo de avg_wave. |
| DSP, exportación y reporte | Se reutilizan `Transform`, COLA/NOLA, roundtrip, padding, pesos 1/K, exportación por subtipo y `report.json` con parámetros, geometría, estado y motivo por rama. Se mantiene la síntesis parcial y se registra el residuo solo con ambas salidas. |
| Defecto material | `clip` podía convertir ±∞ en límites de máscara. Ahora se verifica la finitud del denominador, numerador real y cociente, en ese orden y antes del recorte. El primer fallo determinista produce `Blocked` con etapa, canal y trama (base cero), y orden de guía en el manifiesto (base uno) cuando aplica. La rama no publica WAV; la otra continúa bajo el contrato existente. Se mantiene el orden de acumulación y la fórmula. |
| Cobertura ausente | Faltaba un recorrido de ambas ramas Core-4 en esta vía, oráculos de bin y bordes, desbordamiento localizado y exportación integral de los tres subtipos. La campaña los cubre sin cambiar ninguna prueba preexistente. |

## Reproducción

Desde raíz, con el intérprete aislado `/tmp/c1-avg-integ-venv/bin/python` (Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2):

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_1/tests -p test_integracion_projected_real.py -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_1/tests -v -k Sintetica -k Sintetico -k IntegracionAvgWave
sha256sum -c auditorias/validacion_c1_projected_real/SHA256SUMS
```

[Campaña](campana.log) y [regresión](regresion.log). Los expedientes temporales reutilizan el generador existente y sus revisiones ficticias, con 19 frames a 8 kHz, Mix de pico nominal 6000/32768 y 4000/32768 por canal, guías escaladas por el generador. Se usa FFT 8, hop 2, raíz de Hann periódica, padding cero de ocho muestras a cada lado y ε=0.25 en potencia, salvo los límites explícitos de los casos. B01 alcanza 0.375, B06 0.5, B05 usa muestras del orden de 1e−15 y extremos positivos de ε (subnormal mínimo y máximo finito de float64); B04 usa coeficientes unitarios y ε=1. La DFT completa explícita y la suma solapada independiente son oráculos; comparación a códigos exactos en exportación. Para DFT flotante se reutiliza 2e−15 de la regresión existente con FFT 8 (1e−28 absoluto para la escala baja, como en el caso histórico); no son nuevas tolerancias de producción. Los valores de fixture no calibran ε ni fijan 4096/1024.

| Caso / subcasos | Oráculo y resultado observado | Estado |
| --- | --- | --- |
| B01 estéreo distinto / canal R nulo | Guardas de reconstrucción satisfechas en L/R; R nulo da error relativo y pico exactamente cero. | PASS ambos |
| B02 válido / NOLA / COLA / hop / borde | Masa válida igual a 2; hop sin solapamiento, ventana no constante, salto no divisor y cobertura de borde anulada por inyección, rechazados cada uno con su motivo. | PASS todos |
| B03 cuatro guías por rama / perturbación L | Ambos WAV y sus hashes válidos; SDV y SDI igualan su oráculo DFT propio. Perturbar guía instrumental L cambia SDV-L; SDV-R y SDI se conservan. Parámetros y geometría coinciden con expediente. | PASS ambos |
| B04 X=1 / X=0 | Inyección de coeficientes 1, i, −1 y 4: en X=1, máscaras 1/2, 0, 0 y 1 implican residual 5/8, verificado antes de síntesis. X=0 produce residual cero. | PASS ambos |
| B05 energía / silencio / ε | R débil queda dentro del oráculo y L nulo exacto. Mix totalmente nulo bloquea ambas ramas. ε ausente, cero, negativo y cadena NaN bloquean SDV; ε extremos positivos coinciden con DFT. | PASS todos |
| B06 N=3 y N=9 | Impulsos de borde: salida de N frames coincide con DFT directa y la STFT de la onda sintetizada difiere del objetivo enmascarado en ambas longitudes. No se usa esa diferencia como bloqueo. | PASS ambos |
| B07 PCM_16 / PCM_24 / FLOAT | Expediente completo por subtipo: cabecera y muestras exportadas coinciden con el oráculo. El codificador rechaza exceso e infinito sin escribir archivos en los tres subcasos. Guía FLOAT con NaN bloquea por finitud de entrada. | PASS todos |
| B07 denominador / numerador / cociente | Espectros internos inyectados solo en SDV después del roundtrip: desborda la potencia, numerador no finito, o división desbordada con operandos finitos, respectivamente. Los tres bloquean en L, trama 0, antes del recorte. No se escribe SDV y SDI conserva su salida. | PASS los tres |
| B08 diagnóstico no complementario | Ambas ramas válidas; residuo no nulo. RMS y pico L/R iguales a los calculados desde WAV. | PASS |
| B09 parcial / común | NOLA inválida en SDV conserva SDI y global BLOCKED; hash incorrecto del Mix bloquea ambas sin WAV. Sin residuo en ambos casos. | PASS ambos |
| B10 regresión | 38 PASS en pruebas existentes incluidas las dos referencias. No se editaron esas pruebas, CLI ni cálculo avg_wave. | PASS 38/38 |

**Límites:** solo expedientes sintéticos. Inyecciones en arnés verifican las guardas, sin afirmar que los extremos inyectados aparezcan en un WAV admitido. NOT_EXECUTED: perfil 4096/1024, calibración de ε, audio real, escucha, MVSEP, modelos, C2–C6 y C7. No se declara un ganador ni se hizo merge.
