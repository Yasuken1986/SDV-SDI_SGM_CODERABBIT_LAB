<!-- coderabbit-ai-generated:v1 -->

# C1: time_smooth v0.1

**Base y padre directo:** `42696f95dcc16800d0a32abf780e337befedc40c`. **Rama:** `coderabbit/c1-time-smooth-v0-1/a1252bd4`.

## Implementación

`time_smooth` admite únicamente `mask_stft` con `projected_real` o `magnitude_ratio`. Cada rama declara una matriz explícita `weights.values` de K guías por T tramas, en el orden de las guías admitidas y de los offsets de `Transform` (incluyendo las tramas de borde). Cada columna se aplica a todos los bins de esa trama en los dos canales, procesados por separado. Se conservan la extracción, el clipping de máscaras, epsilon y la reconstrucción existentes.

Se validan tipos numéricos sin booleanos, finitud, no negatividad, forma exacta, suma por columna con tolerancia absoluta `1e-12` y `abs(w[t] − w[t-1]) <= max_delta` en binary64, con límite inclusivo y sin tolerancia adicional. No se reparan, renormalizan ni interpolan pesos. Una configuración inválida bloquea su rama sin aplicar otro esquema. El informe registra el esquema, la matriz efectivamente aplicada, K, T y max_delta. El modo unificado conserva sus variantes históricas; para `magnitude_ratio` la configuración sigue siendo por rama sin selector global.

## Validación sintética

Ubuntu 26.04.1 x86_64, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2. Se preparó un entorno virtual con `python3 -m venv /tmp/c1-time-smooth-venv` y se instalaron las dependencias con `/tmp/c1-time-smooth-venv/bin/pip install -r experimentos/consenso_1/requirements.txt`.

Desde la raíz del repositorio:

```bash
PYTHON=/tmp/c1-time-smooth-venv/bin/python bash -x auditorias/validacion_c1_time_smooth/comandos.sh
sha256sum -c auditorias/validacion_c1_time_smooth/SHA256SUMS
```

El registro conserva los comandos y resultados; solo se omitió la traza de inicialización de PATH del sandbox.

| Grupo | PASS | FAIL | BLOCKED | NOT_EXECUTED en la selección |
| --- | ---: | ---: | ---: | ---: |
| Pruebas nuevas | 4 | 0 | 0 | 0 |
| Regresiones focalizadas | 12 | 0 | 0 | 0 |

Las pruebas contrastan ambos modos con una DFT independiente y solapamiento-suma para 19 muestras estéreo, FFT 8 y hop 2. Comprueban variación temporal efectiva, independencia L/R, determinismo y preservación de entradas, y rechazan formas, valores y configuraciones incompatibles. Se verifican además la aceptación del límite exacto de max_delta y la ausencia de renormalización dentro de la tolerancia admitida. Las regresiones cubren las dos extracciones existentes, ponderación estática y por frecuencia, guardas de finitud y despacho.

Termux, audio real, MVSEP, C7, pruebas auditivas y comparaciones musicales: **NOT_EXECUTED**. No se repitieron las campañas históricas completas. No se modificaron el adaptador Termux, Core-4, CR-02 ni los contratos de I1. Las pruebas no acreditan calibración acústica, superioridad ni cierre de C1.
