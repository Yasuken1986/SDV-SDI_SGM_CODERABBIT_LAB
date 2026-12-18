"""Oráculos complementarios del núcleo C3; solo datos sintéticos."""
import ast
import hashlib
import inspect
import io
import json
import unittest

import numpy as np

from soft_gating import _prepare, soft_gating
from test_soft_gating import fixture, run


def report_bytes(report):
    return json.dumps(report, sort_keys=True, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def array_bytes(array):
    buffer = io.BytesIO()
    np.save(buffer, array, allow_pickle=False)
    return buffer.getvalue()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def local_reduction(omega, risk):
    # S08 del plan es una fixture local: el valor 1 no atraviesa la guarda
    # contractual. Ejecutar la reducción de producción, sin copiar su fórmula
    # ni anular la guarda en una llamada al núcleo.
    frame_loop = ast.parse(inspect.getsource(soft_gating))
    block = next(
        band_loop.body[i:i + 2]
        for band_loop in ast.walk(frame_loop) if isinstance(band_loop, ast.For)
        for i, stmt in enumerate(band_loop.body)
        if isinstance(stmt, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "penalty" for target in stmt.targets)
    )
    scope = dict(np=np, omega=omega, risk=risk, k=1)
    exec(compile(ast.Module(body=block, type_ignores=[]), "<C3 local reduction>", "exec"), scope)
    return scope["penalty"][0]


class ComplementaryTests(unittest.TestCase):
    evidence = {}

    def test_s08_binary64_and_observable_fallback(self):
        config, cues, masks = fixture()
        keys = ("e_decay", "e_proj", "e_quad")
        tiny = 2.0 ** -52
        weights = dict(zip(keys, (0.5, 0.25, 0.25), strict=True))
        values = dict(zip(keys, (1.0, tiny, tiny), strict=True))
        permutation = keys[1:] + keys[:1]  # Sumando grande al final si no se ordena.
        risks = {key: np.zeros((3, 2, 3, 3), dtype=np.float64) for key in keys}
        for key in keys:
            risks[key][0, 0, 1, 1] = values[key]
        risk_cell = {key: risks[key][:1, 0, 1, 1] for key in keys}
        unsorted = {key: np.float64(weights[key]) for key in permutation}
        control = local_reduction(unsorted, risk_cell)
        self.assertEqual(control, np.nextafter(np.float64(0.5), np.float64(1.0)))

        observations = []
        for order in (keys, permutation):
            configured = dict(config, penalty_convex_weights={key: weights[key] for key in order})
            omega = _prepare(configured)[5]
            self.assertEqual(tuple(omega), keys)
            local = local_reduction(omega, risk_cell)
            self.assertEqual(local.dtype, np.dtype(np.float64))
            self.assertEqual(local.tobytes(), np.float64(0.5).tobytes())

            result, report = run(configured, cues, masks, risks)
            self.assertEqual(report["status"], "PASS_LIMITED")
            self.assertEqual(report["model_order"], ["A", "B", "C"])
            self.assertTrue(np.isnan(result["instant"][0, 1, 1]).all())
            self.assertEqual(
                [(e["channel"], e["frame"], e["band"], e["bin"], e["stage"], e["reason"])
                 for e in report["fallbacks"]],
                [("L", 1, 1, f, "instant", "invalid_indicator") for f in (2, 3)],
            )
            raw = json.dumps(configured, allow_nan=False, separators=(",", ":")).encode("utf-8")
            observations.append(dict(key_order=list(order), local_float64_hex=float(local).hex(),
                                     fixture_config_bytes_sha256=sha256(raw), report=report))
        self.assertNotEqual(observations[0]["fixture_config_bytes_sha256"],
                            observations[1]["fixture_config_bytes_sha256"])
        self.assertEqual(observations[0]["report"], observations[1]["report"])
        self.evidence["S08"] = dict(
            local_reduction="PASS", observed_decision="PASS", valid_cell_end_to_end="BLOCKED",
            blocked_reason="exact_fixture_risk_1_is_outside_half_open_domain",
            unsorted_control_float64_hex=float(control).hex(), observations=observations,
        )

    def test_fallback_structured_and_serialized_reproducibility(self):
        config, cues, masks = fixture()
        cues[0, 1, 1, 0] = np.nan  # Escenario con prior uniforme del informe original.
        first, first_report = run(config, cues, masks)
        second, second_report = run(config, cues, masks)
        self.assertEqual(first_report, second_report)
        self.assertEqual(first_report["status"], "PASS_LIMITED")
        self.assertEqual(report_bytes(first_report), report_bytes(second_report))
        self.assertEqual(first.keys(), second.keys())

        hashes = {}
        for stage, array in first.items():
            np.testing.assert_array_equal(array, second[stage])
            a, b = array_bytes(array), array_bytes(second[stage])
            self.assertEqual(a, b, stage)
            hashes[stage] = sha256(a)

        prior = np.full(3, 1.0 / 3.0, dtype=np.float64)
        self.assertTrue(np.isnan(first["instant"][0, 1, 1]).all())
        self.assertTrue(np.isnan(first["smoothed"][0, 1, 1]).all())
        events = first_report["fallbacks"]
        self.assertEqual([e["bin"] for e in events], [2, 3])
        for event in events:
            self.assertEqual(
                {k: v for k, v in event.items() if k not in {"bin", "vector_ref"}},
                dict(branch="branch_sdv", channel="L", frame=1, band=1, stage="instant",
                     reason="invalid_indicator", weight_type="interpolated_prior",
                     config_sha256=first_report["config_sha256"]),
            )
            applied = first["applied"][0, 1, event["bin"]]
            self.assertEqual(applied.tobytes(), prior.tobytes())
            np.testing.assert_array_equal(first_report["weight_vectors"][event["vector_ref"]],
                                          applied)
        self.evidence["fallback"] = dict(
            structured_equal=True, serialized_equal=True, npy_sha256=hashes,
            report_sha256=sha256(report_bytes(first_report)), report=first_report,
            candidate_instant_and_smoothed="unavailable", applied_prior=prior.tolist(),
        )


if __name__ == "__main__":
    import platform
    import subprocess
    import sys
    from pathlib import Path

    import test_soft_gating

    class Result(unittest.TextTestResult):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.passed = []

        def addSuccess(self, test):
            super().addSuccess(test)
            self.passed.append(test)

    suites = unittest.defaultTestLoader
    suite = unittest.TestSuite((suites.loadTestsFromTestCase(ComplementaryTests),
                               suites.loadTestsFromModule(test_soft_gating)))
    result = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    cases = {
        "PASS": result.passed,
        "FAIL": [case for case, _ in result.errors + result.failures],
        "BLOCKED": [],
        "NOT_EXECUTED": [case for case, _ in result.skipped],
    }
    data = dict(
        tested_head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        python=platform.python_version(), numpy=np.__version__, platform=platform.machine(),
        counts={status: len(tests) for status, tests in cases.items()},
        tests=[dict(name=case.id().rsplit(".", 2)[-2] + "." + case._testMethodName, status=status)
               for status, tests in cases.items() for case in tests],
        evidence=ComplementaryTests.evidence,
    )
    Path(sys.argv[1]).write_text(json.dumps(data, sort_keys=True, indent=2) + "\n",
                                encoding="utf-8")
    sys.exit(not result.wasSuccessful())
