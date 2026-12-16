<!-- coderabbit-ai-generated:v1 -->

# C2 — Ejecución controlada con datos sintéticos

Esta guía usa la CLI existente. El [JSON de ejemplo](config.ejemplo.json) configura Huber para SDV y Tukey para SDI; los valores son de demostración y los SHA de marcador **deben reemplazarse**. El [contrato de entradas y salidas](ENTRADAS_Y_SALIDAS.md) explica los archivos y validaciones. El paquete no descarga ni ejecuta separadores.

## 1. Preparar el entorno

Desde la raíz del repositorio, con Python 3.10 o posterior (validado aquí con 3.14.4), NumPy y SoundFile con libsndfile disponible:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r experimentos/consenso_1/requirements.txt
python -m experimentos.consenso_2.consenso --help
```

Se reutiliza el archivo de dependencias de C1; no fija versiones. La comprobación documentada usó NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2 en Ubuntu 26.04.1.

## 2. Reproducir el recorrido sintético

Ejecutar desde la raíz, en Bash y con el entorno activo:

```bash
export C2_DEMO_DIR="$(mktemp -d)"
python - <<'PY'
import json
import os
from pathlib import Path

from experimentos.consenso_2.tests.test_consenso import Fixture

root = Path(os.environ["C2_DEMO_DIR"])
fixture = Fixture(root)
fixture.write_inputs()
config_path = Path("experimentos/consenso_2/ejecucion_controlada/config.ejemplo.json")
config = json.loads(config_path.read_text(encoding="utf-8"))
config["mix_original"] = fixture.cfg["mix_original"]
for branch in ("branch_sdv", "branch_sdi"):
    config[branch]["manifest"] = fixture.cfg[branch]["manifest"]
fixture.config.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
PY
python -m experimentos.consenso_2.consenso \
  "$C2_DEMO_DIR/case/config.json" "$C2_DEMO_DIR/out" \
  --trusted-review-path "$C2_DEMO_DIR/trust/registry.json"
```

El fixture existente escribe un Mix, diez guías sintéticas y sus expedientes. Selecciona MelBand `11` en SDV y `4` en SDI, una sola variante por rama. El bloque copia los descriptores calculados de esos archivos al ejemplo, manteniendo los parámetros de cada rama.

```text
$C2_DEMO_DIR/
  case/   config.json, mix.wav, sdv.json, sdi.json, guías y evidencias
  trust/  registry.json y respaldos de revisión
  out/    report.json y WAV de las ramas válidas
```

`out/` no debe existir al invocar la CLI; para repetir, elige otro nombre bajo el directorio temporal o genera un caso nuevo. Los documentos dentro de `case/` referencian rutas relativas a ese directorio; los respaldos del registro se resuelven desde `trust/`.

## 3. Verificar el resultado

En el ejemplo válido, el proceso retorna **0** y escribe `SDV.wav`, `SDI.wav` y `report.json` en `"$C2_DEMO_DIR/out"`. El informe debe mostrar `consensus: "C2"`, `profile: "core5"` y `status: "PASS_LIMITED"`. Cada WAV tiene 77 cuadros estéreo a 8 kHz, subtipo FLOAT.

Para comprobar automáticamente el éxito y el bloqueo sin mantener otro fixture:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v experimentos.consenso_2.tests.test_consenso.TestC2CLI
```

Si el proceso retorna **2** con informe `BLOCKED`, revisa `branches.sdv.reason` y `branches.sdi.reason` según la rama afectada. Una rama válida puede exportar su WAV aunque la otra quede bloqueada. El estado `PASS_LIMITED` confirma el recorrido con las validaciones implementadas; no certifica alineación acústica ni calidad perceptual. Audio real, evaluación auditiva, modelos, MVSEP y C7: `NOT_EXECUTED`.
