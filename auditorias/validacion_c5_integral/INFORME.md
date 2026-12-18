<!-- coderabbit-ai-generated:v1 -->

# C5 · Síntesis integral sintética de log_ratio_geom

Rama `coderabbit/c5-sintesis-integral/a1252bd4` de Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB. Base y padre directo `195663f0e88352b46967ed071c8c537cdf6123e4`; perfil anterior `f99dd9d0d09d35190e708f20d9612a788c61679f`. [Regla incorporada](../cierre_documental_c5/ROUNDTRIP_C5.md) · [Implementación](../../experimentos/consenso_5/sintesis.py) · [Pruebas y parámetros](../../experimentos/consenso_5/tests/test_sintesis.py).

**PASS_LIMITED para la ruta sintética** en el entorno descrito, pendiente de auditoría de Cris. Campaña final: **16 PASS, 0 FAIL, 0 BLOCKED y 0 NOT_EXECUTED** de los 16 métodos seleccionados. Los 18 abortos BLOCKED son operaciones negativas esperadas dentro de las pruebas; no se cuentan como éxitos de síntesis. El [primer log](ejecucion.log) registra 14 pruebas previas a reforzar la transacción, los diagnósticos y el arnés; excluido del total. [Log final íntegro](final.log) · [Informe nominal](report.json) · [Abortos](abortos.json). Los JSON se extrajeron del log final; los WAV temporales se regeneran con el arnés.

## Ejecución y evidencia

Se reutilizan la admisión documental de guías de `_ReviewedCase.admit`, las funciones auxiliares de lectura, ventanas, exportación PCM y residuo de C1, sin ejecutar los demás motores. El Mix tiene lectura propia para admitir silencio total. Cada guía declarada, incluso inactiva, necesita identidad, rol, SHA, geometría, solicitud, respuesta, descarga y revisión externa con artefacto vinculado al Mix y a la guía, desplazamiento, recorte y latencia residuales cero y polaridad coherente. Los registros son ficticios; el cotejo no mide alineación acústica. No se contacta a proveedores.

API `synthesize(root, mix, branches, registry, specs, destination, output_subtype=...)`. Destino nuevo en padre existente. Parámetros efectivos en report.json. Caso nominal: 61 frames estéreo a 8 kHz, PCM_16, cuatro guías por rama, pesos 0,1,2,3 por modelo en orden de manifiesto. SDV retira instrumental (FFT/hop 16/8, Hann periódica); SDI retira voz (12/5, raíz de Hann periódica). Pisos de amplitud 2⁻²⁸ y 2⁻³⁰; piso de potencia 2⁻⁴⁰; techo adimensional 2; piso Frobenius 10⁻¹². Parámetros de fixture sin calibración musical.

Se reserva el trabajo lógico con budget sin descontar inactivos: C=358, P=1432, 10740 unidades de intervalo y 26492 comparaciones presupuestadas. Sin cambios en certificador ni núcleo. El recorrido SDV-L/R, SDI-L/R, trama/bin certificó las 358 celdas nominales con intervalos de 128 bits. El espectro unilateral conserva DC y, si corresponde, Nyquist reales. La compuerta inclusiva devuelve retirada cero; fuera de ella se usa certified_retirement(X,g) tras validar rango y techo. No hay exigencia de complementariedad.

| Ámbito | Celdas | ε_rt | delta_stft |
|---|---:|---:|---:|
| branch_sdv L | 81 | 1.9553768291649237e-16 | 0.00006142500387908517 |
| branch_sdv R | 81 | 1.3043839948702241e-16 | 0.00009837030003642655 |
| branch_sdi L | 98 | 2.719540995925826e-16 | 0.00011030613480171438 |
| branch_sdi R | 98 | 2.4121184051967834e-16 | 0.00020133160877283717 |

