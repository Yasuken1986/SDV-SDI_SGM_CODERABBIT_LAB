<!-- coderabbit-ai-generated:v1 -->

# Diagnóstico de C5: test_nominal_repetition en Termux

**Estado: fallo de la comparación histórica confirmado por el reporte de ejecución; C5 no queda aprobado.** La explicación más probable es la variación de redondeo entre entornos. Confianza alta en la fragilidad de la aserción exacta, moderada en la causa concreta de las ocho diferencias: faltan las cifras del dispositivo y una comparación aislada que distinga arquitectura, versión de biblioteca y compilación.

## Evidencia y alcance

En Android 16 / Termux, según el resultado aportado: 23 pruebas, 22 PASS y un FAIL. En [test_alcance_sintetico.py, líneas 54–60](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/5ca4cef2ef2cfa85393098aa282e8832e12abe43/experimentos/consenso_5/tests/test_alcance_sintetico.py#L54-L60), la igualdad de los dos diccionarios nominales en el mismo entorno pasa; la igualdad con el fixture histórico falla en la línea 58; el bucle posterior de comparación directa de archivos no se alcanza. Cada corrida había pasado las comprobaciones de éxito sintético y presencia de ambos WAV.

El [informe original](../INFORME.md) documenta Ubuntu 26.04.1 x86_64, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y gmpy2 2.2.2. El fixture entró en `2c07f9238ec7459c4c85ac54a835ba0f3f4b9069`. El Poco es AArch64 y Termux nativo; Python 3.14.6 y NumPy 2.5.4 fueron informados en el preflight anterior, no verificados para esta corrida de 23 pruebas. El historial prueba que la referencia procede de otro entorno; no permite atribuir el cambio a una biblioteca concreta.

## Ocho campos discrepantes

`A` = valor de Android; `H` = valor histórico. Los valores históricos de la tabla conservan las cifras del JSON consultado por campos con `jq --stream` (45 700 bytes en total). No se adjuntó ninguna de las ocho cifras Android en la evidencia disponible; por ello no es posible informar `A−H` exacto ni confirmar independientemente su magnitud. El reporte de Will las describe como muy pequeñas.

| Campo bajo branches | H | A | A−H |
|---|---:|---|---|
| branch_sdi.channels.L.delta_stft | 0.00011030613480171438 | No aportado | Pendiente |
| branch_sdi.channels.L.roundtrip.error | 2.719540995925826e-16 | No aportado | Pendiente |
| branch_sdi.channels.R.delta_stft | 0.00020133160877283717 | No aportado | Pendiente |
| branch_sdi.channels.R.roundtrip.error | 2.4121184051967834e-16 | No aportado | Pendiente |
| branch_sdv.channels.L.delta_stft | 0.00006142500387908517 | No aportado | Pendiente |
| branch_sdv.channels.L.roundtrip.error | 1.9553768291649237e-16 | No aportado | Pendiente |
| branch_sdv.channels.R.delta_stft | 0.00009837030003642655 | No aportado | Pendiente |
| branch_sdv.channels.R.roundtrip.error | 1.3043839948702241e-16 | No aportado | Pendiente |

## Interpretación y tolerancias

- **Roundtrip:** `Grid.check` calcula el error L2 relativo de señal original frente a STFT/inversa con ventana y solapamiento. El numerador cercano a cero es sensible al redondeo; una comparación relativa entre dos residuos minúsculos no expresa la calidad de la reconstrucción. El criterio real para señal no silenciosa es error finito y **≤ 1e-10**, con forma, finitud y NOLA conservadas. El silencio se comprueba por separado con reconstrucción exacta. No usar 1e-10 como tolerancia de las demás métricas. Por el camino de éxito descrito, los cuatro errores pasaron la guarda; falta documentar los valores y márgenes exactos en Android.
- **delta_stft:** es el residuo relativo entre el STFT retirado y el reanálisis de la estimación reconstruida. Incluye una discrepancia de consistencia del espectrograma, no solo ruido de redondeo. Se informa `evaluated` o `below_norm_floor`; el piso es una condición del denominador, no un máximo aceptable para delta. No hay un umbral de aceptación de esta métrica en el flujo examinado. Conservar estado, semántica de nulo y finitud/no negatividad del valor evaluado. Si se exige equivalencia numérica entre plataformas, primero acotar la perturbación de numerador y denominador para estas rejillas. Para cocientes `n/d` y `n'/d'` con denominadores positivos, la diferencia queda acotada por `(|n'-n| + |n/d|·|d'-d|)/d'`. Sin esas cotas o evidencia independiente representativa no se justifica un atol/rtol concreto; ocho diferencias de una corrida no bastan para elegirlo.
- Ambos caminos usan FFT de NumPy, operaciones de ventana y acumulación, resta y norma escalada. El [redondeo de coma flotante](https://docs.python.org/3/tutorial/floatingpoint.html) permite variaciones de los diagnósticos sin implicar un cambio en los PCM codificados. La localización de las ocho diferencias y la repetibilidad en el mismo equipo respaldan esa explicación; no prueban su origen exacto. **No hay evidencia aportada de que se haya excedido un criterio de síntesis**, y tampoco evidencia independiente completa para declarar equivalencia.

## WAV y toma de evidencia focalizada

La igualdad de los informes incluye los hashes registrados en `outputs`. Si los ocho campos son toda la diferencia histórica, los hashes registrados coincidieron con la referencia. La síntesis verifica cada WAV por relectura y digest al exportar. Aun así, la aserción directa del test quedó sin ejecutar y aquí no se recibieron WAV ni hashes calculados por separado en Termux: **identidad WAV independiente: no verificada**.

Referencias SHA-256 históricas:
- SDI.wav: `6814dc22c8d7078939618bb239ff1044e177115c976ccffe28f3b510bd7fe4e7`
- SDV.wav: `77b1af20b57aa89ae851f64b6034f6ec208c5f1442f3d96f97fb5a4515def9ff`

SHA-256 exacto es adecuado para exigir identidad del archivo; mantener la comparación sin tolerancia para la reproducibilidad en el mismo entorno y para cualquier compromiso explícito de identidad binaria histórica. Si difiere entre plataformas, comparar primero formato, frecuencia, canales, longitud y PCM decodificado exactamente para distinguir cabeceras de una diferencia de señal. PCM idéntico no significa archivo idéntico. No debilitar ninguna de esas comprobaciones a partir del fallo de dos métricas diagnósticas.

Si se conservaron ambos pares, ejecutar únicamente `sha256sum first/{SDI,SDV}.wav second/{SDI,SDV}.wav`. Si los borró la limpieza automática, esta propuesta invoca solo el caso artificial dos veces sin llamar a la aserción histórica; imprime ocho cifras por corrida y hashes leídos desde los WAV, sin volcar informes. Desde la raíz del commit investigado en Termux:

```sh
PYTHONPATH=.:experimentos/consenso_1:experimentos/consenso_1/tests:experimentos/integracion_c1_c6/tests python -B -s - <<'PY'
from hashlib import file_digest
from experimentos.consenso_5.tests.test_alcance_sintetico import ScopeTests, s

case = ScopeTests("test_nominal_repetition")
try:
    case.setUp()
    for name in ("first", "second"):
        dest = case.root / name
        mix = case.f.cfg["mix_original"]
        rep = s.synthesize(case.f.case, mix, case.rows, case.f.registry,
                           case.specs, dest, output_subtype="PCM_16")
        if rep["status"] != "PASS_LIMITED" or rep["scope"] != "synthetic":
            raise SystemExit(f'{name}: {rep["status"]} {rep.get("code")}')
        for branch in ("branch_sdi", "branch_sdv"):
            for ch in ("L", "R"):
                diag = rep["branches"][branch]["channels"][ch]
                print(name, branch, ch, repr(diag["delta_stft"]),
                      repr(diag["roundtrip"]["error"]))
        for wav in ("SDI.wav", "SDV.wav"):
            with (dest / wav).open("rb") as f:
                print(name, wav, file_digest(f, "sha256").hexdigest())
finally:
    case.doCleanups()
PY
```

## Recomendación y trazabilidad

**Conservar el fixture.** Si los valores y WAV confirman la hipótesis, actualizar en un cambio autorizado solo el test: separar reproducción binaria de la evaluación de métricas portables, ejecutar la comprobación WAV independientemente de la comparación diagnóstica y conservar las aserciones exactas de los demás campos. No regenerar la referencia desde Android para ocultar la diferencia. Si el WAV o los criterios reales difieren, investigar antes de relajar cualquier aserción.

Base `5ca4cef2ef2cfa85393098aa282e8832e12abe43`. [SHA-256 de los archivos examinados](SHA256_FUENTES). Solo se añaden este informe y el inventario; código y fixture intactos. No se ejecutó la suite, la toma focalizada, audio real, MVSEP ni C7.
