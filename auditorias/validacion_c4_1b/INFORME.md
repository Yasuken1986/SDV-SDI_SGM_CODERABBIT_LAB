<!-- coderabbit-ai-generated:v1 -->

# C4-1B — entrega del motor y validación sintética

**Resultado: PASS_LIMITED.** Pruebas locales del piloto; pendiente de auditoría de Cris y aprobación del propietario.

## Trazabilidad

- Rama: `coderabbit/c4-1b/a1252bd4`.
- Padre e implementación contractual: `86bf45c436c6d4cec8bfa9c4360138170fb5899b` (v0.2.1). Diseño operativo v0.3 comprobado en `76e1cef604d20cc00d31b068eda9c41306a03b11`.
- La referencia anterior es el `merge-base` y ancestro de `68c472a0f9085676e2be7725e149c31a9ed3f1be`, no a la inversa. Ese último commit está en `coderabbit/respond-spanish-greeting/a1252bd4`; añade solo el informe, JSON y parche C3-K5. Estos archivos no están en la rama aislada.
- SHA del commit final: se resuelve con `git log -1 --format=%H -- auditorias/validacion_c4_1b/INFORME.md`. El enlace de entrega está fijado al SHA publicado.

Archivos añadidos:

- `experimentos/consenso_4/consenso.py`: motor, configuración por rama, admisión, STFT, síntesis, WAV e informe.
- `experimentos/consenso_4/statistics_c4.py`: matrices, ESS, QP y validación exacta de máscara combinada.
- `experimentos/consenso_4/requirements.txt`: versiones de dependencias de esta campaña.
- `experimentos/consenso_4/tests/fixtures.py`: generador reproducible y configuración exclusivamente sintética.
- `experimentos/consenso_4/tests/test_consenso.py`: campaña C4 propia.
- `auditorias/validacion_c4_1b/INFORME.md`: este informe.

## Reproducción

Ubuntu 26.04.1; Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2. En el sandbox se usó el intérprete preparado en `/tmp/c3-operativo-venv/bin/python`; las dependencias están fijadas en el archivo del piloto. Desde la raíz del repositorio:

```bash
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH=experimentos/consenso_4
python -m unittest discover -s experimentos/consenso_4/tests -v
scratch=$(mktemp -d)
python experimentos/consenso_4/tests/fixtures.py "$scratch/fixture"
for n in 1 2; do
  python experimentos/consenso_4/consenso.py "$scratch/fixture/config.json" \
    "$scratch/fixture/manifest.json" "$scratch/out$n"
done
for f in SDV.wav SDI.wav report.json; do cmp "$scratch/out1/$f" "$scratch/out2/$f"; done
```

Suite definitiva: **15 PASS / 0 FAIL / 0 BLOCKED / 0 NOT_EXECUTED** entre las pruebas seleccionadas. Una ejecución de desarrollo anterior detectó seis errores de forma de matrices y del dato de prueba del prior; la suite definitiva se ejecutó después de corregirlos. Los dos comandos de CLI devolvieron 0 y `SUCCESS` para ambas ramas. Los WAV y el JSON resultaron idénticos byte a byte. No se sumó evidencia de otras campañas.

## Cobertura del contrato

| Caso ejecutado | Entrada y esperado | Observado |
| --- | --- | --- |
| schema | Perfil explícito válido; ausente, booleano, no finito, representación/clave indebida y banda inválida se rechazan | PASS; admitió solo la configuración válida |
| prior | Tres IDs en orden no alfabético y vector por banda; mapas incompletos, sobrantes, fuera de rango y booleanos | PASS; orden acreditado y rechazos |
| projection_and_classification | Proyección negativa, intermedia y alta; nulo exacto, igualdad con umbral y no nulo inferior | PASS; máscaras [0,.8,1], un nulo conservado, dos no resueltos, una celda con prior |
| covariance_and_correlations | Vectores opuestos, matriz conocida, varianza degenerada, discrepancia cero y ESS de rango 2 | PASS; Ω, Ω_reg, R_reg, R_diff y ESS coinciden con los oráculos |
| qp_certificate | Correlación definida positiva y cota activa, dos soluciones repetidas, presupuesto menor | PASS; [.1,.45,.45], certificado KKT reproducible y respaldo por presupuesto |
| exact_mask_range | Máscara límite y exceso menor que resolución del resultado redondeado | PASS; conserva 1 exacto y rechaza incluso el exceso oculto por redondeo |
| stft_geometry | Soporte de 31 muestras y hop válido; hop sin cobertura | PASS; reconstrucción dentro de tolerancia y rechazo NOLA |
| success_reproducible | K=3 por rama con WAV sintéticos estéreo de 31 cuadros a 8 kHz; dos ejecuciones | PASS; SUCCESS, geometría correcta y mismas salidas |
| admission_and_branch_isolation | Dos identidades duplicadas y una procedencia incorrecta en SDV | PASS; SDV suspendida sin WAV; SDI SUCCESS |
| channel_independence | Cambiar solo estimaciones R | PASS; cambian R y sus diagnósticos, L idéntico |
| exact_null_channel | Canal R exactamente nulo; L observable | PASS; nulos exactos en R y ambos WAV válidos |
| no_observations | Mix sin celdas observables | PASS; SUSPENDED, sin WAV |
| fallback_and_low_energy | SDV con soporte estadístico menor al mínimo de potencia; SDI con coeficientes no nulos no fiables | PASS; SDV FALLBACK_PRIOR sin matrices; SDI SUSPENDED |
| reg_guard_and_exact_range_failed | Condición de R_reg excedida en SDV; máscara combinada exacta >1 en SDI aunque el prior supera validación de masa | PASS; FALLBACK_PRIOR y FAILED respectivamente, precedencia FAILED |
| write_failure_isolated | Fallo simulado de escritura en SDV | PASS; informe FAILED, SDI SUCCESS y su WAV íntegro |

La admisión valida bytes SHA-256 y geometría, identidad y declaraciones sintéticas de pertenencia, alineación y polaridad. El manifiesto es una declaración local; no autentica procedencia externa. Ω describe discrepancias condicionadas a celdas fiables y no equivale a covarianza de errores. El cálculo enumera conjuntos activos dentro del presupuesto y usa suma de productos exacta para certificar el rango de la máscara; no hay afirmación de rendimiento a escala de canciones. La prueba de reproducibilidad se limita al entorno indicado. No se ejecutó MVSEP, separación real, evaluación perceptual ni integración. **C7: NOT_EXECUTED.**
