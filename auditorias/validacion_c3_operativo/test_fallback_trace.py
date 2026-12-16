"""Ejercita las guardas reales del gating y observa el producto de síntesis."""
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from auditorias.validacion_c3_operativo import test_operativo as shared


fixtures, inv = shared.fixtures, shared.inv


class TestFallbackTrace(unittest.TestCase):
    def check_fallback(self, cause, stage):
        captured = []
        original_gating, original_mask = inv._gating, inv._mask
        original_normalize, original_interp = inv._normalize, np.interp
        target_bin = 128
        injected = False

        # El producto real de síntesis nos da el vector efectivamente usado.
        class ObservedMask(np.ndarray):
            __array_priority__ = 1000

            def __rmul__(self, weights):
                if not captured:
                    captured.append(weights.copy())
                return weights * np.asarray(self)

        def mask(*args):
            return original_mask(*args).view(ObservedMask)

        def gating(*args):
            nonlocal injected
            if injected:
                return original_gating(*args)
            injected = True
            calls = {False: 0, True: 0}

            def normalize(values, *rest, check_total):
                calls[check_total] += 1
                target = (cause == "invalid_softmax" and not check_total
                          or cause == "invalid_smoothed_weights" and check_total)
                if target and calls[check_total] == 2:
                    values = np.full_like(values, np.nan)
                return original_normalize(values, *rest, check_total=check_total)

            def interp(*a, **kw):
                values = original_interp(*a, **kw)
                values[target_bin] = np.nan
                return values

            with ExitStack() as stack:
                stack.enter_context(patch.object(inv, "_normalize", side_effect=normalize))
                if cause == "invalid_interpolated_weights":
                    stack.enter_context(patch.object(np, "interp", side_effect=interp))
                return original_gating(*args)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(fixtures, "config", shared.TestConfiguration().config):
                manifest = fixtures.corpus(root)
            manifest["branch_sdv"]["prior_weights"] = {
                "sdv0": [0.25, 0.5], "sdv1": [0.5, 0.125], "sdv2": [0.25, 0.375],
            }
            path, out = root / "manifest.json", root / "out"
            fixtures.write_json(path, manifest)
            with patch.object(inv, "_gating", side_effect=gating), patch.object(inv, "_mask", side_effect=mask):
                inv.render_consensus(path, out)
            report = json.loads((out / "report.json").read_text())

        self.assertEqual((report["status"], report["C7"]), ("OUTPUTS_WRITTEN", "NOT_EXECUTED"))
        branch = report["branches"]["sdv"]
        trace = branch["diagnostics"]["effective_weight_fallbacks"]
        other = report["branches"]["sdi"]["diagnostics"]["effective_weight_fallbacks"]
        self.assertEqual(other["events"], [])
        self.assertEqual(trace["admitted_ids"], ["sdv0", "sdv1", "sdv2"])
        self.assertEqual(trace["coordinate_base"], 0)
        sha = hashlib.sha256(inv.io._json_bytes(branch["config"])).hexdigest()
        self.assertEqual(trace["config_sha256"], sha)
        applied, = captured
        self.assertEqual(applied.shape, (3, 2049))
        # La segunda banda empieza en ceil(500 * 4096 / 44100) = 47.
        interpolation = stage == "interpolation"
        bins = [target_bin] if interpolation else list(range(47, 2049))
        self.assertEqual([event["bin"] for event in trace["events"]], bins)
        self.assertEqual(trace["unique_replaced_bins"], len(bins))
        self.assertEqual(trace["band_events"], int(not interpolation))
        self.assertEqual(len(trace["vectors"]), len({tuple(v) for v in trace["vectors"]}))
        if not interpolation:
            self.assertLess(len(trace["vectors"]), len(bins))
        for event in trace["events"]:
            self.assertEqual(
                {k: v for k, v in event.items() if k not in ("bin", "effective_vector")},
                dict(branch="sdv", channel="L", frame=0, band=1, stage=stage, cause=cause,
                     weight_type="interpolated_prior", config_sha256=sha),
            )
            bin_index = event["bin"]
            vector = trace["vectors"][event["effective_vector"]]
            np.testing.assert_array_equal(vector, applied[:, bin_index])
            # Oráculo lineal independiente entre centros de banda, con bordes constantes.
            ratio = min(1, (bin_index * 44100 / 4096 - 250) / (11275 - 250))
            expected = np.array([.25, .5, .25]) + ratio * np.array([.25, -.375, .125])
            np.testing.assert_allclose(vector, expected, rtol=0, atol=5e-16)

        vector = trace["vectors"][trace["events"][bins.index(target_bin)]["effective_vector"]]
        self.assertNotEqual(vector, [.5, .125, .375])
        print("EVIDENCIA", json.dumps(dict(cause=cause, stage=stage, branch="sdv", channel="L",
                                         frame=0, band=1, bin=target_bin, config_sha256=sha,
                                         registered=vector, applied=applied[:, target_bin].tolist()),
                                     sort_keys=True), flush=True)

    def test_invalid_softmax(self):
        self.check_fallback("invalid_softmax", "decision")

    def test_invalid_smoothed_weights(self):
        self.check_fallback("invalid_smoothed_weights", "smoothing")

    def test_invalid_interpolated_weights(self):
        self.check_fallback("invalid_interpolated_weights", "interpolation")

    def test_band_matrix_cannot_be_recorded_as_bin_weights(self):
        trace = inv._FallbackTrace("sdv", ["a", "b"], {})
        with self.assertRaisesRegex(ValueError, "por modelo y bin"):
            trace.record(0, "L", np.full((2, 2), .5), [("invalid_softmax", 1)],
                         np.zeros(2049, dtype=bool), np.array([0, 47, 2049]))
        self.assertEqual(trace.report()["events"], [])
