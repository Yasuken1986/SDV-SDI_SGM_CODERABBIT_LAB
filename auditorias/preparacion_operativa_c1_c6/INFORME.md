<!-- coderabbit-ai-generated:v1 -->

# Cierre de preparación operativa C1–C6

Base y padre directo: `1574dfe4a146cd8791bec8e2b08b500b042d07ce`. Rama: `coderabbit/preparacion-operativa-c1-c6/a1252bd4`. La rama fuente y main se conservan. No se ejecutó audio real, modelos, MVSEP ni C7.

| Consenso | Estado | Evidencia y alcance |
|---|---|---|
| C1 | PASS_LIMITED, heredado | Mismo motor, contrato y pruebas que en la base; no se repitió su validación. |
| C2 | PASS_LIMITED | Productor desde WAV ficticios, fórmulas contrastadas con FFT de referencia, rechazos por geometría, hash, forma y evidencia, aislamiento y salida sintética verificadas. |
| C3 | PASS_LIMITED | Extracción de puntajes reutilizable probada con C6. La prueba operativa existente verificó que su CLI sigue generando ambas salidas con independencia y reproducibilidad. |
| C4 | PASS_LIMITED, admisión | El nuevo modo coteja un expediente externo y reporta por rama. La modalidad de render sintético mantuvo su comportamiento. No se añadió una vía de render con audio real. |
| C5 | BLOCKED para síntesis | [Propuesta de síntesis](PROPUESTA_SINTESIS_C5.md) pendiente de ratificación. Núcleo y pruebas históricas intactos. |
| C6 | PASS_LIMITED | Preparación desde WAV artificiales, puntajes variables y reproducibles, soporte de uno y cuatro, rutas lineal y Huber con diagnóstico, aislamiento y rechazos. El agregador H3 permanece intacto. |

## Interfaces y dependencias

- **C2 y C6:** se amplía `run_synthetic` con `wav_estimates`, mapa de ramas a listas de guías, y `trusted_review`, archivo de revisión seleccionado por quien ejecuta. Mantiene el contrato anterior para máscaras preparadas sin esos campos. El descriptor de Mix, cada guía y el registro externo reutilizan los esquemas [del C1 existente](../../experimentos/consenso_1/consenso.py); `wav_estimates` usa claves `branch_sdv` y `branch_sdi`, mientras que cada fila usa `branch: "sdv"` o `"sdi"`, según el formato C1. Se comprueban rol, SHA-256, frecuencia, longitud, geometría, identidad, hashes de solicitudes y respuestas y de respaldo de revisión. Una guía con incoherencia bloquea su rama; un duplicado entre ramas bloquea las implicadas. Las ramas no comparten guías ni estadísticas. El Mix común se lee y coteja una sola vez en esta entrada.
- **Evidencia de alineación y polaridad:** además del registro original, cada guía necesita el control externo `alignment_and_polarity` con `result: "consistent"`, una referencia y un descriptor `artifact` que se relee por SHA-256 desde el directorio de confianza. Su JSON vincula `mix_sha256`, `estimate_sha256`, `role`, `residual_offset`, `residual_trim`, `residual_latency` y `polarity`. Solo admite los tres residuos enteros cero y polaridad `coherent`. El compromiso externo lo asigna el operador; el expediente no se selecciona a sí mismo como autoridad. Esto acredita identidad y trazabilidad bajo esa revisión de confianza. No demuestra por sí solo la alineación o la polaridad física contra una fuente de referencia, ni las corrige automáticamente.
- **C2:** cada rama declara `stft_params`, `fusion_domain: "mask_stft"`, `mask_extraction_mode: "projected_real"`, `projected_epsilon_power`, `method` y `params`. La proyección oficial de Inv. 1 que usa Inv. 2 incluye la cota a [0,1] tras dividir. El productor invoca esa misma función existente; no agrega otra etapa de clipping ni normaliza o altera datos. Reutiliza Transform de C1 y el adaptador y coordinador C2. La rejilla y el orden L/R de origen están ligados al Mix y a cada máscara.
- **C6 H3:** comparte la preparación anterior para `projected_real`, con K≥3. En lugar de `method/params`, declara `des` (bordes Hz, banda vocal, escalas, HPSS/transitorios, `des_scale>0`, afinidades, priors, coeficientes, penalizaciones y guardas) y `h3` (dominio exterior `soft_mask_proj`, agregador, margen, kernel, EMA y Huber cuando se use). Los IDs, dominios y bordes de bins se derivan del lote y de la configuración de bandas; se comprueba que la asignación Hz/bins concuerde. Salidas: `values(K,2,T,F)`, `total_scores(K,2,T,B)` y metadatos por guía. De I3 §3 se reutilizan HPSS, indicadores por rol y `log(prior)+des_scale*(alpha_reg*afinidad−alpha_pen*riesgo)` en la rejilla realmente usada, antes de cualquier softmax o suavizado de C3. H3 aplica sus propias reglas de elegibilidad, suavizado, soporte y Huber. Un indicador inválido bloquea la preparación de la rama: no se sustituyen puntajes por constantes ni se inventa un fallback de DES. Para eliminar la incompatibilidad de geometría y evitar duplicar la fórmula, se exponen en C3 el puntaje existente y los argumentos opcionales de rejilla y tiempo; los llamadores previos conservan su geometría y sus operaciones. Los cambios de imports habilitan el uso como paquete y conservan la ejecución histórica como script.
- **C4:** llamar `admit_c4_manifest(path, config_por_rama, trusted_review_path=…)`. El manifiesto tiene exactamente `admission_mode: "reviewed_real"`, `mix` y `branches` (el mismo esquema revisado anterior). Además de validar procedencia, separación, geometría, alineación y polaridad, comprueba reglas de configuración, K y prior nativos C4 por rama. No admite un flag `synthetic_fixture` como prueba. Siempre devuelve `processing: NOT_EXECUTED`; el CLI sintético conserva su esquema, sus restricciones y su DSP. C4 solo añade resolución de imports para su uso como paquete.

