<!-- coderabbit-ai-generated:v1 -->

# C3 — primer incremento operativo

Esta rama implementa `mask_stft/subband_soft_gating` con `projected_real` o `magnitude_ratio`, bandas declaradas e independencia L/R y SDV/SDI. El HPSS es centrado y el suavizado temporal de pesos es causal. No implementa Top-M, DES, Viterbi ni compuerta vocal; la interpretación de M frente a K permanece abierta.

## Requisitos y configuración

Desde la raíz, con Python 3.14 y los paquetes fijados:

```bash
python3 -m venv /tmp/c3-venv
/tmp/c3-venv/bin/python -m pip install -r experimentos/v2_evaluaciones/elis/motor/requirements.txt
```

El manifiesto exige `mix_original`, `inst_estimates`, `voc_estimates`, `branch_sdv` y `branch_sdi`. Las rutas y referencias de procedencia y alineación son relativas al manifiesto y deben pertenecer a su directorio. Se comprueban integridad SHA-256, geometría WAV, identidad, sesión o hash de Mix, linaje, evidencia temporal y colisiones. El piloto usa 44.100 Hz, FFT 4096 y salto 1024; las entradas son estéreo y las guías se exigen FLOAT. La verificación de alineación es documental, no acústica.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ca6b23f1a0afacb2c4d34887b1e281842521aa410f6dfaa7f1a6f158347c5026 -->

Para comenzar con fixtures sintéticos, usa el [perfil inicial de ejemplo](config_ramas_ejemplo.json), que declara `tau_config=1e-12` en ambas ramas. Es un fragmento de manifiesto y un punto de partida provisional, pendiente de validación experimental. Cada rama debe declarar su valor finito y no negativo: el motor lo verifica antes de abrir el Mix y no asigna un valor por defecto. Se aplica a perfiles y penalizaciones; el prior explícito conserva `min(sum_tol, 1e-12)` y los pesos operativos conservan `sum_tol`. Véanse la [justificación, las pruebas de borde y la reserva M/K](M_K_Y_TAU_CONFIG.md).

<!-- /coderabbit-ai-generated:v1 -->

`prior_weights` ausente significa uniforme sobre los admitidos; un mapa explícito cubre los IDs declarados y debe ser positivo, finito y convexo por banda. Con dos entradas admitidas se exige un expediente que documente la complementariedad del par exacto; con menos de dos se suspende la rama.

## Ejemplo sintético

Los siguientes comandos reutilizan el fixture histórico; se crean solo señales y registros artificiales. Desde la raíz del repositorio:

```bash
export C3_FIXTURE_DIR="$(mktemp -d)"
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-venv/bin/python - <<'PY'
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path("auditorias/validacion_inv3").resolve()))
from fixtures import corpus, write_json

root = Path(os.environ["C3_FIXTURE_DIR"])
manifest = corpus(root)
example = json.loads(Path("auditorias/validacion_c3_operativo/config_ramas_ejemplo.json").read_text())
for key in ("branch_sdv", "branch_sdi"):
    manifest[key] = example[key]
write_json(root / "manifest.json", manifest)
PY
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-venv/bin/python experimentos/v2_evaluaciones/elis/motor/c3_cli.py "$C3_FIXTURE_DIR/manifest.json" "$C3_FIXTURE_DIR/out"
```

El destino no debe existir. Código 0 y `OUTPUTS_WRITTEN`: `out/SDV.wav`, `out/SDI.wav` y `out/report.json`. Código 2 y `SUSPENDED`: solo `report.json`, con rechazos, estados y motivos por rama. Código 1: error de configuración, integridad o E/S comunicado en stderr; puede no existir informe. El informe conserva el SHA de los bytes del manifiesto, parámetros por rama, métricas y eventos de fallback. C7 y validación experimental figuran `NOT_EXECUTED`.

## Pruebas

```bash
PYTHONDONTWRITEBYTECODE=1 /tmp/c3-venv/bin/python -m unittest -v auditorias.validacion_c3_operativo.test_operativo
```

Véase [informe de validación](INFORME.md). Este incremento y sus pruebas sintéticas no acreditan calidad auditiva, calibración ni una aprobación global de C3.
