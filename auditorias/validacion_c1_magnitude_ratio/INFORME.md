<!-- coderabbit-ai-generated:v1 -->

# C1 — Magnitude ratio V0.1

Base exacta: `8ed251766d32377a880917df4592444bdbdf8f3d`. Rama: `coderabbit/c1-magnitude-ratio-v0-1/a1252bd4`.

Configure cada rama con `fusion_domain: "mask_stft"`, `mask_extraction_mode: "magnitude_ratio"`, la rejilla STFT existente y `epsilon` explícito, finito, positivo y en unidades de amplitud. Se admite `arithmetic` o `static` con el vector validado existente. La máscara de cada guía es `clip(abs(S) / (abs(X) + epsilon), 0, 1)`; se verifican los intermedios antes de recortar. Se ponderan las máscaras recortadas y se reconstruye `(1 - M) * X` con la fase del Mix y la geometría original. Se conservan las guardas de reconstrucción del Mix, COLA/NOLA y recorte a N muestras. SDV y SDI tienen configuraciones propias; L y R se calculan por separado con pesos compartidos en cada rama.

La nueva ruta se activa mediante la configuración por rama **sin** `variant` global. CR-02 y el adaptador Termux siguen admitiendo sus dos variantes originales. Una rama que solicite la nueva ruta en modo unificado se bloquea con diagnóstico antes de usar su DSP; la otra puede conservar una exportación válida según el contrato existente. Las implementaciones DSP de `waveform` y `projected_real` quedan intactas. No se cambia D-12.

## Ejecución

Ubuntu 26.04.1 x86_64; CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2. Con las dependencias de `experimentos/consenso_1/requirements.txt`, desde la raíz:

```sh
export PYTHONPATH=experimentos/consenso_1/tests
python -B -m unittest -v test_magnitude_ratio
python -B -m unittest -v test_integracion_unificada.C1UnifiedTests.test_selects_avg_wave test_integracion_unificada.C1UnifiedTests.test_selects_projected_real test_static_weights.StaticWeightsTests.test_waveform test_static_weights.StaticWeightsTests.test_projected_real test_integracion_projected_real.C1ProjectedReal.test_B07_nonfinite_before_clip
```

- Nuevas: 4 PASS. La DFT completa independiente verifica el cálculo, el efecto de epsilon, clipping, ambos esquemas de pesos, aislamiento estéreo, muestras WAV y configuraciones separadas. Los valores de epsilon pertenecen exclusivamente a los fixtures.
- Regresiones: 5 PASS. Incluyen ambos dominios en aritmético y estático, y las guardas previas al clipping en proyectado.
- `pruebas.log` conserva el pase inicial: la importación directa de una clase de unittest arrastró accidentalmente diez pruebas de projected_real. El caso WAV nuevo usó un lector ligado a la longitud por defecto del fixture; se corrigió para contrastar la geometría real del caso. El pase expuso también que la base estática pasaba un argumento opcional extra a la prueba histórica de finitud: se restauró la forma de llamada aritmética sin cambiar el cálculo ni el test histórico.
- `NOT_EXECUTED`: restantes campañas históricas, adaptador en Termux, audio real, modelos, MVSEP, evaluación perceptual y C7.
