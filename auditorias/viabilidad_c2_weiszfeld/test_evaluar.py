"""One check for each of the two prespecified evaluation cases."""

import unittest

import numpy as np

from auditorias.viabilidad_c2_weiszfeld.evaluar import DISCRIMINANT, evaluate


class EvaluationTest(unittest.TestCase):
    def test_discriminant(self):
        result = evaluate()["discriminant"]
        self.assertEqual(result["coordinate_median"], [0.6, 0.2])
        self.assertGreater(result["distance"], 0.05)
        self.assertLess(result["geometric_cost_weiszfeld"], result["geometric_cost_coordinate_median"])
        self.assertLess(result["distance_between_runs"], 1e-10)
        for run in (result["weiszfeld"], result["mean_start_tighter"]):
            self.assertTrue(run["converged"])
            # Both final estimates are off the vertices: independently
            # check that the gradient of the exact objective is small.
            offsets = np.subtract(run["value"], DISCRIMINANT)
            gradient = (offsets / np.linalg.norm(offsets, axis=1)[:, None]).sum(axis=0)
            self.assertLessEqual(np.linalg.norm(gradient), run["tolerance"])

    def test_known_reference(self):
        result = evaluate()["utility"]
        self.assertTrue(result["weiszfeld_diagnostic"]["converged"])
        self.assertEqual(result["reference"], [0.45, 0.55])
        for entry in result["methods"].values():
            self.assertTrue(all(0 <= value <= 1 for value in entry["value"]))
            self.assertTrue(np.isfinite(entry["l2_error"]))
        methods = result["methods"]
        self.assertAlmostEqual(methods["median"]["l2_error"], 0.05)
        self.assertGreater(methods["weiszfeld"]["l2_error"],
                           max(methods[name]["l2_error"] for name in ("median", "huber", "tukey")))
