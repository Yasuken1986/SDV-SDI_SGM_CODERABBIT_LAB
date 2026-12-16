<!-- coderabbit-ai-generated:v1 -->

# C1 — Admisión de stems Core-4

**Dictamen: PASS_LIMITED.** Corrección y regresión sintéticas; revisión independiente de Cris pendiente.

- Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`.
- Rama de publicación: `coderabbit/c1-core4-stems/a1252bd4`.
- Base exacta y padre del cambio: `68c472a0f9085676e2be7725e149c31a9ed3f1be`; blob base de `consenso.py`: `d5b48b7e4ca5eb43b24028c81afea2b9c4597844`.
- Commit final: el que añade este informe. Se puede obtener su SHA exacto con `git log -1 --format=%H -- auditorias/validacion_c1_motor/ADMISION_STEMS_CORE4.md` en la rama de publicación.

## Cambio

El piloto ya cotejaba la etiqueta declarada con la respuesta acreditada, pero dos etiquetas incorrectas e iguales podían pasar. Ahora `load_branch()` coteja la etiqueta acreditada con el mapa literal de C1 V2 §6.1 (`ac28b869d5073002f5844c9d750c41978658299b`), después de validar la configuración MVSEP y la procedencia. Si no coincide, solo la rama afectada queda `BLOCKED` por ese motivo. El informe indica ID de entrada, modelo, rama, rol, etiqueta observada y esperada. El perfil `custom` sigue sin aplicar el mapa.

| Modelo | Configuración | SDV (instrumental) | SDI (vocal) |
| --- | --- | --- | --- |
| M01_BS124 | 40:171 | `other` | `vocals` |
| M02_MEL | 48:11 o 48:4 | `other` | `vocals` |
| M03_POLAR124 | 123:163 | `instrumental` | `vocals` |
| M04_SUB | 146:189 | `instrum` | `vocals` |

Se conserva la comparación literal, sin normalizar mayúsculas ni espacios. No cambia el esquema de evidencia, las validaciones anteriores ni las vías DSP.

## Archivos

- `experimentos/consenso_1/consenso.py`: mapa y validación de admisión.
- `experimentos/consenso_1/tests/test_flujo_sintetico.py`: adaptación del fixture activo, cobertura explícita del mapa positivo y dos pruebas nuevas.
- `auditorias/validacion_c1_motor/ADMISION_STEMS_CORE4.md`: este informe.

## Validación

Suite activa C1 ejecutada localmente con Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2:

```bash
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 /tmp/c3-operativo-venv/bin/python -m unittest discover -s experimentos/consenso_1/tests -v
```

**24 PASS, 0 FAIL, 0 BLOCKED en la ejecución de pruebas** (dos métodos nuevos y 22 de regresión). Los bloqueos de motor esperados son resultados comprobados dentro de pruebas PASS: ocho subcasos (uno por modelo y rama), con respuesta, manifiesto, registro de procedencia y hashes coherentes. Cada caso verificó que solo la rama afectada queda bloqueada y sin WAV; la otra conserva su WAV y `PASS_LIMITED`. Se verificaron las ocho combinaciones aceptadas para ambas variantes MelBand, ambas vías DSP y `custom` con etiquetas ajenas al mapa.

No se ejecutó el runner histórico de 34 PASS ni se agregan pruebas a los conteos históricos. No se ejecutaron CI, campañas fuera de C1, audio real, MVSEP, modelos ni evaluación auditiva. **C7: `NOT_EXECUTED`**. La evidencia no acredita alineación acústica, calidad perceptual ni funcionamiento con archivos reales.
