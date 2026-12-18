"""Pruebas del incremento C3 con fixtures y oráculos históricos."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

REPO = Path(__file__).resolve().parents[2]
MOTOR = REPO / "experimentos/v2_evaluaciones/elis/motor"
OLD = REPO / "auditorias/validacion_inv3"
AD = REPO / "auditorias/adenda_validacion_inv3"
sys.path[:0] = [str(REPO), str(MOTOR), str(OLD), str(AD)]
import consenso_inv3 as inv
import fixtures
import auditorias.validacion_inv3.fixtures as package_fixtures

TEST_TAU = 1e-12  # Exclusivamente valor representativo de prueba.


def configured_config(original, role="vocal"):
    value = original(role)
    value["tau_config"] = TEST_TAU
    return value


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


historical = load("historical_inv3", OLD / "run.py")
addon = load("historical_addon_inv3", AD / "run.py")
OLD_CONFIG = fixtures.config
PACKAGE_CONFIG = package_fixtures.config


class TestConfiguration(unittest.TestCase):
    def config(self, role="vocal"):
        return configured_config(OLD_CONFIG, role)

    def test_required_explicit_and_validated_before_mix(self):
        for invalid in ("missing", None, -1, True, float("inf"), float("nan"), 10**400):
            with self.subTest(value=str(invalid)):
                manifest = dict(mix_original={}, inst_estimates=[], voc_estimates=[],
                                branch_sdv=self.config("instrumental"), branch_sdi=self.config())
                if invalid == "missing":
                    del manifest["branch_sdi"]["tau_config"]
                else:
                    manifest["branch_sdi"]["tau_config"] = invalid
                with patch.object(inv, "_input", side_effect=AssertionError("Mix abierto")):
                    with self.assertRaises(ValueError):
                        inv._prepare(manifest, Path("."), {})

    def test_inclusive_boundary_and_separation_from_sum_tol(self):
        tau = 0.125
        for mass in (np.nextafter(1.125, 1), 1.125):
            self.assertEqual(inv._config_mass([mass], "prueba", tau), mass)
        with self.assertRaises(ValueError):
            inv._config_mass([np.nextafter(1.125, 2)], "prueba", tau)
        cfg = self.config()
        cfg["tau_config"] = 0
        cfg["safety_fallback"]["sum_tol"] = 0.875
        cfg["penalty_convex_weights"] = {"e_proj": 0.125}
        with self.assertRaises(ValueError):
            inv._global_config(cfg, "vocal")
        cfg["penalty_convex_weights"] = {"e_proj": 1}
        inv._global_config(cfg, "vocal")

    def test_profiles_and_penalties_use_per_branch_tolerance(self):
        cfg = self.config()
        cfg["tau_config"] = 0.125
        cfg["model_profiles"] = {"A": [[1, 0.125, 0], [0, 1, 0]]}
        cfg["penalty_convex_weights"] = {"e_proj": 0.5, "e_quad": 0.625}
        effective, cuts, _ = inv._global_config(cfg, "vocal")
        prior, profiles = inv._weights_config(effective, ["A", "B"], {"A", "B"}, len(cuts)-1)
        np.testing.assert_allclose(profiles[0, 0], [1/1.125, 0.125/1.125, 0])
        np.testing.assert_allclose(prior, [[.5, .5], [.5, .5]])
        np.testing.assert_allclose(list(effective["penalty_convex_weights"].values()), [0.5/1.125, 0.625/1.125])
        strict = dict(effective, tau_config=0)
        with self.assertRaises(ValueError):
            inv._weights_config(strict, ["A", "B"], {"A", "B"}, len(cuts)-1)


class TestCLI(unittest.TestCase):
    def run_cli(self, manifest, out):
        return subprocess.run([sys.executable, str(MOTOR / "c3_cli.py"), str(manifest), str(out)],
                              capture_output=True, text=True, cwd=REPO, timeout=60)

    def test_complete_synthetic_and_suspension(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(fixtures, "config", self.config):
            root = Path(tmp)
            m = fixtures.corpus(root)
            source = root / "manifest.json"
            fixtures.write_json(source, m)
            out = root / "result"
            ok = self.run_cli(source, out)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(ok.stdout.strip(), "OUTPUTS_WRITTEN")
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(report["C7"], "NOT_EXECUTED")
            self.assertEqual(report["metric_definitions"]["tolerances"]["tau_config_by_branch"],
                             {"sdv": TEST_TAU, "sdi": TEST_TAU})
            self.assertEqual({p.name for p in out.iterdir()}, {"SDV.wav", "SDI.wav", "report.json"})
            m["inst_estimates"] = []
            fixtures.write_json(source, m)
            suspended = root / "suspended"
            result = self.run_cli(source, suspended)
            self.assertEqual((result.returncode, result.stdout.strip()), (2, "SUSPENDED"))
            self.assertEqual({p.name for p in suspended.iterdir()}, {"report.json"})

    @staticmethod
    def config(role="vocal"):
        return configured_config(OLD_CONFIG, role)

    def test_cli_missing_tau_and_existing_destination(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(fixtures, "config", self.config):
            root = Path(tmp)
            m = fixtures.corpus(root)
            del m["branch_sdv"]["tau_config"]
            path = root / "manifest.json"
            fixtures.write_json(path, m)
            bad = self.run_cli(path, root / "bad")
            self.assertEqual(bad.returncode, 1)
            self.assertFalse((root / "bad").exists())
            self.assertIn("tau_config", bad.stderr)
            out = root / "occupied"
            out.mkdir()
            (out / "sentinel").write_text("intacto")
            exists = self.run_cli(path, out)
            self.assertEqual(exists.returncode, 1)
            self.assertEqual((out / "sentinel").read_text(), "intacto")

    def test_magnitude_ratio_with_projected_other_branch(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(fixtures, "config", self.config):
            root = Path(tmp)
            manifest = fixtures.corpus(root)
            branch = manifest["branch_sdi"]
            branch["mask_extraction_mode"] = "magnitude_ratio"
            del branch["projected_epsilon_power"]
            branch["magnitude_epsilon_amplitude"] = 1.0
            path, out = root / "manifest.json", root / "ratio"
            fixtures.write_json(path, manifest)
            result = self.run_cli(path, out)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads((out / "report.json").read_text())
            self.assertEqual(report["branches"]["sdi"]["mask_epsilon"]["mode"], "magnitude_ratio")
            self.assertEqual(report["branches"]["sdv"]["mask_epsilon"]["mode"], "projected_real")
            mask = inv._mask(np.array([3+4j]), np.array([[3+4j]]), branch)
            np.testing.assert_allclose(mask, [[5/6]], rtol=0, atol=1e-15)


# Selección afectada por la configuración; adapta fixtures en memoria sin
# modificar el historial ni sus resultados.
HISTORICAL_IDS = ({f"A{i:02}" for i in range(1, 16)} |
                  {f"B{i:02}" for i in range(1, 26)} |
                  {"C01", "C02", "C03", "D01", "D02", "D03", "D05"})
ADDON_IDS = {"AD-A0", "AD-A1", "AD-B1", "AD-B2", "AD-B3", "AD-B4", "AD-C1", "AD-D1"}


class TestRegression(unittest.TestCase):
    pass


def regression_test(case, is_addon):
    def run(self):
        with tempfile.TemporaryDirectory() as tmp:
            if is_addon:
                with patch.object(package_fixtures, "config",
                                  lambda role="vocal": configured_config(PACKAGE_CONFIG, role)):
                    case[-1](Path(tmp), {})
            else:
                with patch.object(fixtures, "config", lambda role="vocal": configured_config(OLD_CONFIG, role)), \
                     patch.object(historical, "config", lambda role="vocal": configured_config(OLD_CONFIG, role)):
                    case[-1](Path(tmp))
    return run


for cases, ids, is_addon in ((historical.CASES, HISTORICAL_IDS, False),
                             (addon.CASES, ADDON_IDS, True)):
    selected = [case for case in cases if case[0] in ids]
    if {case[0] for case in selected} != ids:
        raise RuntimeError("No se encontraron todos los casos históricos seleccionados")
    for case in selected:
        setattr(TestRegression, "test_" + case[0].replace("-", "_"), regression_test(case, is_addon))


if __name__ == "__main__":
    unittest.main()
