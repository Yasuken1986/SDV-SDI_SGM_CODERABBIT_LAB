<!-- coderabbit-ai-generated:v1 -->

# C1: ponderación por bandas de frecuencia V0.1

## Alcance y trazabilidad

Base y padre previsto: `6921a048a183dfd45635e234d910c5595c609c37`. Rama: `coderabbit/c1-frequency-bands-v0-1/a1252bd4`. Se modifica exclusivamente el motor C1 autorizado y se añade el módulo de pruebas indicado. El adaptador Termux, CR-02, los demás consensos y los documentos y evidencias anteriores permanecen intactos.

`frequency_bands` se admite solo en `mask_stft` para `projected_real` y `magnitude_ratio`. Se validan matrices explícitas `alpha` (K × B, B ≥ 2) y `phi` (B × F), entradas numéricas reales, finitas y no negativas, y sumas por columna con tolerancia absoluta `1e-12`. Se calculan los pesos efectivos `W[k,f] = Σ_b alpha[k,b] phi[b,f]` y se comprueba nuevamente su no negatividad, finitud y suma unitaria por frecuencia. No hay normalización ni corrección silenciosa. Las configuraciones inválidas y el dominio waveform se bloquean.

Se reutilizan las extracciones, el recorte de máscaras y la síntesis existentes. Cada rama emplea su configuración y los mismos pesos por bin para ambos canales, calculados independientemente. El informe de rama incluye esquema, K, B, F, tolerancia, confirmaciones y la matriz efectiva realmente aplicada; el SHA-256 de configuración sigue en el informe general. No se calibran los pesos acústicamente.

## Entorno y comandos reproducibles

Ubuntu 26.04.1, x86_64, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2. Dependencias declaradas por `experimentos/consenso_1/requirements.txt`; se utilizó un entorno virtual local con esos paquetes. Desde la raíz del repositorio, con un Python que los tenga instalados:

```bash
PYTHONPATH=experimentos/consenso_1/tests python -B -m unittest -v test_frequency_bands
PYTHONPATH=experimentos/consenso_1/tests python -B -m unittest -v test_static_weights test_magnitude_ratio test_integracion_projected_real.C1ProjectedReal.test_B03_independence_direction test_integracion_projected_real.C1ProjectedReal.test_B04_analytic_bin test_integracion_projected_real.C1ProjectedReal.test_B07_nonfinite_before_clip test_integracion_unificada.C1UnifiedTests.test_selects_avg_wave test_integracion_unificada.C1UnifiedTests.test_selects_projected_real
```

Para esta ejecución concreta se sustituyó `python` por `/tmp/c1-frequency-bands-venv/bin/python`. Las entradas y los WAV eran sintéticos y temporales.

## Resultados ejecutados en Linux

| Grupo | Resultado | Evidencia |
| --- | --- | --- |
| Pruebas nuevas, pase inicial | 6 PASS, salida 0 | `pruebas_iniciales.log` |
| Pruebas nuevas, pase final | 7 PASS, 0 FAIL, salida 0 | `pruebas_nuevas.log` |
| Regresiones focalizadas | 15 PASS, 0 FAIL, salida 0 | `regresiones.log` |

Entre los dos pases nuevos se añadió un caso del borde de tolerancia y de no renormalización; no hubo fallos iniciales. Las pruebas comprueban dimensiones, sumas, valores inválidos, pesos efectivos y solapamiento, especialización, equivalencia con static, rechazo en waveform, determinismo y conservación de entradas. Una DFT y solapamiento-suma independientes contrastan las muestras de ambos modos, incluidos informes y archivos de las ramas SDV y SDI. Se perturba solo L para comprobar que R permanece inalterado. Las regresiones cubren static, magnitude_ratio, projected_real y selección unificada.

## Límites

Validación Android/Termux, campañas históricas completas, audio musical real, MVSEP, evaluación perceptual y C7: **NOT_EXECUTED**. Las pruebas son sintéticas en Linux y no prueban superioridad acústica ni cierran C1. No se implementaron complex_stft, generación adaptativa ni otros dominios o esquemas. La aceptación corresponde a Cris y Will.

## Archivos y hashes

`SHA256SUMS` identifica el código, la prueba, el informe y los registros. El propio manifiesto se identifica separadamente en la entrega para evitar una referencia circular.
