<!-- coderabbit-ai-generated:v1 -->

# C1 — Fusión STFT compleja sintética

- Rama: `coderabbit/c1-complex-stft-v0-1/a1252bd4`.
- Base exacta y padre directo: `0cb3fb7d3b36cfaa96fe6f8cfef6bdadca6bad11`.
- Commit final: el commit que añade este informe (identificable con `git log -1 --format='%H %P' -- auditorias/validacion_c1_complex_stft/INFORME.md`). El SHA final se entrega con el enlace de publicación.

## Contrato y alcance

[Investigación 1 §§3.2, 6.2 y 6.3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L302) define los cinco esquemas y la suma compleja sobre una rejilla común. Se selecciona `fusion_domain: "complex_stft"` en la configuración de cada rama, sin `variant` global, `mask_extraction_mode` ni `epsilon`. CR-02 conserva sus dos variantes actuales. La admisión y exportación no cambian.

En cada trama se calcula `S_fusion = Σ(w_k · STFT(guía_k))` y, una vez reconstruida la retirada, `salida = Mix_original − iSTFT(S_fusion)`. La misma rejilla se usa para la verificación del Mix y para las guías. Se mantienen el padding de un FFT por lado, COLA/NOLA, la cobertura de bordes y el recorte a las N muestras originales. Se verifican espectros, suma, reconstrucción y resta finitos. El bucle conserva un espectro por guía y trama y un acumulador por canal, sin materializar K×T×F. Los pesos de `arithmetic` son implícitos; los otros cuatro esquemas reutilizan sus validadores y sus límites sin generar pesos desde la señal.

La suma conserva fase propia y cancelación. Las condiciones de fase conocidas de las señales sintéticas permiten verificar ese comportamiento. No se fija un umbral de fase ni se acredita coherencia acústica con entradas reales. Cualquier verificación de fase operativa para audio real necesitará evidencia y criterios autorizados; el roundtrip del Mix no la sustituye.

## Pruebas

| Prueba o grupo | Resultado definitivo |
| --- | --- |
| Referencia de DFT completa para los cinco esquemas | PASS |
| Linealidad, roundtrip estéreo y equivalencia con waveform para pesos constantes | PASS |
| Cancelación e independencia L/R | PASS |
| Parámetros, dimensiones, tramas, bins y claves incompatibles | PASS |
| Rechazo de espectro complejo no finito, incluso para guía de peso cero | PASS |
| Expediente Core-4 sintético: ambas ramas, configuración diferenciada, muestras, geometría y hashes WAV | PASS |
| El selector global no despacha complex_stft | PASS |
| Cinco regresiones dirigidas de waveform, máscaras y selector global | 5 PASS |

Las comparaciones analíticas reutilizan la tolerancia absoluta DFT del arnés proyectado para la misma rejilla pequeña (FFT 8, hop 2, raíz de Hann periódica). El test de PCM admite el error de cuantización de medio paso y el margen de redondeo del oráculo. No se añadieron tolerancias al motor. La [primera corrida](ejecucion_inicial.log) falló porque el caso temporal saltaba de 0,75 a 0,25 con límite de 0,25. Se corrigió solo la trama del fixture; el límite y el código de producción no cambiaron.

Selección final: **7 nuevas y 5 regresiones PASS; 0 FAIL, 0 BLOCKED y 0 casos seleccionados sin ejecutar**. Linux x86_64 Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. [Registro final](ejecucion.log).

Desde la raíz del repositorio, con las dependencias de `experimentos/consenso_1/requirements.txt` instaladas:

```bash
PYTHON=python3 bash auditorias/validacion_c1_complex_stft/comandos.sh
sha256sum -c auditorias/validacion_c1_complex_stft/SHA256SUMS
```

## Inventario y límites

Se modificó `experimentos/consenso_1/consenso.py` y se añadió `experimentos/consenso_1/tests/test_complex_stft.py`. Esta carpeta añade el informe, el script, dos logs y el manifiesto que identifica los demás archivos. CR-01, el selector de CR-02, Core-4 y el adaptador Termux permanecen intactos.

NOT_EXECUTED: audio real, evaluación perceptual, Android/Termux, MVSEP, modelos externos, C7, integración productiva y campañas históricas completas. D-12 permanece pendiente. La entrega requiere la auditoría de Cris.
