<!-- coderabbit-ai-generated:v1 -->

# C5 log_ratio_geom — certificación aislada y bloqueo de síntesis

**Estado: BLOCKED para la ruta integral; certificador de celda PASS_LIMITED en los casos listados.** Rama `coderabbit/c5-sintesis-certificada/a1252bd4`, base y padre directo `f99dd9d0d09d35190e708f20d9612a788c61679f`. Esta entrega no acredita la síntesis ni autoriza audio real.

## Bloqueo contractual

La [adenda ratificada §1](../cierre_documental_c5/ADENDA_PERFIL_SINTESIS_C5_LOG_RATIO_GEOM.md) exige una **regla de roundtrip con escala, métrica y tolerancia explícitas y ratificadas**; declara que no asigna tolerancias. La autorización solicita verificar el roundtrip y parámetros explícitos, pero no identifica esa regla. Un umbral elegido por la implementación o la adopción automática de las guardas de C1 sería una decisión nueva. Se solicitó al responsable la regla aprobada. Hasta recibirla permanecen bloqueados la integración STFT/iSTFT, resta temporal, exportación, publicación atómica y pruebas que dependen de esas fases.

La autorización sí permite preparar la certificación numérica independiente. [certificador.py](../../experimentos/consenso_5/certificador.py) evalúa celdas binarias64; **no es un motor de audio**, no implementa ni llama a la síntesis y no cambia `nucleo_log_ratios.py`. No se reejecutó N01–N16.

## Implementación parcial

- `certify_cell` valida tipos, pesos originales y componentes activos, comprueba energía exacta antes de la compuerta inclusiva y selecciona retirada nula válida bajo el piso. Entradas no finitas y energía fuera del rango se rechazan; una guía inactiva no interviene.
- Para cocientes iguales, usa cuadrados racionales exactos y búsqueda binaria sobre representaciones positivas binary64; decide puntos medios con paridad. Para cocientes diferentes, emplea MPFR 4.2.1 mediante gmpy2 2.2.2, raíces, logaritmos, productos, suma, división y exponencial con extremos dirigidos; recorre 128, 256, 512, 1024, 2048 y 4096 bits. Comprueba el rango antes del techo y devuelve `magnitude_precision_limit` si no puede decidir.
- `budget` comprueba límites 64 guías, C≤2²⁷ y P≤2²⁹; devuelve reservas lógicas. `certified_retirement` verifica rango del producto y redondea sus componentes conservando el signo del cero. Se distinguen `log_synthesis_resource_limit`, `log_synthesis_resource_exhausted` y `magnitude_precision_limit` en el alcance de estas funciones. La reserva efectiva de memoria, registro por prefijo y aborto del conjunto aún no están implementados.
- Las funciones no tienen estado compartido. La independencia y la atomicidad **del flujo completo** requieren pruebas después de conectar la síntesis; no se deducen de estas pruebas unitarias.

## Evidencia

Python 3.14.4; gmpy2 2.2.2, MPFR 4.2.1; mpmath 1.3.0 con backend Python puro (`MPMATH_NOGMPY=1`); Ubuntu 26.04.1 x86_64. El oráculo independiente aproxima a 300 o 500 decimales y se usa para comprobar fixtures, no como prueba universal de redondeo correcto. Los parámetros concretos de las fixtures, entradas y diagnósticos están en el [código de las pruebas](../../experimentos/consenso_5/tests/test_certificador.py).

Comando desde la raíz:

```bash
uv venv /tmp/c5-cert-venv
uv pip install --python /tmp/c5-cert-venv/bin/python -r experimentos/consenso_5/requirements-pruebas-certificacion.txt
MPMATH_NOGMPY=1 PYTHONDONTWRITEBYTECODE=1 /tmp/c5-cert-venv/bin/python -m unittest -v experimentos.consenso_5.tests.test_certificador
sha256sum -c auditorias/validacion_c5_certificada/SHA256SUMS
```

La ejecución real usó `/tmp/c1-avg-integ-venv/bin/python` con las mismas versiones. [Log completo](ejecucion.log) y [resultados individuales](resultados.json): 14 PASS, 0 FAIL, 0 BLOCKED y 0 NOT_EXECUTED entre las pruebas **ejecutadas del certificador**. No sumar estos resultados a campañas históricas.

| Cobertura solicitada | Estado concreto |
|---|---|
| Operador, pesos, cancelación, finitud y energía | PASS en las fixtures unitarias del log. La igualdad y límites incluyen d, Fmax y un único activo. |
| Precisión, oráculo y redondeo | PASS para casos algebraicos, 128 bits y un caso que necesita 256 bits. Punto medio comprobado con racional exacto. El límite de precisión se ejercitó mediante una agenda reducida inyectada en el arnés; no prueba un caso natural que agote 4096 bits. Las precisiones 512–4096 y casos naturales de agotamiento quedan NOT_EXECUTED. |
| Rango y techo; producto de fase | PASS para techo posterior al rango, q individual superior a Fmax con G finito y producto complejo verificable con rechazo de desborde. |
| STFT/iSTFT, NOLA, roundtrip, consistencia y resta temporal | BLOCKED por la regla de roundtrip pendiente; no implementados. |
| L/R y SDV/SDI completos, geometría, reproducibilidad de WAV | BLOCKED por falta de la ruta de síntesis. Se verificó únicamente repetición idéntica de una celda. |
| Fallos de escritura, reconstrucción, finalización y ausencia de WAV parciales | BLOCKED: no existe aún el publicador ni el informe de prefijo. Inyectar fallo de memoria en la celda solo verifica su clasificación. |

El `SHA256SUMS` identifica código, dependencias, prueba, resultado, informe y contrato base. [Salida del verificador](verificacion_sha256.log): se recalcularon efectivamente los hashes. La propia salida no está incluida en el inventario para evitar una dependencia circular.

**Pendiente de auditoría:** corrección matemática de la implementación de intervalos, límites de recursos, precedencias y su cobertura, además de la regla explícita de roundtrip y la implementación y campaña integrales. **No se declara C5 implementado ni apto para audio real.** No hubo modelos, MVSEP, WAV o canciones; C7 permanece `NOT_EXECUTED`.