Los perfiles C2/C6 de esta entrega usan la infraestructura STFT/decodificación actual (WAV estéreo PCM_16, PCM_24 o FLOAT). La preparación conserva tensores completos que el consenso recibe hoy; no se ha medido memoria ni tiempo en canciones. Un expediente real debe llegar con evidencia externa de confianza. Esta rama no ejecuta ni autoriza campañas musicales y no cambia fórmulas ni valores calibrados.

## Pruebas

Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2; Ubuntu 26.04.1 (Linux x86_64, glibc 2.43), sin servicios ni archivos de música. Solo fixtures artificiales en temporales. [Pruebas nuevas: 6 PASS](ejecucion_nueva.log). [Regresión focalizada: 5 PASS](ejecucion_regresion.log). Cero fallos y cero casos seleccionados sin ejecutar en ambos resultados finales; no se repitieron las campañas previas. [Resultados por caso](resultados.json) y [SHA256SUMS](SHA256SUMS).

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_1/tests
/tmp/c1-avg-integ-venv/bin/python -m unittest -v experimentos.integracion_c1_c6.tests.test_preparacion
p=experimentos.integracion_c1_c6.tests.test_consensos.Integration
/tmp/c1-avg-integ-venv/bin/python -m unittest -v "$p.test_c2_and_c6_keep_native_irls_diagnostics" "$p.test_c2_mask_bridge_and_declared_mix" "$p.test_c3_operational_dispatch_and_independence" "$p.test_c4_operational_dispatch_and_independence" "$p.test_c6_mask_bridge_grid_and_partial_output"
sha256sum -c auditorias/preparacion_operativa_c1_c6/SHA256SUMS
```

**Pendientes antes de uso musical:** revisión independiente de Cris, expedientes reales acreditados, autorización explícita de uso y, en C4, una autorización aparte para habilitar una ejecución posterior a la admisión. C5 requiere ratificar la ruta y las guardas antes de implementar. C7: `NOT_EXECUTED`.
