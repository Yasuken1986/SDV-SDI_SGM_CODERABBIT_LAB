<!-- coderabbit-ai-generated:v1 -->

# C1 — Ponderación estática V0.1

Base exacta: `8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d`. Rama: `coderabbit/c1-static-weights-v0-1/a1252bd4`.

`static` exige por rama una lista explícita de K pesos numéricos, finitos y no negativos, en el orden de las guías del manifiesto. Se comprueba `abs(math.fsum(weights) - 1.0) <= 1e-12` en precisión binary64, sin renormalizar. El informe registra el vector aplicado en `weights_shared_lr`. SDV y SDI se configuran por separado; cada rama comparte el vector entre L y R.

- `waveform`: resta al Mix la suma ponderada de guías.
- `mask_stft/projected_real`: conserva la proyección y recorta cada máscara antes de ponderarla. Aplica la máscara residual al espectro del Mix y conserva sus guardas de análisis y reconstrucción.
- `arithmetic`: conserva el orden de acumulación y la división final. El selector CR-02, el adaptador Termux, Core-4 y los otros consensos no se modificaron.

## Validación sintética Linux

Ubuntu 26.04.1 x86_64, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Desde la raíz, con el entorno de Python que contiene las dependencias de `experimentos/consenso_1/requirements.txt`:

```sh
export PYTHONPATH=experimentos/consenso_1/tests
python -B -m unittest -v test_static_weights
python -B -m unittest -v test_integracion_unificada.C1UnifiedTests.test_selects_avg_wave test_integracion_unificada.C1UnifiedTests.test_selects_projected_real
```

- Nuevas: 6 de 6 superadas entre la ejecución del módulo y la repetición aislada del único caso afectado por la falta de configuración de la ruta del fixture. Se conserva la primera ejecución en `pruebas.log`.
- Regresiones: 2 de 2 superadas; las salidas aritméticas de CR-02 coinciden byte a byte con las de la entrada anterior en ambos dominios.
- `NOT_EXECUTED`: campañas históricas completas, pruebas del adaptador Termux, Android, audio real, MVSEP, evaluación perceptual y C7.

D-12 permanece abierto. El cambio no incorpora `prior_weights`, calibración ni otros esquemas; tampoco acredita calidad perceptual.
