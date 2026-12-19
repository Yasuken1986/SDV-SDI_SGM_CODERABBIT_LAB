<!-- coderabbit-ai-generated:v1 -->

# C1 — Ponderación conjunta tiempo y frecuencia

- Rama: `coderabbit/c1-time-frequency-v0-1/a1252bd4`.
- Base y padre directo: `e9471c3259274deb183b29de2237f556a57ce3a0`.
- Commit final: el commit que contiene este informe. Se identifica con `git log -1 --format='%H %P' -- auditorias/validacion_c1_time_frequency/INFORME.md`; su SHA se entrega junto al enlace publicado para evitar una autorreferencia en el árbol.

## Contrato implementado

En cada rama, declarar `fusion_domain: "mask_stft"`, `weighting_scheme: "time_frequency"` y el modo `projected_real` o `magnitude_ratio`. Los demás parámetros STFT y epsilon mantienen sus reglas existentes. Ejemplo de estructura para dos guías, dos bandas y dos tramas:

```json
{
  "alpha": [[0.75, 0.25], [0.25, 0.75]],
  "phi": [[1, 0.5, 0], [0, 0.5, 1]],
  "values": [[0.5, 0.75], [0.5, 0.25]],
  "max_delta_time": 0.5,
  "max_delta_frequency": 0.5
}
```

Estas cinco claves van dentro de `weights`. Las cantidades de tramas y bins del ejemplo ilustran las formas y deben coincidir con las del transform real. Se reutiliza `frequency_bands` para validar convexidad y obtener `w = alpha @ phi`, y la validación de forma, dominio numérico y convexidad temporal de `time_smooth` para `g`. Los límites se aplican a los pesos conjuntos finales, con comparación inclusiva en ambos ejes; no se aplican por separado a los factores.

En cada bin de cada trama se calcula `q = g * w` y se divide por su suma entre guías. Los productos diminutos se calculan con una escala común de potencia de dos que se cancela en el cociente. Las posiciones sin soporte conjunto se rechazan, igual que denominadores negativos o no finitos y sumas finales fuera de la tolerancia absoluta `1e-12`. No se reparan matrices ni se sustituyen pesos. Las infracciones se localizan en orden de trama, primero frecuencia y después tiempo; los índices de trama, bin y guía empiezan en cero.

La validación conserva solo dos matrices contiguas K×F; se vuelve a calcular una matriz por trama al extraer las máscaras de cada canal. Ambos canales reciben pesos idénticos, pero cada señal conserva su propio análisis y reconstrucción. El informe registra las dimensiones, los límites y ambos factores efectivos sin almacenar un tensor K×T×F. El contrato documentado en CR-02.1 §D.5 se mantiene: se selecciona únicamente la vía factorizada sobre máscaras existentes.

## Evidencia reproducible

Desde la raíz del repositorio, en un entorno de Python con las dependencias de `experimentos/consenso_1/requirements.txt`:

```bash
PYTHON=python3 bash auditorias/validacion_c1_time_frequency/comandos.sh
sha256sum -c auditorias/validacion_c1_time_frequency/SHA256SUMS
```

La ejecución observada usó Ubuntu 26.04.1 x86_64, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. El [registro](ejecucion.log) contiene la selección final completa. Una corrida preliminar pasó 6 pruebas nuevas y 5 regresiones; se añadió después el caso de subdesbordamiento, sin corregir ningún fallo de esa corrida.

| Selección final | PASS | FAIL | BLOCKED |
| --- | ---: | ---: | ---: |
| Pruebas nuevas | 7 | 0 | 0 |
| Regresiones focalizadas | 5 | 0 | 0 |

Una referencia racional escalar contrastó los pesos, y una DFT independiente verificó ambas salidas sintéticas. Las pruebas cubren, entre otros casos, soporte disjunto, productos subnormales, los límites inclusivos de ambos ejes e independencia L/R.

**NOT_EXECUTED:** campañas históricas completas, Android/Termux, audio real, evaluación perceptual, MVSEP, modelos externos, C7 e integración productiva. Los resultados no demuestran calibración acústica ni cierran C1. CR-02, Core-4, el adaptador y los contratos documentales permanecen intactos; D-12 sigue abierto.

## Archivos

- Modificado: `experimentos/consenso_1/consenso.py`.
- Añadido: `experimentos/consenso_1/tests/test_time_frequency.py`.
- Añadidos en esta carpeta: `INFORME.md`, `comandos.sh`, `ejecucion.log` y `SHA256SUMS`. El manifiesto identifica los otros cinco archivos; el commit Git identifica también el manifiesto.