| Prueba final (test_) | Oráculo y observación | Estado |
|---|---|---|
| roundtrips | 1,16,37,61 muestras × 3 rejillas × silencio, impulsos extremos, seno y suma; longitud, finitud, NOLA y límite cumplidos | PASS |
| stable_extremes | x frente a −x, subnormal mínimo y máximo finito: razón 2 | PASS |
| inclusive_limit_and_silence | Inyección: igualdad admitida, siguiente float rechazado y silencio alterado rechazado | PASS |
| phase_gate_cap_and_range | Fasores conocidos; tres retiradas cero incluyendo igualdad, ganancias 0.5, 1, 2 y techo; rechazos de energía y ganancia antes del techo | PASS |
| repeat_and_consistency | Dos corridas: WAV, hashes y reporte idénticos byte a byte; cuatro deltas positivos sin aborto | PASS |
| silent_mix | Expediente de Mix nulo, cuatro reconstrucciones de cero exactas, ambos WAV nulos | PASS |
| zero_retirement | Piso 10⁶: todas las celdas en fallback, delta nulo, salida igual al Mix | PASS |
| temporal_subtraction | Comparación exacta de las dos restas con estimaciones observadas antes de cuantizar y códigos PCM releídos | PASS |
| isolation | Cambiar SDV-L y SDI-R por separado altera solo la salida correspondiente | PASS |
| review_and_config | Rechazos de revisión, hash, techo, pisos, representación y pesos | PASS |
| nola_and_coverage | Saltos 12 y 13 con FFT 12: NOLA y hueco, cero visitas | PASS |
| failure_channels_and_inverse | Fallo de error L, longitud R, no finito SDI-R y retirada SDI-L inválida: aborto | PASS |
| rejection_prefix | Rechazo inyectado ordinal 4: cinco visitas, un rechazo | PASS |
| corrupt_temporary | Alteración de bytes detectada en relectura | PASS |
| export_abort | Fallo escribiendo SDI tras crear SDV privado: cero WAV publicados | PASS |
| publish_abort_and_no_replace | Fallo con dos WAV e informe privados; destino vacío existente protegido | PASS |

Publicación Linux: directorio privado en el mismo padre, verificación de cabeceras, muestras, SHA e informe, una transición renameat2 con RENAME_NOREPLACE. En excepción se limpia el área y se enlaza sin reemplazo el informe lateral `<destino>.failure.json`; si no se puede escribir se devuelve el diagnóstico con diagnostic_write_error. El informe conserva el prefijo confirmado. No se garantiza recuperación frente a terminación abrupta del proceso o pérdida del dispositivo. El perfil admite PCM_16/24 coincidente con el Mix; PCM_24 no se ejercitó en esta campaña. La certificación numérica cubre celdas y productos, no la FFT completa. No se midió rendimiento a escala musical.

## Reproducción desde la raíz

Ubuntu 26.04.1 x86_64, Python 3.14.4. Se reutilizó el entorno indicado; para recrearlo si no existe:

```bash
uv venv --python 3.14.4 /tmp/c1-avg-integ-venv
uv pip install --python /tmp/c1-avg-integ-venv/bin/python numpy==2.5.5 soundfile==0.14.0 gmpy2==2.2.2
```

Comando de la corrida final (redirigir a /tmp al reproducir para preservar la evidencia; los tiempos pueden variar):

```bash
PYTHONPATH=experimentos/consenso_1/tests PYTHONDONTWRITEBYTECODE=1 /tmp/c1-avg-integ-venv/bin/python -u -m unittest -v experimentos.consenso_5.tests.test_sintesis > auditorias/validacion_c5_integral/final.log 2>&1
sha256sum -c auditorias/validacion_c5_integral/SHA256SUMS
```

[Parche de implementación, pruebas y regla](sintesis.patch) aplicable desde la base con `git apply auditorias/validacion_c5_integral/sintesis.patch` tras copiarlo a la base. El parche completo del commit se obtiene añadiendo `.patch` al enlace GitHub del commit. [Inventario](SHA256SUMS) y [verificación](verificacion_sha256.log); inventario y su salida excluidos del propio inventario. Las dependencias locales heredadas están fijadas por el padre.

**NOT_EXECUTED**: N01–N16, campañas previas, canciones, audio real, modelos, MVSEP, evaluación perceptual, integración definitiva y C7. No se atribuye aprobación ni calidad musical.
