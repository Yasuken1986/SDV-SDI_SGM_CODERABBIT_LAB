<!-- coderabbit-ai-generated:v1 -->

# C2 — Verificación final de reproducibilidad

**Resultado: reproducido.** Se ejecutaron íntegros y en orden los tres bloques Bash del [README](../../experimentos/consenso_2/ejecucion_controlada/README.md) en una copia limpia extraída con `git archive` del commit `b9b6f23ed11d3b9bc0c9264f60aedb3d3aab7509`. No se modificaron la guía, el motor, las pruebas ni los fixtures.

## Entorno y comandos

Ubuntu 26.04.1, Python 3.14.4, entorno `.venv` nuevo. La instalación desde el archivo de requisitos resolvió NumPy 2.5.5, SoundFile 0.14.0 (libsndfile 1.2.2), cffi 2.1.1, pycparser 3.12 y typing_extensions 4.16.0. `python -m pip check` no encontró requisitos rotos.

1. `python3 -m venv .venv`, `source .venv/bin/activate`, `python -m pip install -r experimentos/consenso_1/requirements.txt` y `python -m experimentos.consenso_2.consenso --help`.
2. Bloque íntegro del README: `export C2_DEMO_DIR="$(mktemp -d)"`; el heredoc `python -` invoca `Fixture.write_inputs()` y sustituye los descriptores con sus hashes. Después ejecuta `python -m experimentos.consenso_2.consenso "$C2_DEMO_DIR/case/config.json" "$C2_DEMO_DIR/out" --trusted-review-path "$C2_DEMO_DIR/trust/registry.json"`.
3. `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v experimentos.consenso_2.tests.test_consenso.TestC2CLI`.

## Resultados observados

| Comprobación | Resultado |
| --- | --- |
| CLI del ejemplo | Código 0; `report.json` indica `C2`, `core5` y `PASS_LIMITED`; ambas ramas admitieron cinco guías. |
| `SDV.wav` | Huber IRLS; WAV FLOAT, 77 cuadros, 2 canales, 8.000 Hz. |
| `SDI.wav` | Tukey Biweight; WAV FLOAT, 77 cuadros, 2 canales, 8.000 Hz. |
| `TestC2CLI` válido | PASS: código 0 y dos WAV con la geometría esperada. |
| `TestC2CLI` con `sigma_min=0` en SDV | PASS: código 2, SDV `BLOCKED` con diagnóstico y sin WAV; SDI conserva su WAV. |

El fixture generó 44 archivos bajo `case/` (configuración, manifiestos, Mix, diez guías y evidencias), y dos bajo `trust/` (registro y respaldo). `out/` contenía exactamente `SDV.wav`, `SDI.wav` y `report.json`. La geometría se comprobó leyendo las cabeceras con `soundfile.info`.

## Incidencias y límites

Sin incidencias en esta ejecución limpia. Las dependencias no están fijadas en el archivo de requisitos; el resultado verifica las versiones indicadas. No se ejecutaron la suite completa, CI, otros entornos Python, audio real, modelos, MVSEP, evaluación perceptual ni C7. `PASS_LIMITED` se refiere al flujo sintético y no acredita calidad musical.
