"""Verifica el perfil inicial de tau_config por la CLI de C3."""
import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from auditorias.validacion_inv3.fixtures import corpus, write_json

PACKAGE = Path(__file__).resolve().parent
CLI = PACKAGE.parents[1] / "experimentos/v2_evaluaciones/elis/motor/c3_cli.py"


class TestInitialTauConfig(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = corpus(self.root)
        self.manifest.update(json.loads((PACKAGE / "config_ramas_ejemplo.json").read_text()))
        self.config = self.manifest["branch_sdv"]
        self.tau = self.config["tau_config"]
        self.assertEqual(self.tau, 1e-12)
        # 1 + tau puede redondearse hacia arriba. Construir los vecinos de la
        # frontera según el error real representado, no sumas decimales ideales.
        rounded = 1 + self.tau
        self.inside = (math.nextafter(rounded, 1) if rounded - 1 > self.tau else rounded)
        self.outside = math.nextafter(self.inside, math.inf)
        self.assertLessEqual(self.inside - 1, self.tau)
        self.assertGreater(self.outside - 1, self.tau)
        self.assertLess(self.outside - 1, self.config["safety_fallback"]["sum_tol"])

    def run_cli(self, manifest, name):
        path = self.root / f"{name}.json"
        write_json(path, manifest)
        out = self.root / name
        result = subprocess.run([sys.executable, str(CLI), str(path), str(out)],
                                capture_output=True, text=True, timeout=60)
        return result, out

    def set_mass(self, branch, field, mass):
        if field == "model_profiles":
            branch[field] = {"sdv0": [[0.5, mass - 0.5, 0.0], [1, 0, 0]]}
        else:
            branch[field] = {"e_quad": mass - 0.5, "e_proj": 0.5}

    def test_initial_profile_applies_nearest_admitted_mass(self):
        for field in ("model_profiles", "penalty_convex_weights"):
            self.set_mass(self.config, field, self.inside)
        result, out = self.run_cli(self.manifest, "accepted")
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "OUTPUTS_WRITTEN"), result.stderr)
        report = json.loads((out / "report.json").read_text())
        self.assertEqual(report["C7"], "NOT_EXECUTED")
        self.assertEqual(report["metric_definitions"]["tolerances"]["tau_config_by_branch"],
                         {"sdv": self.tau, "sdi": self.tau})
        effective = report["branches"]["sdv"]["config"]["penalty_convex_weights"]
        self.assertEqual(effective, {"e_proj": 0.5 / self.inside, "e_quad": (self.inside - 0.5) / self.inside})
        print(f"EVIDENCIA suma_admitida={self.inside.hex()} tau_config={self.tau.hex()}",
              flush=True)

    def test_rejects_next_float_in_each_validator_before_reading_mix(self):
        for field in ("model_profiles", "penalty_convex_weights"):
            with self.subTest(field=field):
                manifest = copy.deepcopy(self.manifest)
                self.set_mass(manifest["branch_sdv"], field, self.outside)
                manifest["mix_original"]["file_path"] = "missing-mix.wav"
                result, out = self.run_cli(manifest, field)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(field, result.stderr)
                self.assertIn("no convexa", result.stderr)
                self.assertFalse(out.exists())
                print(f"EVIDENCIA {field} suma_rechazada={self.outside.hex()} sin abrir Mix", flush=True)
