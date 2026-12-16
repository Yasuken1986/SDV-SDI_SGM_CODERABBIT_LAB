<!-- coderabbit-ai-generated:v1 -->

# C3 — campaña sintética K=5

**Resultado:** 5 PASS, 0 FAIL, 0 BLOCKED y 0 NOT_EXECUTED en cada uno de dos pases independientes; comparación de reproducibilidad PASS. El alcance es el piloto y los escenarios de abajo, sin aprobación operativa global ni perceptual. **C7: NOT_EXECUTED**.

Base exacta [e1aab67](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/e1aab67e68b0b54d3c3ada84632ef315d4be87bf), punta verificada de la rama de la adenda al iniciar. Se usó una copia de trabajo aislada en esa revisión. No hay diferencias bajo experimentos respecto a la primera base validada 5daa53e; los ocho cambios entre ambas bases son documentación, runners, fixtures y resultados históricos. Se cotejó la referencia V3.1 d772d234. No se reutilizaron resultados históricos como resultados nuevos ni se sobrescribieron.

## Plan y casos

Generar cinco expedientes y señales por rama a partir del esquema de procedencia histórico. Usar dos canales con tonos distintos (4096 muestras a 44.100 Hz), ganancias diferenciadas por modelo, perfiles y priors por ID y banda. Ejecutar el motor intacto y contrastar resultados con oráculos de admisión, softmax, síntesis, aislamiento y estados. Repetir en temporales nuevos.

| Caso | Comprobación | Resultado por pase |
| --- | --- | --- |
| K5-ABC | Cinco IDs en orden, hashes de señal y expedientes, sin rechazos. Priors y riesgos 5×2, perfiles 5×2×3, pesos 5×2049. Oráculo independiente de ponderación y proyección sobre espectros observados; comprueba el espectro entregado a OLA y contribución no nula de cada uno de los cinco modelos en ambas ramas. | PASS |
| K5-D | Cambiar L de la quinta guía SDV y, por separado, R de la quinta guía SDI. El canal opuesto y toda la otra rama conservan las muestras exactamente. También se comprueba el diagnóstico de pesos del canal opuesto. | PASS |
| K5-E1 | Offset declarado incompatible en SDV y SHA repetido en SDI. Cada rechazo queda en la posición prevista; la síntesis usa cuatro modelos admitidos por rama y prior renormalizado sobre esos IDs conforme al motor. | PASS |
| K5-E2 | Forzar un indicador no finito en SDV/L, primera trama y banda. Verificar motivo, banda, bins, cinco IDs y vector interpolado del prior en la traza. La otra rama no registra fallback. | PASS |
| K5-E3 | Reducir K a uno por rechazos, y a dos sin y con expediente del par exacto. Los dos primeros escenarios generan únicamente report.json, sin WAV; con expediente se obtienen ambos WAV. Se registran los rechazos y el motivo de suspensión. | PASS |
| Reproducibilidad | Comparar estados, diagnósticos, configuraciones, hashes de insumos y muestras y bytes de WAV salvo la fecha PEAK. | PASS |

Las tolerancias del oráculo son absolutas: 2e-15 para pesos y 2e-13 para coeficientes espectrales sin normalizar; el error máximo observado de estos últimos fue cero. Los cambios máximos de muestra del canal perturbado fueron 0,03772369 en SDV/L y 0,01754160 en SDI/R. Los demás canales comprobados conservaron identidad exacta. El valor τ_config = 1e-12 se verificó como el del piloto y no se alteró.

## Reproducción y comprobaciones

Entorno usado: Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Desde la raíz:

    PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /tmp/c3-operativo-venv/bin/python auditorias/validacion_inv3_k5/run.py > /tmp/c3-k5-resultados.json

El runner conserva hashes brutos por salida y una segunda huella que neutraliza exclusivamente los cuatro bytes de fecha del bloque RIFF PEAK. Verifica cada hash bruto contra el informe del motor y compara hashes de muestras float32 little endian. Si varía cualquier otro byte del WAV, la segunda huella detecta la divergencia. Solo las rutas absolutas de los temporales y la fecha PEAK se excluyen de la comparación; la generación de WAV sintéticos fija la fecha PEAK de las entradas para obtener expedientes reproducibles. Véase [resultados.json](resultados.json).

Durante el desarrollo, el primer intento falló al detectar WAV con SHA duplicado entre ramas debido a ganancias coincidentes. Tras corregir las ganancias del fixture, un segundo intento detectó que el escenario “sin expediente” heredaba uno del generador. Se corrigieron únicamente los fixtures; los dos pases finales son los registrados. No se detectó un defecto del motor en los casos cubiertos. El fallback se comprueba mediante inyección controlada y su traza, sin afirmar cobertura de todas las causas posibles. No se prueba calidad auditiva, material real, C7, Top-M, DES ni Viterbi. Los 48 PASS, D06 FAIL por identidad binaria RIFF/PEAK y D04 NOT_EXECUTED, más los 8 PASS de la adenda, conservan su alcance histórico y no se repitieron.
