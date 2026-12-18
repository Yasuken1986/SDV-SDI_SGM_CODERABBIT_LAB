"""Pruebas sintéticas de la frontera de admisión, sin archivos de audio."""
import copy
import json
import unittest
from unittest.mock import patch

import numpy as np

import adaptador_mascaras as adapter


def fixture(branch="branch_sdv", mode="projected_real", values=(0.1, 0.6, 0.9)):
    context = dict(branch=branch, target_scope=adapter.SCOPES[branch],
                   mask_extraction_mode=mode, mix_sha256="a"*64, grid_id="fixture-grid",
                   frames=2, bins=3, channels=["L", "R"], branch_config_sha256="b"*64,
                   dtype=np.dtype("float64").str)
    guides = []
    for i, v in enumerate(values):
        mask = np.full((2, 2, 3), v, dtype=np.float64)
        mask[1, 0, 1] = (v + .1) / 2
        guides.append(dict(**copy.deepcopy(context), guide_id=f"g{i}", model_id=f"m{i}",
                           model_config_sha256=str(i+1)*64, source_sha256=str(i+4)*64,
                           mask_sha256=adapter.mask_sha256(mask), mask=mask))
    return context, guides


class AdaptadorTest(unittest.TestCase):
    def test_sdv_projected_valido(self):
        ctx, guides = fixture()
        result, report = adapter.adaptar_mascaras(ctx, guides)
        expected = np.full((2, 2, 3), .6)
        expected[1, 0, 1] = .35
        np.testing.assert_array_equal(result, expected)
        self.assertEqual((report["status"], report["k_received"], report["k_validated"],
                          report["k_rejected"], report["k_admitted"], report["k_withheld"]),
                         ("PASS_LIMITED", 3, 3, 0, 3, 0))
        self.assertEqual(report["accepted_guide_ids"], ["g0", "g1", "g2"])
        self.assertEqual(report["admitted_metadata"][1]["model_config_sha256"], "2"*64)

    def test_sdi_magnitude_valido(self):
        ctx, guides = fixture("branch_sdi", "magnitude_ratio")
        actual, report = adapter.adaptar_mascaras(ctx, guides)
        self.assertEqual(report["context"]["target_scope"], "full_vocal_with_reverb")
        np.testing.assert_equal(actual[0], .6)

    def test_independencia_ramas(self):
        c1, g1 = fixture()
        c2, g2 = fixture("branch_sdi", "magnitude_ratio")
        out1, rep1 = adapter.adaptar_mascaras(c1, g1)
        out2, rep2 = adapter.adaptar_mascaras(c2, g2)
        g1[0]["target_scope"] = "full_vocal_with_reverb"
        self.assertEqual(adapter.adaptar_mascaras(c1, g1)[1]["status"], "BLOCKED")
        current2, rr2 = adapter.adaptar_mascaras(c2, g2)
        np.testing.assert_array_equal(out2, current2)
        self.assertEqual(rep2, rr2)
        g1[0]["target_scope"] = c1["target_scope"]
        g2[0]["mix_sha256"] = "f"*64
        self.assertEqual(adapter.adaptar_mascaras(c2, g2)[1]["status"], "BLOCKED")
        current1, rr1 = adapter.adaptar_mascaras(c1, g1)
        np.testing.assert_array_equal(out1, current1)
        self.assertEqual(rep1, rr1)

    def test_independencia_lr_y_no_mutacion(self):
        c, guides = fixture()
        previous = [g["mask"].copy() for g in guides]
        a, _ = adapter.adaptar_mascaras(c, guides)
        for g in guides:
            g["mask"][0] = .95
            g["mask_sha256"] = adapter.mask_sha256(g["mask"])
        snapshots = [g["mask"].copy() for g in guides]
        b, _ = adapter.adaptar_mascaras(c, guides)
        np.testing.assert_array_equal(a[1], b[1])
        np.testing.assert_equal(b[0], .95)
        self.assertTrue(any(not np.array_equal(x, y["mask"]) for x, y in zip(previous, guides)))
        for x, y in zip(snapshots, guides):
            np.testing.assert_array_equal(x, y["mask"])
            self.assertFalse(np.shares_memory(b, y["mask"]))

    def test_incompatibilidades_metadatos(self):
        cases = {"target_scope": "full_vocal_with_reverb", "mask_extraction_mode": "magnitude_ratio",
                 "mix_sha256": "f"*64, "grid_id": "otra-rejilla", "channels": ["R", "L"],
                 "branch": "branch_sdi", "branch_config_sha256": "c"*64,
                 "model_id": "", "source_sha256": "", "mask_sha256": "f"*64,
                 "model_config_sha256": "m"*64, "frames": True}
        for key, value in cases.items():
            with self.subTest(field=key):
                c, g = fixture()
                g[0][key] = value
                output, r = adapter.adaptar_mascaras(c, g)
                self.assertIsNone(output)
                self.assertEqual((r["k_validated"], r["k_rejected"], r["k_withheld"],
                                  r["k_admitted"]), (2, 1, 2, 0))
                self.assertEqual(r["reason"], "invalid_guide_in_batch")
                self.assertIn("mask_sha256_mismatch" if key == "mask_sha256" else key,
                              r["decisions"][0]["reasons"])

    def test_rechaza_forma_dtype_y_datos_no_finitos_o_rango(self):
        c, original = fixture()
        for bad, reason in ((np.zeros((2, 3, 2)), "mask_shape"),
                            (np.zeros((2, 2, 3), np.float32), "mask_dtype"),
                            (np.full((2, 2, 3), np.nan), "mask_nonfinite"),
                            (np.full((2, 2, 3), np.inf), "mask_nonfinite"),
                            (np.full((2, 2, 3), -np.inf), "mask_nonfinite"),
                            (np.full((2, 2, 3), -0.001), "mask_range"),
                            (np.full((2, 2, 3), 1.001), "mask_range"),
                            (np.ma.masked_array(np.zeros((2,2,3)), mask=True), "mask_type")):
            with self.subTest(reason=reason, value=str(bad.dtype)):
                g = copy.deepcopy(original)
                g[0]["mask"] = bad
                result, report = adapter.adaptar_mascaras(c, g)
                self.assertIsNone(result)
                self.assertIn(reason, report["decisions"][0]["reasons"])

    def test_k_insuficiente_y_duplicados(self):
        ctx, guides = fixture()
        output, report = adapter.adaptar_mascaras(ctx, guides[:2])
        self.assertIsNone(output)
        self.assertEqual((report["reason"], report["k_validated"], report["k_admitted"],
                          report["k_withheld"]), ("insufficient_k", 2, 0, 2))
        guides[0]["guide_id"] = guides[1]["guide_id"]
        output, report = adapter.adaptar_mascaras(ctx, guides)
        self.assertIsNone(output)
        self.assertEqual((report["k_rejected"], report["k_validated"], report["k_admitted"]),
                         (2, 1, 0))
        self.assertEqual(report["decisions"][0]["reasons"], ["duplicate_guide_id"])

    def test_no_reduce_k_automaticamente_si_sobran_guias_validas(self):
        ctx, guides = fixture(values=(.1, .4, .6, .8))
        guides[0]["grid_id"] = "otro"
        mask, report = adapter.adaptar_mascaras(ctx, guides)
        self.assertIsNone(mask)
        self.assertEqual((report["k_received"], report["k_validated"], report["k_rejected"],
                          report["k_withheld"], report["k_admitted"]), (4, 3, 1, 3, 0))
        self.assertEqual(report["reason"], "invalid_guide_in_batch")

    def test_llama_al_nucleo_y_no_lo_llama_con_rechazos(self):
        ctx, guides = fixture()
        with patch("adaptador_mascaras.mediana_mascaras", wraps=adapter.mediana_mascaras) as median:
            expected, report = adapter.adaptar_mascaras(ctx, guides)
            median.assert_called_once()
            self.assertEqual(median.call_args.args[0].shape, (3, 2, 2, 3))
            self.assertEqual(report["status"], "PASS_LIMITED")
        guides[0]["grid_id"] = "otra"
        with patch("adaptador_mascaras.mediana_mascaras") as median:
            self.assertIsNone(adapter.adaptar_mascaras(ctx, guides)[0])
            median.assert_not_called()

    def test_reproducibilidad(self):
        c, guides = fixture()
        first, report1 = adapter.adaptar_mascaras(c, guides)
        second, report2 = adapter.adaptar_mascaras(c, guides)
        self.assertEqual(first.tobytes(), second.tobytes())
        self.assertEqual(json.dumps(report1, sort_keys=True), json.dumps(report2, sort_keys=True))

    def test_rechaza_contexto_invalido_y_guia_incompleta(self):
        ctx, guides = fixture()
        for field, value in (("branch", "x"), ("channels", ["R", "L"]),
                             ("frames", 0), ("dtype", "object"), ("mix_sha256", "abc")):
            bad = copy.deepcopy(ctx)
            bad[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                adapter.adaptar_mascaras(bad, guides)
        del guides[0]["source_sha256"]
        self.assertEqual(adapter.adaptar_mascaras(ctx, guides)[1]["decisions"][0]["reasons"],
                         ["guide_fields"])


if __name__ == "__main__":
    unittest.main()
